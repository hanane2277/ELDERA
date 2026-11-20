package com.eldera.app.reminders

import android.app.AlarmManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Build
import android.util.Log
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import com.eldera.app.BuildConfig
import com.eldera.app.ElderaApplication
import com.eldera.app.R
import com.eldera.app.data.model.Medication
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.AppError
import com.eldera.app.data.remote.DoseLogBody
import com.eldera.app.notify.NotificationHelper
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import java.time.Instant
import java.time.LocalDate
import java.time.LocalTime
import java.time.ZoneId
import java.time.ZonedDateTime

/*
 * UC004 Receive Medication Reminder (CR-07). Reminders are LOCAL alarms (AlarmManager), so they ring even
 * without internet. Flow for one dose:
 *   1st reminder at the time -> "Taken" or "Snooze 15 min" (snooze = same reminder again later);
 *   no answer for 15 min -> 2nd reminder; no answer again for 15 min -> "missed".
 * Each dose ends as "taken" or "missed" and is sent to the server (queued while offline); a missed dose makes
 * the server tell the family (UC004 EF1).
 */

/** One daily time of one medicine, as kept on the phone. */
@Serializable
data class ReminderItem(
    val scheduleId: Int,
    val medicationId: Int,
    val name: String,
    val dosage: String,
    val instructions: String? = null,
    val time: String,
) {
    val spoken: String get() = "Time for your medicine. $name, $dosage.${instructions?.let { " $it." } ?: ""}"
}

fun Medication.toReminderItems(): List<ReminderItem> =
    times.map { ReminderItem(it.scheduleId, medicationId, name, dosage, instructions, it.time) }

/** Minutes between reminders (15 in the app; can be shortened for testing with REMINDER_REPEAT_MINUTES in local.properties). */
val REPEAT_MINUTES: Long get() = BuildConfig.REMINDER_REPEAT_MINUTES.toLong()

/** The next moment this "HH:mm" comes, today or tomorrow. */
fun nextOccurrence(time: String, now: ZonedDateTime = ZonedDateTime.now()): ZonedDateTime {
    val t = LocalTime.parse(time)
    val today = now.with(t).withSecond(0).withNano(0)
    return if (today.isAfter(now)) today else today.plusDays(1)
}

// ------------------------------------------------------------------ storage

/** Reminder list and not-yet-sent dose results, kept in SharedPreferences (survive restarts and reboots). */
class ReminderStore(context: Context) {
    private val prefs = context.applicationContext.getSharedPreferences("eldera_reminders", Context.MODE_PRIVATE)
    private val json = Json { ignoreUnknownKeys = true }

    var items: List<ReminderItem>
        get() = prefs.getString(KEY_ITEMS, null)?.let { runCatching { json.decodeFromString<List<ReminderItem>>(it) }.getOrNull() }.orEmpty()
        set(value) { prefs.edit().putString(KEY_ITEMS, json.encodeToString(value)).apply() }

    var pending: List<DoseLogBody>
        get() = prefs.getString(KEY_PENDING, null)?.let { runCatching { json.decodeFromString<List<DoseLogBody>>(it) }.getOrNull() }.orEmpty()
        set(value) { prefs.edit().putString(KEY_PENDING, json.encodeToString(value)).apply() }

    fun find(scheduleId: Int) = items.firstOrNull { it.scheduleId == scheduleId }

    fun clear() = prefs.edit().clear().apply()

    private companion object {
        const val KEY_ITEMS = "items"
        const val KEY_PENDING = "pending"
    }
}

// ------------------------------------------------------------------ alarms

class ReminderScheduler(private val context: Context) {
    private val alarms = context.getSystemService(AlarmManager::class.java)
    private val store = ReminderStore(context)

    /** Replaces the reminder list (after loading the medicines) and sets every daily alarm again. */
    fun sync(items: List<ReminderItem>) {
        val removed = store.items.map { it.scheduleId }.toSet() - items.map { it.scheduleId }.toSet()
        removed.forEach { cancelAll(it) }
        store.items = items
        items.forEach { scheduleDaily(it) }
    }

    /** After a reboot or time change: set the stored alarms again. */
    fun restore() = store.items.forEach { scheduleDaily(it) }

    /** Logout: no reminders for a user who is not logged in on this phone. */
    fun clear() {
        store.items.forEach { cancelAll(it.scheduleId) }
        store.clear()
    }

    fun scheduleDaily(item: ReminderItem, now: ZonedDateTime = ZonedDateTime.now()) {
        val at = nextOccurrence(item.time, now)
        set(at.toInstant().toEpochMilli(), pending(ReminderReceiver.ACTION_FIRE, item.scheduleId, KIND_DAILY, at.toInstant().toEpochMilli(), 1, 0, daily = true))
    }

    /** Snooze or 2nd reminder for the same dose. */
    fun scheduleRepeat(scheduleId: Int, doseAt: Long, reminderCount: Int, snoozeCount: Int) {
        val at = System.currentTimeMillis() + REPEAT_MINUTES * 60_000
        set(at, pending(ReminderReceiver.ACTION_FIRE, scheduleId, KIND_REPEAT, doseAt, reminderCount, snoozeCount))
    }

    /** "No answer" check REPEAT_MINUTES after a reminder rang. */
    fun scheduleFollowUp(scheduleId: Int, doseAt: Long, reminderCount: Int, snoozeCount: Int) {
        val at = System.currentTimeMillis() + REPEAT_MINUTES * 60_000
        set(at, pending(ReminderReceiver.ACTION_FOLLOW_UP, scheduleId, KIND_FOLLOW_UP, doseAt, reminderCount, snoozeCount))
    }

    fun cancelDose(scheduleId: Int) {
        alarms.cancel(pending(ReminderReceiver.ACTION_FIRE, scheduleId, KIND_REPEAT, 0, 0, 0))
        alarms.cancel(pending(ReminderReceiver.ACTION_FOLLOW_UP, scheduleId, KIND_FOLLOW_UP, 0, 0, 0))
    }

    private fun cancelAll(scheduleId: Int) {
        alarms.cancel(pending(ReminderReceiver.ACTION_FIRE, scheduleId, KIND_DAILY, 0, 0, 0))
        cancelDose(scheduleId)
        NotificationManagerCompat.from(context).cancel(notificationId(scheduleId))
    }

    private fun set(triggerAt: Long, operation: PendingIntent) {
        val exact = Build.VERSION.SDK_INT < Build.VERSION_CODES.S || alarms.canScheduleExactAlarms()
        if (exact) alarms.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, triggerAt, operation)
        else alarms.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, triggerAt, operation) // may ring a few minutes late
    }

    private fun pending(action: String, scheduleId: Int, kind: Int, doseAt: Long, count: Int, snooze: Int, daily: Boolean = false): PendingIntent {
        val intent = Intent(context, ReminderReceiver::class.java).apply {
            this.action = action
            putExtra(EXTRA_SCHEDULE, scheduleId)
            putExtra(EXTRA_DOSE_AT, doseAt)
            putExtra(EXTRA_COUNT, count)
            putExtra(EXTRA_SNOOZE, snooze)
            putExtra(EXTRA_DAILY, daily)
        }
        return PendingIntent.getBroadcast(context, scheduleId * 10 + kind, intent, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
    }

    companion object {
        const val EXTRA_SCHEDULE = "scheduleId"
        const val EXTRA_DOSE_AT = "doseAt"
        const val EXTRA_COUNT = "reminderCount"
        const val EXTRA_SNOOZE = "snoozeCount"
        const val EXTRA_DAILY = "daily"
        private const val KIND_DAILY = 0
        private const val KIND_REPEAT = 1
        private const val KIND_FOLLOW_UP = 2
        fun notificationId(scheduleId: Int) = 300_000 + scheduleId
    }
}

// ------------------------------------------------------------------ what happens when an alarm rings or a button is pressed

object ReminderActions {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val sendLock = Mutex()

    /** A dose was answered, snoozed or missed: an open reminder screen for it closes itself. */
    val doseClosed = kotlinx.coroutines.flow.MutableSharedFlow<Int>(extraBufferCapacity = 8)

    /** A reminder rings: notification (full screen when the phone is locked) + "no answer" check. */
    fun fire(context: Context, scheduleId: Int, doseAt: Long, count: Int, snooze: Int, daily: Boolean) {
        val store = ReminderStore(context)
        val scheduler = ReminderScheduler(context)
        val item = store.find(scheduleId) ?: return // medicine was removed
        if (daily) scheduler.scheduleDaily(item, ZonedDateTime.now().plusMinutes(1)) // tomorrow's reminder
        showReminder(context, item, doseAt, count, snooze)
        scheduler.scheduleFollowUp(scheduleId, doseAt, count, snooze)
    }

    fun taken(context: Context, scheduleId: Int, doseAt: Long, count: Int, snooze: Int) {
        ReminderScheduler(context).cancelDose(scheduleId)
        NotificationManagerCompat.from(context).cancel(ReminderScheduler.notificationId(scheduleId))
        doseClosed.tryEmit(scheduleId)
        record(context, DoseLogBody(scheduleId, Instant.ofEpochMilli(doseAt).toString(), "taken", count, snooze))
    }

    fun snooze(context: Context, scheduleId: Int, doseAt: Long, count: Int, snooze: Int) {
        ReminderScheduler(context).run { cancelDose(scheduleId); scheduleRepeat(scheduleId, doseAt, count, snooze + 1) }
        NotificationManagerCompat.from(context).cancel(ReminderScheduler.notificationId(scheduleId))
        doseClosed.tryEmit(scheduleId)
    }

    /** No answer: 1st reminder -> ring again; 2nd reminder -> the dose is missed. */
    fun noAnswer(context: Context, scheduleId: Int, doseAt: Long, count: Int, snooze: Int) {
        if (count < 2) {
            fire(context, scheduleId, doseAt, count + 1, snooze, daily = false)
        } else {
            NotificationManagerCompat.from(context).cancel(ReminderScheduler.notificationId(scheduleId))
            doseClosed.tryEmit(scheduleId)
            record(context, DoseLogBody(scheduleId, Instant.ofEpochMilli(doseAt).toString(), "missed", count, snooze))
        }
    }

    /** Saves the result on the phone first, then sends everything not yet sent. */
    fun record(context: Context, body: DoseLogBody) {
        val store = ReminderStore(context)
        store.pending = store.pending.filterNot { it.scheduleId == body.scheduleId && it.scheduledFor == body.scheduledFor } + body
        flush(context)
    }

    /** Sends queued dose results (called after each dose and when the app starts / reconnects). */
    fun flush(context: Context) {
        scope.launch {
            sendLock.withLock {
                val store = ReminderStore(context)
                if (store.pending.isEmpty()) return@withLock
                val container = (context.applicationContext as ElderaApplication).container
                if (container.sessionManager.token == null && container.sessionManager.restoreToken() == null) return@withLock
                for (body in store.pending) {
                    val r = container.medicationRepository.logDose(body)
                    // Keep it only if the server could not be reached; other errors (e.g. medicine deleted) will not get better.
                    if (r is ApiResult.Failure && r.error.code == AppError.NETWORK) break
                    store.pending = store.pending.filterNot { it == body }
                }
            }
        }
    }

    private fun showReminder(context: Context, item: ReminderItem, doseAt: Long, count: Int, snooze: Int) {
        if (!NotificationHelper.canNotify(context)) return
        val id = ReminderScheduler.notificationId(item.scheduleId)
        fun action(a: String, code: Int) = PendingIntent.getBroadcast(
            context, id * 10 + code,
            Intent(context, ReminderReceiver::class.java).apply {
                action = a
                putExtra(ReminderScheduler.EXTRA_SCHEDULE, item.scheduleId)
                putExtra(ReminderScheduler.EXTRA_DOSE_AT, doseAt)
                putExtra(ReminderScheduler.EXTRA_COUNT, count)
                putExtra(ReminderScheduler.EXTRA_SNOOZE, snooze)
            },
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )
        val fullScreen = PendingIntent.getActivity(
            context, id,
            ReminderActivity.intent(context, item.scheduleId, doseAt, count, snooze),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )
        val text = "${item.dosage}${item.instructions?.let { " · $it" } ?: ""}"
        val n = NotificationCompat.Builder(context, NotificationHelper.CHANNEL_MEDICINE)
            .setSmallIcon(R.drawable.ic_stat_pill)
            .setContentTitle(if (count > 1) "Reminder: take ${item.name}" else "Time for ${item.name}")
            .setContentText(text)
            .setCategory(NotificationCompat.CATEGORY_ALARM)
            .setPriority(NotificationCompat.PRIORITY_MAX)
            .setContentIntent(fullScreen)
            .setFullScreenIntent(fullScreen, true)
            .setOngoing(true)
            .addAction(0, "Taken", action(ReminderReceiver.ACTION_TAKEN, 1))
            .addAction(0, "Snooze $REPEAT_MINUTES min", action(ReminderReceiver.ACTION_SNOOZE, 2))
            .build()
        try {
            NotificationManagerCompat.from(context).notify(id, n)
        } catch (e: SecurityException) {
            Log.w("ElderaReminders", "No permission to show the reminder", e)
        }
    }
}

/** Receives the alarms, the notification buttons and "phone restarted". */
class ReminderReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val scheduleId = intent.getIntExtra(ReminderScheduler.EXTRA_SCHEDULE, -1)
        val doseAt = intent.getLongExtra(ReminderScheduler.EXTRA_DOSE_AT, 0)
        val count = intent.getIntExtra(ReminderScheduler.EXTRA_COUNT, 1)
        val snooze = intent.getIntExtra(ReminderScheduler.EXTRA_SNOOZE, 0)
        when (intent.action) {
            ACTION_FIRE -> ReminderActions.fire(context, scheduleId, doseAt, count, snooze, intent.getBooleanExtra(ReminderScheduler.EXTRA_DAILY, false))
            ACTION_TAKEN -> ReminderActions.taken(context, scheduleId, doseAt, count, snooze)
            ACTION_SNOOZE -> ReminderActions.snooze(context, scheduleId, doseAt, count, snooze)
            ACTION_FOLLOW_UP -> ReminderActions.noAnswer(context, scheduleId, doseAt, count, snooze)
            Intent.ACTION_BOOT_COMPLETED, Intent.ACTION_TIME_CHANGED, Intent.ACTION_TIMEZONE_CHANGED, Intent.ACTION_MY_PACKAGE_REPLACED -> {
                ReminderScheduler(context).restore()
                ReminderActions.flush(context)
            }
        }
    }

    companion object {
        const val ACTION_FIRE = "com.eldera.app.reminder.FIRE"
        const val ACTION_TAKEN = "com.eldera.app.reminder.TAKEN"
        const val ACTION_SNOOZE = "com.eldera.app.reminder.SNOOZE"
        const val ACTION_FOLLOW_UP = "com.eldera.app.reminder.FOLLOW_UP"
    }
}

/** Today's dose time of an item, as the same instant the reminder uses (for the "Today" list). */
fun doseInstantToday(time: String, zone: ZoneId = ZoneId.systemDefault()): Instant =
    LocalDate.now(zone).atTime(LocalTime.parse(time)).atZone(zone).toInstant()
