package com.eldera.app.ui.screens.admin

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.eldera.app.data.model.User
import com.eldera.app.data.model.UserRole
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.repository.AdminRepository
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

// ------------------------------------------------------------------ UC010 user list
data class AdminUsersUiState(
    val search: String = "",
    val roleFilter: UserRole? = null,
    val users: List<User> = emptyList(),
    val page: Int = 0,
    val totalPages: Int = 0,
    val total: Int = 0,
    val isLoading: Boolean = true,
    val errorMessage: String? = null,
) {
    val canLoadMore: Boolean get() = page < totalPages
}

class AdminUsersViewModel(private val admin: AdminRepository) : ViewModel() {
    private val _state = MutableStateFlow(AdminUsersUiState())
    val state: StateFlow<AdminUsersUiState> = _state
    private var searchJob: Job? = null

    fun onSearchChange(text: String) {
        _state.update { it.copy(search = text) }
        // Wait until the user stops typing before calling the server.
        searchJob?.cancel()
        searchJob = viewModelScope.launch { delay(400); reload() }
    }

    fun onRoleFilter(role: UserRole?) {
        _state.update { it.copy(roleFilter = role) }
        reload()
    }

    fun reload() = load(page = 1, append = false)
    fun loadMore() { if (_state.value.canLoadMore) load(_state.value.page + 1, append = true) }

    private fun load(page: Int, append: Boolean) {
        val s = _state.value
        _state.update { it.copy(isLoading = true, errorMessage = null) }
        viewModelScope.launch {
            when (val r = admin.listUsers(s.roleFilter?.apiValue, s.search.trim(), page)) {
                is ApiResult.Success -> _state.update {
                    it.copy(
                        isLoading = false,
                        users = if (append) it.users + r.data.users else r.data.users,
                        page = r.data.pagination.page,
                        totalPages = r.data.pagination.totalPages,
                        total = r.data.pagination.total,
                    )
                }
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = r.error.message) }
            }
        }
    }
}

// ------------------------------------------------------------------ UC019 pending caregivers
data class PendingCaregiversUiState(
    val isLoading: Boolean = true,
    val caregivers: List<User> = emptyList(),
    val busyUserId: Int? = null,
    val errorMessage: String? = null,
    val successMessage: String? = null,
)

class PendingCaregiversViewModel(private val admin: AdminRepository) : ViewModel() {
    private val _state = MutableStateFlow(PendingCaregiversUiState())
    val state: StateFlow<PendingCaregiversUiState> = _state

    fun load() {
        _state.update { it.copy(isLoading = true, errorMessage = null) }
        viewModelScope.launch {
            when (val r = admin.pendingCaregivers()) {
                is ApiResult.Success -> _state.update { it.copy(isLoading = false, caregivers = r.data) }
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = r.error.message) }
            }
        }
    }

    fun decide(caregiver: User, approve: Boolean, reason: String? = null) {
        _state.update { it.copy(busyUserId = caregiver.userId, errorMessage = null, successMessage = null) }
        viewModelScope.launch {
            when (val r = admin.decideCaregiver(caregiver.userId, approve, reason)) {
                is ApiResult.Success -> _state.update {
                    it.copy(
                        busyUserId = null,
                        caregivers = it.caregivers.filterNot { c -> c.userId == caregiver.userId },
                        successMessage = "${caregiver.name} has been ${if (approve) "approved" else "rejected"}.",
                    )
                }
                is ApiResult.Failure -> _state.update { it.copy(busyUserId = null, errorMessage = r.error.message) }
            }
        }
    }
}

// ------------------------------------------------------------------ UC010 user details
data class AdminUserDetailUiState(
    val isLoading: Boolean = true,
    val user: User? = null,
    val isWorking: Boolean = false,
    val errorMessage: String? = null,
    val successMessage: String? = null,
)

class AdminUserDetailViewModel(private val admin: AdminRepository, private val userId: Int) : ViewModel() {
    private val _state = MutableStateFlow(AdminUserDetailUiState())
    val state: StateFlow<AdminUserDetailUiState> = _state

    init { load() }

    fun load() {
        _state.update { it.copy(isLoading = true, errorMessage = null) }
        viewModelScope.launch {
            when (val r = admin.getUser(userId)) {
                is ApiResult.Success -> _state.update { it.copy(isLoading = false, user = r.data) }
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = r.error.message) }
            }
        }
    }

    /** UC010 AF1: "delete" = deactivate (soft delete); can be undone with activate. */
    fun setActive(active: Boolean) {
        _state.update { it.copy(isWorking = true, errorMessage = null, successMessage = null) }
        viewModelScope.launch {
            when (val r = admin.setActive(userId, active)) {
                is ApiResult.Success -> _state.update {
                    it.copy(isWorking = false, user = r.data,
                        successMessage = if (active) "Account activated" else "Account deactivated")
                }
                is ApiResult.Failure -> _state.update { it.copy(isWorking = false, errorMessage = r.error.message) }
            }
        }
    }

    fun decide(approve: Boolean, reason: String? = null) {
        _state.update { it.copy(isWorking = true, errorMessage = null, successMessage = null) }
        viewModelScope.launch {
            when (val r = admin.decideCaregiver(userId, approve, reason)) {
                is ApiResult.Success -> _state.update {
                    it.copy(isWorking = false, user = r.data, successMessage = if (approve) "Caregiver approved" else "Caregiver rejected")
                }
                is ApiResult.Failure -> _state.update { it.copy(isWorking = false, errorMessage = r.error.message) }
            }
        }
    }
}
