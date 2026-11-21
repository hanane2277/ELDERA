package com.eldera.app.ui.screens.care

import android.content.ActivityNotFoundException
import android.location.Geocoder
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.border
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.OutlinedButton
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.onClick
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextOverflow
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.util.Locale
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
import com.eldera.app.ui.components.ElderaScaffold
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

// ================================================================== elderly user

/**
 * UC003: [raise] = the elderly user pressed the SOS card. CR-36: no "Are you sure?" question any more; the red hold
 * screen is shown and the alert is sent only after the big button is held for 3 seconds (this replaces CR-06's
 * confirmation). Without [raise] the alert that is already active is shown. Cancel = false alarm (AF2).
 */
@Composable
fun SosScreen(raise: Boolean, onBack: () -> Unit) {
    val container = appContainer()
    val context = LocalContext.current
    val vm = elderaViewModel {
        SosViewModel(it.sosRepository) { location, place ->
            val u = it.sessionManager.currentUser.value
            com.eldera.app.util.EmergencySms(context.applicationContext)
                .send(u?.name ?: "An ELDERA user", u?.emergencyContactName, u?.emergencyContactPhone, location, place)
        }
    }
    val s by vm.state.collectAsStateWithLifecycle()
    val user by container.sessionManager.currentUser.collectAsStateWithLifecycle()
    val speaker = LocalSpeaker.current
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    var confirmCancel by remember { mutableStateOf(false) }

    // The position is looked up while the user reads the screen; the alert never waits for it (home location otherwise).
    val locate = {
        scope.launch {
            val here = container.locationProvider.current()
            vm.onLocation(here, here?.let { streetOf(context, it) })
        }; Unit
    }
    // CR-40: permission to text the emergency contact if there is no internet (asked after location).
    val askSms = androidx.activity.compose.rememberLauncherForActivityResult(
        androidx.activity.result.contract.ActivityResultContracts.RequestPermission(),
    ) { }
    val askSmsIfNeeded = {
        if (!user?.emergencyContactPhone.isNullOrBlank() && !com.eldera.app.util.EmergencySms(context).hasPermission()) {
            askSms.launch(android.Manifest.permission.SEND_SMS)
        }
    }
    val askLocation = rememberLocationRequest(onGranted = { locate(); askSmsIfNeeded() }, onDenied = { locate(); askSmsIfNeeded() })
    LaunchedEffect(Unit) {
        if (!raise) vm.showActive()
        else {
            vm.prepare()
            if (container.locationProvider.hasPermission()) { locate(); askSmsIfNeeded() } else askLocation()
        }
    }
    LaunchedEffect(Unit) { container.realtime.notifications.collect { if (it.type == "sos_update") vm.refresh() } }

    if (s.phase == SosPhase.READY || s.phase == SosPhase.SENDING || (raise && s.phase == SosPhase.CHECKING)) {
        SosHoldScreen(s, onBack, onHeld = { vm.raise() })
        return
    }

    ElderaScaffold(topBar = { ElderaTopBar(if (s.phase == SosPhase.ACTIVE) "Alert Status" else "Emergency", onBack) }) { padding ->
        if (s.phase == SosPhase.CHECKING) return@ElderaScaffold LoadingBox(Modifier.padding(padding), "Checking your alert…")
        Column(
            Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(20.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
            s.errorMessage?.let { MessageBanner(it, isError = true) }
            when (s.phase) {
                SosPhase.ACTIVE -> {
                    val alarm = s.nobodyTold
                    StatusBadge(if (alarm) R.drawable.ic_line_urgent else R.drawable.ic_line_check, if (alarm) SosRed else SuccessGreen)
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(if (alarm) "Please call now" else "SOS Alert Sent!", style = MaterialTheme.typography.headlineSmall,
                            fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f, fill = false))
                        Spacer(Modifier.width(6.dp))
                        SpeakButton(44) { speaker?.speak(if (alarm) s.message.orEmpty() else "Your alert was sent. Help is on the way. Stay calm and wait for help.") }
                    }
                    Text(
                        if (alarm) s.message.orEmpty() else "Help is on the way. Stay calm and wait for assistance.",
                        style = MaterialTheme.typography.bodyLarge, textAlign = TextAlign.Center, color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    WhiteCard {
                        DetailRow(R.drawable.ic_line_map_pin, "Location", s.alert?.address ?: "Your home")
                        HorizontalDivider(color = Color(0xFFE3E8DA))
                        DetailRow(R.drawable.ic_line_clock, "Time", sentAt(s.alert?.alertTime))
                        HorizontalDivider(color = Color(0xFFE3E8DA))
                        DetailRow(R.drawable.ic_line_circle_check, "Status", if (alarm) "Nobody reached" else "Sent", if (alarm) SosRed else SuccessGreen)
                    }
                    if (s.recipients.isNotEmpty()) WhiteCard {
                        Text("NOTIFIED CONTACTS", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        s.recipients.forEach { p ->
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                PersonAvatar(p.role, MaterialTheme.colorScheme.primaryContainer)
                                Spacer(Modifier.width(12.dp))
                                Column(Modifier.weight(1f)) {
                                    Text(p.name, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                                    Text("${roleName(p.role)} · Notified", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                }
                                Box(Modifier.size(30.dp).background(SuccessGreen, RoundedCornerShape(8.dp)), contentAlignment = Alignment.Center) {
                                    Icon(painterResource(R.drawable.ic_line_check), contentDescription = "Notified", tint = Color.White, modifier = Modifier.size(20.dp))
                                }
                            }
                        }
                    }
                    val contactPhone = user?.emergencyContactPhone
                    if (!contactPhone.isNullOrBlank()) {
                        PrimaryButton("Call ${user?.emergencyContactName ?: "my emergency contact"}", { dial(context, contactPhone) },
                            containerColor = if (alarm) SosRed else MaterialTheme.colorScheme.primary, icon = Icons.Filled.Call)
                    }
                    OutlinedButton(
                        onClick = { confirmCancel = true }, enabled = !s.busy,
                        modifier = Modifier.fillMaxWidth().height(58.dp), shape = RoundedCornerShape(30.dp),
                        border = BorderStroke(1.5.dp, SosRed),
                        colors = ButtonDefaults.outlinedButtonColors(containerColor = Color.White, contentColor = SosRed),
                    ) { Text("Cancel Alert", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold) }
                }
                SosPhase.OFFLINE -> OfflineResult(s.sms, onCall = { p -> dial(context, p) }, onRetry = vm::raise, onBack = onBack)
                SosPhase.CANCELLED -> {
                    StatusBadge(R.drawable.ic_line_check, SuccessGreen)
                    Text("Your alert was cancelled", style = MaterialTheme.typography.headlineSmall, textAlign = TextAlign.Center)
                    Text("We told everybody that you are safe.", style = MaterialTheme.typography.titleMedium, textAlign = TextAlign.Center)
                    PrimaryButton("Back to home", onBack)
                }
                SosPhase.RESOLVED -> {
                    StatusBadge(R.drawable.ic_line_heart_handshake, SuccessGreen)
                    Text("Help has arrived", style = MaterialTheme.typography.headlineSmall)
                    Text("${s.alert?.resolvedBy ?: "A helper"} marked your emergency as handled.", style = MaterialTheme.typography.titleMedium, textAlign = TextAlign.Center)
                    PrimaryButton("Back to home", onBack)
                }
                else -> {
                    StatusBadge(R.drawable.ic_line_check, SuccessGreen)
                    Text("No active alert", style = MaterialTheme.typography.headlineSmall)
                    PrimaryButton("Back to home", onBack)
                }
            }
        }
    }
    if (confirmCancel) ConfirmDialog("Cancel the alert?", "Only do this if you are safe. We will tell everybody.", "Yes, I am safe",
        onConfirm = { confirmCancel = false; vm.cancel() }, onDismiss = { confirmCancel = false })
}

/** CR-40: the alert went out as a text message because the server could not be reached. */
@Composable
private fun OfflineResult(sms: com.eldera.app.util.SmsOutcome?, onCall: (String) -> Unit, onRetry: () -> Unit, onBack: () -> Unit) {
    val who = sms?.contactName ?: "your emergency contact"
    val (title, text, ok) = when {
        sms?.sent == true -> Triple("Text message sent", "There is no internet, so we sent a text message with your location to $who (${sms.to}). Help is on the way.", true)
        sms?.openedApp == true -> Triple("Press Send", "There is no internet. Your messages app is open with the text to $who ready. Press Send.", false)
        else -> Triple("No internet", "We could not send the alert. Please call for help now.", false)
    }
    StatusBadge(if (ok) R.drawable.ic_line_message_circle else R.drawable.ic_line_alert_triangle, if (ok) SuccessGreen else SosRed)
    Text(title, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold, textAlign = TextAlign.Center)
    Text(text, style = MaterialTheme.typography.bodyLarge, textAlign = TextAlign.Center, color = MaterialTheme.colorScheme.onSurfaceVariant)
    sms?.to?.let { p -> PrimaryButton("Call ${sms.contactName ?: "my emergency contact"}", { onCall(p) }, containerColor = SosRed, icon = Icons.Filled.Call) }
    SecondaryButton("Try again with internet", onRetry)
    androidx.compose.material3.TextButton(onClick = onBack) { Text("Back to home") }
}

/** The phone's street, if the phone can find it (needs the internet; 5 s at most). */
private suspend fun streetOf(context: Context, p: com.eldera.app.util.GeoPoint): String? = withContext(Dispatchers.IO) {
    withTimeoutOrNull(5_000) {
        runCatching<String?> {
            if (!Geocoder.isPresent()) return@runCatching null
            @Suppress("DEPRECATION")
            val a = Geocoder(context, Locale.ENGLISH).getFromLocation(p.latitude, p.longitude, 1)?.firstOrNull() ?: return@runCatching null
            // Street and town only; never a "plus code" such as HC6M+GF2.
            val street = listOfNotNull(a.subThoroughfare, a.thoroughfare).joinToString(" ").takeIf { it.isNotBlank() }
            listOfNotNull(street, a.subLocality ?: a.locality).distinct().joinToString(", ").takeIf { it.isNotBlank() }
        }.getOrNull()
    }
}

private val sentFormat = DateTimeFormatter.ofPattern("h:mm a, MMM d", Locale.ENGLISH)
private fun sentAt(iso: String?): String =
    iso?.let { runCatching { sentFormat.format(Instant.parse(it).atZone(ZoneId.systemDefault())) }.getOrNull() } ?: "—"

private fun roleName(role: String) = if (role == "caregiver") "Caregiver" else "Family member"

/**
 * CR-36: the red "press and hold" screen (from the student's design). Holding the big button for 3 seconds fills the
 * white ring and sends the alert; letting go earlier sends nothing. Shows where the phone is and who will be told.
 */
@Composable
private fun SosHoldScreen(s: SosState, onBack: () -> Unit, onHeld: () -> Unit) {
    val speaker = LocalSpeaker.current
    val haptics = LocalHapticFeedback.current
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    val progress = remember { Animatable(0f) }
    val sending = s.phase == SosPhase.SENDING
    val secondsLeft = kotlin.math.ceil(3f - 3f * progress.value).toInt().coerceAtLeast(1)

    Box(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFFB3161B), Color(0xFFE0453A))))) {
        Canvas(Modifier.matchParentSize()) {
            val w = size.width; val h = size.height
            drawCircle(Color.White.copy(alpha = 0.07f), radius = w * 0.45f, center = Offset(w * 0.95f, h * 0.12f))
            drawCircle(Color.White.copy(alpha = 0.06f), radius = w * 0.35f, center = Offset(w * 0.05f, h * 0.55f))
            drawCircle(Color.White.copy(alpha = 0.06f), radius = w * 0.30f, center = Offset(w * 0.90f, h * 0.95f))
        }
        Column(
            Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding().verticalScroll(rememberScrollState()).padding(20.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(Modifier.size(48.dp).background(Color.White.copy(alpha = 0.18f), RoundedCornerShape(14.dp)).clickable(onClickLabel = "Back", onClick = onBack),
                    contentAlignment = Alignment.Center) {
                    Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Back", tint = Color.White)
                }
                Text("Emergency SOS", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold, color = Color.White,
                    textAlign = TextAlign.Center, modifier = Modifier.weight(1f))
                Box(Modifier.size(48.dp).clickable(onClickLabel = "Read aloud") {
                    speaker?.speak("Press and hold the big button for 3 seconds to send an emergency alert.")
                }, contentAlignment = Alignment.Center) {
                    Icon(painterResource(R.drawable.ic_line_volume), contentDescription = "Read aloud", tint = Color.White, modifier = Modifier.size(26.dp))
                }
            }
            Text("Press and hold the button to send an emergency alert", style = MaterialTheme.typography.bodyLarge,
                color = Color.White.copy(alpha = 0.92f), textAlign = TextAlign.Center)
            s.errorMessage?.let { MessageBanner(it, isError = true) }

            // ---- the hold button: two soft rings, a white ring that fills while held, the white SOS disc
            Box(
                Modifier.padding(vertical = 8.dp).size(270.dp)
                    .semantics {
                        contentDescription = "SOS. Press and hold for 3 seconds to send an emergency alert."
                        onClick(label = "Send emergency alert") { if (!sending) onHeld(); true }
                    }
                    .pointerInput(sending) {
                        if (sending) return@pointerInput
                        detectTapGestures(onPress = {
                            haptics.performHapticFeedback(HapticFeedbackType.LongPress)
                            val hold = scope.launch {
                                progress.animateTo(1f, tween(3_000, easing = LinearEasing))
                                haptics.performHapticFeedback(HapticFeedbackType.LongPress)
                                onHeld()
                            }
                            tryAwaitRelease()
                            if (progress.value < 1f) {
                                hold.cancel()
                                scope.launch { progress.animateTo(0f, tween(250)) }
                            }
                        })
                    },
                contentAlignment = Alignment.Center,
            ) {
                Box(Modifier.size(270.dp).background(Color.White.copy(alpha = 0.10f), CircleShape))
                Box(Modifier.size(232.dp).border(2.dp, Color.White.copy(alpha = 0.35f), CircleShape))
                Canvas(Modifier.size(232.dp)) {
                    drawArc(Color.White, -90f, 360f * progress.value, useCenter = false,
                        style = androidx.compose.ui.graphics.drawscope.Stroke(width = 8.dp.toPx(), cap = StrokeCap.Round))
                }
                Column(
                    Modifier.size(196.dp).shadow(16.dp, CircleShape).background(Color.White, CircleShape),
                    horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center,
                ) {
                    Image(painterResource(R.drawable.pic_sos), contentDescription = null, modifier = Modifier.size(72.dp))
                    Spacer(Modifier.size(8.dp))
                    Text(if (sending) "Sending…" else "SOS", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold, color = SosRed)
                }
            }
            Text(
                when {
                    sending -> "Sending your alert…"
                    progress.value > 0f -> "Keep holding… $secondsLeft"
                    else -> "Hold for 3 seconds to activate"
                },
                style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold, color = Color.White,
            )

            // ---- where the phone is
            GlassCard {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(painterResource(R.drawable.ic_line_map_pin), contentDescription = null, tint = Color.White, modifier = Modifier.size(28.dp))
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text(if (s.liveLocation) "Current Location" else "Home address", style = MaterialTheme.typography.labelLarge, color = Color.White.copy(alpha = 0.8f))
                        Text(s.place ?: "Finding your location…", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold,
                            color = Color.White, maxLines = 2, overflow = TextOverflow.Ellipsis)
                    }
                    if (s.liveLocation) {
                        Spacer(Modifier.width(8.dp))
                        Text("Live", style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.Bold, color = Color.White,
                            modifier = Modifier.background(SuccessGreen, RoundedCornerShape(50)).padding(horizontal = 14.dp, vertical = 6.dp))
                    }
                }
            }

            // ---- who will be told
            GlassCard {
                Text("ALERT WILL BE SENT TO", style = MaterialTheme.typography.labelLarge, color = Color.White.copy(alpha = 0.8f))
                when {
                    !s.previewLoaded -> Text("Checking…", style = MaterialTheme.typography.bodyLarge, color = Color.White)
                    s.preview.isEmpty() -> Text("Nobody is linked to you yet. Please also call your emergency contact.",
                        style = MaterialTheme.typography.bodyLarge, color = Color.White)
                    else -> s.preview.forEach { p ->
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            PersonAvatar(p.role, Color.White.copy(alpha = 0.22f))
                            Spacer(Modifier.width(12.dp))
                            Text(p.name, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold, color = Color.White, modifier = Modifier.weight(1f))
                            Text(roleName(p.role), style = MaterialTheme.typography.bodyMedium, color = Color.White.copy(alpha = 0.8f))
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun GlassCard(content: @Composable androidx.compose.foundation.layout.ColumnScope.() -> Unit) {
    Column(
        Modifier.fillMaxWidth()
            .background(Color.White.copy(alpha = 0.14f), RoundedCornerShape(20.dp))
            .border(1.dp, Color.White.copy(alpha = 0.28f), RoundedCornerShape(20.dp))
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
        content = content,
    )
}

@Composable
private fun WhiteCard(content: @Composable androidx.compose.foundation.layout.ColumnScope.() -> Unit) {
    Column(
        Modifier.fillMaxWidth()
            .background(Color.White, RoundedCornerShape(20.dp))
            .border(1.dp, Color(0xFFE3E8DA), RoundedCornerShape(20.dp))
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
        content = content,
    )
}

@Composable
private fun DetailRow(icon: Int, label: String, value: String, valueColor: Color = Color.Unspecified) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Icon(painterResource(icon), contentDescription = null, tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(22.dp))
        Spacer(Modifier.width(10.dp))
        Text(label, style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Spacer(Modifier.width(12.dp))
        Text(value, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold, color = valueColor,
            textAlign = TextAlign.End, modifier = Modifier.weight(1f), maxLines = 2, overflow = TextOverflow.Ellipsis)
    }
}

@Composable
private fun PersonAvatar(role: String, background: Color) {
    Box(Modifier.size(44.dp).background(background, CircleShape), contentAlignment = Alignment.Center) {
        Image(painterResource(if (role == "caregiver") R.drawable.pic_health_worker else R.drawable.pic_woman), null, Modifier.size(28.dp))
    }
}

/** Big round status picture at the top of the status page. */
@Composable
private fun StatusBadge(icon: Int, color: Color) {
    Box(Modifier.size(150.dp).background(color.copy(alpha = 0.14f), CircleShape), contentAlignment = Alignment.Center) {
        Box(Modifier.size(112.dp).shadow(10.dp, CircleShape, spotColor = color).background(color, CircleShape), contentAlignment = Alignment.Center) {
            Icon(painterResource(icon), contentDescription = null, tint = Color.White, modifier = Modifier.size(62.dp))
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

    ElderaScaffold(topBar = { ElderaTopBar("Emergency alert", onBack) }) { padding ->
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
                Card(shape = RoundedCornerShape(20.dp), colors = CardDefaults.cardColors(containerColor = if (a.isActive) SosRed else Color.White),
                    border = if (a.isActive) null else BorderStroke(1.dp, Color(0xFFE3E8DA))) {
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
                Card(shape = RoundedCornerShape(18.dp), colors = CardDefaults.cardColors(containerColor = Color.White),
                    border = BorderStroke(1.dp, Color(0xFFE3E8DA))) {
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
                Image(painterResource(R.drawable.pic_sos), null, Modifier.size(42.dp))
            }
            Spacer(Modifier.width(12.dp))
            Column {
                Text(if (forElderly) "Your emergency alert is on" else "${alert.elderly.name} needs help!", color = Color.White, style = MaterialTheme.typography.titleMedium)
                Text(if (forElderly) "Tap to see who was told or to cancel it" else "Tap to see where and to call", color = Color.White.copy(alpha = 0.9f), style = MaterialTheme.typography.bodyMedium)
            }
        }
    }
}
