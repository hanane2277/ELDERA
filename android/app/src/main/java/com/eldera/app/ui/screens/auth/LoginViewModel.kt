package com.eldera.app.ui.screens.auth

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.eldera.app.data.model.User
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.repository.AuthRepository
import com.eldera.app.util.Validators
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class LoginUiState(
    /** Email, phone number or username (CR-25). */
    val identifier: String = "",
    val password: String = "",
    val identifierError: String? = null,
    val passwordError: String? = null,
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val loggedInUser: User? = null,
)

/** UC002 Login with email, phone number or username: validates input, calls the repository, exposes the result. */
class LoginViewModel(private val auth: AuthRepository) : ViewModel() {

    private val _state = MutableStateFlow(LoginUiState())
    val state: StateFlow<LoginUiState> = _state

    fun onIdentifierChange(v: String) = _state.update { it.copy(identifier = v, identifierError = null, errorMessage = null) }
    fun onPasswordChange(v: String) = _state.update { it.copy(password = v, passwordError = null, errorMessage = null) }

    fun login() {
        val s = _state.value
        val identifierError = Validators.loginIdentifier(s.identifier)
        val passwordError = if (s.password.isEmpty()) "Password is required" else null
        if (identifierError != null || passwordError != null) {
            _state.update { it.copy(identifierError = identifierError, passwordError = passwordError) }
            return
        }
        _state.update { it.copy(isLoading = true, errorMessage = null) }
        viewModelScope.launch {
            when (val r = auth.login(s.identifier.trim(), s.password)) {
                is ApiResult.Success -> _state.update { it.copy(isLoading = false, loggedInUser = r.data) }
                // UC002 AF1 / EF1: show the server's message (wrong credentials, deactivated, no connection)
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = r.error.message, password = "") }
            }
        }
    }
}
