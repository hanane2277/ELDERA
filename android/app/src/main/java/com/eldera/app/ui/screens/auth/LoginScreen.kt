package com.eldera.app.ui.screens.auth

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
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.runtime.remember
import kotlinx.coroutines.launch
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.runtime.setValue
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.eldera.app.data.model.User
import com.eldera.app.ui.components.ElderaPortrait
import com.eldera.app.ui.components.ElderaTextField
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.components.SoftCircles
import com.eldera.app.ui.elderaViewModel
import com.eldera.app.ui.theme.LocalElderaPalette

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
    var serverOpen by remember { androidx.compose.runtime.mutableStateOf(false) }
    if (serverOpen) ServerDialog { serverOpen = false }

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
                    // CR-45: a long press on the name opens the server address (hidden; normal users never need it).
                    Text("ELDERA", style = MaterialTheme.typography.headlineLarge, color = palette.onHeader,
                        modifier = Modifier.pointerInput(Unit) {
                            detectTapGestures(onLongPress = { serverOpen = true })
                        })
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

/** CR-42 / CR-45: change and test the server address (opened by a long press on "ELDERA"). */
@Composable
private fun ServerDialog(onClose: () -> Unit) {
    val context = androidx.compose.ui.platform.LocalContext.current
    val current = remember { com.eldera.app.util.ServerConfig.baseUrl(context) }
    var text by remember { androidx.compose.runtime.mutableStateOf(com.eldera.app.util.ServerConfig.display(current)) }
    var status by remember { androidx.compose.runtime.mutableStateOf<String?>(null) }
    var testing by remember { androidx.compose.runtime.mutableStateOf(false) }
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    androidx.compose.material3.AlertDialog(
        onDismissRequest = onClose,
        title = { Text("ELDERA server") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text("The address of the computer that runs the ELDERA server, e.g. 192.168.1.20 (port 3000 is added). " +
                    "The phone and the computer must be on the same Wi-Fi.", style = MaterialTheme.typography.bodyMedium)
                ElderaTextField(text, { text = it; status = null }, "Server address", keyboardType = KeyboardType.Uri)
                status?.let { Text(it, style = MaterialTheme.typography.bodyMedium,
                    color = if (it.startsWith("Connected")) Color(0xFF2E7D32) else MaterialTheme.colorScheme.error) }
                TextButton(onClick = {
                    val url = com.eldera.app.util.ServerConfig.normalise(text)
                    if (url == null) { status = "Please write an address." } else {
                        testing = true
                        scope.launch {
                            status = if (com.eldera.app.util.ServerConfig.test(url)) "Connected to the ELDERA server." else
                                "Cannot reach ${com.eldera.app.util.ServerConfig.display(url)}. Check the address, the Wi-Fi and that the server is running."
                            testing = false
                        }
                    }
                }, enabled = !testing) { Text(if (testing) "Testing…" else "Test connection") }
            }
        },
        confirmButton = {
            androidx.compose.material3.Button(onClick = {
                com.eldera.app.util.ServerConfig.normalise(text)?.let { com.eldera.app.util.ServerConfig.saveAndRestart(context, it) }
                    ?: run { status = "Please write an address." }
            }) { Text("Save") }
        },
        dismissButton = { TextButton(onClick = onClose) { Text("Cancel") } },
    )
}
