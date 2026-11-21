package com.eldera.app.ui.screens.care

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Card
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.eldera.app.R
import com.eldera.app.data.model.HealthReading
import com.eldera.app.ui.components.ConfirmDialog
import com.eldera.app.ui.components.ElderaScaffold
import com.eldera.app.ui.components.ElderaTextField
import com.eldera.app.ui.components.ElderaTopBar
import com.eldera.app.ui.components.ErrorWithRetry
import com.eldera.app.ui.components.IconSquare
import com.eldera.app.ui.components.LineCardBorder
import com.eldera.app.ui.components.LoadingBox
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.components.StatusChip
import com.eldera.app.ui.components.lineCardColors
import com.eldera.app.ui.elderaViewModel
import com.eldera.app.ui.screens.requests.SpeakButton
import com.eldera.app.ui.theme.SosRed
import com.eldera.app.ui.theme.SuccessGreen
import com.eldera.app.ui.theme.WarningAmber
import com.eldera.app.util.LocalSpeaker
import com.eldera.app.util.formatDateTime
import java.time.Instant

private val CONTEXTS = listOf("fasting" to "Before eating", "after_meal" to "After a meal", "random" to "Other time")

fun readingColor(status: String): Color = when (status) {
    "high" -> SosRed
    "low" -> WarningAmber
    else -> SuccessGreen
}

fun readingLabel(status: String) = when (status) { "high" -> "High"; "low" -> "Low"; else -> "Normal" }

/** "BP 128/82 · Sugar 110" for the dashboard row, or null with no readings. */
fun vitalsSubtitle(v: com.eldera.app.data.model.VitalsLatest?): String? {
    val parts = listOfNotNull(v?.bloodPressure?.let { "BP ${it.valueText}" }, v?.bloodSugar?.let { "Sugar ${it.valueText}" })
    return parts.takeIf { it.isNotEmpty() }?.joinToString(" · ")
}

/**
 * CR-41: blood pressure and blood sugar. The elderly user ([elderlyId] null), a family member or the caregiver adds
 * readings; the page shows the latest of each, a 30-day chart and the list. Out-of-range readings are marked.
 */
@Composable
fun HealthScreen(elderlyId: Int?, elderlyName: String?, onBack: () -> Unit) {
    val vm = elderaViewModel(key = "health-$elderlyId") { HealthViewModel(elderlyId, it.healthRepository) }
    val s by vm.state.collectAsStateWithLifecycle()
    val own = elderlyId == null
    val speaker = LocalSpeaker.current
    var adding by remember { mutableStateOf<String?>(null) }
    var chart by remember { mutableStateOf("blood_pressure") }
    var deleting by remember { mutableStateOf<HealthReading?>(null) }
    LaunchedEffect(s.saved) { if (s.saved > 0) adding = null }

    ElderaScaffold(topBar = { ElderaTopBar(if (own) "My Health" else "Health of ${elderlyName?.substringBefore(' ') ?: "your relative"}", onBack) }) { padding ->
        when {
            s.isLoading -> LoadingBox(Modifier.padding(padding), "Looking at the health readings…")
            s.errorMessage != null && s.readings.isEmpty() && s.latest.bloodPressure == null && s.latest.bloodSugar == null && !s.saving ->
                ErrorWithRetry(s.errorMessage!!, vm::load, Modifier.padding(padding))
            else -> Column(
                Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp),
            ) {
                s.successMessage?.let { MessageBanner(it, isError = false) }
                s.errorMessage?.let { MessageBanner(it, isError = true) }
                Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    LatestCard(Modifier.weight(1f), "Blood pressure", R.drawable.ic_line_heart_rate_monitor, s.latest.bloodPressure) {
                        vm.clearErrors(); adding = "blood_pressure"
                    }
                    LatestCard(Modifier.weight(1f), "Blood sugar", R.drawable.ic_line_droplet, s.latest.bloodSugar) {
                        vm.clearErrors(); adding = "blood_sugar"
                    }
                }
                if (own) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text("Tap Add after you measure. Your family can see the readings.", style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.weight(1f))
                        SpeakButton(44) { speaker?.speak(sayLatest(s.latest)) }
                    }
                }

                // ---- 30-day chart
                Card(Modifier.fillMaxWidth(), shape = RoundedCornerShape(20.dp), colors = lineCardColors(), border = LineCardBorder) {
                    Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                        Text("Last 30 days", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            FilterChip(chart == "blood_pressure", { chart = "blood_pressure" }, { Text("Blood pressure") })
                            FilterChip(chart == "blood_sugar", { chart = "blood_sugar" }, { Text("Blood sugar") })
                        }
                        val points = s.readings.filter { it.type == chart }.reversed()
                        if (points.size < 2) {
                            Text("The chart appears after two readings.", style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurfaceVariant)
                        } else {
                            ReadingsChart(points, chart)
                            ChartLegend(chart)
                        }
                    }
                }

                // ---- list
                Text("Readings", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                if (s.readings.isEmpty()) {
                    Text("No readings yet.", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                s.readings.forEach { r -> ReadingRow(r) { deleting = r } }
            }
        }
    }
    adding?.let { type ->
        AddReadingDialog(type, s.saving, s.errors, onDismiss = { adding = null }, onBp = vm::addBloodPressure, onSugar = vm::addBloodSugar)
    }
    deleting?.let { r ->
        ConfirmDialog("Remove this reading?", "${if (r.isBloodPressure) "Blood pressure" else "Blood sugar"} ${r.valueText} ${r.unit}", "Remove",
            onConfirm = { deleting = null; vm.delete(r.readingId) }, onDismiss = { deleting = null }, destructive = true)
    }
}

private fun sayLatest(v: com.eldera.app.data.model.VitalsLatest): String {
    val bp = v.bloodPressure?.let { "Your last blood pressure was ${it.systolic} over ${it.diastolic}, which is ${readingLabel(it.status).lowercase()}." }
    val sugar = v.bloodSugar?.let { "Your last blood sugar was ${it.sugar}, which is ${readingLabel(it.status).lowercase()}." }
    return listOfNotNull(bp, sugar).joinToString(" ").ifEmpty { "No readings yet. Tap Add after you measure your blood pressure or blood sugar." }
}

@Composable
private fun LatestCard(modifier: Modifier, title: String, icon: Int, r: HealthReading?, onAdd: () -> Unit) {
    Card(modifier, shape = RoundedCornerShape(20.dp), colors = lineCardColors(), border = LineCardBorder) {
        Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            IconSquare(icon, 44.dp, tint = r?.let { readingColor(it.status) } ?: MaterialTheme.colorScheme.primary)
            Text(title, style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
            if (r == null) {
                Text("No reading yet", style = MaterialTheme.typography.titleMedium)
            } else {
                Row(verticalAlignment = Alignment.Bottom) {
                    Text(r.valueText, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                    Spacer(Modifier.width(4.dp))
                    Text(r.unit, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.padding(bottom = 4.dp))
                }
                StatusChip(readingLabel(r.status), readingColor(r.status))
            }
            TextButton(onClick = onAdd, modifier = Modifier.padding(top = 2.dp)) {
                Icon(painterResource(R.drawable.ic_line_plus), contentDescription = null, modifier = Modifier.size(20.dp))
                Spacer(Modifier.width(6.dp))
                Text("Add", style = MaterialTheme.typography.titleSmall)
            }
        }
    }
}

@Composable
private fun ReadingRow(r: HealthReading, onDelete: () -> Unit) {
    Card(Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp), colors = lineCardColors(), border = LineCardBorder) {
        Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
            IconSquare(if (r.isBloodPressure) R.drawable.ic_line_heart_rate_monitor else R.drawable.ic_line_droplet, 44.dp, tint = readingColor(r.status))
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text("${r.valueText} ${r.unit}", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                val what = if (r.isBloodPressure) "Blood pressure" else "Blood sugar, " + (CONTEXTS.firstOrNull { it.first == r.sugarContext }?.second?.lowercase() ?: "other time")
                Text(what, style = MaterialTheme.typography.bodySmall)
                Text(formatDateTime(r.measuredAt) + (r.recordedBy?.let { " · by $it" } ?: ""), style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant)
                r.note?.let { Text("“$it”", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
            }
            Column(horizontalAlignment = Alignment.End) {
                StatusChip(readingLabel(r.status), readingColor(r.status))
                TextButton(onClick = onDelete) { Text("Remove", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall) }
            }
        }
    }
}

/** A simple line chart: blood pressure (top and bottom numbers) or blood sugar, with the normal limits dashed. */
@Composable
private fun ReadingsChart(points: List<HealthReading>, type: String) {
    val primary = MaterialTheme.colorScheme.primary
    val second = MaterialTheme.colorScheme.secondary
    val grid = Color(0xFFE3E8DA)
    val series: List<List<Float>> = if (type == "blood_pressure") {
        listOf(points.map { (it.systolic ?: 0).toFloat() }, points.map { (it.diastolic ?: 0).toFloat() })
    } else listOf(points.map { (it.sugar ?: 0).toFloat() })
    val limits = if (type == "blood_pressure") listOf(140f, 90f) else listOf(70f, 180f)
    val all = series.flatten() + limits
    val min = (all.minOrNull() ?: 0f) - 10f
    val max = (all.maxOrNull() ?: 100f) + 10f
    val times = points.map { runCatching { Instant.parse(it.measuredAt).toEpochMilli() }.getOrDefault(0L) }
    val t0 = times.min(); val span = (times.max() - t0).coerceAtLeast(1L)
    Canvas(Modifier.fillMaxWidth().height(170.dp)) {
        val x = { i: Int -> (times[i] - t0).toFloat() / span * size.width }
        val y = { v: Float -> size.height - (v - min) / (max - min) * size.height }
        limits.forEach { l ->
            drawLine(grid, Offset(0f, y(l)), Offset(size.width, y(l)), strokeWidth = 2.dp.toPx(),
                pathEffect = PathEffect.dashPathEffect(floatArrayOf(14f, 10f)))
        }
        series.forEachIndexed { si, values ->
            val c = if (si == 0) primary else second
            for (i in 1 until values.size) {
                drawLine(c, Offset(x(i - 1), y(values[i - 1])), Offset(x(i), y(values[i])), strokeWidth = 3.dp.toPx(), cap = StrokeCap.Round)
            }
            values.forEachIndexed { i, v ->
                val abnormal = points[i].status != "normal"
                drawCircle(if (abnormal) SosRed else c, radius = if (abnormal) 6.dp.toPx() else 4.dp.toPx(), center = Offset(x(i), y(v)))
            }
        }
    }
}

@Composable
private fun ChartLegend(type: String) {
    Row(horizontalArrangement = Arrangement.spacedBy(14.dp), verticalAlignment = Alignment.CenterVertically) {
        if (type == "blood_pressure") {
            LegendDot(MaterialTheme.colorScheme.primary, "Top")
            LegendDot(MaterialTheme.colorScheme.secondary, "Bottom")
        } else LegendDot(MaterialTheme.colorScheme.primary, "Sugar")
        LegendDot(SosRed, "Out of range")
    }
    Text(if (type == "blood_pressure") "Dashed lines: 140 and 90 mmHg" else "Dashed lines: 70 and 180 mg/dL",
        style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
}

@Composable
private fun LegendDot(color: Color, label: String) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Box(Modifier.size(10.dp).background(color, CircleShape))
        Spacer(Modifier.width(6.dp))
        Text(label, style = MaterialTheme.typography.bodySmall)
    }
}

@Composable
private fun AddReadingDialog(
    type: String,
    saving: Boolean,
    errors: Map<String, String>,
    onDismiss: () -> Unit,
    onBp: (String, String, String?) -> Unit,
    onSugar: (String, String, String?) -> Unit,
) {
    var a by remember { mutableStateOf("") }
    var b by remember { mutableStateOf("") }
    var context by remember { mutableStateOf("fasting") }
    var note by remember { mutableStateOf("") }
    val bp = type == "blood_pressure"
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(if (bp) "Add blood pressure" else "Add blood sugar") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                if (bp) {
                    ElderaTextField(a, { a = it.filter(Char::isDigit).take(3) }, "Top number (systolic)", error = errors["systolic"],
                        keyboardType = KeyboardType.Number, hint = "e.g. 120")
                    ElderaTextField(b, { b = it.filter(Char::isDigit).take(3) }, "Bottom number (diastolic)", error = errors["diastolic"],
                        keyboardType = KeyboardType.Number, hint = "e.g. 80")
                } else {
                    ElderaTextField(a, { a = it.filter(Char::isDigit).take(3) }, "Blood sugar (mg/dL)", error = errors["sugar"],
                        keyboardType = KeyboardType.Number, hint = "e.g. 110")
                    Text("When?", style = MaterialTheme.typography.labelLarge)
                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        CONTEXTS.forEach { (value, label) -> FilterChip(context == value, { context = value }, { Text(label) }) }
                    }
                }
                ElderaTextField(note, { note = it.take(255) }, "Note (optional)")
            }
        },
        confirmButton = {
            PrimaryButton("Save", { if (bp) onBp(a, b, note) else onSugar(a, context, note) }, loading = saving)
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Cancel") } },
    )
}
