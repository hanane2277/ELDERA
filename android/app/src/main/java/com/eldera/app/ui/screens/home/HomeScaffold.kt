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
import com.eldera.app.ui.components.DashboardTile
import com.eldera.app.ui.components.InfoDialog
import com.eldera.app.ui.theme.LocalElderaPalette
import java.time.LocalTime

fun greeting(now: LocalTime = LocalTime.now()): String = when (now.hour) {
    in 5..11 -> "Good morning"
    in 12..16 -> "Good afternoon"
    else -> "Good evening"
}

/** Dashboard layout: blue header with greeting + notification/profile buttons, scrollable body. */
@Composable
fun HomeScaffold(
    name: String,
    roleLabel: String,
    onNotifications: () -> Unit,
    onProfile: () -> Unit,
    headerExtra: @Composable ColumnScope.() -> Unit = {},
    content: @Composable ColumnScope.() -> Unit,
) {
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState())) {
        Column(
            Modifier.fillMaxWidth()
                .background(LocalElderaPalette.current.headerBrush, RoundedCornerShape(bottomStart = 28.dp, bottomEnd = 28.dp))
                .statusBarsPadding()
                .padding(horizontal = 20.dp, vertical = 18.dp),
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text("${greeting()},", style = MaterialTheme.typography.titleMedium, color = Color.White.copy(alpha = 0.85f))
                    Text(name, style = MaterialTheme.typography.headlineMedium, color = Color.White)
                    Text(roleLabel, style = MaterialTheme.typography.bodyMedium, color = Color.White.copy(alpha = 0.85f))
                    // Today's date helps elderly users stay oriented in time.
                    Text(todayLabel(), style = MaterialTheme.typography.bodyMedium, color = Color.White.copy(alpha = 0.85f))
                }
                IconButton(onClick = onNotifications, modifier = Modifier.size(56.dp)) {
                    Icon(Icons.Filled.Notifications, contentDescription = "Notifications", tint = Color.White, modifier = Modifier.size(32.dp))
                }
                IconButton(onClick = onProfile, modifier = Modifier.size(56.dp)) {
                    Icon(Icons.Filled.AccountCircle, contentDescription = "My profile", tint = Color.White, modifier = Modifier.size(36.dp))
                }
            }
            headerExtra()
        }
        Column(Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(14.dp), content = content)
    }
}

data class TileSpec(val title: String, val subtitle: String, val icon: androidx.compose.ui.graphics.vector.ImageVector, val onClick: () -> Unit)

fun todayLabel(today: java.time.LocalDate = java.time.LocalDate.now()): String =
    today.format(java.time.format.DateTimeFormatter.ofPattern("EEEE, d MMMM", java.util.Locale.ENGLISH))

/** Two tiles per row — large touch targets for elderly users. */
@Composable
fun TileGrid(tiles: List<TileSpec>) {
    val tints = LocalElderaPalette.current.tileTints
    tiles.chunked(2).forEachIndexed { rowIndex, row ->
        Row(horizontalArrangement = Arrangement.spacedBy(14.dp)) {
            // Each tile has its own gentle colour so the dashboard feels friendly and tiles are easy to tell apart.
            row.forEachIndexed { i, t ->
                DashboardTile(t.title, t.subtitle, t.icon, t.onClick, Modifier.weight(1f), tint = tints[(rowIndex * 2 + i) % tints.size])
            }
            if (row.size == 1) Spacer(Modifier.weight(1f))
        }
    }
}

/** Features planned for later sprints show a friendly message instead of doing nothing. */
@Composable
fun ComingSoonDialog(feature: String?, onDismiss: () -> Unit) {
    if (feature != null) {
        InfoDialog(feature, "This feature is coming in the next version of ELDERA.", onDismiss)
    }
}
