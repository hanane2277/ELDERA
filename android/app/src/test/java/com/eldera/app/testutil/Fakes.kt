package com.eldera.app.testutil

import com.eldera.app.data.local.TokenStorage
import com.eldera.app.data.model.User
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.AppError
import com.eldera.app.data.remote.RegisterRequest
import com.eldera.app.data.remote.ResetPasswordRequest
import com.eldera.app.data.repository.AuthRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import org.junit.rules.TestWatcher
import org.junit.runner.Description

/** Replaces Dispatchers.Main (used by viewModelScope) with a test dispatcher. */
@OptIn(ExperimentalCoroutinesApi::class)
class MainDispatcherRule : TestWatcher() {
    override fun starting(description: Description) = Dispatchers.setMain(UnconfinedTestDispatcher())
    override fun finished(description: Description) = Dispatchers.resetMain()
}

class InMemoryTokenStorage(var token: String? = null) : TokenStorage {
    override suspend fun readToken() = token
    override suspend fun saveToken(token: String) { this.token = token }
    override suspend fun clear() { token = null }
}

fun sampleUser(userType: String = "elderly", id: Int = 1) = User(
    userId = id, name = "Margaret Wilson", username = "margaret", email = "margaret@email.com", phoneNumber = "0123456789", userType = userType,
    approvalStatus = if (userType == "caregiver") "pending" else null,
)

/** Fake repository that records calls and returns preset results. */
class FakeAuthRepository : AuthRepository {
    var loginResult: ApiResult<User> = ApiResult.Success(sampleUser())
    var registerResult: ApiResult<User> = ApiResult.Success(sampleUser())
    var lastLogin: Pair<String, String>? = null
    var lastRegister: RegisterRequest? = null
    var forgotResult: ApiResult<String> = ApiResult.Success("If an account with these details exists, a 6-digit code has been sent to its email address.")
    var resetResult: ApiResult<String> = ApiResult.Success("Your password has been changed. Please log in with your new password.")
    var lastForgot: String? = null
    var lastReset: ResetPasswordRequest? = null
    var forgotCalls = 0
    var resetCalls = 0
    var loginCalls = 0
    var registerCalls = 0

    override suspend fun register(request: RegisterRequest): ApiResult<User> {
        registerCalls++; lastRegister = request; return registerResult
    }
    override suspend fun login(identifier: String, password: String): ApiResult<User> {
        loginCalls++; lastLogin = identifier to password; return loginResult
    }
    override suspend fun forgotPassword(identifier: String): ApiResult<String> {
        forgotCalls++; lastForgot = identifier; return forgotResult
    }
    override suspend fun resetPassword(request: ResetPasswordRequest): ApiResult<String> {
        resetCalls++; lastReset = request; return resetResult
    }
    override suspend fun restoreSession(): ApiResult<User?> = ApiResult.Success(null)
    override suspend fun logout() = Unit

    fun failLogin(code: String, message: String, status: Int) {
        loginResult = ApiResult.Failure(AppError(code, message, status))
    }
}
