package com.eldera.app.notify

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.media.AudioAttributes
import android.media.RingtoneManager
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import com.eldera.app.MainActivity
import com.eldera.app.R
import com.eldera.app.realtime.LiveNotification

/**
 * Shows ELDERA notifications on the phone (UC017). The same code is used for notifications that arrive
 * over Socket.IO (app running) and over FCM (app closed), so they look the same.
 */
object NotificationHelper {

    const val CHANNEL_SOS = "sos"
    const val CHANNEL_MEDICINE = "medicine"
    const val CHANNEL_CHAT = "chat"
    const val CHANNEL_UPDATES = "updates"

    /** Extras of the intent that opens the app from a notification (see [OpenTarget]). */
    const val EXTRA_TYPE = "eldera.type"
    const val EXTRA_RELATED_ID = "eldera.relatedId"

    fun createChannels(context: Context) {
        val manager = context.getSystemService(NotificationManager::class.java)
        val alarm = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()
        manager.createNotificationChannels(listOf(
            NotificationChannel(CHANNEL_SOS, "Emergency alerts", NotificationManager.IMPORTANCE_HIGH).apply {
                description = "Someone you care for pressed the SOS button"
                setSound(RingtoneManager.getDefaultUri(RingtoneManager.TYPE_ALARM), alarm)
                enableVibration(true)
                vibrationPattern = longArrayOf(0, 800, 400, 800, 400, 800)
            },
            NotificationChannel(CHANNEL_MEDICINE, "Medicine reminders", NotificationManager.IMPORTANCE_HIGH).apply {
                description = "Time to take your medicine"
                setSound(RingtoneManager.getDefaultUri(RingtoneManager.TYPE_ALARM), alarm)
                enableVibration(true)
            },
            NotificationChannel(CHANNEL_CHAT, "Messages", NotificationManager.IMPORTANCE_HIGH).apply {
                description = "New chat messages"
            },
            NotificationChannel(CHANNEL_UPDATES, "Updates", NotificationManager.IMPORTANCE_DEFAULT).apply {
                description = "Care requests, approvals and other updates"
            },
        ))
    }

    fun canNotify(context: Context): Boolean =
        android.os.Build.VERSION.SDK_INT < 33 ||
            ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED

    fun channelFor(type: String): String = when (type) {
        "sos", "sos_update" -> CHANNEL_SOS
        "chat" -> CHANNEL_CHAT
        "medication_missed", "medication" -> CHANNEL_MEDICINE
        else -> CHANNEL_UPDATES
    }

    /** Intent that opens the app on the right screen for this notification. */
    fun openAppIntent(context: Context, type: String, relatedId: Int?, requestCode: Int): PendingIntent {
        val intent = Intent(context, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_SINGLE_TOP
            putExtra(EXTRA_TYPE, type)
            relatedId?.let { putExtra(EXTRA_RELATED_ID, it) }
        }
        return PendingIntent.getActivity(context, requestCode, intent, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
    }

    fun show(context: Context, n: LiveNotification) {
        if (!canNotify(context)) return
        // One notification per chat partner / alert, so new ones replace old ones instead of piling up.
        val id = when (n.type) {
            "chat" -> 100_000 + (n.relatedId ?: 0)
            "sos", "sos_update" -> 200_000 + (n.relatedId ?: 0)
            else -> n.notificationId ?: (n.title + n.message).hashCode()
        }
        val urgent = n.type == "sos"
        val builder = NotificationCompat.Builder(context, channelFor(n.type))
            .setSmallIcon(if (urgent) R.drawable.ic_stat_sos else R.drawable.ic_stat_eldera)
            .setContentTitle(n.title)
            .setContentText(n.message)
            .setStyle(NotificationCompat.BigTextStyle().bigText(n.message))
            .setAutoCancel(true)
            .setContentIntent(openAppIntent(context, n.type, n.relatedId, id))
            .setPriority(if (urgent) NotificationCompat.PRIORITY_MAX else NotificationCompat.PRIORITY_HIGH)
            .setCategory(
                when (n.type) {
                    "sos" -> NotificationCompat.CATEGORY_ALARM
                    "chat" -> NotificationCompat.CATEGORY_MESSAGE
                    else -> NotificationCompat.CATEGORY_STATUS
                },
            )
        if (urgent) builder.setColor(0xFFC62828.toInt()).setColorized(true).setOngoing(false)
        try {
            NotificationManagerCompat.from(context).notify(id, builder.build())
        } catch (_: SecurityException) {
            // Permission was removed in the meantime: the notification stays in the in-app list.
        }
    }

    fun cancelChat(context: Context, userId: Int) = NotificationManagerCompat.from(context).cancel(100_000 + userId)
}

/** Where to go when the app is opened from a notification. */
data class OpenTarget(val type: String, val relatedId: Int?)
