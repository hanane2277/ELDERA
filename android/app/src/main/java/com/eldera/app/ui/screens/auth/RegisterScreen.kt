package com.eldera.app.ui.screens.auth

import androidx.compose.foundation.BorderStroke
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
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Face
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material.icons.filled.Person
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import com.eldera.app.ui.components.ElderaScaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.eldera.app.data.model.UserRole
import com.eldera.app.ui.components.ElderaTextField
import com.eldera.app.ui.components.ElderaTopBar
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.elderaViewModel
import com.eldera.app.ui.screens.profile.ProfileFormFields
import com.eldera.app.util.Validators

@Composable
fun RegisterScreen(onBack: () -> Unit, onRegistered: (String) -> Unit) {
    val vm = elderaViewModel { RegisterViewModel(it.authRepository) }
    val state by vm.state.collectAsStateWithLifecycle()

    LaunchedEffect(state.registeredMessage) { state.registeredMessage?.let(onRegistered) }
    val scroll = rememberScrollState()
    // Show the error banner at the top of the form after a failed attempt (elderly users may not scroll up).
    LaunchedEffect(state.errorCount) { if (state.errorCount > 0) scroll.animateScrollTo(0) }

    val role = state.role
    ElderaScaffold(topBar = {
        ElderaTopBar(
            title = if (role == null) "Create Account" else "Register as ${role.label}",
            onBack = if (role == null) onBack else vm::clearRole,
        )
    }) { padding ->
        Column(
            Modifier.fillMaxSize().padding(padding).imePadding().verticalScroll(scroll).padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            if (role == null) {
                // Step 1: choose a role (large cards, one tap).
                Text("Who are you?", style = MaterialTheme.typography.headlineSmall)
                Text("Choose the account type that describes you.", style = MaterialTheme.typography.bodyLarge,
                    color = MaterialTheme.colorScheme.onSurfaceVariant)
                RoleCard(UserRole.ELDERLY, Icons.Filled.Person, "I want to request care, companionship and get medicine reminders.", vm::selectRole)
                RoleCard(UserRole.CAREGIVER, Icons.Filled.Favorite, "I provide care services to elderly people.", vm::selectRole)
                RoleCard(UserRole.FAMILY, Icons.Filled.Face, "I want to stay informed about my elderly relative.", vm::selectRole)
            } else {
                // Step 2: details for the chosen role.
                state.errorMessage?.let { MessageBanner(it, isError = true) }
                if (role == UserRole.CAREGIVER) {
                    MessageBanner("Caregiver accounts are reviewed by an administrator before you can receive requests.", isError = false)
                }
                ProfileFormFields(state.form, role, showLoginFields = true, onChange = vm::onFormChange)
                ElderaTextField(state.password, vm::onPasswordChange, "Password", error = state.passwordError,
                    isPassword = true, hint = "At least ${Validators.PASSWORD_MIN} characters, with a letter and a number")
                ElderaTextField(state.confirmPassword, vm::onConfirmChange, "Confirm password", error = state.confirmError,
                    isPassword = true, imeAction = ImeAction.Done)
                PrimaryButton("Create Account", vm::register, loading = state.isLoading)
                Spacer(Modifier.size(12.dp))
            }
        }
    }
}

@Composable
private fun RoleCard(role: UserRole, icon: ImageVector, description: String, onSelect: (UserRole) -> Unit) {
    Card(
        modifier = Modifier.fillMaxWidth().clickable { onSelect(role) },
        shape = RoundedCornerShape(20.dp),
        border = BorderStroke(2.dp, MaterialTheme.colorScheme.primaryContainer),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
    ) {
        Row(Modifier.padding(18.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(
                Modifier.size(60.dp).background(MaterialTheme.colorScheme.primaryContainer, RoundedCornerShape(16.dp)),
                contentAlignment = Alignment.Center,
            ) { Icon(icon, contentDescription = null, tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(34.dp)) }
            Spacer(Modifier.width(16.dp))
            Column {
                Text(role.label, style = MaterialTheme.typography.titleMedium)
                Text(description, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}
