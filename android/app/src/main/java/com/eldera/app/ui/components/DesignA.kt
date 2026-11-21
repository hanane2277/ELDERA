package com.eldera.app.ui.components

import androidx.annotation.DrawableRes
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.eldera.app.R
import com.eldera.app.ui.theme.LocalElderaPalette
import com.eldera.app.util.LocalSpeaker

/** Very faint decorative circles behind a screen (login, dashboards — CR-33 / CR-35). */
@Composable
fun SoftCircles(modifier: Modifier = Modifier) {
    val tint = LocalElderaPalette.current.decor
    Canvas(modifier) {
        val w = size.width
        val h = size.height
        drawCircle(tint.copy(alpha = 0.55f), radius = w * 0.42f, center = Offset(w * 1.02f, h * 0.38f))
        drawCircle(tint.copy(alpha = 0.45f), radius = w * 0.30f, center = Offset(-w * 0.06f, h * 0.62f))
        drawCircle(tint.copy(alpha = 0.40f), radius = w * 0.20f, center = Offset(w * 0.78f, h * 0.92f))
        drawCircle(tint.copy(alpha = 0.35f), radius = w * 0.10f, center = Offset(w * 0.18f, h * 0.30f))
    }
}

/**
 * Design A row (CR-35, chosen by the student): a light-green rounded square with a line icon, the title, one short line
 * of live information, and a speaker button that reads the row aloud only when tapped (CR-34).
 */
@Composable
fun ActionRow(
    title: String,
    @DrawableRes icon: Int,
    subtitle: String?,
    spoken: String,
    onClick: () -> Unit,
    readAloud: Boolean = true,
    badge: Int = 0,
) {
    val palette = LocalElderaPalette.current
    val speaker = LocalSpeaker.current
    Row(
        Modifier.fillMaxWidth()
            .background(Color.White, RoundedCornerShape(18.dp))
            .border(1.dp, Color(0xFFE3E8DA), RoundedCornerShape(18.dp))
            .clickable(onClickLabel = title, onClick = onClick)
            .padding(12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Box(Modifier.size(56.dp).background(palette.primaryContainer, RoundedCornerShape(16.dp)), contentAlignment = Alignment.Center) {
            Icon(painterResource(icon), contentDescription = null, tint = palette.primary, modifier = Modifier.size(30.dp))
            if (badge > 0) {
                Box(Modifier.align(Alignment.TopEnd).size(22.dp).background(com.eldera.app.ui.theme.SosRed, CircleShape), contentAlignment = Alignment.Center) {
                    Text(if (badge > 9) "9+" else "$badge", color = Color.White, style = MaterialTheme.typography.labelSmall)
                }
            }
        }
        Spacer(Modifier.width(14.dp))
        Column(Modifier.weight(1f)) {
            Text(title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
            subtitle?.let {
                Text(it, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1, overflow = TextOverflow.Ellipsis)
            }
        }
        if (readAloud) {
            Box(
                Modifier.size(48.dp).clickable(onClickLabel = "Read aloud") { speaker?.speak(spoken) },
                contentAlignment = Alignment.Center,
            ) { Icon(painterResource(R.drawable.ic_line_volume), contentDescription = "Read aloud", tint = palette.secondary, modifier = Modifier.size(26.dp)) }
        } else {
            Icon(painterResource(R.drawable.ic_line_chevron_right), contentDescription = null, tint = palette.textMuted, modifier = Modifier.size(24.dp))
        }
    }
}

/** CR-35: "How do you feel today?" — three faces; the chosen one turns white. */
@Composable
fun MoodCard(selected: String?, message: String?, onPick: (String) -> Unit) {
    val palette = LocalElderaPalette.current
    val speaker = LocalSpeaker.current
    Column(
        Modifier.fillMaxWidth().background(palette.headerBrush, RoundedCornerShape(22.dp)).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text("How do you feel today?", style = MaterialTheme.typography.titleMedium, color = Color.White, modifier = Modifier.weight(1f))
            Box(Modifier.size(40.dp).clickable(onClickLabel = "Read aloud") { speaker?.speak("How do you feel today? Tap good, okay, or not well.") },
                contentAlignment = Alignment.Center) {
                Icon(painterResource(R.drawable.ic_line_volume), contentDescription = "Read aloud", tint = Color.White, modifier = Modifier.size(24.dp))
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            listOf(Triple("good", "Good", R.drawable.ic_line_mood_happy), Triple("okay", "Okay", R.drawable.ic_line_mood_empty),
                Triple("not_well", "Not well", R.drawable.ic_line_mood_sad)).forEach { (value, label, icon) ->
                val on = selected == value
                Column(
                    Modifier.weight(1f)
                        .background(if (on) Color.White else Color.White.copy(alpha = 0.22f), RoundedCornerShape(18.dp))
                        .clickable(onClickLabel = label) { onPick(value) }
                        .padding(vertical = 12.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Icon(painterResource(icon), contentDescription = null, tint = if (on) palette.headerStart else Color.White, modifier = Modifier.size(38.dp))
                    Text(label, style = MaterialTheme.typography.labelLarge, color = if (on) palette.headerStart else Color.White)
                }
            }
        }
        message?.let { Text(it, style = MaterialTheme.typography.bodyMedium, color = Color.White) }
    }
}
