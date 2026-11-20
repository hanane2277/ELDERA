package com.eldera.app.ui.screens.care

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Call
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.LocationOn
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.eldera.app.R
import com.eldera.app.data.model.SosAlert
import com.eldera.app.ui.appContainer
import com.eldera.app.ui.components.ConfirmDialog
import com.eldera.app.ui.components.ElderaTopBar
import com.eldera.app.ui.components.ErrorWithRetry
import com.eldera.app.ui.components.InfoRow
import com.eldera.app.ui.components.LoadingBox
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.components.SecondaryButton
import com.eldera.app.ui.components.StatusChip
import com.eldera.app.ui.elderaViewModel
import com.eldera.app.ui.screens.requests.SpeakButton
import com.eldera.app.ui.screens.requests.rememberLocationRequest
import com.eldera.app.ui.theme.SosRed
import com.eldera.app.ui.theme.SuccessGreen
import com.eldera.app.util.LocalSpeaker
import com.eldera.app.util.formatDateTime
import kotlinx.coroutines.launch

/** Opens the phone's dialer with the number filled in (no call permission needed; the user presses Call). */
fun dial(context: Context, phone: String) {
    runCatching { context.startActivity(Intent(Intent.ACTION_DIAL, Uri.parse("tel:$phone")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
}

/** Opens a map app at the alert's position. */
fun openMap(context: Context, lat: Double, lng: Double, label: String) {
    val uri = Uri.parse("geo:$lat,$lng?q=$lat,$lng(${Uri.encode(label)})")
    try {
        context.startActivity(Intent(Intent.ACTION_VIEW, uri).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
    } catch (_: ActivityNotFoundException) {
        runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://maps.google.com/?q=$lat,$lng")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
    }
}

/** UC003 step 2: "Are you sure?" so the alert is not sent by accident (CR-06: confirmation instead of press-and-hold). */
@Composable
fun SosConfirmDialog(onConfirm: () -> Unit, onDismiss: () -> Unit) {
    val speaker = LocalSpeaker.current
    LaunchedEffect(Unit) { speaker?.speak("Do you need help? Tap Yes, send help.") }
    androidx.compose.material3.AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Do you need help?", style = MaterialTheme.typography.headlineSmall) },
        text = {
            Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Image(painterResource(R.drawable.pic_ambulance), contentDescription = null, modifier = Modifier.size(96.dp))
                Text("Your caregivers and family will be told at once, with your location.", style = MaterialTheme.typography.bodyLarge, textAlign = TextAlign.Center)
            }
        },
        confirmButton = {
            androidx.compose.material3.Button(onClick = onConfirm, colors = androidx.compose.material3.ButtonDefaults.buttonColors(containerColor = SosRed)) {
                Text("Yes, send help", style = MaterialTheme.typography.titleMedium)
            }
        },
        dismissButton = { androidx.compose.material3.TextButton(onClick = onDismiss) { Text("No") } },
    )
}

// ================================================================== elderly user

/** UC003: sends the alert ([raise]) or shows the active one; cancel = false alarm (AF2). */
@Composable
fun SosScreen(raise: Boolean, onBack: () -> Unit) {
    val container = appContainer()
    val vm = elderaViewModel { SosViewModel(it.sosRepository) }
    val s by vm.state.collectAsStateWithLifecycle()
    val user by container.sessionManager.currentUser.collectAsStateWithLifecycle()
    val context = LocalContext.current
    val speaker = LocalSpeaker.current
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    var confirmCancel by remember { mutableStateOf(false) }

    // Location is asked for, but the alert never waits for it: without GPS the home location is used.
    val send = { scope.launch { vm.raise(container.locationProvider.current()) }; Unit }
    val askLocation = rememberLocationRequest(onGranted = send, onDenied = send)
    LaunchedEffect(Unit) {
        if (!raise) vm.showActive()
        else if (container.locationProvider.hasPermission()) send() else askLocation()
    }
    LaunchedEffect(s.phase, s.message) {
        when (s.phase) {
            SosPhase.ACTIVE -> s.message?.let { speaker?.speak(it) }
            SosPhase.CANCELLED -> speaker?.speak("Your alert was cancelled. We told everybody you are safe.")
            else -> Unit
        }
    }
    LaunchedEffect(Unit) { container.realtime.notifications.collect { if (it.type == "sos_update") vm.refresh() } }

    Scaffold(topBar = { ElderaTopBar("Emergency", onBack) }) { padding ->
        Column(
            Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(22.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
            s.errorMessage?.let { MessageBanner(it, isError = true) }
            when (s.phase) {
                SosPhase.CHECKING, SosPhase.SENDING -> {
                    BigPicture(R.drawable.pic_ambulance, SosRed)
                    Text(if (s.phase == SosPhase.SENDING) "Sending your alert…" else "One moment…", style = MaterialTheme.typography.headlineSmall)
                    androidx.compose.material3.CircularProgressIndicator(color = SosRed)
                }
                SosPhase.ACTIVE -> {
                    BigPicture(if (s.nobodyTold) R.drawable.pic_telephone else R.drawable.pic_ambulance, if (s.nobodyTold) SosRed else SuccessGreen)
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(if (s.nobodyTold) "Please call now" else "Help is on the way", style = MaterialTheme.typography.headlineMedium, modifier = Modifier.weight(1f, fill = false))
                        Spacer(Modifier.width(8.dp))
                        SpeakButton(48) { s.message?.let { speaker?.speak(it) } }
                    }
                    val n = s.recipients.size
                    Text(
                        if (s.nobodyTold) s.message.orEmpty() else "We told $n ${if (n == 1) "person" else "people"}. They can see where you are.",
                        style = MaterialTheme.typography.titleMedium, textAlign = TextAlign.Center,
                    )
                    if (s.recipients.isNotEmpty()) {
                        Card(shape = RoundedCornerShape(18.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
                            Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                                Text("We told", style = MaterialTheme.typography.titleSmall)
                                s.recipients.forEach { p ->
                                    Row(verticalAlignment = Alignment.CenterVertically) {
                                        Image(painterResource(if (p.role == "caregiver") R.drawable.pic_health_worker else R.drawable.pic_woman), null, Modifier.size(36.dp))
                                        Spacer(Modifier.width(10.dp))
                                        Column(Modifier.weight(1f)) {
                                            Text(p.name, style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.Medium)
                                            Text(p.reason?.replaceFirstChar { it.uppercase() } ?: p.roleLabel, style = MaterialTheme.typography.bodySmall)
                                        }
                                    }
                                }
                            }
                        }
                    }
                    val contactPhone = user?.emergencyContactPhone
                    if (!contactPhone.isNullOrBlank()) {
                        PrimaryButton("Call ${user?.emergencyContactName ?: "my emergency contact"}", { dial(context, contactPhone) },
                            containerColor = if (s.nobodyTold) SosRed else MaterialTheme.colorScheme.primary, icon = Icons.Filled.Call)
                    }
                    SecondaryButton("I am safe – cancel the alert", { confirmCancel = true }, color = SosRed)
                    s.alert?.alertTime?.let { Text("Sent ${formatDateTime(it)}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                }
                SosPhase.CANCELLED -> {
                    BigPicture(R.drawable.pic_check, SuccessGreen)
                    Text("Your alert was cancelled", style = MaterialTheme.typography.headlineSmall, textAlign = TextAlign.Center)
                    Text("We told everybody that you are safe.", style = MaterialTheme.typography.titleMedium, textAlign = TextAlign.Center)
                    PrimaryButton("Back to home", onBack)
                }
                SosPhase.RESOLVED -> {
                    BigPicture(R.drawable.pic_check, SuccessGreen)
                    Text("Help has arrived", style = MaterialTheme.typography.headlineSmall)
                    Text("${s.alert?.resolvedBy ?: "A helper"} marked your emergency as handled.", style = MaterialTheme.typography.titleMedium, textAlign = TextAlign.Center)
                    PrimaryButton("Back to home", onBack)
                }
                SosPhase.NONE -> {
                    BigPicture(R.drawable.pic_check, SuccessGreen)
                    Text("No active alert", style = MaterialTheme.typography.headlineSmall)
                    PrimaryButton("Back to home", onBack)
                }
            }
        }
    }
    if (confirmCancel) ConfirmDialog("Cancel the alert?", "Only do this if you are safe. We will tell everybody.", "Yes, I am safe",
        onConfirm = { confirmCancel = false; vm.cancel() }, onDismiss = { confirmCancel = false })
}

@Composable
private fun BigPicture(picture: Int, ring: Color) {
    Box(Modifier.size(150.dp).background(ring.copy(alpha = 0.12f), CircleShape), contentAlignment = Alignment.Center) {
        Box(Modifier.size(118.dp).background(Color.White, CircleShape), contentAlignment = Alignment.Center) {
            Image(painterResource(picture), contentDescription = null, modifier = Modifier.size(86.dp))
        }
    }
}

// ================================================================== caregiver / family member

/** What a helper sees: who, where, medical notes; call, map, and "Mark as handled". */
@Composable
fun SosAlertScreen(alertId: Int, onBack: () -> Unit) {
    val vm = elderaViewModel(key = "sos-$alertId") { SosAlertViewModel(alertId, it.sosRepository) }
    val s by vm.state.collectAsStateWithLifecycle()
    val context = LocalContext.current
    var confirm by remember { mutableStateOf(false) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { vm.load() }

    Scaffold(topBar = { ElderaTopBar("Emergency alert", onBack) }) { padding ->
        val a = s.alert
        when {
            s.isLoading -> LoadingBox(Modifier.padding(padding))
            a == null -> ErrorWithRetry(s.errorMessage ?: "Alert not found", vm::load, Modifier.padding(padding))
            else -> Column(
                Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp),
            ) {
                s.successMessage?.let { MessageBanner(it, isError = false) }
                s.errorMessage?.let { MessageBanner(it, isError = true) }
                Card(shape = RoundedCornerShape(20.dp), colors = CardDefaults.cardColors(containerColor = if (a.isActive) SosRed else MaterialTheme.colorScheme.surfaceVariant)) {
                    Row(Modifier.fillMaxWidth().padding(18.dp), verticalAlignment = Alignment.CenterVertically) {
                        Box(Modifier.size(64.dp).background(Color.White, RoundedCornerShape(18.dp)), contentAlignment = Alignment.Center) {
                            Image(painterResource(R.drawable.pic_sos), null, Modifier.size(50.dp))
                        }
                        Spacer(Modifier.width(14.dp))
                        Column {
                            val onCard = if (a.isActive) Color.White else MaterialTheme.colorScheme.onSurface
                            Text(if (a.isActive) "${a.elderly.name} needs help" else "${a.elderly.name}'s emergency", style = MaterialTheme.typography.titleLarge, color = onCard)
                            Text("Pressed SOS ${formatDateTime(a.alertTime)}", style = MaterialTheme.typography.bodyMedium, color = onCard)
                        }
                    }
                }
                StatusChip(statusLabel(a), if (a.isActive) SosRed else SuccessGreen)
                Card(shape = RoundedCornerShape(18.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
                    Column(Modifier.fillMaxWidth().padding(16.dp)) {
                        InfoRow("Where", a.address ?: "Location not available")
                        a.elderly.phoneNumber?.let { InfoRow("Phone", it) }
                        if (!a.elderly.medicalNotes.isNullOrBlank()) InfoRow("Medical notes", a.elderly.medicalNotes)
                        a.elderly.emergencyContactPhone?.let { InfoRow("Emergency contact", listOfNotNull(a.elderly.emergencyContactName, it).joinToString(", ")) }
                    }
                }
                if (a.isActive) {
                    a.elderly.phoneNumber?.let { PrimaryButton("Call ${a.elderly.name.substringBefore(' ')}", { dial(context, it) }, containerColor = SosRed, icon = Icons.Filled.Call) }
                    if (a.latitude != null && a.longitude != null) {
                        PrimaryButton("Open the map", { openMap(context, a.latitude, a.longitude, a.elderly.name) }, icon = Icons.Filled.LocationOn)
                    }
                    a.elderly.emergencyContactPhone?.let { SecondaryButton("Call the emergency contact", { dial(context, it) }) }
                    PrimaryButton("Mark as handled", { confirm = true }, loading = s.busy, containerColor = SuccessGreen, icon = Icons.Filled.Check)
                }
            }
        }
    }
    if (confirm) ConfirmDialog("Is the emergency handled?", "Everybody who was told, and the elderly user, will see that you handled it.", "Yes, handled",
        onConfirm = { confirm = false; vm.resolve() }, onDismiss = { confirm = false })
}

private fun statusLabel(a: SosAlert) = when (a.status) {
    "active" -> "Active – help needed"
    "resolved" -> "Handled by ${a.resolvedBy ?: "a helper"}"
    "cancelled" -> "Cancelled – ${a.elderly.name.substringBefore(' ')} is safe"
    else -> a.status
}

/** Red banner on the caregiver / family dashboard for every active alert they were told about. */
@Composable
fun ActiveAlertBanner(alert: SosAlert, forElderly: Boolean, onOpen: () -> Unit) {
    Card(
        Modifier.fillMaxWidth().clickable(onClickLabel = "Open the alert", onClick = onOpen),
        shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.cardColors(containerColor = SosRed),
    ) {
        Row(Modifier.padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(54.dp).background(Color.White, RoundedCornerShape(16.dp)), contentAlignment = Alignment.Center) {
                Image(painterResource(R.drawable.pic_ambulance), null, Modifier.size(42.dp))
            }
            Spacer(Modifier.width(12.dp))
            Column {
                Text(if (forElderly) "Your emergency alert is on" else "${alert.elderly.name} needs help!", color = Color.White, style = MaterialTheme.typography.titleMedium)
                Text(if (forElderly) "Tap to see who was told or to cancel it" else "Tap to see where and to call", color = Color.White.copy(alpha = 0.9f), style = MaterialTheme.typography.bodyMedium)
            }
        }
    }
}
