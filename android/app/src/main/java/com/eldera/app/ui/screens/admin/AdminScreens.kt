package com.eldera.app.ui.screens.admin

import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AccountCircle
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.PrimaryTabRow
import com.eldera.app.ui.components.ElderaScaffold
import androidx.compose.material3.Tab
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.eldera.app.data.model.User
import com.eldera.app.data.model.UserRole
import com.eldera.app.ui.components.ConfirmDialog
import com.eldera.app.ui.components.ElderaTopBar
import com.eldera.app.ui.components.ErrorWithRetry
import com.eldera.app.ui.components.InfoRow
import com.eldera.app.ui.components.LoadingBox
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.components.SecondaryButton
import com.eldera.app.ui.components.StatusChip
import com.eldera.app.ui.elderaViewModel
import com.eldera.app.ui.screens.profile.ProfileHeader
import com.eldera.app.ui.screens.profile.UserDetailsCard
import com.eldera.app.ui.theme.SosRed
import com.eldera.app.ui.theme.SuccessGreen
import com.eldera.app.ui.theme.WarningAmber
import com.eldera.app.util.formatDateTime

// ------------------------------------------------------------------ Admin panel (tabs)
@Composable
fun AdminHomeScreen(onUserClick: (Int) -> Unit, onProfile: () -> Unit, onRequestClick: (Int) -> Unit = {}) {
    var tab by rememberSaveable { mutableIntStateOf(0) }
    val pendingVm = elderaViewModel { PendingCaregiversViewModel(it.adminRepository) }
    val usersVm = elderaViewModel { AdminUsersViewModel(it.adminRepository) }
    val pending by pendingVm.state.collectAsStateWithLifecycle()
    val requestsVm = elderaViewModel { com.eldera.app.ui.screens.family.AdminRequestsViewModel(it.adminRepository) }

    // Always show fresh data: reload whenever this screen becomes visible again
    // (first open, back from user details, app brought to front) and when the tab changes.
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { pendingVm.load(); usersVm.reload(); requestsVm.load() }

    ElderaScaffold(topBar = {
        ElderaTopBar("Administrator Panel") {
            IconButton(onClick = { pendingVm.load(); usersVm.reload(); requestsVm.load() }) { Icon(Icons.Filled.Refresh, contentDescription = "Refresh") }
            IconButton(onClick = onProfile) { Icon(Icons.Filled.AccountCircle, contentDescription = "My profile") }
        }
    }) { padding ->
        Column(Modifier.fillMaxSize().padding(padding)) {
            PrimaryTabRow(selectedTabIndex = tab) {
                Tab(selected = tab == 0, onClick = { tab = 0; usersVm.reload() },
                    text = { Text("Users", style = MaterialTheme.typography.titleSmall) })
                Tab(selected = tab == 1, onClick = { tab = 1; pendingVm.load() }, text = {
                    val count = pending.caregivers.size
                    Text(if (count > 0) "Pending ($count)" else "Pending", style = MaterialTheme.typography.titleSmall)
                })
                Tab(selected = tab == 2, onClick = { tab = 2; requestsVm.load() },
                    text = { Text("Requests", style = MaterialTheme.typography.titleSmall) })
            }
            when (tab) {
                0 -> UsersTab(usersVm, onUserClick)
                1 -> PendingCaregiversTab(pendingVm, onUserClick)
                else -> RequestsTab(requestsVm, onRequestClick)
            }
        }
    }
}

@Composable
private fun UsersTab(vm: AdminUsersViewModel, onUserClick: (Int) -> Unit) {
    val s by vm.state.collectAsStateWithLifecycle()
    Column(Modifier.fillMaxSize()) {
        Column(Modifier.padding(horizontal = 16.dp, vertical = 10.dp)) {
            OutlinedTextField(
                value = s.search, onValueChange = vm::onSearchChange, modifier = Modifier.fillMaxWidth(),
                placeholder = { Text("Search name, email, username or phone") }, singleLine = true,
                leadingIcon = { Icon(Icons.Filled.Search, contentDescription = null) },
                textStyle = MaterialTheme.typography.bodyLarge, shape = RoundedCornerShape(14.dp),
            )
            Row(Modifier.horizontalScroll(rememberScrollState()).padding(top = 8.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                FilterChip(selected = s.roleFilter == null, onClick = { vm.onRoleFilter(null) }, label = { Text("All") })
                UserRole.entries.forEach { role ->
                    FilterChip(selected = s.roleFilter == role, onClick = { vm.onRoleFilter(role) }, label = { Text(role.label) })
                }
            }
            Text("${s.total} user(s)", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(top = 4.dp))
        }
        when {
            s.isLoading && s.users.isEmpty() -> LoadingBox()
            s.errorMessage != null && s.users.isEmpty() -> ErrorWithRetry(s.errorMessage!!, vm::reload)
            else -> LazyColumn(
                contentPadding = PaddingValues(start = 16.dp, end = 16.dp, bottom = 24.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                items(s.users, key = { it.userId }) { u -> UserRow(u) { onUserClick(u.userId) } }
                if (s.canLoadMore) item {
                    SecondaryButton(if (s.isLoading) "Loading…" else "Load more", vm::loadMore)
                }
            }
        }
    }
}

@Composable
private fun UserRow(u: User, onClick: () -> Unit) {
    Card(
        modifier = Modifier.fillMaxWidth().clickable(onClick = onClick),
        shape = RoundedCornerShape(16.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
    ) {
        Column(Modifier.padding(14.dp)) {
            Text(u.name, style = MaterialTheme.typography.titleSmall)
            Text(u.email, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Row(Modifier.padding(top = 6.dp), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                StatusChip(u.role.label, MaterialTheme.colorScheme.primary)
                if (u.isActive) StatusChip("Active", SuccessGreen) else StatusChip("Deactivated", SosRed)
                u.approvalStatus?.let { ApprovalChip(it) }
            }
        }
    }
}

@Composable
private fun ApprovalChip(status: String) = when (status) {
    "approved" -> StatusChip("Approved", SuccessGreen)
    "rejected" -> StatusChip("Rejected", SosRed)
    else -> StatusChip("Pending approval", WarningAmber)
}

@Composable
private fun PendingCaregiversTab(vm: PendingCaregiversViewModel, onUserClick: (Int) -> Unit) {
    val s by vm.state.collectAsStateWithLifecycle()
    var rejecting by remember { mutableStateOf<User?>(null) }

    when {
        s.isLoading -> LoadingBox()
        s.errorMessage != null && s.caregivers.isEmpty() -> ErrorWithRetry(s.errorMessage!!, vm::load)
        else -> LazyColumn(contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            s.successMessage?.let { item { MessageBanner(it, isError = false) } }
            s.errorMessage?.let { item { MessageBanner(it, isError = true) } }
            if (s.caregivers.isEmpty()) item {
                Text("No caregiver applications are waiting for review.", style = MaterialTheme.typography.bodyLarge,
                    modifier = Modifier.padding(top = 24.dp))
            }
            items(s.caregivers, key = { it.userId }) { c ->
                Card(shape = RoundedCornerShape(18.dp), colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
                    Column(Modifier.fillMaxWidth().padding(16.dp)) {
                        Text(c.name, style = MaterialTheme.typography.titleMedium, modifier = Modifier.clickable { onUserClick(c.userId) })
                        InfoRow("Email", c.email)
                        InfoRow("Phone", c.phoneNumber)
                        InfoRow("Experience", "${c.experienceYears ?: 0} years")
                        InfoRow("Specialization", c.specialization)
                        InfoRow("Registered", formatDateTime(c.createdAt))
                        Spacer(Modifier.size(8.dp))
                        Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                            Button(
                                onClick = { vm.decide(c, approve = true) }, enabled = s.busyUserId == null,
                                modifier = Modifier.weight(1f).heightIn(min = 54.dp),
                                colors = ButtonDefaults.buttonColors(containerColor = SuccessGreen),
                            ) { Icon(Icons.Filled.Check, null); Text(" Approve") }
                            Button(
                                onClick = { rejecting = c }, enabled = s.busyUserId == null,
                                modifier = Modifier.weight(1f).heightIn(min = 54.dp),
                                colors = ButtonDefaults.buttonColors(containerColor = SosRed),
                            ) { Icon(Icons.Filled.Close, null); Text(" Reject") }
                        }
                    }
                }
            }
        }
    }
    rejecting?.let { c ->
        RejectDialog(c.name, onConfirm = { reason -> vm.decide(c, approve = false, reason = reason); rejecting = null },
            onDismiss = { rejecting = null })
    }
}

/** UC019 AF1: reject with an optional reason that is sent to the caregiver. */
@Composable
private fun RejectDialog(name: String, onConfirm: (String) -> Unit, onDismiss: () -> Unit) {
    var reason by remember { mutableStateOf("") }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Reject $name?", style = MaterialTheme.typography.titleLarge) },
        text = {
            Column {
                Text("You can tell the caregiver why (optional).", style = MaterialTheme.typography.bodyMedium)
                OutlinedTextField(reason, { reason = it.take(255) }, Modifier.fillMaxWidth().padding(top = 8.dp),
                    placeholder = { Text("Reason, e.g. missing certificate") }, minLines = 2)
            }
        },
        confirmButton = {
            Button(onClick = { onConfirm(reason) }, colors = ButtonDefaults.buttonColors(containerColor = SosRed)) { Text("Reject") }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Cancel") } },
    )
}

// ------------------------------------------------------------------ User details (UC010)
@Composable
fun AdminUserDetailScreen(userId: Int, onBack: () -> Unit, onEdit: (Int) -> Unit) {
    val vm = elderaViewModel(key = "user-$userId") { AdminUserDetailViewModel(it.adminRepository, userId) }
    val s by vm.state.collectAsStateWithLifecycle()
    var confirmActive by remember { mutableStateOf<Boolean?>(null) }
    var rejecting by remember { mutableStateOf(false) }

    ElderaScaffold(topBar = { ElderaTopBar("User Details", onBack) }) { padding ->
        val u = s.user
        when {
            s.isLoading && u == null -> LoadingBox(Modifier.padding(padding))
            u == null -> ErrorWithRetry(s.errorMessage ?: "User not found", vm::load, Modifier.padding(padding))
            else -> Column(
                Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                s.successMessage?.let { MessageBanner(it, isError = false) }
                s.errorMessage?.let { MessageBanner(it, isError = true) }
                ProfileHeader(u)
                UserDetailsCard(u)
                if (u.role == UserRole.ADMIN) {
                    Text("Administrator accounts cannot be changed here.", style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant)
                } else {
                    if (u.role == UserRole.CAREGIVER && u.approvalStatus != "approved") {
                        PrimaryButton("Approve Caregiver", { vm.decide(true) }, containerColor = SuccessGreen, loading = s.isWorking, icon = Icons.Filled.Check)
                    }
                    if (u.role == UserRole.CAREGIVER && u.approvalStatus == "pending") {
                        SecondaryButton("Reject Caregiver", { rejecting = true }, color = SosRed)
                    }
                    PrimaryButton("Edit User", { onEdit(u.userId) }, icon = Icons.Filled.Edit)
                    if (u.isActive) {
                        SecondaryButton("Deactivate Account", { confirmActive = false }, color = SosRed)
                    } else {
                        PrimaryButton("Activate Account", { confirmActive = true }, containerColor = SuccessGreen, loading = s.isWorking)
                    }
                }
            }
        }
    }
    confirmActive?.let { activate ->
        ConfirmDialog(
            title = if (activate) "Activate account?" else "Deactivate account?",
            text = if (activate) "The user will be able to log in again."
            else "The user will be logged out and will not be able to log in. Their data is kept and the account can be activated again.",
            confirmText = if (activate) "Activate" else "Deactivate",
            onConfirm = { vm.setActive(activate); confirmActive = null },
            onDismiss = { confirmActive = null },
            destructive = !activate,
        )
    }
    if (rejecting) {
        RejectDialog(s.user?.name.orEmpty(), onConfirm = { vm.decide(false, it); rejecting = false }, onDismiss = { rejecting = false })
    }
}


// ================================================================== UC020 Monitor Requests

private val STATUS_FILTERS = com.eldera.app.data.model.RequestStatus.entries

@Composable
private fun RequestsTab(vm: com.eldera.app.ui.screens.family.AdminRequestsViewModel, onOpen: (Int) -> Unit) {
    val s by vm.state.collectAsStateWithLifecycle()
    Column(Modifier.fillMaxSize()) {
        Column(Modifier.padding(horizontal = 16.dp, vertical = 10.dp)) {
            OutlinedTextField(
                value = s.search, onValueChange = vm::onSearch, modifier = Modifier.fillMaxWidth(),
                placeholder = { Text("Search elderly user, caregiver or request number") }, singleLine = true,
                leadingIcon = { Icon(Icons.Filled.Search, contentDescription = null) },
                textStyle = MaterialTheme.typography.bodyLarge, shape = RoundedCornerShape(14.dp),
            )
            Row(Modifier.horizontalScroll(rememberScrollState()).padding(top = 8.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                FilterChip(selected = s.status == null, onClick = { vm.onStatus(null) }, label = { Text("All (${s.counts.values.sum()})") })
                STATUS_FILTERS.forEach { st ->
                    FilterChip(selected = s.status == st.apiValue, onClick = { vm.onStatus(st.apiValue) },
                        label = { Text("${st.label} (${s.counts[st.apiValue] ?: 0})") })
                }
            }
            Row(Modifier.padding(top = 4.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                FilterChip(selected = s.requestType == "service", onClick = { vm.onType("service") }, label = { Text("Service") })
                FilterChip(selected = s.requestType == "companionship", onClick = { vm.onType("companionship") }, label = { Text("Companionship") })
            }
            Text("${s.total} request(s)", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(top = 4.dp))
        }
        when {
            s.isLoading && s.requests.isEmpty() -> LoadingBox()
            s.errorMessage != null && s.requests.isEmpty() -> ErrorWithRetry(s.errorMessage!!, vm::load) // UC020 EF1
            s.requests.isEmpty() -> Text("No requests match these filters.", Modifier.padding(24.dp), style = MaterialTheme.typography.bodyLarge)
            else -> LazyColumn(
                contentPadding = PaddingValues(start = 16.dp, end = 16.dp, bottom = 24.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                items(s.requests, key = { it.requestId }) { r -> AdminRequestRow(r) { onOpen(r.requestId) } }
            }
        }
    }
}

@Composable
private fun AdminRequestRow(r: com.eldera.app.data.model.ServiceRequest, onClick: () -> Unit) {
    val status = r.statusEnum
    Card(
        Modifier.fillMaxWidth().clickable(onClickLabel = "Request details", onClick = onClick),
        shape = RoundedCornerShape(16.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
    ) {
        Row(Modifier.padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
            androidx.compose.foundation.Image(
                androidx.compose.ui.res.painterResource(com.eldera.app.ui.screens.requests.requestPicture(r)), null, Modifier.size(40.dp),
            )
            Spacer(Modifier.size(12.dp))
            Column(Modifier.weight(1f)) {
                Text("#${r.requestId} · ${r.title}", style = MaterialTheme.typography.titleSmall)
                Text("For ${r.elderly.name}" + (r.caregiver?.let { " · ${it.name}" } ?: ""), style = MaterialTheme.typography.bodyMedium)
                Text(com.eldera.app.ui.screens.requests.formatWhen(r.scheduledAt), style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            StatusChip(status.label, com.eldera.app.ui.screens.requests.statusColor(status))
        }
    }
}
