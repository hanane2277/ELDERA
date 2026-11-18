package com.eldera.app.ui.screens.auth

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import com.eldera.app.data.model.User
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.repository.AuthRepository
import com.eldera.app.ui.components.MessageBanner
import com.eldera.app.ui.components.PrimaryButton
import com.eldera.app.ui.components.SecondaryButton
import com.eldera.app.ui.elderaViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

sealed interface SplashState {
    data object Loading : SplashState
    data object NoSession : SplashState
    data class LoggedIn(val user: User) : SplashState
    data class Error(val message: String) : SplashState
}

/** On start-up: if a token was saved, check it with the server (GET /auth/me). */
class SplashViewModel(private val auth: AuthRepository) : ViewModel() {
    private val _state = MutableStateFlow<SplashState>(SplashState.Loading)
    val state: StateFlow<SplashState> = _state

    init { restore() }

    fun restore() {
        _state.value = SplashState.Loading
        viewModelScope.launch {
            _state.value = when (val r = auth.restoreSession()) {
                is ApiResult.Success -> r.data?.let { SplashState.LoggedIn(it) } ?: SplashState.NoSession
                is ApiResult.Failure -> SplashState.Error(r.error.message)
            }
        }
    }

    fun goToLogin() {
        viewModelScope.launch {
            auth.logout()
            _state.value = SplashState.NoSession
        }
    }
}

@Composable
fun SplashScreen(onNoSession: () -> Unit, onLoggedIn: (User) -> Unit) {
    val vm = elderaViewModel { SplashViewModel(it.authRepository) }
    val state by vm.state.collectAsStateWithLifecycle()

    LaunchedEffect(state) {
        when (val s = state) {
            is SplashState.NoSession -> onNoSession()
            is SplashState.LoggedIn -> onLoggedIn(s.user)
            else -> Unit
        }
    }

    Column(
        Modifier.fillMaxSize().background(MaterialTheme.colorScheme.primary).padding(32.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Icon(Icons.Filled.Favorite, contentDescription = null, tint = Color.White, modifier = Modifier.size(88.dp))
        Spacer(Modifier.size(16.dp))
        Text("ELDERA", style = MaterialTheme.typography.headlineLarge, color = Color.White)
        Text("Smart Elderly Care", style = MaterialTheme.typography.titleMedium, color = Color.White.copy(alpha = 0.85f))
        Spacer(Modifier.size(40.dp))
        when (val s = state) {
            is SplashState.Error -> {
                MessageBanner(s.message, isError = true, modifier = Modifier.background(Color.White, MaterialTheme.shapes.medium))
                Spacer(Modifier.size(16.dp))
                PrimaryButton("Try again", vm::restore, containerColor = MaterialTheme.colorScheme.secondary)
                Spacer(Modifier.size(8.dp))
                SecondaryButton("Go to login", vm::goToLogin, color = Color.White)
            }
            else -> CircularProgressIndicator(color = Color.White)
        }
    }
}
