package com.eldera.app.ui.screens.home

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.combinedClickable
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
import com.eldera.app.R
import com.eldera.app.data.model.User
import com.eldera.app.ui.components.LoadingBox
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.components.SecondaryButton
import com.eldera.app.ui.elderaViewModel
import com.eldera.app.ui.screens.care.ActiveAlertBanner
import com.eldera.app.ui.screens.care.HomeLiveViewModel
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import com.eldera.app.ui.theme.SosRed
import com.eldera.app.util.LocalSpeaker
import com.eldera.app.ui.theme.WarningAmber

@Composable
private fun homeViewModel(): HomeViewModel = elderaViewModel { HomeViewModel(it.sessionManager, it.profileRepository) }

/** Active SOS alerts and the unread badge, refreshed when the dashboard is shown and live (Sprint 3). */
@Composable
private fun homeLive(forElderly: Boolean = false): HomeLiveViewModel {
    val vm = elderaViewModel {
        HomeLiveViewModel(it.sosRepository, it.profileRepository, it.realtime.notifications, it.chatRepository,
            if (forElderly) it.medicationRepository else null, if (forElderly) it.healthRepository else null)
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { vm.refresh() }
    return vm
}

// ------------------------------------------------------------------ Elderly user
@Composable
fun ElderlyHomeScreen(
    onNotifications: () -> Unit,
    onProfile: () -> Unit,
    onRequestService: () -> Unit,
    onCompanionship: () -> Unit,
    onMyRequests: () -> Unit,
    onSos: () -> Unit,
    onActiveSos: () -> Unit,
    onMedication: () -> Unit,
    onHealth: () -> Unit,
    onChat: () -> Unit,
    onFamily: () -> Unit,
) {
    val vm = homeViewModel()
    val user by vm.user.collectAsStateWithLifecycle()
    val live by homeLive(forElderly = true).state.collectAsStateWithLifecycle()
    val moodVm = elderaViewModel { com.eldera.app.ui.screens.care.MoodViewModel(it.moodRepository) }
    val mood by moodVm.state.collectAsStateWithLifecycle()
    val speaker = LocalSpeaker.current
    val u = user ?: return LoadingBox()

    HomeScaffold(u.firstName, onNotifications, onProfile, unread = live.unread) {
        live.alerts.firstOrNull()?.let { ActiveAlertBanner(it, forElderly = true, onOpen = onActiveSos) }
        // SOS is always the first and largest element on the elderly dashboard (PSM 1 UI design).
        Card(
            modifier = Modifier.fillMaxWidth().combinedClickable(
                // UC003: confirmation first (CR-06); with an alert already on, show that alert instead.
                onClick = { if (live.alerts.isNotEmpty()) onActiveSos() else onSos() }, // CR-36: the hold screen, no question
                onLongClickLabel = "Read aloud",
                onLongClick = { speaker?.speak("Emergency alert. Press here, then hold the big button to call for help.") },
            ),
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(containerColor = SosRed),
        ) {
            Row(Modifier.padding(20.dp), verticalAlignment = Alignment.CenterVertically) {
                Box(Modifier.size(72.dp).background(Color.White, RoundedCornerShape(20.dp)), contentAlignment = Alignment.Center) {
                    androidx.compose.foundation.Image(androidx.compose.ui.res.painterResource(R.drawable.pic_sos), contentDescription = null, modifier = Modifier.size(58.dp))
                }
                Spacer(Modifier.width(16.dp))
                Column {
                    Text("Emergency Alert", color = Color.White, style = MaterialTheme.typography.titleLarge)
                    Text("Press to call for help", color = Color.White.copy(alpha = 0.9f), style = MaterialTheme.typography.bodyMedium)
                }
            }
        }
        // CR-35: one tap a day tells the family how the elderly user feels.
        com.eldera.app.ui.components.MoodCard(mood.mood, mood.message, moodVm::pick)
        Text("Quick actions", style = MaterialTheme.typography.titleMedium)
        TileGrid(
            listOf(
                TileSpec("Request Service", R.drawable.ic_line_stethoscope, "A caregiver comes home", "Request a service. A caregiver comes to help you at home.", onClick = onRequestService),
                TileSpec("Companionship", R.drawable.ic_line_users, "Someone to keep you company", "Companionship. Someone comes to keep you company.", onClick = onCompanionship),
                TileSpec("Medication", R.drawable.ic_line_pill, medicineSubtitle(live.nextDose), null, onClick = onMedication),
                // CR-41: blood pressure and blood sugar
                TileSpec("My Health", R.drawable.ic_line_heart_rate_monitor,
                    com.eldera.app.ui.screens.care.vitalsSubtitle(live.vitals) ?: "Blood pressure and sugar", null, onClick = onHealth),
                TileSpec("Chat", R.drawable.ic_line_message_circle, chatSubtitle(live.unreadChats, "Talk to your caregiver and family"), null, badge = live.unreadChats, onClick = onChat),
                TileSpec("My Requests", R.drawable.ic_line_clipboard_list, "See what is happening", "My requests. See your requests and what is happening with them.", onClick = onMyRequests),
                TileSpec("My Profile", R.drawable.ic_line_user_circle, "Your personal details", "My profile. Your personal details.", onClick = onProfile),
                TileSpec("My Family", R.drawable.ic_line_heart_handshake, "Who can follow your care", "My family. Who can follow your care.", onClick = onFamily),
            ),
        )
    }
}

// ------------------------------------------------------------------ Caregiver
@Composable
fun CaregiverHomeScreen(
    onNotifications: () -> Unit,
    onProfile: () -> Unit,
    onLogout: () -> Unit,
    onAvailability: () -> Unit,
    onOffers: () -> Unit,
    onSchedule: () -> Unit,
    onChat: () -> Unit,
    onAlert: (Int) -> Unit,
) {
    val vm = homeViewModel()
    val user by vm.user.collectAsStateWithLifecycle()
    val refreshing by vm.refreshing.collectAsStateWithLifecycle()
    val message by vm.message.collectAsStateWithLifecycle()
    val live by homeLive().state.collectAsStateWithLifecycle()
    val u = user ?: return LoadingBox()

    when (u.approvalStatus) {
        "approved" -> HomeScaffold(u.firstName, onNotifications, onProfile, unread = live.unread) {
            live.alerts.forEach { a -> ActiveAlertBanner(a, forElderly = false) { onAlert(a.alertId) } }
            CaregiverSummary(u)
            Text("Quick actions", style = MaterialTheme.typography.titleMedium)
            TileGrid(
                listOf(
                    TileSpec("Availability", R.drawable.ic_line_user_check, "Tell us when you can work", "Availability. Tell us when you can work.", onClick = onAvailability),
                    TileSpec("New Requests", R.drawable.ic_line_bell, "Requests waiting for you", "New requests from elderly people.", onClick = onOffers),
                    TileSpec("My Schedule", R.drawable.ic_line_calendar_event, "The requests you accepted", "My schedule. The requests you accepted.", onClick = onSchedule),
                    TileSpec("Chat", R.drawable.ic_line_message_circle, chatSubtitle(live.unreadChats, "Elderly people and their families"), null, badge = live.unreadChats, onClick = onChat),
                ),
                readAloud = false, // caregivers can read; the speaker buttons are for elderly users (CR-23)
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
}

@Composable
private fun CaregiverSummary(u: User) {
    Card(shape = RoundedCornerShape(20.dp), colors = com.eldera.app.ui.components.lineCardColors(), border = com.eldera.app.ui.components.LineCardBorder) {
        Row(Modifier.fillMaxWidth().padding(vertical = 18.dp), horizontalArrangement = Arrangement.SpaceEvenly) {
            SummaryItem(u.ratingAvg?.let { "%.1f".format(it) } ?: "New", "Rating", R.drawable.ic_line_star)
            SummaryItem("${u.experienceYears ?: 0} yrs", "Experience", R.drawable.ic_line_briefcase)
            SummaryItem(if (u.isAvailable == true) "Yes" else "No", "Available", R.drawable.ic_line_user_check)
        }
    }
}

@Composable
private fun SummaryItem(value: String, label: String, icon: Int) {
    Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(4.dp)) {
        com.eldera.app.ui.components.IconSquare(icon, 48.dp)
        Text(value, style = MaterialTheme.typography.titleMedium, fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold)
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
        com.eldera.app.ui.components.IconSquare(if (rejected) R.drawable.ic_line_alert_triangle else R.drawable.ic_line_hourglass, 120.dp,
            tint = color, background = color.copy(alpha = 0.12f))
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
fun FamilyHomeScreen(
    onNotifications: () -> Unit,
    onProfile: () -> Unit,
    onChat: () -> Unit,
    onAlert: (Int) -> Unit,
    onLink: () -> Unit,
    onOpenRelative: (Int, String) -> Unit,
) {
    val vm = homeViewModel()
    val user by vm.user.collectAsStateWithLifecycle()
    val live by homeLive().state.collectAsStateWithLifecycle()
    val links = elderaViewModel { com.eldera.app.ui.screens.family.LinksViewModel(it.familyRepository) }
    val linkState by links.state.collectAsStateWithLifecycle()
    val u = user ?: return LoadingBox()

    HomeScaffold(u.firstName, onNotifications, onProfile, unread = live.unread) {
        live.alerts.forEach { a -> ActiveAlertBanner(a, forElderly = false) { onAlert(a.alertId) } }
        // Sprint 4 (UC018 / UC008): the linked relatives, or how to link one.
        com.eldera.app.ui.screens.family.RelativesSummary(onLink, onOpenRelative)
        Text("Quick actions", style = MaterialTheme.typography.titleMedium)
        TileGrid(
            listOf(
                TileSpec("Link Elderly", R.drawable.ic_line_link, "Follow your relative's care", "Link to your elderly relative.", onClick = onLink),
                TileSpec("Monitoring", R.drawable.ic_line_heart_rate_monitor, "How your relative is doing", "Monitoring. See how your relative is doing.") {
                    // One relative: open their dashboard; otherwise choose from the list.
                    val approved = linkState.approved
                    if (approved.size == 1) onOpenRelative(approved[0].person.userId, approved[0].person.name) else onLink()
                },
                TileSpec("Notifications", R.drawable.ic_line_bell, if (live.unread > 0) "${live.unread} new" else "Alerts and updates", null, onClick = onNotifications),
                TileSpec("Chat", R.drawable.ic_line_message_circle, chatSubtitle(live.unreadChats, "Your relative and their caregivers"), null, badge = live.unreadChats, onClick = onChat),
            ),
            readAloud = false, // CR-37: family members and caregivers read for themselves; speakers are for elderly users
        )
    }
}
