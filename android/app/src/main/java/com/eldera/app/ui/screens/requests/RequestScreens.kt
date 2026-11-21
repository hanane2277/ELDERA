package com.eldera.app.ui.screens.requests

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.annotation.DrawableRes
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.LocationOn
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.DatePicker
import androidx.compose.material3.DatePickerDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import com.eldera.app.ui.components.ElderaScaffold
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TimePicker
import androidx.compose.material3.rememberDatePickerState
import androidx.compose.material3.rememberTimePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.eldera.app.R
import com.eldera.app.data.model.Recommendation
import com.eldera.app.data.model.RequestStatus
import com.eldera.app.data.model.ServiceCategory
import com.eldera.app.data.model.ServiceRequest
import com.eldera.app.ui.components.ConfirmDialog
import com.eldera.app.ui.components.ElderaTextField
import com.eldera.app.ui.components.ElderaTopBar
import com.eldera.app.ui.components.ErrorWithRetry
import com.eldera.app.ui.components.IllustratedLoading
import com.eldera.app.ui.components.InfoRow
import com.eldera.app.ui.components.LoadingBox
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.ChoiceTile
import com.eldera.app.ui.components.LineCardBorder
import com.eldera.app.ui.components.lineCardColors
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.components.SecondaryButton
import com.eldera.app.ui.components.StatusChip
import com.eldera.app.ui.elderaViewModel
import com.eldera.app.ui.theme.LocalElderaPalette
import com.eldera.app.ui.theme.SosRed
import com.eldera.app.ui.theme.SuccessGreen
import com.eldera.app.ui.theme.WarningAmber
import com.eldera.app.util.LocalSpeaker
import com.eldera.app.util.LocationProvider
import com.eldera.app.util.appendSpoken
import com.eldera.app.util.rememberVoiceInput
import java.time.Instant
import java.time.LocalDate
import java.time.LocalTime
import java.time.ZoneId
import java.time.ZoneOffset
import java.time.format.DateTimeFormatter
import java.util.Locale

// ================================================================== shared look

private val whenFormat = DateTimeFormatter.ofPattern("EEE d MMM, h:mm a", Locale.ENGLISH)
private val dayFormat = DateTimeFormatter.ofPattern("EEEE d MMMM", Locale.ENGLISH)

fun formatWhen(iso: String?): String =
    iso?.let { runCatching { whenFormat.format(Instant.parse(it).atZone(ZoneId.systemDefault())) }.getOrNull() } ?: "—"

fun formatDuration(minutes: Int): String = when {
    minutes < 60 -> "$minutes minutes"
    minutes % 60 == 0 -> if (minutes == 60) "1 hour" else "${minutes / 60} hours"
    else -> "${minutes / 60} h ${minutes % 60} min"
}

/** Line icons for the square choices on the request form (CR-36). */
@DrawableRes
fun categoryIcon(category: String?): Int = when (category) {
    "home_cleaning" -> R.drawable.ic_line_spray
    "medical_help" -> R.drawable.ic_line_first_aid_kit
    "grocery_help" -> R.drawable.ic_line_shopping_cart
    "transportation" -> R.drawable.ic_line_car
    else -> R.drawable.ic_line_stethoscope
}

@DrawableRes
fun activityIcon(activity: String?): Int = when (activity) {
    "Walk together" -> R.drawable.ic_line_walk
    "Tea and a chat" -> R.drawable.ic_line_coffee
    "Read together" -> R.drawable.ic_line_book
    "Play games" -> R.drawable.ic_line_chess_knight
    else -> R.drawable.ic_line_users
}

@DrawableRes
fun categoryPicture(category: String?): Int = when (category) {
    "home_cleaning" -> R.drawable.pic_broom
    "medical_help" -> R.drawable.pic_stethoscope
    "grocery_help" -> R.drawable.pic_shopping_cart
    "transportation" -> R.drawable.pic_car
    else -> R.drawable.pic_health_worker
}

@DrawableRes
fun activityPicture(activity: String?): Int = when (activity) {
    "Walk together" -> R.drawable.pic_walking
    "Tea and a chat" -> R.drawable.pic_tea
    "Read together" -> R.drawable.pic_books
    "Play games" -> R.drawable.pic_chess
    else -> R.drawable.pic_woman
}

@DrawableRes
fun requestPicture(r: ServiceRequest): Int = if (r.isCompanionship) activityPicture(r.activity) else categoryPicture(r.serviceCategory)

/** Line icon for a request: its service type or companionship activity (CR-37). */
@DrawableRes
fun requestIcon(r: ServiceRequest): Int = if (r.isCompanionship) activityIcon(r.activity) else categoryIcon(r.serviceCategory)

@DrawableRes
fun statusIcon(s: RequestStatus): Int = when (s) {
    RequestStatus.PENDING, RequestStatus.RECOMMENDED -> R.drawable.ic_line_hourglass
    RequestStatus.ASSIGNED -> R.drawable.ic_line_check
    RequestStatus.IN_PROGRESS -> R.drawable.ic_line_heart_handshake
    RequestStatus.COMPLETED -> R.drawable.ic_line_star
    RequestStatus.CANCELLED -> R.drawable.ic_line_alert_triangle
}

@DrawableRes
fun statusPicture(s: RequestStatus): Int = when (s) {
    RequestStatus.PENDING, RequestStatus.RECOMMENDED -> R.drawable.pic_hourglass
    RequestStatus.ASSIGNED -> R.drawable.pic_check
    RequestStatus.IN_PROGRESS -> R.drawable.pic_health_worker
    RequestStatus.COMPLETED -> R.drawable.pic_star
    RequestStatus.CANCELLED -> R.drawable.pic_cross
}

fun statusColor(s: RequestStatus): Color = when (s) {
    RequestStatus.PENDING, RequestStatus.RECOMMENDED -> WarningAmber
    RequestStatus.ASSIGNED, RequestStatus.IN_PROGRESS -> Color(0xFF2E6DA4)
    RequestStatus.COMPLETED -> SuccessGreen
    RequestStatus.CANCELLED -> SosRed
}

/** What the status means, in plain words, for the person looking at it. */
fun statusText(r: ServiceRequest, caregiverView: Boolean): String = when (r.statusEnum) {
    RequestStatus.PENDING -> "No caregiver yet. Please choose one of the recommended caregivers."
    RequestStatus.RECOMMENDED -> if (caregiverView) "Waiting for your answer." else "Sent to the caregiver. Waiting for their answer."
    RequestStatus.ASSIGNED -> if (caregiverView) "You accepted this request." else "${r.caregiver?.name ?: "The caregiver"} will come at the chosen time."
    RequestStatus.IN_PROGRESS -> "The service has started."
    RequestStatus.COMPLETED -> "The service is finished."
    RequestStatus.CANCELLED -> "This request was cancelled."
}

/** A line icon in a light-green rounded square, used on cards and empty pages (CR-37). */
@Composable
internal fun RoundPicture(@DrawableRes icon: Int, size: Int = 64) = com.eldera.app.ui.components.IconSquare(icon, size.dp)

@Composable
private fun SectionTitle(text: String, error: String? = null, spoken: String? = null) {
    val speaker = LocalSpeaker.current
    Column(Modifier.padding(top = 8.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(text, style = MaterialTheme.typography.titleMedium, modifier = Modifier.weight(1f))
            if (spoken != null) SpeakButton { speaker?.speak(if (error != null) "$spoken $error" else spoken) }
        }
        if (error != null) Text(error, color = SosRed, style = MaterialTheme.typography.bodyMedium)
    }
}

/** Round speaker button (CR-23/29): reads a question, a caregiver card or a status aloud. */
@Composable
internal fun SpeakButton(size: Int = 48, onClick: () -> Unit) {
    Box(
        Modifier.size(size.dp).background(Color.White, CircleShape).clickable(onClickLabel = "Read aloud", onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        androidx.compose.material3.Icon(painterResource(R.drawable.ic_line_volume), contentDescription = "Read aloud",
            tint = com.eldera.app.ui.theme.LocalElderaPalette.current.secondary, modifier = Modifier.size((size * 0.56).dp))
    }
}

// Questions read aloud on the request form (CR-29).
private const val SAY_SERVICE = "What do you need? Tap a picture: home cleaning, medical help, grocery help, or transportation."
private const val SAY_COMPANION = "What would you like to do? Tap a picture: walk together, tea and a chat, read together, or play games. Or tap something else."
private const val SAY_WHEN = "When? Tap today, tomorrow, or another day. Then tap a time."
private const val SAY_LONG = "For how long? Tap thirty minutes, one hour, two hours, three hours, or four hours."
private const val SAY_WHERE = "Where? Your home address is already written. To change it, tap the microphone and say the address."
private const val SAY_NOTES = "Anything else? You can tap the microphone and say what the caregiver should know. This is optional."

/** Asks for location permission once; calls [onGranted] or [onDenied]. */
@Composable
internal fun rememberLocationRequest(onGranted: () -> Unit, onDenied: () -> Unit): () -> Unit {
    val launcher = rememberLauncherForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { result ->
        if (result.values.any { it }) onGranted() else onDenied()
    }
    return { launcher.launch(LocationProvider.PERMISSIONS) }
}

// ================================================================== UC005 / UC006 form

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun NewRequestScreen(companionship: Boolean, onBack: () -> Unit, onCreated: (Int) -> Unit) {
    val vm = elderaViewModel(key = "new-$companionship") {
        NewRequestViewModel(companionship, it.sessionManager.currentUser.value, it.requestRepository, it.locationProvider::current)
    }
    val s by vm.state.collectAsStateWithLifecycle()
    val scroll = rememberScrollState()
    val askLocation = rememberLocationRequest(onGranted = vm::useCurrentLocation, onDenied = vm::locationDenied)
    var pickDate by remember { mutableStateOf(false) }
    var pickTime by remember { mutableStateOf(false) }
    val palette = LocalElderaPalette.current
    val speaker = LocalSpeaker.current
    var confirmSummary by remember { mutableStateOf(false) }
    // CR-29: speak instead of typing (the typed fields keep working as before).
    val sayAddress = rememberVoiceInput("Say your address") { vm.onAddress(it.replaceFirstChar { c -> c.uppercase() }) }
    val sayNotes = rememberVoiceInput("Say what the caregiver should know") { vm.onDescription(appendSpoken(s.description, it)) }
    val sayActivity = rememberVoiceInput("Say what you would like to do") { vm.onOtherActivity(it.replaceFirstChar { c -> c.uppercase() }) }

    LaunchedEffect(Unit) {
        if (s.location == null) askLocation()
    }
    LaunchedEffect(s.createdRequestId) { s.createdRequestId?.let(onCreated) }
    LaunchedEffect(s.errorCount) { if (s.errorCount > 0) scroll.animateScrollTo(0) }

    if (s.isSubmitting) {
        ElderaScaffold(topBar = { ElderaTopBar(if (companionship) "Companionship" else "Request Service") }) { p ->
            IllustratedLoading("Finding the best caregiver for you…", Modifier.padding(p))
        }
        return
    }

    ElderaScaffold(topBar = { ElderaTopBar(if (companionship) "Companionship" else "Request Service", onBack) }) { padding ->
        Column(
            Modifier.fillMaxSize().padding(padding).imePadding().verticalScroll(scroll).padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            s.errorMessage?.let { MessageBanner(it, isError = true) }

            if (!companionship) {
                SectionTitle("1. What do you need?", s.errors["serviceCategory"], SAY_SERVICE)
                ServiceCategory.entries.chunked(2).forEachIndexed { row, pair ->
                    Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                        pair.forEachIndexed { i, c ->
                            ChoiceTile(c.label, categoryIcon(c.apiValue), s.category == c, { vm.chooseCategory(c) }, Modifier.weight(1f))
                        }
                    }
                }
            } else {
                SectionTitle("1. What would you like to do?", s.errors["activity"], SAY_COMPANION)
                COMPANION_ACTIVITIES.chunked(2).forEachIndexed { row, pair ->
                    Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                        pair.forEachIndexed { i, a ->
                            ChoiceTile(a, activityIcon(a), s.activity == a, { vm.chooseActivity(a) }, Modifier.weight(1f))
                        }
                    }
                }
                FilterChip(
                    selected = s.activity == NewRequestViewModel.OTHER,
                    onClick = { vm.chooseActivity(NewRequestViewModel.OTHER) },
                    label = { Text("Something else", style = MaterialTheme.typography.bodyLarge) },
                )
                if (s.activity == NewRequestViewModel.OTHER) {
                    ElderaTextField(s.otherActivity, vm::onOtherActivity, "What would you like to do?", onVoice = sayActivity,
                        capitalization = KeyboardCapitalization.Sentences)
                }
            }

            SectionTitle("2. When?", s.errors["scheduledAt"], SAY_WHEN)
            val today = vm.today()
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                FilterChip(s.date == today, { vm.chooseDate(today) }, { Text("Today", style = MaterialTheme.typography.bodyLarge) })
                FilterChip(s.date == today.plusDays(1), { vm.chooseDate(today.plusDays(1)) }, { Text("Tomorrow", style = MaterialTheme.typography.bodyLarge) })
                FilterChip(s.date != null && s.date!! > today.plusDays(1), { pickDate = true },
                    { Text(if (s.date != null && s.date!! > today.plusDays(1)) s.date!!.format(dayFormat) else "Another day", style = MaterialTheme.typography.bodyLarge) })
            }
            val times = listOf(LocalTime.of(9, 0) to "Morning 9:00", LocalTime.of(12, 0) to "Noon 12:00",
                LocalTime.of(15, 0) to "Afternoon 3:00", LocalTime.of(18, 0) to "Evening 6:00")
            val soonest = vm.soonestTime()
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                // Today: times that have already passed cannot be chosen; "In 1 hour" is offered instead.
                if (s.date == today && soonest.isAfter(LocalTime.of(0, 59))) {
                    FilterChip(s.time == soonest, { vm.chooseTime(soonest) },
                        { Text("In 1 hour (${soonest.format(DateTimeFormatter.ofPattern("h:mm a", Locale.ENGLISH))})", style = MaterialTheme.typography.bodyLarge) })
                }
                times.forEach { (t, label) ->
                    FilterChip(s.time == t, { vm.chooseTime(t) }, { Text(label, style = MaterialTheme.typography.bodyLarge) },
                        enabled = s.date == null || vm.isTimeAllowed(s.date!!, t))
                }
                val custom = s.time != null && s.time != soonest && times.none { it.first == s.time }
                FilterChip(custom, { pickTime = true }, { Text(if (custom) s.time!!.format(DateTimeFormatter.ofPattern("h:mm a", Locale.ENGLISH)) else "Other time", style = MaterialTheme.typography.bodyLarge) })
            }

            SectionTitle("3. For how long?", s.errors["durationMinutes"], SAY_LONG)
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                listOf(30, 60, 120, 180, 240).forEach { m ->
                    FilterChip(s.durationMinutes == m, { vm.chooseDuration(m) }, { Text(formatDuration(m), style = MaterialTheme.typography.bodyLarge) })
                }
            }

            SectionTitle("4. Where?", s.errors["latitude"], SAY_WHERE)
            ElderaTextField(s.address, vm::onAddress, "Address", error = s.errors["address"], singleLine = false, onVoice = sayAddress,
                capitalization = KeyboardCapitalization.Words)
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(Icons.Filled.LocationOn, contentDescription = null, tint = if (s.location != null) SuccessGreen else WarningAmber)
                Spacer(Modifier.width(6.dp))
                Text(
                    when {
                        s.locating -> "Finding your location…"
                        s.locationMessage != null -> s.locationMessage!!
                        s.location != null -> "Your location is ready"
                        else -> "Location is needed to find caregivers near you"
                    },
                    style = MaterialTheme.typography.bodyMedium, modifier = Modifier.weight(1f),
                )
                TextButton(onClick = askLocation) { Text(if (s.location == null) "Share location" else "Update") }
            }

            SectionTitle("5. Anything else? (optional)", spoken = SAY_NOTES)
            ElderaTextField(s.description, vm::onDescription, "Notes for the caregiver", singleLine = false, minLines = 2, onVoice = sayNotes,
                capitalization = KeyboardCapitalization.Sentences, hint = "e.g. please bring gloves, I use a wheelchair")

            PrimaryButton("Find a caregiver", {
                // All good: read the request back first (CR-29). Otherwise submit() shows what is missing.
                if (vm.validated().isEmpty()) confirmSummary = true else vm.submit()
            }, icon = Icons.Filled.Check)
            Spacer(Modifier.size(12.dp))
        }
    }

    if (confirmSummary) {
        SummaryDialog(
            picture = if (companionship) activityIcon(s.activity) else categoryIcon(s.category?.apiValue),
            summary = vm.summary(),
            onListen = { speaker?.speak("${vm.summary()} Is this right?") },
            onConfirm = { confirmSummary = false; speaker?.stop(); vm.submit() },
            onDismiss = { confirmSummary = false; speaker?.stop() },
        )
    }
    if (pickDate) DatePick(onPicked = { vm.chooseDate(it); pickDate = false }, onDismiss = { pickDate = false })
    if (pickTime) TimePick(onPicked = { vm.chooseTime(it); pickTime = false }, onDismiss = { pickTime = false })
}

/** CR-29: the request in one sentence, with its picture, read aloud; "Yes, send" or "Change". */
@Composable
private fun SummaryDialog(@DrawableRes picture: Int, summary: String, onListen: () -> Unit, onConfirm: () -> Unit, onDismiss: () -> Unit) {
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Is this right?") },
        text = {
            Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(12.dp)) {
                RoundPicture(picture, 96)
                Text(summary, style = MaterialTheme.typography.bodyLarge, textAlign = TextAlign.Center)
                SpeakButton(56, onListen)
            }
        },
        confirmButton = { Button(onClick = onConfirm) { Text("Yes, send") } },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Change") } },
    )
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun DatePick(onPicked: (LocalDate) -> Unit, onDismiss: () -> Unit) {
    val state = rememberDatePickerState()
    DatePickerDialog(
        onDismissRequest = onDismiss,
        confirmButton = {
            TextButton(onClick = {
                state.selectedDateMillis?.let { onPicked(Instant.ofEpochMilli(it).atZone(ZoneOffset.UTC).toLocalDate()) } ?: onDismiss()
            }) { Text("OK") }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Cancel") } },
    ) { DatePicker(state) }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun TimePick(onPicked: (LocalTime) -> Unit, onDismiss: () -> Unit) {
    val state = rememberTimePickerState(initialHour = 10, initialMinute = 0, is24Hour = false)
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Choose a time") },
        text = { TimePicker(state) },
        confirmButton = { TextButton(onClick = { onPicked(LocalTime.of(state.hour, state.minute)) }) { Text("OK") } },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Cancel") } },
    )
}

// ================================================================== UC007 Top-5

@Composable
fun RecommendationsScreen(requestId: Int, onBack: () -> Unit, onDone: (Int) -> Unit) {
    val vm = elderaViewModel(key = "rec-$requestId") { RecommendationsViewModel(requestId, it.requestRepository) }
    val s by vm.state.collectAsStateWithLifecycle()
    var confirm by remember { mutableStateOf<Recommendation?>(null) }
    var confirmCancel by remember { mutableStateOf(false) }
    LaunchedEffect(s.doneRequestId) { s.doneRequestId?.let(onDone) }

    ElderaScaffold(topBar = { ElderaTopBar("Recommended caregivers", onBack) }) { padding ->
        when {
            s.isLoading -> IllustratedLoading("Finding the best caregiver for you…", Modifier.padding(padding))
            s.recommendations.isEmpty() -> Column(
                Modifier.fillMaxSize().padding(padding).padding(24.dp),
                verticalArrangement = Arrangement.Center, horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                RoundPicture(R.drawable.ic_line_hourglass, 120)
                Spacer(Modifier.size(16.dp))
                Text(s.message ?: RecommendationsViewModel.NO_CAREGIVER, style = MaterialTheme.typography.titleMedium, textAlign = TextAlign.Center)
                s.errorMessage?.let { Spacer(Modifier.size(12.dp)); MessageBanner(it, isError = true) }
                Spacer(Modifier.size(24.dp))
                PrimaryButton("Search again", vm::searchAgain, icon = Icons.Filled.Refresh)
                Spacer(Modifier.size(10.dp))
                SecondaryButton("Cancel this request", { confirmCancel = true }, color = SosRed)
            }
            else -> LazyColumn(
                Modifier.fillMaxSize().padding(padding),
                contentPadding = PaddingValues(16.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                item {
                    Text("These caregivers are near you and free at that time. The best match is first.",
                        style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    s.errorMessage?.let { Spacer(Modifier.size(8.dp)); MessageBanner(it, isError = true) }
                }
                items(s.recommendations, key = { it.caregiverId }) { r -> RecommendationCard(r, s.busy) { confirm = r } }
            }
        }
    }
    confirm?.let { r ->
        ConfirmDialog("Choose ${r.name}?", "We will send your request to ${r.name}. If they cannot come, we will automatically ask the next best caregiver.",
            "Send request", onConfirm = { confirm = null; vm.choose(r.caregiverId) }, onDismiss = { confirm = null })
    }
    if (confirmCancel) {
        ConfirmDialog("Cancel this request?", "The request will be closed.", "Cancel request",
            onConfirm = { confirmCancel = false; vm.cancelRequest() }, onDismiss = { confirmCancel = false }, destructive = true)
    }
}

@Composable
private fun RecommendationCard(r: Recommendation, busy: Boolean, onChoose: () -> Unit) {
    Card(
        shape = RoundedCornerShape(22.dp),
        colors = CardDefaults.cardColors(containerColor = if (r.rank == 1) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceVariant),
    ) {
        Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(Modifier.size(64.dp).background(Color.White, CircleShape), contentAlignment = Alignment.Center) {
                    Image(painterResource(R.drawable.pic_health_worker), contentDescription = null, modifier = Modifier.size(46.dp))
                }
                Spacer(Modifier.width(12.dp))
                Column(Modifier.weight(1f)) {
                    if (r.rank == 1) StatusChip("Best match", SuccessGreen)
                    Text(r.name, style = MaterialTheme.typography.titleLarge)
                    r.specialization?.let { Text(it, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                }
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Text("${r.score.toInt()}", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold, color = MaterialTheme.colorScheme.primary)
                    Text("Score", style = MaterialTheme.typography.labelMedium)
                }
            }
            val speaker = LocalSpeaker.current
            Row(verticalAlignment = Alignment.CenterVertically) {
                SpeakButton(44) { speaker?.speak(describe(r)) }
                Spacer(Modifier.width(8.dp))
                Text("Listen", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Row(horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) {
                Fact(R.drawable.pic_pin, "%.1f km".format(r.distanceKm))
                Fact(R.drawable.pic_star, r.ratingAvg?.let { "%.1f (%d)".format(it, r.ratingCount ?: 0) } ?: "New")
                Fact(R.drawable.pic_calendar, "${r.experienceYears ?: 0} yrs")
            }
            PrimaryButton("Choose ${r.name.substringBefore(' ')}", onChoose, loading = busy)
        }
    }
}

/** A caregiver card as one spoken sentence (CR-29). */
fun describe(r: Recommendation): String = buildString {
    if (r.rank == 1) append("Best match. ")
    append("${r.name}. ")
    r.specialization?.let { append("$it. ") }
    append("%.1f kilometres away. ".format(r.distanceKm))
    append(r.ratingAvg?.let { "Rating %.1f out of 5 stars. ".format(it) } ?: "New caregiver, no ratings yet. ")
    append("${r.experienceYears ?: 0} years of experience.")
}

@Composable
private fun Fact(@DrawableRes picture: Int, text: String) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Image(painterResource(picture), contentDescription = null, modifier = Modifier.size(28.dp))
        Spacer(Modifier.width(6.dp))
        Text(text, style = MaterialTheme.typography.bodyLarge)
    }
}

// ================================================================== lists

@Composable
fun RequestListScreen(mode: RequestListMode, onBack: () -> Unit, onOpen: (Int) -> Unit, onNew: (() -> Unit)? = null) {
    val vm = elderaViewModel(key = "list-$mode") { RequestListViewModel(mode, it.requestRepository) }
    val s by vm.state.collectAsStateWithLifecycle()
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { vm.load() }
    val title = when (mode) {
        RequestListMode.MY_REQUESTS -> "My Requests"
        RequestListMode.OFFERS -> "New Requests"
        RequestListMode.SCHEDULE -> "My Schedule"
    }
    ElderaScaffold(topBar = {
        ElderaTopBar(title, onBack) { IconButton(onClick = vm::load) { Icon(Icons.Filled.Refresh, contentDescription = "Refresh") } }
    }) { padding ->
        when {
            s.isLoading -> IllustratedLoading(if (mode == RequestListMode.OFFERS) "Checking for new requests…" else "Loading your requests…", Modifier.padding(padding))
            s.errorMessage != null && s.items.isEmpty() -> ErrorWithRetry(s.errorMessage!!, vm::load, Modifier.padding(padding))
            s.items.isEmpty() -> Column(
                Modifier.fillMaxSize().padding(padding).padding(28.dp),
                verticalArrangement = Arrangement.Center, horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                RoundPicture(if (mode == RequestListMode.OFFERS) R.drawable.ic_line_bell else R.drawable.ic_line_clipboard_list, 120)
                Spacer(Modifier.size(16.dp))
                Text(
                    when (mode) {
                        RequestListMode.MY_REQUESTS -> "You have no requests yet."
                        RequestListMode.OFFERS -> "No new requests right now. Make sure you are available."
                        RequestListMode.SCHEDULE -> "You have not accepted any requests yet."
                    },
                    style = MaterialTheme.typography.titleMedium, textAlign = TextAlign.Center,
                )
                if (onNew != null) { Spacer(Modifier.size(20.dp)); PrimaryButton("Request a service", onNew) }
            }
            else -> LazyColumn(
                Modifier.fillMaxSize().padding(padding),
                contentPadding = PaddingValues(16.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                items(s.items, key = { it.requestId }) { r -> RequestCard(r, caregiverView = mode != RequestListMode.MY_REQUESTS) { onOpen(r.requestId) } }
            }
        }
    }
}

@Composable
private fun RequestCard(r: ServiceRequest, caregiverView: Boolean, onClick: () -> Unit) {
    val status = r.statusEnum
    Card(
        modifier = Modifier.fillMaxWidth().clickable(onClick = onClick),
        shape = RoundedCornerShape(20.dp),
        colors = lineCardColors(), border = LineCardBorder,
    ) {
        Row(Modifier.padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
            RoundPicture(requestIcon(r), 56)
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text(r.title, style = MaterialTheme.typography.titleMedium)
                Text(formatWhen(r.scheduledAt), style = MaterialTheme.typography.bodyMedium)
                if (caregiverView) Text("For ${r.elderly.name}", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                else r.caregiver?.let { Text("Caregiver: ${it.name}", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                r.offer?.let { Text("%.1f km away".format(it.distanceKm), style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                Spacer(Modifier.size(4.dp))
                StatusChip(if (caregiverView && status == RequestStatus.RECOMMENDED) "Waiting for your answer" else status.label, statusColor(status))
            }
            Icon(painterResource(R.drawable.ic_line_chevron_right), contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

// ================================================================== details + actions

@Composable
fun RequestDetailScreen(
    requestId: Int,
    caregiverView: Boolean,
    onBack: () -> Unit,
    onChooseCaregiver: (Int) -> Unit,
    onChat: (Int) -> Unit = {},
    onMedicines: (elderlyId: Int, name: String) -> Unit = { _, _ -> },
    onHealth: (elderlyId: Int, name: String) -> Unit = { _, _ -> },
    /** Sprint 4: a family member (UC008) or the administrator (UC020) only looks; no buttons. */
    readOnly: Boolean = false,
) {
    val vm = elderaViewModel(key = "detail-$requestId") { RequestDetailViewModel(requestId, it.requestRepository) }
    val s by vm.state.collectAsStateWithLifecycle()
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { vm.load() }
    LaunchedEffect(s.closed) { if (s.closed) onBack() }
    var confirm by remember { mutableStateOf<String?>(null) }
    var rating by remember { mutableStateOf(false) }

    ElderaScaffold(topBar = { ElderaTopBar("Request details", onBack) }) { padding ->
        val r = s.request
        when {
            s.isLoading -> LoadingBox(Modifier.padding(padding))
            r == null -> ErrorWithRetry(s.errorMessage ?: "Request not found", vm::load, Modifier.padding(padding))
            else -> Column(
                Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp),
            ) {
                s.successMessage?.let { MessageBanner(it, isError = false) }
                s.errorMessage?.let { MessageBanner(it, isError = true) }
                val status = r.statusEnum
                Row(verticalAlignment = Alignment.CenterVertically) {
                    RoundPicture(requestIcon(r), 80)
                    Spacer(Modifier.width(14.dp))
                    Column {
                        Text(r.title, style = MaterialTheme.typography.titleLarge)
                        StatusChip(if (caregiverView && status == RequestStatus.RECOMMENDED) "Waiting for your answer" else status.label, statusColor(status))
                    }
                }
                Card(shape = RoundedCornerShape(18.dp), colors = CardDefaults.cardColors(containerColor = statusColor(status).copy(alpha = 0.10f))) {
                    Row(Modifier.fillMaxWidth().padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
                        com.eldera.app.ui.components.IconSquare(statusIcon(status), 44.dp, tint = statusColor(status), background = Color.White)
                        Spacer(Modifier.width(12.dp))
                        Text(statusText(r, caregiverView), style = MaterialTheme.typography.bodyLarge, modifier = Modifier.weight(1f))
                        if (!caregiverView && !readOnly) {
                            val speaker = LocalSpeaker.current
                            SpeakButton(44) { speaker?.speak("${r.title}. ${formatWhen(r.scheduledAt)}. ${statusText(r, false)}") }
                        }
                    }
                }
                Card(shape = RoundedCornerShape(18.dp), colors = lineCardColors(), border = LineCardBorder) {
                    Column(Modifier.fillMaxWidth().padding(16.dp)) {
                        InfoRow("When", formatWhen(r.scheduledAt))
                        InfoRow("How long", formatDuration(r.durationMinutes))
                        InfoRow("Address", r.address)
                        if (!r.description.isNullOrBlank()) InfoRow("Notes", r.description)
                        r.offer?.let { InfoRow("Distance", "%.1f km from you".format(it.distanceKm)); InfoRow("Please answer by", formatWhen(it.respondBy)) }
                        if (caregiverView) {
                            InfoRow("Elderly user", r.elderly.name)
                            r.elderly.phoneNumber?.let { InfoRow("Phone", it) }
                        } else {
                            r.caregiver?.let { cg ->
                                InfoRow("Caregiver", cg.name)
                                cg.phoneNumber?.let { InfoRow("Caregiver phone", it) }
                            }
                        }
                        r.rating?.let { InfoRow("Rating", "★".repeat(it.stars) + "☆".repeat(5 - it.stars) + (it.comment?.let { c -> "  “$c”" } ?: "")) }
                    }
                }

                // ---- actions
                if (readOnly) {
                    // CR-38: a family member may rate for their relative (the administrator only looks).
                    val family = com.eldera.app.ui.appContainer().sessionManager.currentUser.collectAsStateWithLifecycle().value?.role == com.eldera.app.data.model.UserRole.FAMILY
                    if (family && status == RequestStatus.COMPLETED && r.rating == null) PrimaryButton("Rate the caregiver", { rating = true })
                } else if (!caregiverView) {
                    if (status == RequestStatus.PENDING) PrimaryButton("Choose a caregiver", { onChooseCaregiver(r.requestId) })
                    if (status == RequestStatus.COMPLETED && r.rating == null) PrimaryButton("Rate the caregiver", { rating = true })
                    // Sprint 3: talk to the caregiver who accepted (UC011, CR-09).
                    r.caregiver?.takeIf { status == RequestStatus.ASSIGNED || status == RequestStatus.IN_PROGRESS || status == RequestStatus.COMPLETED }?.let { cg ->
                        SecondaryButton("Message ${cg.name.substringBefore(' ')}", { onChat(cg.userId) })
                    }
                    if (status.cancellable) SecondaryButton("Cancel request", { confirm = "cancel" }, color = SosRed)
                } else {
                    when (status) {
                        RequestStatus.RECOMMENDED -> {
                            PrimaryButton("Accept", { confirm = "accept" }, loading = s.busy, containerColor = SuccessGreen)
                            SecondaryButton("Decline", { confirm = "decline" }, color = SosRed)
                        }
                        RequestStatus.ASSIGNED -> PrimaryButton("Start service", { confirm = "start" }, loading = s.busy)
                        RequestStatus.IN_PROGRESS -> PrimaryButton("Complete service", { confirm = "complete" }, loading = s.busy, containerColor = SuccessGreen)
                        else -> Unit
                    }
                    // Sprint 3: while working for the elderly user: chat and their medicines (UC011, UC023).
                    if (status == RequestStatus.ASSIGNED || status == RequestStatus.IN_PROGRESS) {
                        SecondaryButton("Message ${r.elderly.name.substringBefore(' ')}", { onChat(r.elderly.userId) })
                        SecondaryButton("Medicines of ${r.elderly.name.substringBefore(' ')}", { onMedicines(r.elderly.userId, r.elderly.name) })
                        SecondaryButton("Health of ${r.elderly.name.substringBefore(' ')}", { onHealth(r.elderly.userId, r.elderly.name) })
                    }
                }
                Spacer(Modifier.size(8.dp))
            }
        }
    }

    when (confirm) {
        "cancel" -> ConfirmDialog("Cancel this request?", "If a caregiver was already chosen, they will be told.", "Cancel request",
            onConfirm = { confirm = null; vm.cancel() }, onDismiss = { confirm = null }, destructive = true)
        "accept" -> ConfirmDialog("Accept this request?", "The elderly user will be told that you are coming at the chosen time.", "Accept",
            onConfirm = { confirm = null; vm.accept() }, onDismiss = { confirm = null })
        "decline" -> ConfirmDialog("Decline this request?", "It will be sent to another caregiver.", "Decline",
            onConfirm = { confirm = null; vm.decline() }, onDismiss = { confirm = null }, destructive = true)
        "start" -> ConfirmDialog("Start the service?", "Tap this when you arrive and begin.", "Start",
            onConfirm = { confirm = null; vm.start() }, onDismiss = { confirm = null })
        "complete" -> ConfirmDialog("Complete the service?", "Tap this when you have finished.", "Complete",
            onConfirm = { confirm = null; vm.complete() }, onDismiss = { confirm = null })
    }
    if (rating) RatingDialog(onRate = { stars, comment -> rating = false; vm.rate(stars, comment) }, onDismiss = { rating = false })
}

/** UC022: five big stars (pictures, no reading needed) and an optional comment. */
@Composable
private fun RatingDialog(onRate: (Int, String?) -> Unit, onDismiss: () -> Unit) {
    var stars by remember { mutableIntStateOf(0) }
    var comment by remember { mutableStateOf("") }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("How was the service?") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Row(horizontalArrangement = Arrangement.SpaceEvenly, modifier = Modifier.fillMaxWidth()) {
                    (1..5).forEach { n ->
                        Image(
                            painterResource(R.drawable.pic_star), contentDescription = "$n stars",
                            alpha = if (n <= stars) 1f else 0.25f,
                            modifier = Modifier.size(46.dp).clickable { stars = n },
                        )
                    }
                }
                Text(if (stars == 0) "Tap the stars" else "$stars out of 5", style = MaterialTheme.typography.bodyLarge, modifier = Modifier.align(Alignment.CenterHorizontally))
                ElderaTextField(comment, { comment = it }, "Comment (optional)", singleLine = false, capitalization = KeyboardCapitalization.Sentences)
            }
        },
        confirmButton = { Button(onClick = { onRate(stars, comment) }, enabled = stars > 0) { Text("Send rating") } },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Later") } },
    )
}

// ================================================================== caregiver availability

@Composable
fun AvailabilityScreen(onBack: () -> Unit) {
    val vm = elderaViewModel { AvailabilityViewModel(it.sessionManager, it.requestRepository, it.locationProvider::current) }
    val user by vm.user.collectAsStateWithLifecycle()
    val s by vm.state.collectAsStateWithLifecycle()
    val turnOn = rememberLocationRequest(onGranted = { vm.set(true) }, onDenied = vm::locationDenied)
    val available = user?.isAvailable == true

    ElderaScaffold(topBar = { ElderaTopBar("Availability", onBack) }) { padding ->
        Column(
            Modifier.fillMaxSize().padding(padding).padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(18.dp), horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            s.successMessage?.let { MessageBanner(it, isError = false) }
            s.errorMessage?.let { MessageBanner(it, isError = true) }
            RoundPicture(if (available) R.drawable.ic_line_user_check else R.drawable.ic_line_hourglass, 140)
            Text(if (available) "You are available" else "You are not available", style = MaterialTheme.typography.headlineSmall)
            Text(
                if (available) "Elderly users within 10 km can choose you. Your location is shared only to find requests near you."
                else "Turn this on when you are ready to receive new requests. We will use your location to find requests near you.",
                style = MaterialTheme.typography.bodyLarge, textAlign = TextAlign.Center, color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(if (available) "On" else "Off", style = MaterialTheme.typography.titleLarge)
                Spacer(Modifier.width(16.dp))
                Switch(checked = available, enabled = !s.busy, onCheckedChange = { on -> if (on) turnOn() else vm.set(false) },
                    modifier = Modifier.size(width = 80.dp, height = 48.dp))
            }
            if (s.busy) Text("Saving…", style = MaterialTheme.typography.bodyMedium)
        }
    }
}
