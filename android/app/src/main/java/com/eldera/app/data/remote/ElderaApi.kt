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

    // UC019
    @GET("admin/caregivers/pending")
    suspend fun pendingCaregivers(): CaregiversResponse

    @PATCH("admin/caregivers/{id}/approval")
    suspend fun decideCaregiver(@Path("id") userId: Int, @Body body: ApprovalRequest): CaregiverResponse
}
