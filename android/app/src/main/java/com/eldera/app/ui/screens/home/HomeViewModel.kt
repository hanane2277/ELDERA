package com.eldera.app.ui.screens.home

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.eldera.app.data.local.SessionManager
import com.eldera.app.data.model.User
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.repository.ProfileRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

/** Shared by all dashboards: the logged-in user plus a "refresh" (used by the pending caregiver screen). */
class HomeViewModel(
    session: SessionManager,
    private val profile: ProfileRepository,
) : ViewModel() {

    val user: StateFlow<User?> = session.currentUser

    private val _refreshing = MutableStateFlow(false)
    val refreshing: StateFlow<Boolean> = _refreshing

    private val _message = MutableStateFlow<String?>(null)
    val message: StateFlow<String?> = _message

    fun refresh() {
        _refreshing.value = true
        _message.value = null
        viewModelScope.launch {
            val r = profile.refreshProfile()
            if (r is ApiResult.Failure) _message.value = r.error.message
            _refreshing.value = false
        }
    }
}
