package com.eldera.app.data.remote

import retrofit2.http.Body
import retrofit2.http.DELETE
import retrofit2.http.HTTP
import retrofit2.http.GET
import retrofit2.http.PATCH
import retrofit2.http.POST
import retrofit2.http.PUT
import retrofit2.http.Path
import retrofit2.http.Query

/** Retrofit description of the ELDERA REST API (see backend/API.md). */
interface ElderaApi {

    // UC001 / UC002
    @POST("auth/register")
    suspend fun register(@Body body: RegisterRequest): UserResponse

    @POST("auth/login")
    suspend fun login(@Body body: LoginRequest): LoginResponse

    // Forgot Password (CR-26)
    @POST("auth/forgot-password")
    suspend fun forgotPassword(@Body body: ForgotPasswordRequest): MessageResponse

    @POST("auth/reset-password")
    suspend fun resetPassword(@Body body: ResetPasswordRequest): MessageResponse

    @GET("auth/me")
    suspend fun me(): UserResponse

    // UC014
    @PUT("users/me")
    suspend fun updateProfile(@Body body: UpdateProfileRequest): UserResponse

    @PUT("users/me/password")
    suspend fun changePassword(@Body body: ChangePasswordRequest): MessageResponse

    @GET("users/me/notifications")
    suspend fun notifications(): NotificationsResponse

    // UC010
    @GET("admin/users")
    suspend fun listUsers(
        @Query("userType") userType: String? = null,
        @Query("search") search: String? = null,
        @Query("page") page: Int = 1,
        @Query("pageSize") pageSize: Int = 20,
    ): UsersResponse

    @GET("admin/users/{id}")
    suspend fun getUser(@Path("id") userId: Int): UserResponse

    @PUT("admin/users/{id}")
    suspend fun updateUser(@Path("id") userId: Int, @Body body: UpdateProfileRequest): UserResponse

    @PATCH("admin/users/{id}/deactivate")
    suspend fun deactivateUser(@Path("id") userId: Int): UserResponse

    @PATCH("admin/users/{id}/activate")
    suspend fun activateUser(@Path("id") userId: Int): UserResponse

    // Sprint 2: UC005, UC006, UC007, UC009, UC012, UC013, UC021, UC022
    @POST("requests")
    suspend fun createRequest(@Body body: CreateRequestBody): CreateRequestResponse

    @GET("requests")
    suspend fun myRequests(): RequestsResponse

    @GET("requests/offers")
    suspend fun offers(): RequestsResponse

    @GET("requests/{id}")
    suspend fun request(@Path("id") id: Int): RequestResponse

    @GET("requests/{id}/recommendations")
    suspend fun recommendations(@Path("id") id: Int): RecommendationsResponse

    @POST("requests/{id}/recommendations")
    suspend fun searchAgain(@Path("id") id: Int): RecommendationsResponse

    @POST("requests/{id}/select")
    suspend fun selectCaregiver(@Path("id") id: Int, @Body body: SelectCaregiverBody): RequestResponse

    @POST("requests/{id}/cancel")
    suspend fun cancelRequest(@Path("id") id: Int): RequestResponse

    @POST("requests/{id}/rating")
    suspend fun rate(@Path("id") id: Int, @Body body: RatingBody): RequestResponse

    @POST("requests/{id}/accept")
    suspend fun accept(@Path("id") id: Int): RequestResponse

    @POST("requests/{id}/decline")
    suspend fun decline(@Path("id") id: Int): MessageResponse

    @POST("requests/{id}/start")
    suspend fun startService(@Path("id") id: Int): RequestResponse

    @POST("requests/{id}/complete")
    suspend fun completeService(@Path("id") id: Int): RequestResponse

    @PUT("caregivers/me/availability")
    suspend fun setAvailability(@Body body: AvailabilityBody): UserResponse

    // Sprint 3 — UC017 notifications and FCM device tokens
    @GET("users/me/notifications/unread-count")
    suspend fun unreadCount(): UnreadResponse

    @POST("users/me/notifications/read")
    suspend fun markNotificationsRead(): MessageResponse

    @POST("users/me/devices")
    suspend fun registerDevice(@Body body: DeviceTokenBody): MessageResponse

    @HTTP(method = "DELETE", path = "users/me/devices", hasBody = true)
    suspend fun removeDevice(@Body body: DeviceTokenBody): MessageResponse

    // UC003 SOS
    @POST("sos")
    suspend fun raiseSos(@Body body: SosBody): SosResponse

    @GET("sos/preview")
    suspend fun sosPreview(@Query("latitude") latitude: Double?, @Query("longitude") longitude: Double?): SosPreview

    @GET("sos/active")
    suspend fun activeSos(): SosAlertsResponse

    @GET("sos/{id}")
    suspend fun sos(@Path("id") id: Int): SosResponse

    @POST("sos/{id}/cancel")
    suspend fun cancelSos(@Path("id") id: Int): SosResponse

    @POST("sos/{id}/resolve")
    suspend fun resolveSos(@Path("id") id: Int): SosResponse

    // UC023 / UC004 medication
    @GET("medications")
    suspend fun medications(@Query("elderlyId") elderlyId: Int? = null): MedicationsResponse

    @GET("medications/history")
    suspend fun medicationHistory(@Query("elderlyId") elderlyId: Int? = null, @Query("days") days: Int = 7): HistoryResponse

    @POST("medications")
    suspend fun addMedication(@Body body: MedicationBody): MedicationResponse

    @PUT("medications/{id}")
    suspend fun updateMedication(@Path("id") id: Int, @Body body: MedicationBody): MedicationResponse

    @DELETE("medications/{id}")
    suspend fun deleteMedication(@Path("id") id: Int): MessageResponse

    @POST("medications/logs")
    suspend fun logDose(@Body body: DoseLogBody): DoseLogResponse

    // UC011 chat
    @GET("chat/contacts")
    suspend fun chatContacts(): ContactsResponse

    @GET("chat/{userId}/messages")
    suspend fun conversation(@Path("userId") userId: Int, @Query("before") before: Int? = null, @Query("limit") limit: Int = 50): ConversationResponse

    @POST("chat/{userId}/messages")
    suspend fun sendMessage(@Path("userId") userId: Int, @Body body: SendMessageBody): ChatMessageResponse

    @POST("chat/{userId}/read")
    suspend fun markChatRead(@Path("userId") userId: Int): MessageResponse

    // Sprint 4 — UC018 / UC024 family linking, UC008 family dashboard
    @POST("links")
    suspend fun requestLink(@Body body: LinkBody): LinkResponse

    @GET("links")
    suspend fun links(): LinksResponse

    @POST("links/{id}/answer")
    suspend fun answerLink(@Path("id") id: Int, @Body body: LinkAnswerBody): LinkResponse

    @DELETE("links/{id}")
    suspend fun removeLink(@Path("id") id: Int): MessageResponse

    @GET("family/elderly/{id}/overview")
    suspend fun familyOverview(@Path("id") elderlyId: Int): com.eldera.app.data.model.FamilyOverview

    // CR-41 blood pressure and blood sugar (elderly user, family member or caregiver)
    @GET("vitals/readings")
    suspend fun readings(@Query("elderlyId") elderlyId: Int?, @Query("days") days: Int): com.eldera.app.data.model.ReadingsResponse

    @POST("vitals/readings")
    suspend fun addReading(@Body body: com.eldera.app.data.model.ReadingBody): com.eldera.app.data.model.ReadingSaved

    @DELETE("vitals/readings/{id}")
    suspend fun deleteReading(@Path("id") id: Int): MessageResponse

    // CR-35 daily mood check-in (elderly user)
    @GET("moods/today")
    suspend fun moodToday(@Query("date") date: String): com.eldera.app.data.model.MoodTodayResponse

    @POST("moods")
    suspend fun saveMood(@Body body: com.eldera.app.data.model.MoodBody): com.eldera.app.data.model.MoodSaveResponse

    // UC020 admin request monitoring (details: GET requests/{id})
    @GET("admin/requests")
    suspend fun adminRequests(
        @Query("status") status: String? = null,
        @Query("requestType") requestType: String? = null,
        @Query("search") search: String? = null,
        @Query("page") page: Int = 1,
        @Query("pageSize") pageSize: Int = 30,
    ): AdminRequestsResponse

    // UC019
    @GET("admin/caregivers/pending")
    suspend fun pendingCaregivers(): CaregiversResponse

    @PATCH("admin/caregivers/{id}/approval")
    suspend fun decideCaregiver(@Path("id") userId: Int, @Body body: ApprovalRequest): CaregiverResponse
}
