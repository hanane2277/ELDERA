package com.eldera.app.ui.screens.home

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.windowInsetsTopHeight
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AccountCircle
import androidx.compose.material.icons.filled.Notifications
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import com.eldera.app.ui.components.ActionRow
import com.eldera.app.ui.components.InfoDialog
import com.eldera.app.ui.components.SoftCircles
import com.eldera.app.ui.theme.LocalElderaPalette
import java.time.LocalTime

fun greeting(now: LocalTime = LocalTime.now()): String = when (now.hour) {
    in 5..11 -> "Good morning"
    in 12..16 -> "Good afternoon"
    else -> "Good evening"
}

/** Dashboard layout: pastel header with greeting + name and notification/profile buttons, scrollable body. */
@Composable
fun HomeScaffold(
    name: String,
    onNotifications: () -> Unit,
    onProfile: () -> Unit,
    /** Unread notifications (UC017): shown as a number on the bell. */
    unread: Int = 0,
    headerExtra: @Composable ColumnScope.() -> Unit = {},
    content: @Composable ColumnScope.() -> Unit,
) {
    // The header stays fixed at the top; only the content below it scrolls (CR-33).
    Column(Modifier.fillMaxSize()) {
        Column(
            Modifier.fillMaxWidth()
                .background(LocalElderaPalette.current.headerBrush, RoundedCornerShape(bottomStart = 28.dp, bottomEnd = 28.dp))
                .statusBarsPadding()
                .padding(horizontal = 20.dp, vertical = 18.dp),
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text("${greeting()},", style = MaterialTheme.typography.titleMedium, color = LocalElderaPalette.current.onHeader.copy(alpha = 0.85f))
                    Text(name, style = MaterialTheme.typography.headlineMedium, color = LocalElderaPalette.current.onHeader)
                }
                IconButton(onClick = onNotifications, modifier = Modifier.size(56.dp)) {
                    androidx.compose.material3.BadgedBox(badge = {
                        if (unread > 0) androidx.compose.material3.Badge { Text(if (unread > 99) "99+" else "$unread") }
                    }) {
                        Icon(Icons.Filled.Notifications, contentDescription = if (unread > 0) "Notifications, $unread new" else "Notifications",
                            tint = LocalElderaPalette.current.onHeader, modifier = Modifier.size(32.dp))
                    }
                }
                IconButton(onClick = onProfile, modifier = Modifier.size(56.dp)) {
                    Icon(Icons.Filled.AccountCircle, contentDescription = "My profile", tint = LocalElderaPalette.current.onHeader, modifier = Modifier.size(36.dp))
                }
            }
            headerExtra()
        }
        // Very faint circles behind the content, the same as on the login screen (CR-35).
        androidx.compose.foundation.layout.Box(Modifier.fillMaxWidth().weight(1f)) {
            SoftCircles(Modifier.matchParentSize())
            Column(
                Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp),
                content = content,
            )
        }
    }
}

/**
 * One dashboard action, shown as a design-A row (CR-35): a line [icon] in a light-green square, the [title] and a
 * short live [subtitle] ("Next: Metformin, 8:00 PM", "2 new messages"). The speaker reads [spoken] once, or the
 * title and subtitle when [spoken] is null (rows whose subtitle changes).
 */
data class TileSpec(
    val title: String,
    @param:androidx.annotation.DrawableRes val icon: Int,
    val subtitle: String? = null,
    val spoken: String? = null,
    val badge: Int = 0,
    val onClick: () -> Unit,
)

/** The dashboard rows, one under the other. */
@Composable
fun TileGrid(tiles: List<TileSpec>, readAloud: Boolean = true) {
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        tiles.forEach { t ->
            ActionRow(t.title, t.icon, t.subtitle, t.spoken ?: listOfNotNull(t.title, t.subtitle).joinToString(". "), t.onClick, readAloud, t.badge)
        }
    }
}

/** "Next: Metformin, 8:00 PM" for the Medication row. */
fun medicineSubtitle(next: com.eldera.app.ui.screens.care.TodayDose?): String = when {
    next == null -> "Your medicine reminders"
    next.status == com.eldera.app.ui.screens.care.DoseStatus.NOW -> "Now: ${next.medicine.name}"
    else -> "Next: ${next.medicine.name}, ${com.eldera.app.ui.screens.care.displayTime(next.time)}"
}

fun chatSubtitle(unread: Int, otherwise: String): String = when (unread) {
    0 -> otherwise
    1 -> "1 new message"
    else -> "$unread new messages"
}

/** Features planned for later sprints show a friendly message instead of doing nothing. */
@Composable
fun ComingSoonDialog(feature: String?, onDismiss: () -> Unit) {
    if (feature != null) {
        InfoDialog(feature, "This feature is coming in the next version of ELDERA.", onDismiss)
    }
}
