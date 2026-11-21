package com.eldera.app.ui.screens.auth

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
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
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.eldera.app.data.model.User
import com.eldera.app.ui.components.ElderaPortrait
import com.eldera.app.ui.components.ElderaTextField
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.elderaViewModel
import com.eldera.app.ui.theme.LocalElderaPalette

/** Very faint decorative circles behind the login form (CR-33, from the student's reference design). */
@Composable
private fun SoftCircles(modifier: Modifier = Modifier) {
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

@Composable
fun LoginScreen(
    message: String?,
    messageIsError: Boolean,
    onLoggedIn: (User) -> Unit,
    onRegister: () -> Unit,
    onForgotPassword: () -> Unit,
) {
    val vm = elderaViewModel { LoginViewModel(it.authRepository) }
    val state by vm.state.collectAsStateWithLifecycle()
    val palette = LocalElderaPalette.current

    LaunchedEffect(state.loggedInUser) { state.loggedInUser?.let(onLoggedIn) }

    Box(Modifier.fillMaxSize().background(MaterialTheme.colorScheme.background)) {
        SoftCircles(Modifier.fillMaxSize())
        Column(Modifier.fillMaxSize().imePadding().verticalScroll(rememberScrollState())) {
            // Green header: dark at the top-left, bright at the bottom-right.
            Row(
                Modifier.fillMaxWidth()
                    .background(palette.headerBrush, RoundedCornerShape(bottomStart = 36.dp, bottomEnd = 36.dp))
                    .statusBarsPadding()
                    .padding(start = 24.dp, end = 16.dp, top = 20.dp, bottom = 26.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column(Modifier.weight(1f)) {
                    Text("ELDERA", style = MaterialTheme.typography.headlineLarge, color = palette.onHeader)
                    Text("Care and company,\nright at your home.", style = MaterialTheme.typography.bodyLarge, color = palette.onHeader.copy(alpha = 0.9f))
                }
                ElderaPortrait(size = 120.dp)
            }

            Column(
                Modifier.padding(horizontal = 24.dp, vertical = 20.dp).navigationBarsPadding(),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                Text("Welcome back", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onBackground)
                if (message != null) MessageBanner(message, isError = messageIsError)
                state.errorMessage?.let { MessageBanner(it, isError = true) }

                ElderaTextField(
                    value = state.identifier, onValueChange = vm::onIdentifierChange, label = "Email, phone or username",
                    error = state.identifierError, keyboardType = KeyboardType.Email,
                )
                ElderaTextField(
                    value = state.password, onValueChange = vm::onPasswordChange, label = "Password",
                    error = state.passwordError, isPassword = true, imeAction = ImeAction.Done,
                )
                TextButton(onClick = onForgotPassword, modifier = Modifier.align(Alignment.End)) {
                    Text("Forgot your password?", style = MaterialTheme.typography.labelLarge, color = palette.primary)
                }
                PrimaryButton("Log In", vm::login, loading = state.isLoading)

                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically) {
                    Text("New to ELDERA?", style = MaterialTheme.typography.bodyMedium)
                    TextButton(onClick = onRegister) {
                        Text("Create an account", style = MaterialTheme.typography.labelLarge, color = Color(0xFF5E8F22))
                    }
                }
                Spacer(Modifier.size(8.dp))
            }
        }
    }
}
