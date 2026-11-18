package com.eldera.app.data.repository

import com.eldera.app.data.local.SessionManager
import com.eldera.app.data.model.User
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.AppError
import com.eldera.app.data.remote.ElderaApi
import com.eldera.app.data.remote.LoginRequest
import com.eldera.app.data.remote.RegisterRequest
import com.eldera.app.data.remote.safeApiCall
import kotlinx.serialization.json.Json

/** UC001 Register, UC002 Login, session restore and logout. */
interface AuthRepository {
    suspend fun register(request: RegisterRequest): ApiResult<User>
    suspend fun login(email: String, password: String): ApiResult<User>
    /** Restores a saved session on app start. Success(null) = no saved session. */
    suspend fun restoreSession(): ApiResult<User?>
    suspend fun logout()
}

class AuthRepositoryImpl(
    private val api: ElderaApi,
    private val session: SessionManager,
    private val json: Json,
) : AuthRepository {

    override suspend fun register(request: RegisterRequest): ApiResult<User> =
        safeApiCall(json) { api.register(request).user }

    override suspend fun login(email: String, password: String): ApiResult<User> {
        val result = safeApiCall(json) { api.login(LoginRequest(email.trim(), password)) }
        return when (result) {
            is ApiResult.Success -> {
                session.start(result.data.token, result.data.user)
                ApiResult.Success(result.data.user)
            }
            is ApiResult.Failure -> result
        }
    }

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

    override suspend fun logout() = session.logout()
}

/** Shared helper: ends the session when the server says the token is no longer valid. */
internal fun sessionEndedHandler(session: SessionManager): suspend (AppError) -> Unit = { error ->
    session.endSession(error.message)
}
