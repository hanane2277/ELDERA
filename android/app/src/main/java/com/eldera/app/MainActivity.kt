package com.eldera.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Modifier
import com.eldera.app.ui.navigation.ElderaNavHost
import com.eldera.app.ui.theme.ElderaTheme
import com.eldera.app.util.LocalSpeaker
import com.eldera.app.util.rememberSpeaker

/** Single-activity app: every screen is a Compose destination in [ElderaNavHost]. */
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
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
}
