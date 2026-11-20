package com.eldera.app.data.repository

import com.eldera.app.data.local.SessionManager
import com.eldera.app.data.model.Recommendation
import com.eldera.app.data.model.ServiceRequest
import com.eldera.app.data.model.User
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.AvailabilityBody
import com.eldera.app.data.remote.CreateRequestBody
import com.eldera.app.data.remote.ElderaApi
import com.eldera.app.data.remote.RatingBody
import com.eldera.app.data.remote.SelectCaregiverBody
import com.eldera.app.data.remote.safeApiCall
import kotlinx.serialization.json.Json

/** Result of creating a request: the saved request plus the Top-5 (UC007). */
data class CreatedRequest(val request: ServiceRequest, val recommendations: List<Recommendation>, val message: String?)

/** Recommendations plus the server's explanation (e.g. "No caregivers are available…"). */
data class RecommendationList(val recommendations: List<Recommendation>, val message: String?)

/** Sprint 2: care requests for elderly users and caregivers. */
interface RequestRepository {
    // elderly user
    suspend fun create(body: CreateRequestBody): ApiResult<CreatedRequest>
    suspend fun recommendations(requestId: Int): ApiResult<RecommendationList>
    suspend fun searchAgain(requestId: Int): ApiResult<RecommendationList>
    suspend fun select(requestId: Int, caregiverId: Int): ApiResult<ServiceRequest>
    suspend fun cancel(requestId: Int): ApiResult<ServiceRequest>
    suspend fun rate(requestId: Int, stars: Int, comment: String?): ApiResult<ServiceRequest>
    // caregiver
    suspend fun offers(): ApiResult<List<ServiceRequest>>
    suspend fun accept(requestId: Int): ApiResult<ServiceRequest>
    suspend fun decline(requestId: Int): ApiResult<String>
    suspend fun start(requestId: Int): ApiResult<ServiceRequest>
    suspend fun complete(requestId: Int): ApiResult<ServiceRequest>
    suspend fun setAvailability(isAvailable: Boolean, latitude: Double?, longitude: Double?): ApiResult<User>
    // both
    suspend fun mine(): ApiResult<List<ServiceRequest>>
    suspend fun get(requestId: Int): ApiResult<ServiceRequest>
}

class RequestRepositoryImpl(
    private val api: ElderaApi,
    private val session: SessionManager,
    private val json: Json,
) : RequestRepository {

    private val onEnded = sessionEndedHandler(session)
    private suspend fun <T> call(block: suspend () -> T) = safeApiCall(json, onEnded, block)

    override suspend fun create(body: CreateRequestBody) =
        call { api.createRequest(body).let { CreatedRequest(it.request, it.recommendations, it.message) } }

    override suspend fun recommendations(requestId: Int) =
        call { api.recommendations(requestId).let { RecommendationList(it.recommendations, it.message) } }

    override suspend fun searchAgain(requestId: Int) =
        call { api.searchAgain(requestId).let { RecommendationList(it.recommendations, it.message) } }

    override suspend fun select(requestId: Int, caregiverId: Int) =
        call { api.selectCaregiver(requestId, SelectCaregiverBody(caregiverId)).request }

    override suspend fun cancel(requestId: Int) = call { api.cancelRequest(requestId).request }

    override suspend fun rate(requestId: Int, stars: Int, comment: String?) =
        call { api.rate(requestId, RatingBody(stars, comment?.trim()?.ifBlank { null })).request }

    override suspend fun offers() = call { api.offers().requests }
    override suspend fun accept(requestId: Int) = call { api.accept(requestId).request }
    override suspend fun decline(requestId: Int) = call { api.decline(requestId).message }
    override suspend fun start(requestId: Int) = call { api.startService(requestId).request }
    override suspend fun complete(requestId: Int) = call { api.completeService(requestId).request }

    override suspend fun setAvailability(isAvailable: Boolean, latitude: Double?, longitude: Double?): ApiResult<User> =
        call { api.setAvailability(AvailabilityBody(isAvailable, latitude, longitude)).user }.also {
            if (it is ApiResult.Success) session.updateUser(it.data)
        }

    override suspend fun mine() = call { api.myRequests().requests }
    override suspend fun get(requestId: Int) = call { api.request(requestId).request }
}
