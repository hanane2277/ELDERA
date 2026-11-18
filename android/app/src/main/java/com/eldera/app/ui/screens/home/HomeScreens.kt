package com.eldera.app.ui.screens.home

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
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material.icons.filled.AccountCircle
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.DateRange
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Notifications
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Star
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.eldera.app.data.model.User
import com.eldera.app.ui.components.LoadingBox
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.components.SecondaryButton
import com.eldera.app.ui.elderaViewModel
import com.eldera.app.ui.theme.SosRed
import com.eldera.app.ui.theme.WarningAmber

@Composable
private fun homeViewModel(): HomeViewModel = elderaViewModel { HomeViewModel(it.sessionManager, it.profileRepository) }

// ------------------------------------------------------------------ Elderly user
@Composable
fun ElderlyHomeScreen(onNotifications: () -> Unit, onProfile: () -> Unit) {
    val vm = homeViewModel()
    val user by vm.user.collectAsStateWithLifecycle()
    var comingSoon by remember { mutableStateOf<String?>(null) }
    val u = user ?: return LoadingBox()

    HomeScaffold(u.firstName, "Elderly User", onNotifications, onProfile) {
        // SOS is always the first and largest element on the elderly dashboard (PSM 1 UI design).
        Card(
            modifier = Modifier.fillMaxWidth().clickable { comingSoon = "Emergency SOS" },
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(containerColor = SosRed),
        ) {
            Row(Modifier.padding(20.dp), verticalAlignment = Alignment.CenterVertically) {
                Box(Modifier.size(64.dp).background(Color.White.copy(alpha = 0.2f), RoundedCornerShape(50)), contentAlignment = Alignment.Center) {
                    Text("SOS", color = Color.White, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                }
                Spacer(Modifier.width(16.dp))
                Column {
                    Text("Emergency Alert", color = Color.White, style = MaterialTheme.typography.titleLarge)
                    Text("Press to call for help", color = Color.White.copy(alpha = 0.9f), style = MaterialTheme.typography.bodyMedium)
                }
            }
        }
        Text("Quick actions", style = MaterialTheme.typography.titleMedium)
        TileGrid(
            listOf(
                TileSpec("Request Service", "Find a caregiver", Icons.Filled.Home) { comingSoon = "Request Service" },
                TileSpec("Companionship", "Request a companion", Icons.Filled.Favorite) { comingSoon = "Companionship" },
                TileSpec("Medication", "View reminders", Icons.Filled.DateRange) { comingSoon = "Medication" },
                TileSpec("Chat", "Message caregiver", Icons.AutoMirrored.Filled.Send) { comingSoon = "Chat" },
                TileSpec("My Requests", "Status & history", Icons.AutoMirrored.Filled.List) { comingSoon = "My Requests" },
                TileSpec("My Profile", "Personal details", Icons.Filled.Person, onProfile),
            ),
        )
    }
    ComingSoonDialog(comingSoon) { comingSoon = null }
}

// ------------------------------------------------------------------ Caregiver
@Composable
fun CaregiverHomeScreen(onNotifications: () -> Unit, onProfile: () -> Unit, onLogout: () -> Unit) {
    val vm = homeViewModel()
    val user by vm.user.collectAsStateWithLifecycle()
    val refreshing by vm.refreshing.collectAsStateWithLifecycle()
    val message by vm.message.collectAsStateWithLifecycle()
    var comingSoon by remember { mutableStateOf<String?>(null) }
    val u = user ?: return LoadingBox()

    when (u.approvalStatus) {
        "approved" -> HomeScaffold(u.firstName, "Caregiver", onNotifications, onProfile) {
            CaregiverSummary(u)
            Text("Quick actions", style = MaterialTheme.typography.titleMedium)
            TileGrid(
                listOf(
                    TileSpec("Availability", "Set when you can work", Icons.Filled.DateRange) { comingSoon = "Availability" },
                    TileSpec("New Requests", "Accept or decline", Icons.Filled.Notifications) { comingSoon = "New Requests" },
                    TileSpec("Assigned", "My schedule", Icons.AutoMirrored.Filled.List) { comingSoon = "Assigned Requests" },
                    TileSpec("Chat", "Elderly & families", Icons.AutoMirrored.Filled.Send) { comingSoon = "Chat" },
                ),
            )
        }
        // UC019: a caregiver cannot work until an administrator approves the account (CR-10).
        else -> ApprovalStatusScreen(
            rejected = u.approvalStatus == "rejected",
            refreshing = refreshing,
            message = message,
            onRefresh = vm::refresh,
            onNotifications = onNotifications,
            onLogout = onLogout,
        )
    }
    ComingSoonDialog(comingSoon) { comingSoon = null }
}

@Composable
private fun CaregiverSummary(u: User) {
    Card(shape = RoundedCornerShape(20.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primaryContainer)) {
        Row(Modifier.fillMaxWidth().padding(18.dp), horizontalArrangement = Arrangement.SpaceEvenly) {
            SummaryItem(u.ratingAvg?.let { "%.1f".format(it) } ?: "New", "Rating", Icons.Filled.Star)
            SummaryItem("${u.experienceYears ?: 0} yrs", "Experience", Icons.Filled.AccountCircle)
            SummaryItem(if (u.isAvailable == true) "Yes" else "No", "Available", Icons.Filled.Info)
        }
    }
}

@Composable
private fun SummaryItem(value: String, label: String, icon: androidx.compose.ui.graphics.vector.ImageVector) {
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Icon(icon, contentDescription = null, tint = MaterialTheme.colorScheme.primary)
        Text(value, style = MaterialTheme.typography.titleMedium)
        Text(label, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable
private fun ApprovalStatusScreen(
    rejected: Boolean,
    refreshing: Boolean,
    message: String?,
    onRefresh: () -> Unit,
    onNotifications: () -> Unit,
    onLogout: () -> Unit,
) {
    val color = if (rejected) SosRed else WarningAmber
    Column(
        Modifier.fillMaxSize().statusBarsPadding().padding(28.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Icon(if (rejected) Icons.Filled.Warning else Icons.Filled.Refresh, contentDescription = null, tint = color, modifier = Modifier.size(80.dp))
        Spacer(Modifier.size(16.dp))
        Text(
            if (rejected) "Application not approved" else "Waiting for approval",
            style = MaterialTheme.typography.headlineSmall, textAlign = TextAlign.Center,
        )
        Spacer(Modifier.size(8.dp))
        Text(
            if (rejected) "Your caregiver application was not approved. Check your notifications for the reason, or contact the administrator."
            else "Thank you for registering. An administrator is reviewing your caregiver account. You will be notified when it is approved.",
            style = MaterialTheme.typography.bodyLarge, textAlign = TextAlign.Center,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Spacer(Modifier.size(24.dp))
        message?.let { MessageBanner(it, isError = true); Spacer(Modifier.size(12.dp)) }
        if (!rejected) PrimaryButton("Check again", onRefresh, loading = refreshing, icon = Icons.Filled.Refresh)
        Spacer(Modifier.size(10.dp))
        SecondaryButton("View notifications", onNotifications)
        Spacer(Modifier.size(10.dp))
        SecondaryButton("Log out", onLogout, color = SosRed)
    }
}

// ------------------------------------------------------------------ Family member
@Composable
fun FamilyHomeScreen(onNotifications: () -> Unit, onProfile: () -> Unit) {
    val vm = homeViewModel()
    val user by vm.user.collectAsStateWithLifecycle()
    var comingSoon by remember { mutableStateOf<String?>(null) }
    val u = user ?: return LoadingBox()

    HomeScaffold(u.firstName, "Family Member", onNotifications, onProfile) {
        Card(shape = RoundedCornerShape(20.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primaryContainer)) {
            Column(Modifier.fillMaxWidth().padding(18.dp)) {
                Text("No elderly relative linked yet", style = MaterialTheme.typography.titleMedium)
                Text("Link your account to an elderly relative to see their care activity and receive alerts.",
                    style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        Text("Quick actions", style = MaterialTheme.typography.titleMedium)
        TileGrid(
            listOf(
                TileSpec("Link Elderly", "Send a link request", Icons.Filled.Add) { comingSoon = "Link to Elderly User" },
                TileSpec("Monitoring", "Care status & history", Icons.AutoMirrored.Filled.List) { comingSoon = "Monitoring Dashboard" },
                TileSpec("Notifications", "Alerts & updates", Icons.Filled.Notifications, onNotifications),
                TileSpec("Chat", "Elderly & caregivers", Icons.AutoMirrored.Filled.Send) { comingSoon = "Chat" },
            ),
        )
    }
    ComingSoonDialog(comingSoon) { comingSoon = null }
}
