package com.eldera.app.ui.screens.auth

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.systemBarsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.eldera.app.data.model.User
import com.eldera.app.ui.components.ElderaTextField
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.elderaViewModel

@Composable
fun LoginScreen(
    message: String?,
    messageIsError: Boolean,
    onLoggedIn: (User) -> Unit,
    onRegister: () -> Unit,
) {
    val vm = elderaViewModel { LoginViewModel(it.authRepository) }
    val state by vm.state.collectAsStateWithLifecycle()

    LaunchedEffect(state.loggedInUser) { state.loggedInUser?.let(onLoggedIn) }

    Column(
        Modifier.fillMaxSize().systemBarsPadding().imePadding().verticalScroll(rememberScrollState()),
    ) {
        // Header
        Column(
            Modifier.fillMaxWidth()
                .background(MaterialTheme.colorScheme.primary, RoundedCornerShape(bottomStart = 32.dp, bottomEnd = 32.dp))
                .padding(vertical = 40.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Icon(Icons.Filled.Favorite, contentDescription = null, tint = Color.White, modifier = Modifier.size(64.dp))
            Text("ELDERA", style = MaterialTheme.typography.headlineLarge, color = Color.White)
            Text("Welcome back", style = MaterialTheme.typography.titleMedium, color = Color.White.copy(alpha = 0.85f))
        }

        Column(Modifier.padding(24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            if (message != null) MessageBanner(message, isError = messageIsError)
            state.errorMessage?.let { MessageBanner(it, isError = true) }

            ElderaTextField(
                value = state.email, onValueChange = vm::onEmailChange, label = "Email",
                error = state.emailError, keyboardType = KeyboardType.Email,
            )
            ElderaTextField(
                value = state.password, onValueChange = vm::onPasswordChange, label = "Password",
                error = state.passwordError, isPassword = true, imeAction = ImeAction.Done,
            )
            PrimaryButton("Log In", vm::login, loading = state.isLoading)

            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically) {
                Text("New to ELDERA?", style = MaterialTheme.typography.bodyMedium)
                TextButton(onClick = onRegister) { Text("Create an account", style = MaterialTheme.typography.labelLarge) }
            }
            Spacer(Modifier.size(8.dp))
        }
    }
}
