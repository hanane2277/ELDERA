package com.eldera.app.ui.screens.auth

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.eldera.app.ui.components.ElderaTextField
import com.eldera.app.ui.components.ElderaTopBar
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.elderaViewModel
import com.eldera.app.util.Validators

/** Forgot Password (CR-26): step 1 asks who the user is, step 2 takes the e-mailed code and a new password. */
@Composable
fun ForgotPasswordScreen(onBack: () -> Unit, onDone: (String) -> Unit) {
    val vm = elderaViewModel { ForgotPasswordViewModel(it.authRepository) }
    val s by vm.state.collectAsStateWithLifecycle()
    val scroll = rememberScrollState()

    LaunchedEffect(s.doneMessage) { s.doneMessage?.let(onDone) }
    LaunchedEffect(s.errorMessage, s.codeSent) { scroll.animateScrollTo(0) }

    Scaffold(topBar = { ElderaTopBar("Forgot Password", onBack = if (s.codeSent) vm::startAgain else onBack) }) { padding ->
        Column(
            Modifier.fillMaxSize().padding(padding).imePadding().verticalScroll(scroll).padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            s.errorMessage?.let { MessageBanner(it, isError = true) }

            if (!s.codeSent) {
                Text("Reset your password", style = MaterialTheme.typography.headlineSmall)
                Text(
                    "Type the email, phone number or username of your account. " +
                        "We will send a 6-digit code to your email address.",
                    style = MaterialTheme.typography.bodyLarge,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                ElderaTextField(s.identifier, vm::onIdentifierChange, "Email, phone or username",
                    error = s.errors["identifier"], keyboardType = KeyboardType.Email, imeAction = ImeAction.Done)
                PrimaryButton("Send Code", vm::sendCode, loading = s.isLoading)
            } else {
                s.infoMessage?.let { MessageBanner(it, isError = false) }
                Text("Check your email for the 6-digit code, then choose a new password.",
                    style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                ElderaTextField(s.code, vm::onCodeChange, "6-digit code", error = s.errors["code"],
                    keyboardType = KeyboardType.NumberPassword, hint = "The code is valid for 15 minutes")
                ElderaTextField(s.newPassword, vm::onNewPasswordChange, "New password", error = s.errors["newPassword"],
                    isPassword = true, hint = "At least ${Validators.PASSWORD_MIN} characters, with a letter and a number")
                ElderaTextField(s.confirmPassword, vm::onConfirmChange, "Confirm new password",
                    error = s.errors["confirmNewPassword"], isPassword = true, imeAction = ImeAction.Done)
                PrimaryButton("Change Password", vm::resetPassword, loading = s.isLoading, icon = Icons.Filled.Lock)
                TextButton(onClick = vm::sendCode, enabled = !s.isLoading, modifier = Modifier.align(Alignment.CenterHorizontally)) {
                    Text("Didn't get the code? Send a new one", style = MaterialTheme.typography.labelLarge)
                }
            }
            Spacer(Modifier.size(12.dp))
        }
    }
}
