package com.eldera.app.ui.screens.profile

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.eldera.app.data.local.SessionManager
import com.eldera.app.data.model.AppNotification
import com.eldera.app.data.model.User
import com.eldera.app.data.model.UserRole
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.UpdateProfileRequest
import com.eldera.app.data.repository.AdminRepository
import com.eldera.app.data.repository.AuthRepository
import com.eldera.app.data.repository.ProfileRepository
import com.eldera.app.util.Validators
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

// ------------------------------------------------------------------ View profile + logout
class ProfileViewModel(session: SessionManager, private val auth: AuthRepository) : ViewModel() {
    val user: StateFlow<User?> = session.currentUser

    private val _loggedOut = MutableStateFlow(false)
    val loggedOut: StateFlow<Boolean> = _loggedOut

    fun logout() {
        viewModelScope.launch {
            auth.logout()
            _loggedOut.value = true
        }
    }
}

// ------------------------------------------------------------------ Edit profile (self = UC014, admin = UC010)
data class EditProfileUiState(
    val isLoading: Boolean = true,
    val role: UserRole = UserRole.ELDERLY,
    val form: ProfileFormState = ProfileFormState(),
    val isSaving: Boolean = false,
    val errorMessage: String? = null,
    val saved: Boolean = false,
    val errorCount: Int = 0,
)

/**
 * Edits either the logged-in user's own profile ([adminTargetUserId] == null)
 * or, for an administrator, another user's account.
 */
class EditProfileViewModel(
    private val profile: ProfileRepository,
    private val admin: AdminRepository,
    private val session: SessionManager,
    private val adminTargetUserId: Int? = null,
) : ViewModel() {

    private val isAdminEdit = adminTargetUserId != null
    private val _state = MutableStateFlow(EditProfileUiState())
    val state: StateFlow<EditProfileUiState> = _state

    init { load() }

    fun load() {
        _state.update { it.copy(isLoading = true, errorMessage = null) }
        viewModelScope.launch {
            val result = if (adminTargetUserId != null) admin.getUser(adminTargetUserId)
            else session.currentUser.value?.let { ApiResult.Success(it) } ?: profile.refreshProfile()
            when (result) {
                is ApiResult.Success -> _state.update {
                    it.copy(isLoading = false, role = result.data.role, form = ProfileFormState.from(result.data))
                }
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = result.error.message) }
            }
        }
    }

    fun onFormChange(form: ProfileFormState) = _state.update { it.copy(form = form, errorMessage = null) }

    fun save() {
        val s = _state.value
        val form = s.form.validated(s.role, includeLogin = isAdminEdit)
        if (form.errors.isNotEmpty()) {
            _state.update { it.copy(form = form, errorMessage = "Please correct the highlighted fields", errorCount = it.errorCount + 1) }
            return
        }
        val request: UpdateProfileRequest = form.toRequest(s.role, includeLogin = isAdminEdit)
        _state.update { it.copy(isSaving = true, errorMessage = null) }
        viewModelScope.launch {
            val r = if (adminTargetUserId != null) admin.updateUser(adminTargetUserId, request) else profile.updateProfile(request)
            when (r) {
                is ApiResult.Success -> _state.update { it.copy(isSaving = false, saved = true) }
                is ApiResult.Failure -> {
                    val fe = r.error.fieldErrors.toMutableMap()
                    if (r.error.code == "EMAIL_TAKEN") fe["email"] = r.error.message
                    _state.update { it.copy(isSaving = false, errorMessage = r.error.message, form = it.form.copy(errors = fe), errorCount = it.errorCount + 1) }
                }
            }
        }
    }
}

// ------------------------------------------------------------------ Change password
data class ChangePasswordUiState(
    val current: String = "",
    val new: String = "",
    val confirm: String = "",
    val errors: Map<String, String> = emptyMap(),
    val isSaving: Boolean = false,
    val errorMessage: String? = null,
    val successMessage: String? = null,
    val errorCount: Int = 0,
)

class ChangePasswordViewModel(private val profile: ProfileRepository) : ViewModel() {
    private val _state = MutableStateFlow(ChangePasswordUiState())
    val state: StateFlow<ChangePasswordUiState> = _state

    fun onCurrent(v: String) = _state.update { it.copy(current = v, errors = it.errors - "currentPassword", errorMessage = null) }
    fun onNew(v: String) = _state.update { it.copy(new = v, errors = it.errors - "newPassword", errorMessage = null) }
    fun onConfirm(v: String) = _state.update { it.copy(confirm = v, errors = it.errors - "confirmNewPassword", errorMessage = null) }

    fun save() {
        val s = _state.value
        val e = buildMap {
            if (s.current.isEmpty()) put("currentPassword", "Current password is required")
            Validators.password(s.new)?.let { put("newPassword", it) }
            Validators.confirmPassword(s.new, s.confirm)?.let { put("confirmNewPassword", it) }
        }
        if (e.isNotEmpty()) {
            _state.update { it.copy(errors = e, errorCount = it.errorCount + 1) }
            return
        }
        _state.update { it.copy(isSaving = true, errorMessage = null) }
        viewModelScope.launch {
            when (val r = profile.changePassword(s.current, s.new, s.confirm)) {
                is ApiResult.Success -> _state.value = ChangePasswordUiState(successMessage = r.data)
                is ApiResult.Failure -> _state.update {
                    it.copy(isSaving = false, errorMessage = r.error.message, errors = r.error.fieldErrors, errorCount = it.errorCount + 1)
                }
            }
        }
    }
}

// ------------------------------------------------------------------ Notifications (UC017 list)
data class NotificationsUiState(
    val isLoading: Boolean = true,
    val items: List<AppNotification> = emptyList(),
    val errorMessage: String? = null,
)

class NotificationsViewModel(private val profile: ProfileRepository) : ViewModel() {
    private val _state = MutableStateFlow(NotificationsUiState())
    val state: StateFlow<NotificationsUiState> = _state

    init { load() }

    fun load() {
        _state.update { it.copy(isLoading = true, errorMessage = null) }
        viewModelScope.launch {
            _state.value = when (val r = profile.notifications()) {
                is ApiResult.Success -> {
                    // Opening the list counts as reading them (UC017): the badge on the bell goes back to 0.
                    if (r.data.any { !it.isRead }) profile.markNotificationsRead()
                    NotificationsUiState(isLoading = false, items = r.data)
                }
                is ApiResult.Failure -> NotificationsUiState(isLoading = false, errorMessage = r.error.message)
            }
        }
    }
}
