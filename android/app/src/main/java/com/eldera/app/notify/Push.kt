package com.eldera.app.notify

import android.content.Context
import android.util.Log
import com.eldera.app.ElderaApplication
import com.eldera.app.realtime.LiveNotification
import com.google.firebase.FirebaseApp
import com.google.firebase.messaging.FirebaseMessaging
import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.tasks.await

/**
 * Firebase Cloud Messaging (UC017, CR-11). Active only when the app was built with google-services.json;
 * otherwise [isAvailable] is false and notifications come over Socket.IO while the app is running.
 */
object Push {
    private const val TAG = "ElderaPush"
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    fun isAvailable(context: Context): Boolean = FirebaseApp.getApps(context).isNotEmpty()

    /** After login (or app start with a saved session): tell the server where to send pushes. */
    fun register(context: Context) {
        if (!isAvailable(context)) return
        scope.launch {
            runCatching { FirebaseMessaging.getInstance().token.await() }
                .onSuccess { token -> (context.applicationContext as ElderaApplication).container.profileRepository.registerDevice(token) }
                .onFailure { Log.w(TAG, "No FCM token", it) }
        }
    }

    /** Before logout: this phone should no longer receive the user's notifications. */
    suspend fun unregister(context: Context) {
        if (!isAvailable(context)) return
        runCatching { FirebaseMessaging.getInstance().token.await() }.getOrNull()?.let { token ->
            (context.applicationContext as ElderaApplication).container.profileRepository.removeDevice(token)
        }
    }
}

/** Receives FCM data messages (the server sends data-only messages, so the app builds the notification itself). */
class ElderaMessagingService : FirebaseMessagingService() {

    override fun onMessageReceived(message: RemoteMessage) {
        val d = message.data
        val n = LiveNotification(
            notificationId = d["notificationId"]?.toIntOrNull(),
            type = d["type"] ?: "update",
            title = d["title"] ?: "ELDERA",
            message = d["message"].orEmpty(),
            relatedId = d["relatedId"]?.toIntOrNull(),
            sentAt = d["sentAt"],
        )
        val container = (applicationContext as ElderaApplication).container
        // The app is open and connected: Socket.IO already delivered it.
        if (container.realtime.connected.value) return
        if (n.type == "chat" && container.openChatUserId == n.relatedId) return
        NotificationHelper.show(this, n)
    }

    override fun onNewToken(token: String) {
        val container = (applicationContext as ElderaApplication).container
        if (container.sessionManager.token != null) Push.register(this)
    }
}
