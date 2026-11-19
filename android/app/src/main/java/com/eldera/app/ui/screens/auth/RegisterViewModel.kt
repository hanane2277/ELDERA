package com.eldera.app.ui.screens.auth

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.eldera.app.data.model.UserRole
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.RegisterRequest
import com.eldera.app.data.repository.AuthRepository
import com.eldera.app.ui.screens.profile.ProfileFormState
import com.eldera.app.util.Validators
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class RegisterUiState(
    val role: UserRole? = null,
    val form: ProfileFormState = ProfileFormState(),
    val password: String = "",
    val confirmPassword: String = "",
    val passwordError: String? = null,
    val confirmError: String? = null,
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val registeredMessage: String? = null,
    /** Increases on every failed attempt; the screen scrolls to the top so the error banner is visible. */
    val errorCount: Int = 0,
)

/** UC001 Register: role selection, client-side validation, then POST /auth/register. */
class RegisterViewModel(private val auth: AuthRepository) : ViewModel() {

    private val _state = MutableStateFlow(RegisterUiState())
    val state: StateFlow<RegisterUiState> = _state

    fun selectRole(role: UserRole) = _state.update { it.copy(role = role, errorMessage = null) }
    fun clearRole() = _state.update { it.copy(role = null) }
    fun onFormChange(form: ProfileFormState) = _state.update { it.copy(form = form, errorMessage = null) }
    fun onPasswordChange(v: String) = _state.update { it.copy(password = v, passwordError = null) }
    fun onConfirmChange(v: String) = _state.update { it.copy(confirmPassword = v, confirmError = null) }

    fun register() {
        val s = _state.value
        val role = s.role ?: return
        val form = s.form.validated(role, includeLogin = true)
        val passwordError = Validators.password(s.password)
        val confirmError = Validators.confirmPassword(s.password, s.confirmPassword)
        if (form.errors.isNotEmpty() || passwordError != null || confirmError != null) {
            _state.update {
                it.copy(form = form, passwordError = passwordError, confirmError = confirmError,
                    errorMessage = "Please correct the highlighted fields", errorCount = it.errorCount + 1)
            }
            return
        }

        val request = RegisterRequest(
            name = form.name.trim(),
            username = form.username.trim().lowercase(),
            email = form.email.trim(),
            password = s.password,
            confirmPassword = s.confirmPassword,
            phoneNumber = Validators.normalizePhone(form.phoneNumber),
            userType = role.apiValue,
            address = form.address.trim(),
            medicalNotes = form.medicalNotes.trim().takeIf { role == UserRole.ELDERLY },
            emergencyContactName = form.emergencyContactName.trim().ifBlank { null }.takeIf { role == UserRole.ELDERLY },
            emergencyContactPhone = Validators.normalizePhone(form.emergencyContactPhone).takeIf { role == UserRole.ELDERLY },
            experienceYears = form.experienceYears.trim().toIntOrNull().takeIf { role == UserRole.CAREGIVER },
            specialization = form.specialization.trim().takeIf { role == UserRole.CAREGIVER },
        )

        _state.update { it.copy(isLoading = true, errorMessage = null) }
        viewModelScope.launch {
            when (val r = auth.register(request)) {
                is ApiResult.Success -> _state.update {
                    it.copy(
                        isLoading = false,
                        registeredMessage = if (role == UserRole.CAREGIVER) {
                            "Account created. You can log in now; an administrator will review your caregiver account."
                        } else {
                            "Account created successfully. Please log in."
                        },
                    )
                }
                is ApiResult.Failure -> {
                    // Show server-side field errors under the matching fields (EMAIL_TAKEN, USERNAME_TAKEN, PHONE_TAKEN).
                    val fe = r.error.fieldErrors.toMutableMap()
                    if (r.error.code == "EMAIL_TAKEN") fe["email"] = r.error.message
                    _state.update {
                        it.copy(
                            isLoading = false,
                            errorMessage = r.error.message,
                            errorCount = it.errorCount + 1,
                            form = it.form.copy(errors = fe - "password" - "confirmPassword"),
                            passwordError = fe["password"],
                            confirmError = fe["confirmPassword"],
                        )
                    }
                }
            }
        }
    }
}
