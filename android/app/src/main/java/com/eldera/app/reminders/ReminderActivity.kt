package com.eldera.app.reminders

import android.content.Context
import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.launch
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.eldera.app.R
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.components.SecondaryButton
import com.eldera.app.ui.theme.ElderaTheme
import com.eldera.app.ui.theme.SuccessGreen
import com.eldera.app.util.Speaker
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.util.Locale

/**
 * Full-screen medicine reminder (UC004): shown over the lock screen, with the picture, the medicine,
 * the dose read aloud, and two big buttons. Works without internet.
 */
class ReminderActivity : ComponentActivity() {

    private var speaker: Speaker? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setShowWhenLocked(true)
        setTurnScreenOn(true)
        val scheduleId = intent.getIntExtra(ReminderScheduler.EXTRA_SCHEDULE, -1)
        val doseAt = intent.getLongExtra(ReminderScheduler.EXTRA_DOSE_AT, 0)
        val count = intent.getIntExtra(ReminderScheduler.EXTRA_COUNT, 1)
        val snooze = intent.getIntExtra(ReminderScheduler.EXTRA_SNOOZE, 0)
        val item = ReminderStore(this).find(scheduleId) ?: return finish()
        speaker = Speaker(this)
        // Closed elsewhere (notification button, or the dose was missed): this screen goes away.
        lifecycleScope.launch { ReminderActions.doseClosed.collect { if (it == scheduleId) finish() } }
        val at = DateTimeFormatter.ofPattern("h:mm a", Locale.ENGLISH).format(Instant.ofEpochMilli(doseAt).atZone(ZoneId.systemDefault()))

        setContent {
            ElderaTheme {
                LaunchedEffect(Unit) {
                    kotlinx.coroutines.delay(800) // the speech engine needs a moment to start
                    speaker?.speak(item.spoken)
                }
                Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
                    Column(
                        Modifier.fillMaxSize().safeDrawingPadding().padding(28.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.spacedBy(16.dp, Alignment.CenterVertically),
                    ) {
                        Text(if (count > 1) "Reminder" else "Time for your medicine", style = MaterialTheme.typography.headlineSmall, textAlign = TextAlign.Center)
                        Box(Modifier.size(170.dp).background(Color.White, CircleShape), contentAlignment = Alignment.Center) {
                            Image(painterResource(R.drawable.pic_pill), contentDescription = null, modifier = Modifier.size(120.dp))
                        }
                        Text(item.name, style = MaterialTheme.typography.displaySmall, textAlign = TextAlign.Center)
                        Text(item.dosage, style = MaterialTheme.typography.headlineSmall, textAlign = TextAlign.Center)
                        item.instructions?.let { Text(it, style = MaterialTheme.typography.titleMedium, textAlign = TextAlign.Center) }
                        Text(at, style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        Spacer(Modifier.size(12.dp))
                        PrimaryButton("I took it", {
                            ReminderActions.taken(this@ReminderActivity, scheduleId, doseAt, count, snooze)
                            speaker?.speak("Well done.")
                            finish()
                        }, containerColor = SuccessGreen, icon = Icons.Filled.Check)
                        SecondaryButton("Remind me in $REPEAT_MINUTES ${if (REPEAT_MINUTES == 1L) "minute" else "minutes"}", {
                            ReminderActions.snooze(this@ReminderActivity, scheduleId, doseAt, count, snooze)
                            finish()
                        })
                    }
                }
            }
        }
    }

    /** The 2nd reminder of the same dose arrives while this screen is open: show it fresh. */
    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        recreate()
    }

    override fun onDestroy() {
        speaker?.shutdown()
        super.onDestroy()
    }

    companion object {
        fun intent(context: Context, scheduleId: Int, doseAt: Long, count: Int, snooze: Int) =
            Intent(context, ReminderActivity::class.java).apply {
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
                putExtra(ReminderScheduler.EXTRA_SCHEDULE, scheduleId)
                putExtra(ReminderScheduler.EXTRA_DOSE_AT, doseAt)
                putExtra(ReminderScheduler.EXTRA_COUNT, count)
                putExtra(ReminderScheduler.EXTRA_SNOOZE, snooze)
            }
    }
}
