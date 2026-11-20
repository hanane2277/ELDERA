package com.eldera.app.testutil

import com.eldera.app.data.model.PersonRef
import com.eldera.app.data.model.Recommendation
import com.eldera.app.data.model.ServiceRequest
import com.eldera.app.data.model.User
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.AppError
import com.eldera.app.data.remote.CreateRequestBody
import com.eldera.app.data.repository.CreatedRequest
import com.eldera.app.data.repository.RecommendationList
import com.eldera.app.data.repository.RequestRepository

fun sampleRequest(id: Int = 5, status: String = "pending", type: String = "service") = ServiceRequest(
    requestId = id, requestType = type, serviceCategory = if (type == "service") "home_cleaning" else null,
    activity = if (type == "companionship") "Walk together" else null, scheduledAt = "2026-12-01T09:00:00Z",
    durationMinutes = 60, address = "12 Rose Street", status = status, elderly = PersonRef(1, "Zahra Ahmed"),
)

fun sampleRecommendation(id: Int, rank: Int, offerStatus: String = "waiting") = Recommendation(
    caregiverId = id, name = "Caregiver $id", rank = rank, score = 90.0 - rank, distanceKm = rank.toDouble(), offerStatus = offerStatus,
)

/** Records calls and returns preset results (no network). */
class FakeRequestRepository : RequestRepository {
    var lastCreate: CreateRequestBody? = null
    var createResult: ApiResult<CreatedRequest> = ApiResult.Success(CreatedRequest(sampleRequest(), listOf(sampleRecommendation(10, 1)), null))
    var recommendationsResult: ApiResult<RecommendationList> = ApiResult.Success(
        RecommendationList(listOf(sampleRecommendation(10, 1), sampleRecommendation(11, 2), sampleRecommendation(12, 3, "declined")), null),
    )
    var requestResult: ApiResult<ServiceRequest> = ApiResult.Success(sampleRequest())
    var lastSelected: Pair<Int, Int>? = null
    var lastRating: Triple<Int, Int, String?>? = null
    val calls = mutableListOf<String>()

    override suspend fun create(body: CreateRequestBody): ApiResult<CreatedRequest> { calls += "create"; lastCreate = body; return createResult }
    override suspend fun recommendations(requestId: Int) = recommendationsResult.also { calls += "recommendations" }
    override suspend fun searchAgain(requestId: Int) = recommendationsResult.also { calls += "searchAgain" }
    override suspend fun select(requestId: Int, caregiverId: Int): ApiResult<ServiceRequest> {
        calls += "select"; lastSelected = requestId to caregiverId; return requestResult
    }
    override suspend fun cancel(requestId: Int) = requestResult.also { calls += "cancel" }
    override suspend fun rate(requestId: Int, stars: Int, comment: String?): ApiResult<ServiceRequest> {
        calls += "rate"; lastRating = Triple(requestId, stars, comment); return requestResult
    }
    override suspend fun offers() = ApiResult.Success(listOf(sampleRequest(status = "recommended"))).also { calls += "offers" }
    override suspend fun accept(requestId: Int) = requestResult.also { calls += "accept" }
    override suspend fun decline(requestId: Int): ApiResult<String> { calls += "decline"; return ApiResult.Success("You declined the request") }
    override suspend fun start(requestId: Int) = requestResult.also { calls += "start" }
    override suspend fun complete(requestId: Int) = requestResult.also { calls += "complete" }
    override suspend fun setAvailability(isAvailable: Boolean, latitude: Double?, longitude: Double?): ApiResult<User> {
        calls += "availability:$isAvailable:$latitude"; return ApiResult.Success(sampleUser("caregiver").copy(isAvailable = isAvailable))
    }
    override suspend fun mine() = ApiResult.Success(listOf(sampleRequest())).also { calls += "mine" }
    override suspend fun get(requestId: Int) = requestResult.also { calls += "get" }

    fun fail(code: String, message: String, status: Int, fields: Map<String, String> = emptyMap()) =
        ApiResult.Failure(AppError(code, message, status, fields))
}
