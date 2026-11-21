package com.eldera.app.ui.screens.profile

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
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
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.Notifications
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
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
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.eldera.app.data.model.User
import com.eldera.app.data.model.UserRole
import com.eldera.app.ui.components.ConfirmDialog
import com.eldera.app.ui.components.ElderaTextField
import com.eldera.app.ui.components.ElderaTopBar
import com.eldera.app.ui.components.ErrorWithRetry
import com.eldera.app.ui.components.IllustratedLoading
import com.eldera.app.ui.components.InfoRow
import com.eldera.app.ui.components.LoadingBox
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.components.SecondaryButton
import com.eldera.app.ui.components.StatusChip
import com.eldera.app.ui.elderaViewModel
import com.eldera.app.ui.theme.SosRed
import com.eldera.app.util.formatDateTime
import com.eldera.app.util.Validators

// ------------------------------------------------------------------ UC014 view profile
@Composable
fun ProfileScreen(
    onBack: () -> Unit,
    onEdit: () -> Unit,
    onChangePassword: () -> Unit,
    onLoggedOut: () -> Unit,
) {
    val vm = elderaViewModel { ProfileViewModel(it.sessionManager, it.authRepository) }
    val user by vm.user.collectAsStateWithLifecycle()
    val loggedOut by vm.loggedOut.collectAsStateWithLifecycle()
    var confirmLogout by remember { mutableStateOf(false) }

    LaunchedEffect(loggedOut) { if (loggedOut) onLoggedOut() }

    ElderaScaffold(topBar = { ElderaTopBar("My Profile", onBack) }) { padding ->
        val u = user ?: return@ElderaScaffold LoadingBox(Modifier.padding(padding))
        Column(
            Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            ProfileHeader(u)
            UserDetailsCard(u)
            PrimaryButton("Edit Profile", onEdit, icon = Icons.Filled.Edit)
            SecondaryButton("Change Password", onChangePassword)
            SecondaryButton("Log Out", { confirmLogout = true }, color = SosRed)
        }
    }
    if (confirmLogout) {
        ConfirmDialog("Log out?", "To log in again you will need your email, phone or username and your password.", "Log out",
            onConfirm = { confirmLogout = false; vm.logout() }, onDismiss = { confirmLogout = false }, destructive = true)
    }
}

@Composable
fun ProfileHeader(u: User) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Box(
            Modifier.size(72.dp).background(MaterialTheme.colorScheme.primary, RoundedCornerShape(50)),
            contentAlignment = Alignment.Center,
        ) {
            Text(u.name.trim().take(1).uppercase(), color = Color.White, style = MaterialTheme.typography.headlineMedium)
        }
        Spacer(Modifier.width(16.dp))
        Column {
            Text(u.name, style = MaterialTheme.typography.titleLarge)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                StatusChip(u.role.label, MaterialTheme.colorScheme.primary)
                if (!u.isActive) StatusChip("Deactivated", SosRed)
            }
        }
    }
}

/** Every field of the user, including the ones specific to the role. Used by profile and admin screens. */
@Composable
fun UserDetailsCard(u: User) {
    Card(shape = RoundedCornerShape(18.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
        Column(Modifier.fillMaxWidth().padding(16.dp)) {
            InfoRow("Username", u.username.ifBlank { null })
            InfoRow("Email", u.email)
            InfoRow("Phone number", u.phoneNumber)
            InfoRow("Address", u.address)
            when (u.role) {
                UserRole.ELDERLY -> {
                    HorizontalDivider(Modifier.padding(vertical = 6.dp))
                    InfoRow("Medical notes", u.medicalNotes)
                    InfoRow("Emergency contact", listOfNotNull(u.emergencyContactName, u.emergencyContactPhone).joinToString(" · "))
                }
                UserRole.CAREGIVER -> {
                    HorizontalDivider(Modifier.padding(vertical = 6.dp))
                    InfoRow("Approval status", u.approvalStatus?.replaceFirstChar { it.uppercase() })
                    InfoRow("Experience", u.experienceYears?.let { "$it years" })
                    InfoRow("Specialization", u.specialization)
                    InfoRow("Rating", u.ratingAvg?.let { "%.1f / 5 (%d ratings)".format(it, u.ratingCount ?: 0) } ?: "No ratings yet")
                }
                else -> Unit
            }
            InfoRow("Member since", formatDateTime(u.createdAt))
        }
    }
}

// ------------------------------------------------------------------ UC014 edit profile / UC010 admin edit
@Composable
fun EditProfileScreen(onBack: () -> Unit, onSaved: () -> Unit, adminTargetUserId: Int? = null) {
    val vm = elderaViewModel(key = "edit-$adminTargetUserId") {
        EditProfileViewModel(it.profileRepository, it.adminRepository, it.sessionManager, adminTargetUserId)
    }
    val state by vm.state.collectAsStateWithLifecycle()
    LaunchedEffect(state.saved) { if (state.saved) onSaved() }
    val scroll = rememberScrollState()
    LaunchedEffect(state.errorCount) { if (state.errorCount > 0) scroll.animateScrollTo(0) }

    ElderaScaffold(topBar = { ElderaTopBar(if (adminTargetUserId != null) "Edit User" else "Edit Profile", onBack) }) { padding ->
        when {
            state.isLoading -> LoadingBox(Modifier.padding(padding))
            else -> Column(
                Modifier.fillMaxSize().padding(padding).imePadding().verticalScroll(scroll).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                state.errorMessage?.let { MessageBanner(it, isError = true) }
                if (adminTargetUserId == null) {
                    Text("Your email address is your login and cannot be changed here.",
                        style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                ProfileFormFields(state.form, state.role, showLoginFields = adminTargetUserId != null, onChange = vm::onFormChange)
                PrimaryButton("Save Changes", vm::save, loading = state.isSaving)
                SecondaryButton("Cancel", onBack)
            }
        }
    }
}

// ------------------------------------------------------------------ Change password
@Composable
fun ChangePasswordScreen(onBack: () -> Unit) {
    val vm = elderaViewModel { ChangePasswordViewModel(it.profileRepository) }
    val s by vm.state.collectAsStateWithLifecycle()
    val scroll = rememberScrollState()
    LaunchedEffect(s.errorCount) { if (s.errorCount > 0) scroll.animateScrollTo(0) }
    // After a successful change, close the keyboard so the green confirmation is clearly visible.
    val focusManager = LocalFocusManager.current
    LaunchedEffect(s.successMessage) { if (s.successMessage != null) focusManager.clearFocus() }

    ElderaScaffold(topBar = { ElderaTopBar("Change Password", onBack) }) { padding ->
        Column(
            Modifier.fillMaxSize().padding(padding).imePadding().verticalScroll(scroll).padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            s.successMessage?.let { MessageBanner(it, isError = false) }
            s.errorMessage?.let { MessageBanner(it, isError = true) }
            ElderaTextField(s.current, vm::onCurrent, "Current password", error = s.errors["currentPassword"], isPassword = true)
            ElderaTextField(s.new, vm::onNew, "New password", error = s.errors["newPassword"], isPassword = true,
                hint = "At least ${Validators.PASSWORD_MIN} characters, with a letter and a number")
            ElderaTextField(s.confirm, vm::onConfirm, "Confirm new password", error = s.errors["confirmNewPassword"],
                isPassword = true, imeAction = ImeAction.Done)
            PrimaryButton("Change Password", vm::save, loading = s.isSaving, icon = Icons.Filled.Lock)
            if (s.successMessage != null) SecondaryButton("Back to profile", onBack)
        }
    }
}

// ------------------------------------------------------------------ Notifications list
@Composable
fun NotificationsScreen(onBack: () -> Unit, onOpen: (type: String, relatedId: Int?) -> Unit = { _, _ -> }) {
    val vm = elderaViewModel { NotificationsViewModel(it.profileRepository) }
    val s by vm.state.collectAsStateWithLifecycle()
    val live = com.eldera.app.ui.appContainer().realtime.notifications
    androidx.compose.runtime.LaunchedEffect(Unit) { live.collect { if (it.notificationId != null) vm.load() } }

    ElderaScaffold(topBar = {
        ElderaTopBar("Notifications", onBack) {
            IconButton(onClick = vm::load) { Icon(Icons.Filled.Refresh, contentDescription = "Refresh") }
        }
    }) { padding ->
        when {
            s.isLoading -> IllustratedLoading("Checking your messages…", Modifier.padding(padding))
            s.errorMessage != null -> ErrorWithRetry(s.errorMessage!!, vm::load, Modifier.padding(padding))
            s.items.isEmpty() -> Column(
                Modifier.fillMaxSize().padding(padding).padding(32.dp),
                verticalArrangement = Arrangement.Center, horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Icon(Icons.Filled.Notifications, contentDescription = null, modifier = Modifier.size(64.dp),
                    tint = MaterialTheme.colorScheme.onSurfaceVariant)
                Text("No notifications yet", style = MaterialTheme.typography.titleMedium)
            }
            else -> LazyColumn(
                Modifier.fillMaxSize().padding(padding),
                contentPadding = androidx.compose.foundation.layout.PaddingValues(16.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                items(s.items, key = { it.notificationId }) { n ->
                    Card(
                        modifier = Modifier.clickable(onClickLabel = "Open") { onOpen(n.type, n.relatedId) },
                        shape = RoundedCornerShape(16.dp),
                        colors = CardDefaults.cardColors(
                            containerColor = when {
                                n.type == "sos" -> com.eldera.app.ui.theme.SosRed.copy(alpha = 0.12f)
                                n.isRead -> MaterialTheme.colorScheme.surfaceVariant
                                else -> MaterialTheme.colorScheme.primaryContainer
                            },
                        ),
                    ) {
                        Column(Modifier.fillMaxWidth().padding(16.dp)) {
                            Text(n.title, style = MaterialTheme.typography.titleSmall)
                            Text(n.message, style = MaterialTheme.typography.bodyMedium)
                            Text(formatDateTime(n.sentAt), style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                }
            }
        }
    }
}
