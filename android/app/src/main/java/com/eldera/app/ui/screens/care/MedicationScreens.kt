package com.eldera.app.ui.screens.care

import android.Manifest
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.annotation.DrawableRes
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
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
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.InputChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TimePicker
import androidx.compose.material3.rememberTimePickerState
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
import com.eldera.app.data.model.Medication
import com.eldera.app.notify.NotificationHelper
import com.eldera.app.reminders.toReminderItems
import com.eldera.app.ui.appContainer
import com.eldera.app.ui.components.ConfirmDialog
import com.eldera.app.ui.components.ElderaTextField
import com.eldera.app.ui.components.ElderaTopBar
import com.eldera.app.ui.components.ErrorWithRetry
import com.eldera.app.ui.components.IllustratedLoading
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.components.StatusChip
import com.eldera.app.ui.elderaViewModel
import com.eldera.app.ui.screens.requests.SpeakButton
import com.eldera.app.ui.theme.SosRed
import com.eldera.app.ui.theme.SuccessGreen
import com.eldera.app.ui.theme.WarningAmber
import com.eldera.app.util.LocalSpeaker
import com.eldera.app.util.rememberVoiceInput
import java.time.LocalTime
import java.time.format.DateTimeFormatter
import java.util.Locale

private val clock = DateTimeFormatter.ofPattern("h:mm a", Locale.ENGLISH)

/** "08:00" -> "8:00 AM" (easier to read than 24-hour time). */
fun displayTime(time: String): String = runCatching { clock.format(LocalTime.parse(time)) }.getOrDefault(time)

/** A picture for the time of day, so the time can be understood without reading (CR-22). */
@DrawableRes
fun timePicture(time: String): Int {
    val hour = runCatching { LocalTime.parse(time).hour }.getOrDefault(12)
    return when (hour) {
        in 4..10 -> R.drawable.pic_sunrise
        in 11..15 -> R.drawable.pic_sun
        in 16..19 -> R.drawable.pic_sunset
        else -> R.drawable.pic_moon
    }
}

/** The four quick times offered as pictures (the user can still pick any other time). */
private val QUICK_TIMES = listOf("Morning" to "08:00", "Noon" to "13:00", "Evening" to "18:00", "Night" to "21:00")

// ================================================================== list (UC023 + UC004 "today")

/**
 * The elderly user's medicines ([elderlyId] = null) or, for a family member / caregiver, the medicines of
 * [elderlyName]. The elderly user's phone sets a reminder for every time on this list.
 */
@Composable
fun MedicationListScreen(elderlyId: Int?, elderlyName: String?, onBack: () -> Unit, onAdd: () -> Unit, onEdit: (Int) -> Unit) {
    val container = appContainer()
    val context = LocalContext.current
    val vm = elderaViewModel(key = "meds-$elderlyId") {
        MedicationListViewModel(elderlyId, it.medicationRepository) { list -> it.reminderScheduler.sync(list.flatMap { m -> m.toReminderItems() }) }
    }
    val s by vm.state.collectAsStateWithLifecycle()
    val speaker = LocalSpeaker.current
    var deleting by remember { mutableStateOf<Medication?>(null) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { vm.load() }
    LaunchedEffect(Unit) { container.realtime.medicationsChanged.collect { vm.load() } }
    // A reminder was answered (or missed) while this list is open: show the new status once it reached the server.
    LaunchedEffect(Unit) { com.eldera.app.reminders.ReminderActions.doseClosed.collect { kotlinx.coroutines.delay(1500); vm.load() } }

    // Reminders can only be shown if the phone allows notifications (Android 13+).
    val askNotify = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { }
    LaunchedEffect(Unit) {
        if (elderlyId == null && Build.VERSION.SDK_INT >= 33 && !NotificationHelper.canNotify(context)) askNotify.launch(Manifest.permission.POST_NOTIFICATIONS)
    }

    val own = elderlyId == null
    Scaffold(topBar = { ElderaTopBar(if (own) "My Medicines" else "Medicines of ${elderlyName ?: "the elderly user"}", onBack) }) { padding ->
        when {
            s.isLoading -> IllustratedLoading("Looking at your medicines…", Modifier.padding(padding), R.drawable.pic_pill)
            s.errorMessage != null && s.medicines.isEmpty() -> ErrorWithRetry(s.errorMessage!!, { vm.load() }, Modifier.padding(padding))
            else -> Column(
                Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp),
            ) {
                s.successMessage?.let { MessageBanner(it, isError = false) }
                s.errorMessage?.let { MessageBanner(it, isError = true) }
                if (s.medicines.isEmpty()) {
                    Column(Modifier.fillMaxWidth().padding(vertical = 24.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(10.dp)) {
                        Image(painterResource(R.drawable.pic_pill), null, Modifier.size(96.dp))
                        Text("No medicines yet", style = MaterialTheme.typography.titleLarge)
                        Text(if (own) "Add your medicines and the phone will remind you at the right time." else "Add a medicine and the elderly user's phone will remind them.",
                            style = MaterialTheme.typography.bodyLarge, textAlign = TextAlign.Center, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                } else {
                    // ---- today
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text("Today", style = MaterialTheme.typography.titleLarge, modifier = Modifier.weight(1f))
                        if (own) SpeakButton(46) { speaker?.speak(sayToday(s.today)) }
                    }
                    s.today.forEach { d -> TodayRow(d) }
                    // ---- medicines
                    Text(if (own) "My medicines" else "Medicines", style = MaterialTheme.typography.titleLarge, modifier = Modifier.padding(top = 8.dp))
                    s.medicines.forEach { m ->
                        MedicineCard(m, onEdit = { onEdit(m.medicationId) }, onDelete = { deleting = m }, onListen = if (own) { { speaker?.speak(sayMedicine(m)) } } else null)
                    }
                    if (!own && s.history.isNotEmpty()) {
                        Text("Last 7 days", style = MaterialTheme.typography.titleLarge, modifier = Modifier.padding(top = 8.dp))
                        s.history.take(20).forEach { h ->
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Text("${h.name} · ${com.eldera.app.util.formatDateTime(h.scheduledFor)}", style = MaterialTheme.typography.bodyMedium, modifier = Modifier.weight(1f))
                                StatusChip(if (h.taken) "Taken" else "Missed", if (h.taken) SuccessGreen else SosRed)
                            }
                        }
                    }
                }
                PrimaryButton("Add a medicine", onAdd, icon = Icons.Filled.Add)
                Spacer(Modifier.size(8.dp))
            }
        }
    }
    deleting?.let { m ->
        ConfirmDialog("Remove ${m.name}?", if (own) "You will not be reminded about it any more." else "The elderly user will not be reminded about it any more.", "Remove",
            onConfirm = { deleting = null; vm.delete(m) }, onDismiss = { deleting = null }, destructive = true)
    }
}

private fun sayToday(today: List<TodayDose>): String =
    if (today.isEmpty()) "No medicines today."
    else "Today. " + today.joinToString(" ") { "${displayTime(it.time)}, ${it.medicine.name}, ${it.status.label}." }

private fun sayMedicine(m: Medication) =
    "${m.name}, ${m.dosage}. ${m.instructions?.let { "$it. " } ?: ""}At ${m.times.joinToString(" and ") { displayTime(it.time) }}."

@Composable
private fun TodayRow(d: TodayDose) {
    val color = when (d.status) {
        DoseStatus.TAKEN -> SuccessGreen
        DoseStatus.MISSED -> SosRed
        DoseStatus.NOW -> WarningAmber
        DoseStatus.LATER, DoseStatus.EARLIER -> MaterialTheme.colorScheme.onSurfaceVariant
    }
    Card(shape = RoundedCornerShape(16.dp), colors = CardDefaults.cardColors(containerColor = color.copy(alpha = 0.08f))) {
        Row(Modifier.fillMaxWidth().padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
            Image(painterResource(timePicture(d.time)), null, Modifier.size(40.dp))
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(displayTime(d.time), style = MaterialTheme.typography.titleMedium)
                Text("${d.medicine.name} · ${d.medicine.dosage}", style = MaterialTheme.typography.bodyMedium)
            }
            if (d.status == DoseStatus.TAKEN) Image(painterResource(R.drawable.pic_check), "Taken", Modifier.size(30.dp))
            if (d.status == DoseStatus.MISSED) Image(painterResource(R.drawable.pic_cross), "Missed", Modifier.size(28.dp))
            Spacer(Modifier.width(6.dp))
            StatusChip(d.status.label, color)
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun MedicineCard(m: Medication, onEdit: () -> Unit, onDelete: () -> Unit, onListen: (() -> Unit)?) {
    Card(shape = RoundedCornerShape(20.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
        Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(Modifier.size(56.dp).background(Color.White, CircleShape), contentAlignment = Alignment.Center) {
                    Image(painterResource(R.drawable.pic_pill), null, Modifier.size(40.dp))
                }
                Spacer(Modifier.width(12.dp))
                Column(Modifier.weight(1f)) {
                    Text(m.name, style = MaterialTheme.typography.titleLarge)
                    Text(m.dosage, style = MaterialTheme.typography.bodyLarge)
                }
                if (onListen != null) SpeakButton(44, onListen)
            }
            m.instructions?.let { Text(it, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant) }
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                m.times.forEach { t ->
                    Row(Modifier.background(Color.White, RoundedCornerShape(12.dp)).padding(horizontal = 10.dp, vertical = 6.dp), verticalAlignment = Alignment.CenterVertically) {
                        Image(painterResource(timePicture(t.time)), null, Modifier.size(22.dp))
                        Spacer(Modifier.width(4.dp))
                        Text(displayTime(t.time), style = MaterialTheme.typography.labelLarge, maxLines = 1, softWrap = false)
                    }
                }
            }
            m.addedBy?.let { Text("Added by $it", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
            Row {
                TextButton(onClick = onEdit) { Icon(Icons.Filled.Edit, null); Spacer(Modifier.width(6.dp)); Text("Change") }
                TextButton(onClick = onDelete) { Icon(Icons.Filled.Delete, null, tint = SosRed); Spacer(Modifier.width(6.dp)); Text("Remove", color = SosRed) }
            }
        }
    }
}

// ================================================================== add / change (UC023)

@OptIn(ExperimentalLayoutApi::class, ExperimentalMaterial3Api::class)
@Composable
fun MedicationFormScreen(medicationId: Int?, elderlyId: Int?, onBack: () -> Unit, onSaved: () -> Unit) {
    val vm = elderaViewModel(key = "medform-$medicationId-$elderlyId") { MedicationFormViewModel(medicationId, elderlyId, it.medicationRepository) }
    val s by vm.state.collectAsStateWithLifecycle()
    val speaker = LocalSpeaker.current
    var pickTime by remember { mutableStateOf(false) }
    LaunchedEffect(s.saved) { if (s.saved != null) { speaker?.speak(s.saved!!); onSaved() } }

    val sayName = rememberVoiceInput("Say the name of the medicine") { vm.onName(it.replaceFirstChar { c -> c.uppercase() }) }
    val sayDose = rememberVoiceInput("Say how much to take") { vm.onDosage(it) }
    val sayHow = rememberVoiceInput("Say how to take it, for example with food") { vm.onInstructions(it.replaceFirstChar { c -> c.uppercase() }) }

    Scaffold(topBar = { ElderaTopBar(if (medicationId == null) "Add a medicine" else "Change medicine", onBack) }) { padding ->
        if (s.loading) return@Scaffold IllustratedLoading("One moment…", Modifier.padding(padding), R.drawable.pic_pill)
        Column(
            Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            s.errorMessage?.let { MessageBanner(it, isError = true) }
            ElderaTextField(s.name, vm::onName, "Name of the medicine", error = s.errors["name"], hint = "e.g. Metformin", onVoice = sayName)
            ElderaTextField(s.dosage, vm::onDosage, "How much", error = s.errors["dosage"], hint = "e.g. 1 tablet, 500 mg", onVoice = sayDose)
            ElderaTextField(s.instructions, vm::onInstructions, "How to take it (optional)", hint = "e.g. with food", onVoice = sayHow)

            Text("When?", style = MaterialTheme.typography.titleMedium, modifier = Modifier.padding(top = 8.dp))
            s.errors["times"]?.let { Text(it, color = SosRed, style = MaterialTheme.typography.bodyMedium) }
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                QUICK_TIMES.forEach { (label, time) ->
                    TimeTile(label, time, selected = time in s.times, modifier = Modifier.weight(1f)) {
                        vm.toggleTime(time)
                        if (time !in s.times) speaker?.speak("$label, ${displayTime(time)}")
                    }
                }
            }
            val others = s.times.filter { t -> QUICK_TIMES.none { it.second == t } }
            if (others.isNotEmpty()) {
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    others.forEach { t ->
                        InputChip(selected = true, onClick = { vm.toggleTime(t) }, label = { Text(displayTime(t)) },
                            leadingIcon = { Image(painterResource(timePicture(t)), null, Modifier.size(20.dp)) },
                            trailingIcon = { Icon(Icons.Filled.Close, "Remove ${displayTime(t)}") })
                    }
                }
            }
            TextButton(onClick = { pickTime = true }) { Icon(Icons.Filled.Add, null); Spacer(Modifier.width(6.dp)); Text("Other time") }
            PrimaryButton("Save", vm::save, loading = s.saving, icon = Icons.Filled.Check)
        }
    }

    if (pickTime) {
        val state = rememberTimePickerState(initialHour = 9, initialMinute = 0, is24Hour = false)
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { pickTime = false },
            title = { Text("Choose a time") },
            text = { TimePicker(state) },
            confirmButton = { TextButton(onClick = { pickTime = false; vm.toggleTime("%02d:%02d".format(state.hour, state.minute)) }) { Text("OK") } },
            dismissButton = { TextButton(onClick = { pickTime = false }) { Text("Cancel") } },
        )
    }
}

@Composable
private fun TimeTile(label: String, time: String, selected: Boolean, modifier: Modifier = Modifier, onClick: () -> Unit) {
    val border = if (selected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outlineVariant
    Column(
        modifier
            .background(if (selected) MaterialTheme.colorScheme.primaryContainer else Color.White, RoundedCornerShape(18.dp))
            .border(if (selected) 3.dp else 1.dp, border, RoundedCornerShape(18.dp))
            .clickable(onClickLabel = "$label ${displayTime(time)}", onClick = onClick)
            .padding(vertical = 10.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Box {
            Image(painterResource(timePicture(time)), null, Modifier.size(44.dp))
            if (selected) Image(painterResource(R.drawable.pic_check), null, Modifier.size(20.dp).align(Alignment.TopEnd))
        }
        Text(label, style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.SemiBold)
        Text(displayTime(time), style = MaterialTheme.typography.bodySmall)
    }
}
