package com.eldera.app.ui.screens.care

import androidx.annotation.DrawableRes
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material3.AssistChip
import androidx.compose.material3.Badge
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilledIconButton
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.eldera.app.R
import com.eldera.app.data.model.ChatContact
import com.eldera.app.data.model.ChatMessage
import com.eldera.app.data.model.UserRole
import com.eldera.app.notify.NotificationHelper
import com.eldera.app.ui.appContainer
import com.eldera.app.ui.components.ElderaTextField
import com.eldera.app.ui.components.ElderaTopBar
import com.eldera.app.ui.components.ErrorWithRetry
import com.eldera.app.ui.components.IllustratedLoading
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.elderaViewModel
import com.eldera.app.ui.screens.requests.SpeakButton
import com.eldera.app.util.LocalSpeaker
import com.eldera.app.util.rememberVoiceInput
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.util.Locale

@DrawableRes
fun rolePicture(role: String): Int = when (role) {
    "caregiver" -> R.drawable.pic_health_worker
    "family" -> R.drawable.pic_woman
    else -> R.drawable.pic_old_woman
}

private val timeOnly = DateTimeFormatter.ofPattern("h:mm a", Locale.ENGLISH)
private val dayAndTime = DateTimeFormatter.ofPattern("d MMM, h:mm a", Locale.ENGLISH)

/** "3:15 PM" today, "18 Nov, 3:15 PM" on other days. */
fun chatTime(iso: String?): String = iso?.let {
    runCatching {
        val t = Instant.parse(it).atZone(ZoneId.systemDefault())
        if (t.toLocalDate() == LocalDate.now()) timeOnly.format(t) else dayAndTime.format(t)
    }.getOrNull()
} ?: ""

// ================================================================== contacts (UC011, CR-09)

@Composable
fun ChatContactsScreen(onBack: () -> Unit, onOpen: (Int) -> Unit) {
    val container = appContainer()
    val vm = elderaViewModel { ContactsViewModel(it.chatRepository, it.realtime.chatMessages) }
    val s by vm.state.collectAsStateWithLifecycle()
    val user by container.sessionManager.currentUser.collectAsStateWithLifecycle()
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { vm.load() }

    Scaffold(topBar = { ElderaTopBar("Chat", onBack) }) { padding ->
        when {
            s.isLoading -> IllustratedLoading("Finding your contacts…", Modifier.padding(padding), R.drawable.pic_speech)
            s.errorMessage != null && s.contacts.isEmpty() -> ErrorWithRetry(s.errorMessage!!, vm::load, Modifier.padding(padding))
            s.contacts.isEmpty() -> Column(
                Modifier.fillMaxSize().padding(padding).padding(32.dp),
                verticalArrangement = Arrangement.Center, horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Image(painterResource(R.drawable.pic_speech), null, Modifier.size(96.dp))
                Spacer(Modifier.size(12.dp))
                Text("No one to chat with yet", style = MaterialTheme.typography.titleLarge)
                Text(
                    when (user?.role) {
                        UserRole.CAREGIVER -> "When you accept a request, you can chat with the elderly user and their family here."
                        UserRole.FAMILY -> "When your relative approves your link, you can chat with them and their caregivers here."
                        else -> "When a caregiver accepts your request, or your family is linked, you can chat with them here."
                    },
                    style = MaterialTheme.typography.bodyLarge, textAlign = TextAlign.Center, color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            else -> LazyColumn(
                Modifier.fillMaxSize().padding(padding),
                contentPadding = PaddingValues(16.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                items(s.contacts, key = { it.userId }) { c -> ContactRow(c) { onOpen(c.userId) } }
            }
        }
    }
}

@Composable
private fun ContactRow(c: ChatContact, onClick: () -> Unit) {
    Card(
        Modifier.fillMaxWidth().clickable(onClickLabel = "Chat with ${c.name}", onClick = onClick),
        shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.cardColors(containerColor = if (c.unread > 0) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceVariant),
    ) {
        Row(Modifier.padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(58.dp).background(Color.White, CircleShape), contentAlignment = Alignment.Center) {
                Image(painterResource(rolePicture(c.role)), null, Modifier.size(42.dp))
            }
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(c.name, style = MaterialTheme.typography.titleMedium)
                c.relation?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                c.lastMessage?.let {
                    Text((if (c.lastFromMe) "You: " else "") + it, style = MaterialTheme.typography.bodyMedium, maxLines = 1, overflow = TextOverflow.Ellipsis)
                }
            }
            Column(horizontalAlignment = Alignment.End) {
                Text(chatTime(c.lastMessageAt), style = MaterialTheme.typography.bodySmall)
                if (c.unread > 0) Badge(containerColor = MaterialTheme.colorScheme.primary) { Text("${c.unread}", Modifier.padding(2.dp)) }
            }
        }
    }
}

// ================================================================== conversation

/** Short answers for elderly users who find typing hard (each can also be read aloud before sending). */
private val QUICK_REPLIES = listOf("I am fine", "Please call me", "Thank you", "Yes", "No")

@Composable
fun ChatScreen(userId: Int, onBack: () -> Unit) {
    val container = appContainer()
    val context = LocalContext.current
    val me = container.sessionManager.currentUser.value
    val vm = elderaViewModel(key = "chat-$userId") {
        ChatViewModel(userId, me?.userId ?: 0, it.chatRepository, it.realtime::sendChat, it.realtime.chatMessages, it.realtime.chatRead)
    }
    val s by vm.state.collectAsStateWithLifecycle()
    val speaker = LocalSpeaker.current
    val elderly = me?.role == UserRole.ELDERLY
    val list = rememberLazyListState()
    val voice = rememberVoiceInput("Say your message") { vm.onSpoken(it.replaceFirstChar { c -> c.uppercase() }) }

    // While this conversation is open, its messages need no notification.
    DisposableEffect(userId) {
        container.openChatUserId = userId
        NotificationHelper.cancelChat(context, userId)
        onDispose { if (container.openChatUserId == userId) container.openChatUserId = null }
    }
    LaunchedEffect(s.messages.size) { if (s.messages.isNotEmpty()) list.animateScrollToItem(s.messages.size - 1) }

    Scaffold(topBar = { ElderaTopBar(s.contact?.name ?: "Chat", onBack) }) { padding ->
        Column(Modifier.fillMaxSize().padding(padding).imePadding()) {
            when {
                s.isLoading -> Box(Modifier.weight(1f).fillMaxWidth(), contentAlignment = Alignment.Center) { CircularProgressIndicator() }
                s.contact == null -> Box(Modifier.weight(1f)) { ErrorWithRetry(s.errorMessage ?: "Conversation not found", vm::load) }
                else -> LazyColumn(
                    Modifier.weight(1f).fillMaxWidth(),
                    state = list,
                    contentPadding = PaddingValues(14.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    item {
                        s.contact?.relation?.let {
                            Text(it, Modifier.fillMaxWidth(), style = MaterialTheme.typography.bodySmall, textAlign = TextAlign.Center, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                    if (s.messages.isEmpty()) item {
                        Text("Say hello to ${s.contact?.name?.substringBefore(' ')}!", Modifier.fillMaxWidth().padding(24.dp),
                            style = MaterialTheme.typography.titleMedium, textAlign = TextAlign.Center)
                    }
                    items(s.messages, key = { it.messageId }) { m ->
                        Bubble(m, mine = m.senderId == me?.userId, onListen = if (elderly) { { speaker?.speak("${if (m.senderId == me?.userId) "You said" else "${s.contact?.name} said"}: ${m.content}") } } else null)
                    }
                    if (s.readByOther && s.messages.lastOrNull()?.senderId == me?.userId) item {
                        Text("Seen", Modifier.fillMaxWidth(), style = MaterialTheme.typography.bodySmall, textAlign = TextAlign.End, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
            }
            s.errorMessage?.takeIf { s.contact != null }?.let { MessageBanner(it, isError = true, modifier = Modifier.padding(horizontal = 12.dp)) }
            if (elderly && s.contact != null) {
                LazyRow(contentPadding = PaddingValues(horizontal = 12.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    items(QUICK_REPLIES) { r -> AssistChip(onClick = { vm.send(r) }, label = { Text(r, style = MaterialTheme.typography.bodyLarge) }) }
                }
            }
            Row(Modifier.fillMaxWidth().navigationBarsPadding().padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                ElderaTextField(s.input, vm::onInput, "Message", modifier = Modifier.weight(1f), singleLine = false, onVoice = voice)
                Spacer(Modifier.width(8.dp))
                FilledIconButton(onClick = { vm.send() }, enabled = s.input.isNotBlank() && !s.sending, modifier = Modifier.size(58.dp)) {
                    if (s.sending) CircularProgressIndicator(Modifier.size(24.dp), color = Color.White, strokeWidth = 3.dp)
                    else Icon(Icons.AutoMirrored.Filled.Send, contentDescription = "Send")
                }
            }
        }
    }
}

@Composable
private fun Bubble(m: ChatMessage, mine: Boolean, onListen: (() -> Unit)?) {
    Row(Modifier.fillMaxWidth(), horizontalArrangement = if (mine) Arrangement.End else Arrangement.Start, verticalAlignment = Alignment.Bottom) {
        if (!mine && onListen != null) { SpeakButton(40, onListen); Spacer(Modifier.width(6.dp)) }
        Column(
            Modifier.widthIn(max = 290.dp)
                .background(
                    if (mine) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.surfaceVariant,
                    RoundedCornerShape(topStart = 18.dp, topEnd = 18.dp, bottomStart = if (mine) 18.dp else 4.dp, bottomEnd = if (mine) 4.dp else 18.dp),
                )
                .padding(horizontal = 14.dp, vertical = 10.dp),
        ) {
            Text(m.content, style = MaterialTheme.typography.bodyLarge, color = if (mine) Color.White else MaterialTheme.colorScheme.onSurface)
            Text(chatTime(m.sentAt), style = MaterialTheme.typography.labelSmall,
                color = if (mine) Color.White.copy(alpha = 0.8f) else MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.align(Alignment.End))
        }
    }
}
