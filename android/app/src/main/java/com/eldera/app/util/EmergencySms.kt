package com.eldera.app.util

import android.Manifest
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.telephony.SmsManager
import androidx.core.content.ContextCompat

/** What happened to the offline SOS text (CR-40). */
data class SmsOutcome(
    /** The SMS left the phone by itself. */
    val sent: Boolean,
    /** The emergency contact's number, or null when the user has none. */
    val to: String? = null,
    val contactName: String? = null,
    /** No SMS permission: the messages app was opened with the text ready; the user presses Send. */
    val openedApp: Boolean = false,
)

/**
 * CR-40 Offline SOS: when the ELDERA server cannot be reached (no internet), the SOS alert is sent as a normal text
 * message to the elderly user's emergency contact, with the place and a map link. SMS works without mobile data.
 */
class EmergencySms(private val context: Context) {

    fun hasPermission(): Boolean =
        ContextCompat.checkSelfPermission(context, Manifest.permission.SEND_SMS) == PackageManager.PERMISSION_GRANTED

    fun send(userName: String, contactName: String?, contactPhone: String?, location: GeoPoint?, place: String?): SmsOutcome {
        val phone = contactPhone?.takeIf { it.isNotBlank() } ?: return SmsOutcome(sent = false)
        val text = message(userName, location, place)
        if (hasPermission()) {
            val sent = runCatching {
                @Suppress("DEPRECATION")
                val sms = context.getSystemService(SmsManager::class.java) ?: SmsManager.getDefault()
                sms.sendMultipartTextMessage(phone, null, sms.divideMessage(text), null, null)
            }.isSuccess
            if (sent) return SmsOutcome(sent = true, to = phone, contactName = contactName)
        }
        // No permission (or sending failed): open the messages app with the text ready.
        val opened = runCatching {
            context.startActivity(
                Intent(Intent.ACTION_SENDTO, Uri.parse("smsto:$phone")).putExtra("sms_body", text).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
            )
        }.isSuccess
        return SmsOutcome(sent = false, to = phone, contactName = contactName, openedApp = opened)
    }

    companion object {
        /** The text that is sent; kept short so it fits in one or two SMS. */
        fun message(userName: String, location: GeoPoint?, place: String?): String = buildString {
            append("EMERGENCY (ELDERA): $userName needs help now.")
            place?.takeIf { it.isNotBlank() }?.let { append(" Place: $it.") }
            location?.let { append(" Map: https://maps.google.com/?q=%.5f,%.5f".format(java.util.Locale.ROOT, it.latitude, it.longitude)) }
            append(" Please call or go there. (Sent by SMS: no internet.)")
        }
    }
}
