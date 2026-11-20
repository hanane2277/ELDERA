package com.eldera.app.data.repository

import com.eldera.app.data.local.SessionManager
import com.eldera.app.data.model.AppNotification
import com.eldera.app.data.model.User
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.ChangePasswordRequest
import com.eldera.app.data.remote.DeviceTokenBody
import com.eldera.app.data.remote.ElderaApi
import com.eldera.app.data.remote.UpdateProfileRequest
import com.eldera.app.data.remote.safeApiCall
import kotlinx.serialization.json.Json

/** UC014 Manage Profile and the in-app notification list (UC017). */
interface ProfileRepository {
    suspend fun refreshProfile(): ApiResult<User>
    suspend fun updateProfile(request: UpdateProfileRequest): ApiResult<User>
    suspend fun changePassword(current: String, new: String, confirm: String): ApiResult<String>
    suspend fun notifications(): ApiResult<List<AppNotification>>
    suspend fun unreadCount(): ApiResult<Int>
    suspend fun markNotificationsRead(): ApiResult<String>
    /** FCM device token (CR-11). */
    suspend fun registerDevice(token: String): ApiResult<String>
    suspend fun removeDevice(token: String): ApiResult<String>
}

class ProfileRepositoryImpl(
    private val api: ElderaApi,
    private val session: SessionManager,
    private val json: Json,
) : ProfileRepository {

    private val onEnded = sessionEndedHandler(session)

    override suspend fun refreshProfile(): ApiResult<User> =
        safeApiCall(json, onEnded) { api.me().user }.also {
            if (it is ApiResult.Success) session.updateUser(it.data)
        }

    override suspend fun updateProfile(request: UpdateProfileRequest): ApiResult<User> =
        safeApiCall(json, onEnded) { api.updateProfile(request).user }.also {
            if (it is ApiResult.Success) session.updateUser(it.data)
        }

    override suspend fun changePassword(current: String, new: String, confirm: String): ApiResult<String> =
        safeApiCall(json, onEnded) { api.changePassword(ChangePasswordRequest(current, new, confirm)).message }

    override suspend fun notifications(): ApiResult<List<AppNotification>> =
        safeApiCall(json, onEnded) { api.notifications().notifications }

    override suspend fun unreadCount(): ApiResult<Int> = safeApiCall(json, onEnded) { api.unreadCount().unread }
    override suspend fun markNotificationsRead(): ApiResult<String> = safeApiCall(json, onEnded) { api.markNotificationsRead().message }
    override suspend fun registerDevice(token: String): ApiResult<String> = safeApiCall(json, onEnded) { api.registerDevice(DeviceTokenBody(token)).message }
    override suspend fun removeDevice(token: String): ApiResult<String> = safeApiCall(json) { api.removeDevice(DeviceTokenBody(token)).message }
}
