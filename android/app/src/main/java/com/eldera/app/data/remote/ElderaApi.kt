package com.eldera.app.data.remote

import retrofit2.http.Body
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

    // UC019
    @GET("admin/caregivers/pending")
    suspend fun pendingCaregivers(): CaregiversResponse

    @PATCH("admin/caregivers/{id}/approval")
    suspend fun decideCaregiver(@Path("id") userId: Int, @Body body: ApprovalRequest): CaregiverResponse
}
