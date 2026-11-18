package com.eldera.app.data.repository

import com.eldera.app.data.local.SessionManager
import com.eldera.app.data.model.User
import com.eldera.app.data.model.UserPage
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.ApprovalRequest
import com.eldera.app.data.remote.ElderaApi
import com.eldera.app.data.remote.UpdateProfileRequest
import com.eldera.app.data.remote.safeApiCall
import kotlinx.serialization.json.Json

/** UC010 Manage Users and UC019 Approve Caregivers (administrator only). */
interface AdminRepository {
    suspend fun listUsers(userType: String?, search: String?, page: Int): ApiResult<UserPage>
    suspend fun getUser(userId: Int): ApiResult<User>
    suspend fun updateUser(userId: Int, request: UpdateProfileRequest): ApiResult<User>
    suspend fun setActive(userId: Int, active: Boolean): ApiResult<User>
    suspend fun pendingCaregivers(): ApiResult<List<User>>
    suspend fun decideCaregiver(userId: Int, approve: Boolean, reason: String?): ApiResult<User>
}

class AdminRepositoryImpl(
    private val api: ElderaApi,
    session: SessionManager,
    private val json: Json,
) : AdminRepository {

    private val onEnded = sessionEndedHandler(session)

    override suspend fun listUsers(userType: String?, search: String?, page: Int): ApiResult<UserPage> =
        safeApiCall(json, onEnded) {
            val res = api.listUsers(userType = userType, search = search?.takeIf { it.isNotBlank() }, page = page)
            UserPage(res.users, res.pagination)
        }

    override suspend fun getUser(userId: Int): ApiResult<User> =
        safeApiCall(json, onEnded) { api.getUser(userId).user }

    override suspend fun updateUser(userId: Int, request: UpdateProfileRequest): ApiResult<User> =
        safeApiCall(json, onEnded) { api.updateUser(userId, request).user }

    override suspend fun setActive(userId: Int, active: Boolean): ApiResult<User> =
        safeApiCall(json, onEnded) {
            if (active) api.activateUser(userId).user else api.deactivateUser(userId).user
        }

    override suspend fun pendingCaregivers(): ApiResult<List<User>> =
        safeApiCall(json, onEnded) { api.pendingCaregivers().caregivers }

    override suspend fun decideCaregiver(userId: Int, approve: Boolean, reason: String?): ApiResult<User> =
        safeApiCall(json, onEnded) {
            api.decideCaregiver(
                userId,
                ApprovalRequest(if (approve) "approved" else "rejected", reason?.takeIf { it.isNotBlank() }),
            ).caregiver
        }
}
