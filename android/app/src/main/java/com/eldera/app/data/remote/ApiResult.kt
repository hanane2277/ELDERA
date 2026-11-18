package com.eldera.app.data.remote

import kotlinx.serialization.json.Json
import retrofit2.HttpException
import java.io.IOException
import kotlin.coroutines.cancellation.CancellationException

/** Result of every repository call: either data or a user-friendly [AppError]. */
sealed interface ApiResult<out T> {
    data class Success<T>(val data: T) : ApiResult<T>
    data class Failure(val error: AppError) : ApiResult<Nothing>
}

/**
 * An error the UI can display. [fieldErrors] maps a form field (e.g. "email")
 * to the message shown under that field.
 */
data class AppError(
    val code: String,
    val message: String,
    val httpStatus: Int? = null,
    val fieldErrors: Map<String, String> = emptyMap(),
) {
    /** Token missing/expired or account deactivated → the app must log out. */
    val endsSession: Boolean
        get() = httpStatus == 401 && code != "INVALID_CREDENTIALS" || code == "ACCOUNT_DEACTIVATED"

    companion object {
        const val NETWORK = "NETWORK_ERROR"
        val network = AppError(NETWORK, "Cannot reach the ELDERA server. Please check your internet connection and try again.")
        fun unknown(status: Int?) = AppError("SERVER_ERROR", "Something went wrong, please try again later", status)
    }
}

/**
 * Runs an API call and converts exceptions into [ApiResult.Failure]:
 * HTTP errors are parsed from the backend's JSON error body, I/O errors become a network error.
 */
suspend fun <T> safeApiCall(json: Json, onSessionEnded: suspend (AppError) -> Unit = {}, call: suspend () -> T): ApiResult<T> {
    return try {
        ApiResult.Success(call())
    } catch (e: CancellationException) {
        throw e
    } catch (e: HttpException) {
        val error = parseHttpError(json, e)
        if (error.endsSession) onSessionEnded(error)
        ApiResult.Failure(error)
    } catch (e: IOException) {
        ApiResult.Failure(AppError.network)
    } catch (e: Exception) {
        ApiResult.Failure(AppError.unknown(null))
    }
}

internal fun parseHttpError(json: Json, e: HttpException): AppError {
    val status = e.code()
    val raw = runCatching { e.response()?.errorBody()?.string() }.getOrNull()
    val body = raw?.let { runCatching { json.decodeFromString(ErrorEnvelope.serializer(), it).error }.getOrNull() }
        ?: return if (status == 429) {
            AppError("TOO_MANY_ATTEMPTS", "Too many attempts. Please wait a few minutes and try again.", status)
        } else {
            AppError.unknown(status)
        }
    val fieldErrors = body.details.orEmpty()
        .groupBy { it.field }
        .mapValues { (_, list) -> list.first().message }
    return AppError(body.code, body.message, status, fieldErrors)
}
