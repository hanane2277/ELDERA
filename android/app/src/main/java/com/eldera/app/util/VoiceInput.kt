package com.eldera.app.util

import android.app.Activity
import android.content.Intent
import android.speech.RecognizerIntent
import android.widget.Toast
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.platform.LocalContext

/**
 * Voice typing for users who cannot type (CR-29). Opens the phone's own speech-recognition screen
 * ("Speak now"), so the app needs no microphone permission; the recognised sentence is returned as text.
 * Returns null when the phone has no speech recogniser, so the screen simply shows no microphone.
 */
@Composable
fun rememberVoiceInput(prompt: String, onText: (String) -> Unit): (() -> Unit)? {
    val context = LocalContext.current
    val intent = remember(prompt) {
        Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, "en-US") // the app's language (English UI)
            putExtra(RecognizerIntent.EXTRA_PROMPT, prompt)
            putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
        }
    }
    val available = remember(intent) { intent.resolveActivity(context.packageManager) != null }
    val speaker = LocalSpeaker.current
    val launcher = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
        val text = result.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull()?.trim()
        when {
            result.resultCode == Activity.RESULT_OK && !text.isNullOrEmpty() -> onText(text)
            result.resultCode == Activity.RESULT_CANCELED && result.data == null -> Unit // closed by the user
            else -> Toast.makeText(context, NOT_HEARD, Toast.LENGTH_LONG).show()
        }
    }
    // The app's own voice must stop first, or the microphone would hear it instead of the user.
    return if (available) ({ speaker?.stop(); launcher.launch(intent) }) else null
}

private const val NOT_HEARD = "Sorry, I did not hear anything. Check the microphone and try again."

/** Adds spoken text to what is already typed (used for notes), or starts it with a capital letter. */
fun appendSpoken(current: String, spoken: String): String {
    val s = spoken.replaceFirstChar { it.uppercase() }
    return if (current.isBlank()) s else "${current.trimEnd()} $s"
}
