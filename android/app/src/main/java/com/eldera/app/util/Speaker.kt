package com.eldera.app.util

import android.content.Context
import android.speech.tts.TextToSpeech
import android.util.Log
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.remember
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.platform.LocalContext
import java.util.Locale

/**
 * Reads short texts aloud with Android's built-in text-to-speech engine (CR-23), so users who cannot
 * read can hear what each picture tile does. Works offline; speaks a little slower than normal.
 * If the phone has no English voice, [speak] simply does nothing.
 */
class Speaker(context: Context) : TextToSpeech.OnInitListener {

    private val tts = TextToSpeech(context.applicationContext, this)

    @Volatile
    var isReady = false
        private set

    override fun onInit(status: Int) {
        if (status != TextToSpeech.SUCCESS) {
            Log.w(TAG, "Text-to-speech engine not available (status $status)")
            return
        }
        val result = tts.setLanguage(Locale.US)
        isReady = result != TextToSpeech.LANG_MISSING_DATA && result != TextToSpeech.LANG_NOT_SUPPORTED
        tts.setSpeechRate(0.85f) // a little slower for elderly listeners
        Log.i(TAG, "Text-to-speech ready: $isReady")
    }

    /** Stops anything being read and reads [text]. */
    fun speak(text: String) {
        if (!isReady) {
            Log.w(TAG, "speak() ignored, engine not ready: $text")
            return
        }
        tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, "eldera-${text.hashCode()}")
    }

    /** Stops reading (e.g. when the user answers before the sentence ends). */
    fun stop() {
        if (isReady) tts.stop()
    }

    fun shutdown() {
        tts.stop()
        tts.shutdown()
    }

    private companion object {
        const val TAG = "ElderaSpeaker"
    }
}

/** One [Speaker] for the whole app, provided in MainActivity. */
val LocalSpeaker = staticCompositionLocalOf<Speaker?> { null }

@Composable
fun rememberSpeaker(): Speaker {
    val context = LocalContext.current
    val speaker = remember { Speaker(context) }
    DisposableEffect(speaker) { onDispose { speaker.shutdown() } }
    return speaker
}
