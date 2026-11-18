package com.eldera.app.data.local

import com.eldera.app.data.model.User
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.flow.asStateFlow

/**
 * Holds the logged-in user and token in memory (single source of truth for the UI)
 * and persists the token through [TokenStorage].
 */
class SessionManager(private val storage: TokenStorage) {

    @Volatile
    var token: String? = null
        private set

    private val _currentUser = MutableStateFlow<User?>(null)
    val currentUser: StateFlow<User?> = _currentUser.asStateFlow()

    /** Emits a message when the server ends the session (expired token / deactivated account). */
    private val _sessionEnded = MutableSharedFlow<String>(extraBufferCapacity = 1)
    val sessionEnded: SharedFlow<String> = _sessionEnded.asSharedFlow()

    suspend fun restoreToken(): String? {
        token = storage.readToken()
        return token
    }

    suspend fun start(token: String, user: User) {
        this.token = token
        _currentUser.value = user
        storage.saveToken(token)
    }

    fun updateUser(user: User) {
        _currentUser.value = user
    }

    suspend fun logout() {
        token = null
        _currentUser.value = null
        storage.clear()
    }

    suspend fun endSession(message: String) {
        val wasLoggedIn = token != null
        logout()
        if (wasLoggedIn) _sessionEnded.tryEmit(message)
    }
}
