package com.eldera.app

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Modifier
import com.eldera.app.notify.NotificationHelper
import com.eldera.app.notify.OpenTarget
import com.eldera.app.ui.navigation.ElderaNavHost
import com.eldera.app.ui.theme.ElderaTheme
import com.eldera.app.util.LocalSpeaker
import com.eldera.app.util.rememberSpeaker

/** Single-activity app: every screen is a Compose destination in [ElderaNavHost]. */
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // White status-bar icons on the dark green header (CR-33).
        enableEdgeToEdge(statusBarStyle = androidx.activity.SystemBarStyle.dark(android.graphics.Color.TRANSPARENT))
        handleOpen(intent)
        setContent {
            ElderaTheme {
                // One text-to-speech engine shared by all screens (CR-23).
                CompositionLocalProvider(LocalSpeaker provides rememberSpeaker()) {
                    Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
                        ElderaNavHost()
                    }
                }
            }
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        handleOpen(intent)
    }

    /** Opened from a notification: remember where to go (SOS, chat, medicine…); the navigation goes there. */
    private fun handleOpen(intent: Intent?) {
        val type = intent?.getStringExtra(NotificationHelper.EXTRA_TYPE) ?: return
        val related = intent.getIntExtra(NotificationHelper.EXTRA_RELATED_ID, -1).takeIf { it > 0 }
        (application as ElderaApplication).container.pendingOpen.value = OpenTarget(type, related)
        intent.removeExtra(NotificationHelper.EXTRA_TYPE)
    }
}
