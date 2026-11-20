package com.eldera.app.realtime

import android.util.Log
import com.eldera.app.data.model.ChatMessage
import io.socket.client.Ack
import io.socket.client.IO
import io.socket.client.Socket
import io.socket.engineio.client.transports.WebSocket
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withTimeoutOrNull
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import org.json.JSONObject
import java.net.URI
import kotlin.coroutines.resume

/** A notification pushed live by the server (CR-11). [notificationId] is null for chat messages (not stored in the list). */
@Serializable
data class LiveNotification(
    val notificationId: Int? = null,
    val type: String,
    val title: String,
    val message: String,
    val relatedId: Int? = null,
    val sentAt: String? = null,
)

/**
 * Socket.IO connection to the backend (CR-09 chat, CR-11 live notifications). Connected while a user is
 * logged in; reconnects by itself when the network comes back. Screens listen to the flows below.
 */
class RealtimeClient(apiBaseUrl: String, private val json: Json) {

    // "http://127.0.0.1:3000/api/" -> "http://127.0.0.1:3000" (Socket.IO runs on the same port as the API)
    private val origin = URI(apiBaseUrl).let { "${it.scheme}://${it.host}${if (it.port > 0) ":${it.port}" else ""}" }
    private var socket: Socket? = null
    private var token: String? = null

    private val _connected = MutableStateFlow(false)
    val connected: StateFlow<Boolean> = _connected.asStateFlow()

    private val _notifications = MutableSharedFlow<LiveNotification>(extraBufferCapacity = 32)
    val notifications: SharedFlow<LiveNotification> = _notifications.asSharedFlow()

    private val _chatMessages = MutableSharedFlow<ChatMessage>(extraBufferCapacity = 64)
    val chatMessages: SharedFlow<ChatMessage> = _chatMessages.asSharedFlow()

    /** Id of a user who has just read my messages. */
    private val _chatRead = MutableSharedFlow<Int>(extraBufferCapacity = 16)
    val chatRead: SharedFlow<Int> = _chatRead.asSharedFlow()

    private val _medicationsChanged = MutableSharedFlow<Unit>(extraBufferCapacity = 4)
    val medicationsChanged: SharedFlow<Unit> = _medicationsChanged.asSharedFlow()

    @Synchronized
    fun connect(newToken: String) {
        if (socket != null && token == newToken) return
        disconnect()
        token = newToken
        val options = IO.Options.builder()
            .setAuth(mapOf("token" to newToken))
            .setTransports(arrayOf(WebSocket.NAME))
            .setReconnection(true)
            .setReconnectionDelay(2_000)
            .setReconnectionDelayMax(15_000)
            .build()
        socket = IO.socket(origin, options).apply {
            on(Socket.EVENT_CONNECT) { _connected.value = true }
            on(Socket.EVENT_DISCONNECT) { _connected.value = false }
            on(Socket.EVENT_CONNECT_ERROR) { args -> _connected.value = false; Log.w(TAG, "connect error: ${args.firstOrNull()}") }
            on("notification") { args -> decode<LiveNotification>(args)?.let { _notifications.tryEmit(it) } }
            on("chat:message") { args -> decode<ChatMessage>(args)?.let { _chatMessages.tryEmit(it) } }
            on("chat:read") { args -> (args.firstOrNull() as? JSONObject)?.optInt("readerId")?.let { _chatRead.tryEmit(it) } }
            on("medications:changed") { _medicationsChanged.tryEmit(Unit) }
            connect()
        }
    }

    @Synchronized
    fun disconnect() {
        socket?.off()
        socket?.disconnect()
        socket = null
        token = null
        _connected.value = false
    }

    /** Sends a chat message in real time. Returns the saved message, an error text, or null if not connected / no answer. */
    suspend fun sendChat(to: Int, content: String): Result<ChatMessage>? {
        val s = socket?.takeIf { it.connected() } ?: return null
        return withTimeoutOrNull(8_000) {
            suspendCancellableCoroutine { cont ->
                s.emit("chat:send", arrayOf(JSONObject().put("to", to).put("content", content)), Ack { args ->
                    val reply = args.firstOrNull() as? JSONObject
                    val result = when {
                        reply == null -> Result.failure(IllegalStateException("No answer from the server"))
                        reply.optBoolean("ok") -> runCatching { json.decodeFromString<ChatMessage>(reply.getJSONObject("message").toString()) }
                        else -> Result.failure(IllegalStateException(reply.optString("error", "Message not sent")))
                    }
                    if (cont.isActive) cont.resume(result)
                })
            }
        }
    }

    private inline fun <reified T> decode(args: Array<Any?>): T? =
        (args.firstOrNull() as? JSONObject)?.let { runCatching { json.decodeFromString<T>(it.toString()) }.getOrNull() }

    private companion object {
        const val TAG = "ElderaRealtime"
    }
}
