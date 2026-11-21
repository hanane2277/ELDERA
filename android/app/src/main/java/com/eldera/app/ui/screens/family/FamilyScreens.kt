package com.eldera.app.ui.screens.family

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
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
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material.icons.filled.Call
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import com.eldera.app.ui.components.IconSquare
import com.eldera.app.ui.components.LineCardBorder
import com.eldera.app.ui.components.lineCardColors
import com.eldera.app.ui.components.ElderaScaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.foundation.layout.height
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.eldera.app.R
import com.eldera.app.data.model.ElderlyUpdate
import com.eldera.app.data.model.FamilyLink
import com.eldera.app.data.model.RequestStatus
import com.eldera.app.ui.appContainer
import com.eldera.app.ui.components.ConfirmDialog
import com.eldera.app.ui.components.ElderaTextField
import com.eldera.app.ui.components.ElderaTopBar
import com.eldera.app.ui.components.ErrorWithRetry
import com.eldera.app.ui.components.IllustratedLoading
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.components.SecondaryButton
import com.eldera.app.ui.components.StatusChip
import com.eldera.app.ui.elderaViewModel
import com.eldera.app.ui.screens.care.dial
import com.eldera.app.ui.screens.care.displayTime
import com.eldera.app.ui.screens.requests.SpeakButton
import com.eldera.app.ui.screens.requests.formatWhen
import com.eldera.app.ui.screens.requests.statusColor
import com.eldera.app.ui.theme.SosRed
import com.eldera.app.ui.theme.SuccessGreen
import com.eldera.app.ui.theme.WarningAmber
import com.eldera.app.util.LocalSpeaker
import com.eldera.app.util.formatDateTime

@Composable
private fun linksViewModel(): LinksViewModel {
    val vm = elderaViewModel { LinksViewModel(it.familyRepository) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { vm.load() }
    // A link was accepted, declined or asked for while this screen is open.
    val live = appContainer().realtime.notifications
    LaunchedEffect(Unit) { live.collect { if (it.type.startsWith("link_")) vm.load() } }
    return vm
}

@Composable
private fun PersonCircle(picture: Int, size: Int = 56, background: Color = Color.White) {
    Box(Modifier.size(size.dp).background(background, CircleShape), contentAlignment = Alignment.Center) {
        Image(painterResource(picture), null, Modifier.size((size * 0.72).dp))
    }
}

// ================================================================== UC018 family member: link to an elderly user

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun LinkElderlyScreen(onBack: () -> Unit, onOpenRelative: (Int, String) -> Unit) {
    val vm = linksViewModel()
    val s by vm.state.collectAsStateWithLifecycle()
    var removing by remember { mutableStateOf<FamilyLink?>(null) }

    ElderaScaffold(topBar = { ElderaTopBar("My Relatives", onBack) }) { padding ->
        Column(
            Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            s.successMessage?.let { MessageBanner(it, isError = false) }
            s.errorMessage?.let { MessageBanner(it, isError = true) }

            // ---- my relatives
            if (s.links.isNotEmpty()) {
                s.links.forEach { l ->
                    RelativeCard(l, busy = s.busyLinkId == l.linkId, onOpen = { onOpenRelative(l.person.userId, l.person.name) }, onRemove = { removing = l })
                }
            } else if (!s.isLoading) {
                Text("You are not linked to anyone yet.", style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }

            // ---- UC018 form
            Text("Link to an elderly relative", style = MaterialTheme.typography.titleLarge, modifier = Modifier.padding(top = 12.dp))
            Text("Your relative will be asked to accept. After that you can follow their care, get their emergency alerts and chat with them.",
                style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            ElderaTextField(s.identifier, vm::onIdentifier, "Their email, phone number or username", error = s.errors["identifier"],
                keyboardType = KeyboardType.Email)
            Text("You are their…", style = MaterialTheme.typography.titleSmall)
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                (RELATIONSHIPS + LinksState.OTHER).forEach { r ->
                    FilterChip(selected = s.relationship == r, onClick = { vm.onRelationship(r) }, label = { Text(r) })
                }
            }
            if (s.relationship == LinksState.OTHER) {
                ElderaTextField(s.otherRelationship, vm::onOtherRelationship, "How are you related?", hint = "e.g. Nephew, Neighbour")
            }
            s.errors["relationship"]?.let { Text(it, color = SosRed, style = MaterialTheme.typography.bodyMedium) }
            PrimaryButton("Send request", vm::send, loading = s.sending, icon = Icons.AutoMirrored.Filled.Send)
        }
    }
    removing?.let { l ->
        ConfirmDialog(
            if (l.isPending) "Withdraw your request?" else "Stop following ${l.person.name}?",
            if (l.isPending) "${l.person.name} will not be asked any more." else "You will no longer see their care or get their alerts.",
            if (l.isPending) "Withdraw" else "Remove",
            onConfirm = { removing = null; vm.remove(l) }, onDismiss = { removing = null }, destructive = true,
        )
    }
}

@Composable
private fun RelativeCard(l: FamilyLink, busy: Boolean, onOpen: () -> Unit, onRemove: () -> Unit) {
    val (label, color) = when (l.status) {
        "approved" -> "Linked" to SuccessGreen
        "pending" -> "Waiting for their answer" to WarningAmber
        else -> "Declined" to SosRed
    }
    Card(
        Modifier.fillMaxWidth().then(if (l.isApproved) Modifier.clickable(onClickLabel = "Open ${l.person.name}'s care", onClick = onOpen) else Modifier),
        shape = RoundedCornerShape(20.dp),
        colors = lineCardColors(), border = LineCardBorder,
    ) {
        Row(Modifier.padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
            PersonCircle(R.drawable.pic_old_woman, background = MaterialTheme.colorScheme.primaryContainer)
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(l.person.name, style = MaterialTheme.typography.titleMedium)
                Text("You are their ${l.relationship.lowercase()}", style = MaterialTheme.typography.bodySmall)
                StatusChip(label, color, Modifier.padding(top = 4.dp))
            }
            TextButton(onClick = onRemove, enabled = !busy) { Text(if (l.isPending) "Withdraw" else "Remove", color = SosRed) }
        }
    }
}

/** Family dashboard header: one card per linked relative (or the "link now" card). */
@Composable
fun RelativesSummary(onLink: () -> Unit, onOpenRelative: (Int, String) -> Unit) {
    val vm = linksViewModel()
    val s by vm.state.collectAsStateWithLifecycle()
    if (s.isLoading) return
    if (s.approved.isEmpty()) {
        Card(shape = RoundedCornerShape(20.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primaryContainer)) {
            Column(Modifier.fillMaxWidth().padding(18.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text(if (s.pending.isEmpty()) "No elderly relative linked yet" else "Waiting for ${s.pending.first().person.name} to accept",
                    style = MaterialTheme.typography.titleMedium)
                Text(
                    if (s.pending.isEmpty()) "Link your account to an elderly relative to see their care activity and receive alerts."
                    else "You will be told as soon as they answer.",
                    style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                if (s.pending.isEmpty()) TextButton(onClick = onLink) { Text("Link now") }
            }
        }
    } else {
        s.approved.forEach { l ->
            Card(
                Modifier.fillMaxWidth().clickable(onClickLabel = "Open ${l.person.name}'s care") { onOpenRelative(l.person.userId, l.person.name) },
                shape = RoundedCornerShape(20.dp),
                colors = lineCardColors(), border = LineCardBorder,
            ) {
                Row(Modifier.padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
                    PersonCircle(R.drawable.pic_old_woman, 60, MaterialTheme.colorScheme.primaryContainer)
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text(l.person.name, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.SemiBold)
                        Text("Today's care, medicines and alerts", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    Icon(painterResource(R.drawable.ic_line_chevron_right), contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
        }
    }
}

// ================================================================== UC024 elderly user: my family

@Composable
fun MyFamilyScreen(onBack: () -> Unit, onChat: (Int) -> Unit) {
    val vm = linksViewModel()
    val s by vm.state.collectAsStateWithLifecycle()
    val speaker = LocalSpeaker.current
    val context = LocalContext.current
    var removing by remember { mutableStateOf<FamilyLink?>(null) }

    ElderaScaffold(topBar = { ElderaTopBar("My Family", onBack) }) { padding ->
        when {
            s.isLoading -> IllustratedLoading("Looking for your family…", Modifier.padding(padding))
            else -> Column(
                Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                s.successMessage?.let { MessageBanner(it, isError = false) }
                s.errorMessage?.let { MessageBanner(it, isError = true) }
                s.pending.forEach { l ->
                    Card(shape = RoundedCornerShape(22.dp), colors = CardDefaults.cardColors(containerColor = WarningAmber.copy(alpha = 0.10f))) {
                        Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                PersonCircle(R.drawable.pic_woman, 64)
                                Spacer(Modifier.width(12.dp))
                                Column(Modifier.weight(1f)) {
                                    Text(l.person.name, style = MaterialTheme.typography.titleLarge)
                                    Text("Your ${l.relationship.lowercase()} would like to follow your care", style = MaterialTheme.typography.bodyLarge)
                                }
                                SpeakButton(44) { speaker?.speak("${l.person.name}, your ${l.relationship.lowercase()}, would like to follow your care.") }
                            }
                            Text("They will see your care requests, medicines and emergency alerts, and can chat with you.",
                                style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            PrimaryButton("Yes, accept", { vm.answer(l, true) }, loading = s.busyLinkId == l.linkId, containerColor = SuccessGreen, icon = Icons.Filled.Check)
                            SecondaryButton("No, decline", { vm.answer(l, false) }, color = SosRed)
                        }
                    }
                }
                Text("My family", style = MaterialTheme.typography.titleLarge, modifier = Modifier.padding(top = 4.dp))
                if (s.approved.isEmpty()) {
                    Text("No family member follows your care yet. They can send you a request from their phone.",
                        style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                s.approved.forEach { l ->
                    Card(shape = RoundedCornerShape(20.dp), colors = lineCardColors(), border = LineCardBorder) {
                        Column(Modifier.fillMaxWidth().padding(14.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                PersonCircle(R.drawable.pic_woman)
                                Spacer(Modifier.width(12.dp))
                                Column(Modifier.weight(1f)) {
                                    Text(l.person.name, style = MaterialTheme.typography.titleMedium)
                                    Text("Your ${l.relationship.lowercase()}", style = MaterialTheme.typography.bodyMedium)
                                }
                            }
                            Row {
                                l.person.phoneNumber?.let { p -> TextButton(onClick = { dial(context, p) }) { Icon(Icons.Filled.Call, null); Spacer(Modifier.width(6.dp)); Text("Call") } }
                                TextButton(onClick = { onChat(l.person.userId) }) { Text("Message") }
                                Spacer(Modifier.weight(1f))
                                TextButton(onClick = { removing = l }) { Text("Remove", color = SosRed) }
                            }
                        }
                    }
                }
            }
        }
    }
    removing?.let { l ->
        ConfirmDialog("Remove ${l.person.name}?", "They will no longer see your care or get your emergency alerts.", "Remove",
            onConfirm = { removing = null; vm.remove(l) }, onDismiss = { removing = null }, destructive = true)
    }
}

// ================================================================== UC008 family dashboard

@Composable
fun FamilyDashboardScreen(
    elderlyId: Int,
    name: String,
    onBack: () -> Unit,
    onAlert: (Int) -> Unit,
    onRequest: (Int) -> Unit,
    onMedicines: () -> Unit,
    onHealth: (String) -> Unit,
    onChat: () -> Unit,
) {
    val vm = elderaViewModel(key = "dash-$elderlyId") { FamilyDashboardViewModel(elderlyId, it.familyRepository) }
    val s by vm.state.collectAsStateWithLifecycle()
    val context = LocalContext.current
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { vm.load() }
    val live = appContainer().realtime.notifications
    LaunchedEffect(Unit) { live.collect { vm.load() } } // anything new about the relative: refresh

    ElderaScaffold(topBar = {
        ElderaTopBar(s.overview?.elderly?.name ?: name, onBack) { IconButton(onClick = vm::load) { Icon(Icons.Filled.Refresh, contentDescription = "Refresh") } }
    }) { padding ->
        val o = s.overview
        when {
            s.isLoading -> IllustratedLoading("Checking on $name…", Modifier.padding(padding))
            o == null -> ErrorWithRetry(s.errorMessage ?: "Not available", vm::load, Modifier.padding(padding))
            else -> Column(
                Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                // ---- who
                Row(verticalAlignment = Alignment.CenterVertically) {
                    PersonCircle(R.drawable.pic_old_woman, 64, MaterialTheme.colorScheme.primaryContainer)
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text(o.elderly.name, style = MaterialTheme.typography.titleLarge)
                        o.elderly.address?.let { Text(it, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                    }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    o.elderly.phoneNumber?.let { p -> PrimaryButton("Call", { dial(context, p) }, Modifier.weight(1f), icon = Icons.Filled.Call) }
                    SecondaryButton("Message", onChat, Modifier.weight(1f))
                }

                // ---- emergency
                o.activeSos?.let { a ->
                    Card(Modifier.fillMaxWidth().clickable(onClickLabel = "Open the alert") { onAlert(a.alertId) },
                        shape = RoundedCornerShape(20.dp), colors = CardDefaults.cardColors(containerColor = SosRed)) {
                        Row(Modifier.padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
                            Box(Modifier.size(54.dp).background(Color.White, RoundedCornerShape(16.dp)), contentAlignment = Alignment.Center) {
                                Image(painterResource(R.drawable.pic_sos), null, Modifier.size(42.dp))
                            }
                            Spacer(Modifier.width(12.dp))
                            Column {
                                Text("Emergency alert is on", color = Color.White, style = MaterialTheme.typography.titleMedium)
                                Text("Since ${formatWhen(a.alertTime)} – tap to help", color = Color.White.copy(alpha = 0.9f), style = MaterialTheme.typography.bodyMedium)
                            }
                        }
                    }
                }

                // ---- today
                TodayMood(o.mood, o.elderly.name.substringBefore(' '))
                o.wellbeing?.let { WellbeingCard(it, o.elderly.name.substringBefore(' ')) }
                // CR-41: latest blood pressure and blood sugar; tap for the chart and to add a reading.
                HealthSummaryCard(o.health) { onHealth(o.elderly.name) }
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    SummaryCard(
                        Modifier.weight(1f), R.drawable.ic_line_pill, "Medicines today",
                        if (o.medicinesToday.doses == 0) "None" else "${o.medicinesToday.taken} of ${o.medicinesToday.doses} taken",
                        if (o.medicinesToday.missed > 0) "${o.medicinesToday.missed} missed" else null, onMedicines,
                    )
                    val next = o.nextRequest
                    SummaryCard(
                        Modifier.weight(1f), R.drawable.ic_line_calendar_event, "Next care visit",
                        next?.title ?: "None planned",
                        next?.let { "${formatWhen(it.scheduledAt)} · ${it.statusLabel}" },
                        next?.let { { onRequest(it.requestId) } },
                    )
                }

                // ---- updates (UC008 NF3)
                Text("Last ${o.days} days", style = MaterialTheme.typography.titleLarge, modifier = Modifier.padding(top = 8.dp))
                if (o.updates.isEmpty()) {
                    Text("No updates available. Nothing has happened in the last ${o.days} days.", // UC008 EF1
                        style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                o.updates.forEach { u ->
                    UpdateRow(u) {
                        when (u.kind) {
                            "request" -> onRequest(u.id)
                            "sos" -> onAlert(u.id)
                            else -> onMedicines()
                        }
                    }
                }
            }
        }
    }
}

/**
 * CR-39: the wellbeing score with its reasons. The bars show how many points each part gave, so the family can see
 * why the app is (or is not) worried.
 */
@Composable
private fun WellbeingCard(w: com.eldera.app.data.model.Wellbeing, firstName: String) {
    val (label, color, icon) = when (w.level) {
        "high" -> Triple("Needs attention", SosRed, R.drawable.ic_line_alert_triangle)
        "medium" -> Triple("Keep an eye", WarningAmber, R.drawable.ic_line_heart_rate_monitor)
        else -> Triple("Doing well", SuccessGreen, R.drawable.ic_line_heart_handshake)
    }
    Card(Modifier.fillMaxWidth(), shape = RoundedCornerShape(20.dp), colors = lineCardColors(), border = LineCardBorder) {
        Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                IconSquare(icon, 48.dp, tint = color, background = color.copy(alpha = 0.12f))
                Spacer(Modifier.width(12.dp))
                Column(Modifier.weight(1f)) {
                    Text("Wellbeing", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text(label, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold, color = color)
                }
                Column(horizontalAlignment = Alignment.End) {
                    Text("${w.score}", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold, color = color)
                    Text("risk / 100", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            if (w.reasons.isEmpty()) {
                Text("Nothing worrying in the last few days.", style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant)
            } else {
                w.reasons.forEach { r ->
                    Row(verticalAlignment = Alignment.Top) {
                        Box(Modifier.padding(top = 8.dp).size(6.dp).background(color, CircleShape))
                        Spacer(Modifier.width(8.dp))
                        Text(r, style = MaterialTheme.typography.bodyMedium)
                    }
                }
            }
            // Why: every part of the score, as a bar of its maximum points.
            Text("What the score is made of", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(top = 4.dp))
            w.factors.forEach { f ->
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(FACTOR_LABELS[f.key] ?: f.key, style = MaterialTheme.typography.bodySmall, modifier = Modifier.width(96.dp))
                    Box(Modifier.weight(1f).height(8.dp).background(MaterialTheme.colorScheme.primaryContainer, RoundedCornerShape(50))) {
                        Box(Modifier.fillMaxWidth(f.value.toFloat().coerceIn(0f, 1f)).height(8.dp)
                            .background(if (f.points > 0) color else Color.Transparent, RoundedCornerShape(50)))
                    }
                    Text("${f.points}/${f.weight}", style = MaterialTheme.typography.bodySmall, textAlign = TextAlign.End,
                        color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.width(48.dp))
                }
            }
            Text("ELDERA checks $firstName's answers, medicines, SOS alerts, app use and health readings, and tells you when the pattern is worrying.",
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

private val FACTOR_LABELS = mapOf("mood" to "Mood", "medicines" to "Medicines", "sos" to "SOS", "activity" to "App use", "vitals" to "Health")

@Composable
private fun HealthSummaryCard(v: com.eldera.app.data.model.VitalsLatest, onOpen: () -> Unit) {
    Card(Modifier.fillMaxWidth().clickable(onClickLabel = "Health readings", onClick = onOpen), shape = RoundedCornerShape(20.dp),
        colors = lineCardColors(), border = LineCardBorder) {
        Row(Modifier.padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
            IconSquare(R.drawable.ic_line_heart_rate_monitor, 48.dp)
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text("Health readings", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                if (v.bloodPressure == null && v.bloodSugar == null) {
                    Text("No readings yet. Tap to add one.", style = MaterialTheme.typography.titleSmall)
                }
                v.bloodPressure?.let { HealthLine("Blood pressure", "${it.valueText} mmHg", it.status) }
                v.bloodSugar?.let { HealthLine("Blood sugar", "${it.valueText} mg/dL", it.status) }
            }
            Icon(painterResource(R.drawable.ic_line_chevron_right), contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

@Composable
private fun HealthLine(label: String, value: String, status: String) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Text("$label: ", style = MaterialTheme.typography.bodyMedium)
        Text(value, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold)
        Spacer(Modifier.width(8.dp))
        if (status != "normal") StatusChip(com.eldera.app.ui.screens.care.readingLabel(status), com.eldera.app.ui.screens.care.readingColor(status))
    }
}

/** CR-35: how the relative said they feel today ("Not well" stands out in red). */
@Composable
private fun TodayMood(mood: com.eldera.app.data.model.MoodCheckin?, firstName: String) {
    val today = mood?.takeIf { it.date == java.time.LocalDate.now().toString() }
    val (icon, text, color) = when (today?.mood) {
        "good" -> Triple(R.drawable.ic_line_mood_happy, "$firstName feels good today", MaterialTheme.colorScheme.primary)
        "okay" -> Triple(R.drawable.ic_line_mood_empty, "$firstName feels okay today", MaterialTheme.colorScheme.primary)
        "not_well" -> Triple(R.drawable.ic_line_mood_sad, "$firstName is not feeling well today", SosRed)
        else -> Triple(R.drawable.ic_line_mood_empty, "$firstName has not said how they feel today", MaterialTheme.colorScheme.onSurfaceVariant)
    }
    Card(Modifier.fillMaxWidth(), shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primaryContainer)) {
        Row(Modifier.padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
            androidx.compose.material3.Icon(painterResource(icon), contentDescription = null, tint = color, modifier = Modifier.size(36.dp))
            Spacer(Modifier.width(12.dp))
            Column {
                Text("How they feel", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                Text(text, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold, color = if (today?.mood == "not_well") SosRed else MaterialTheme.colorScheme.onSurface)
            }
        }
    }
}

@Composable
private fun SummaryCard(modifier: Modifier, picture: Int, title: String, value: String, extra: String?, onClick: (() -> Unit)?) {
    Card(
        modifier.then(if (onClick != null) Modifier.clickable(onClick = onClick) else Modifier),
        shape = RoundedCornerShape(20.dp),
        colors = lineCardColors(), border = LineCardBorder,
    ) {
        Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            IconSquare(picture, 44.dp)
            Spacer(Modifier.size(2.dp))
            Text(title, style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Text(value, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
            extra?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = if (it.endsWith("missed")) SosRed else MaterialTheme.colorScheme.onSurfaceVariant) }
        }
    }
}

@Composable
private fun UpdateRow(u: ElderlyUpdate, onClick: () -> Unit) {
    val (picture, color) = when (u.kind) {
        "sos" -> R.drawable.ic_line_urgent to (if (u.status == "active") SosRed else SuccessGreen)
        "medication" -> R.drawable.ic_line_pill to (if (u.status == "taken") SuccessGreen else SosRed)
        else -> R.drawable.ic_line_clipboard_list to statusColor(RequestStatus.from(u.status))
    }
    Card(Modifier.fillMaxWidth().clickable(onClickLabel = "Details", onClick = onClick), shape = RoundedCornerShape(16.dp),
        colors = lineCardColors(), border = LineCardBorder) {
        Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
            IconSquare(picture, 44.dp, tint = if (u.kind == "request") MaterialTheme.colorScheme.primary else color)
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(u.title, style = MaterialTheme.typography.titleSmall)
                prettyDoseDetail(u.detail)?.takeIf { it.isNotBlank() }?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
                Text(formatDateTime(u.at), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            StatusChip(u.statusLabel, color)
        }
    }
}

/** "Dose of 08:00" -> "Dose of 8:00 AM" for display. */
fun prettyDoseDetail(detail: String?): String? =
    detail?.let { d -> Regex("(\\d{2}:\\d{2})").replace(d) { displayTime(it.value) } }
