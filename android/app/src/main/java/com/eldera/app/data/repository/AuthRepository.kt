package com.eldera.app.data.repository

import com.eldera.app.data.local.SessionManager
import com.eldera.app.data.model.User
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.AppError
import com.eldera.app.data.remote.ElderaApi
import com.eldera.app.data.remote.ForgotPasswordRequest
import com.eldera.app.data.remote.LoginRequest
import com.eldera.app.data.remote.RegisterRequest
import com.eldera.app.data.remote.ResetPasswordRequest
import com.eldera.app.data.remote.safeApiCall
import kotlinx.serialization.json.Json

/** UC001 Register, UC002 Login, Forgot Password, session restore and logout. */
interface AuthRepository {
    suspend fun register(request: RegisterRequest): ApiResult<User>
    /** [identifier] = email, phone number or username (CR-25). */
    suspend fun login(identifier: String, password: String): ApiResult<User>
    /** Forgot Password step 1 (CR-26): asks the server to e-mail a 6-digit code. Returns the server message. */
    suspend fun forgotPassword(identifier: String): ApiResult<String>
    /** Forgot Password step 2: sets the new password with the code. Returns the server message. */
    suspend fun resetPassword(request: ResetPasswordRequest): ApiResult<String>
    /** Restores a saved session on app start. Success(null) = no saved session. */
    suspend fun restoreSession(): ApiResult<User?>
    suspend fun logout()
}

class AuthRepositoryImpl(
    private val api: ElderaApi,
    private val session: SessionManager,
    private val json: Json,
    /** Sprint 3: clean-up while still logged in (remove this phone's push token, stop reminders). */
    private val beforeLogout: suspend () -> Unit = {},
) : AuthRepository {

    override suspend fun register(request: RegisterRequest): ApiResult<User> =
        safeApiCall(json) { api.register(request).user }

    override suspend fun login(identifier: String, password: String): ApiResult<User> {
        val result = safeApiCall(json) { api.login(LoginRequest(identifier.trim(), password)) }
        return when (result) {
            is ApiResult.Success -> {
                session.start(result.data.token, result.data.user)
                ApiResult.Success(result.data.user)
            }
            is ApiResult.Failure -> result
        }
    }

    override suspend fun forgotPassword(identifier: String): ApiResult<String> =
        safeApiCall(json) { api.forgotPassword(ForgotPasswordRequest(identifier.trim())).message }

    override suspend fun resetPassword(request: ResetPasswordRequest): ApiResult<String> =
        safeApiCall(json) { api.resetPassword(request).message }

    override suspend fun restoreSession(): ApiResult<User?> {
        if (session.restoreToken() == null) return ApiResult.Success(null)
        return when (val result = safeApiCall(json) { api.me().user }) {
            is ApiResult.Success -> {
                session.updateUser(result.data)
                ApiResult.Success(result.data)
            }
            is ApiResult.Failure -> {
                // Expired token or deactivated account: forget it and show the login screen.
                if (result.error.endsSession) {
                    session.logout()
                    ApiResult.Success(null)
                } else {
                    result
                }
            }
        }
    }

    override suspend fun logout() {
        runCatching { beforeLogout() }
        session.logout()
    }
}

/** Shared helper: ends the session when the server says the token is no longer valid. */
internal fun sessionEndedHandler(session: SessionManager): suspend (AppError) -> Unit = { error ->
    session.endSession(error.message)
}
