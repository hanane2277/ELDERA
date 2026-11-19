package com.eldera.app.ui.screens.auth

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.ResetPasswordRequest
import com.eldera.app.data.repository.AuthRepository
import com.eldera.app.util.Validators
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class ForgotPasswordUiState(
    /** false = step 1 (who are you?), true = step 2 (code + new password). */
    val codeSent: Boolean = false,
    val identifier: String = "",
    val code: String = "",
    val newPassword: String = "",
    val confirmPassword: String = "",
    val errors: Map<String, String> = emptyMap(),
    val isLoading: Boolean = false,
    val infoMessage: String? = null,
    val errorMessage: String? = null,
    /** Set when the password was changed; the screen then returns to Login with this message. */
    val doneMessage: String? = null,
)

/**
 * Forgot Password (CR-26), two steps:
 * 1. the user types their email, phone number or username, and the server e-mails a 6-digit code;
 * 2. the user types the code and a new password.
 */
class ForgotPasswordViewModel(private val auth: AuthRepository) : ViewModel() {

    private val _state = MutableStateFlow(ForgotPasswordUiState())
    val state: StateFlow<ForgotPasswordUiState> = _state

    private fun edit(field: String, change: (ForgotPasswordUiState) -> ForgotPasswordUiState) =
        _state.update { change(it).copy(errors = it.errors - field, errorMessage = null) }

    fun onIdentifierChange(v: String) = edit("identifier") { it.copy(identifier = v) }
    fun onCodeChange(v: String) = edit("code") { it.copy(code = v.filter(Char::isDigit).take(6)) }
    fun onNewPasswordChange(v: String) = edit("newPassword") { it.copy(newPassword = v) }
    fun onConfirmChange(v: String) = edit("confirmNewPassword") { it.copy(confirmPassword = v) }

    /** Step 1, and "Send a new code" on step 2. */
    fun sendCode() {
        val s = _state.value
        Validators.loginIdentifier(s.identifier)?.let { error ->
            _state.update { it.copy(errors = mapOf("identifier" to error)) }
            return
        }
        _state.update { it.copy(isLoading = true, errorMessage = null) }
        viewModelScope.launch {
            when (val r = auth.forgotPassword(s.identifier.trim())) {
                is ApiResult.Success -> _state.update {
                    it.copy(isLoading = false, codeSent = true, code = "", infoMessage = r.data)
                }
                is ApiResult.Failure -> _state.update {
                    it.copy(isLoading = false, errorMessage = r.error.message, errors = r.error.fieldErrors)
                }
            }
        }
    }

    /** Step 2. */
    fun resetPassword() {
        val s = _state.value
        val errors = buildMap {
            Validators.resetCode(s.code)?.let { put("code", it) }
            Validators.password(s.newPassword)?.let { put("newPassword", it) }
            Validators.confirmPassword(s.newPassword, s.confirmPassword)?.let { put("confirmNewPassword", it) }
        }
        if (errors.isNotEmpty()) {
            _state.update { it.copy(errors = errors) }
            return
        }
        _state.update { it.copy(isLoading = true, errorMessage = null) }
        viewModelScope.launch {
            val request = ResetPasswordRequest(s.identifier.trim(), s.code.trim(), s.newPassword, s.confirmPassword)
            when (val r = auth.resetPassword(request)) {
                is ApiResult.Success -> _state.update { it.copy(isLoading = false, doneMessage = r.data) }
                is ApiResult.Failure -> _state.update {
                    it.copy(isLoading = false, errorMessage = r.error.message, errors = r.error.fieldErrors)
                }
            }
        }
    }

    /** Back from step 2 to step 1 (e.g. the user typed the wrong email). */
    fun startAgain() = _state.update { ForgotPasswordUiState(identifier = it.identifier) }
}
