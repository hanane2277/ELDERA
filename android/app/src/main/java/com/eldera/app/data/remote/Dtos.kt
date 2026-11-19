package com.eldera.app.data.remote

import com.eldera.app.data.model.AppNotification
import com.eldera.app.data.model.Pagination
import com.eldera.app.data.model.User
import kotlinx.serialization.Serializable

// ---- Requests (null fields are not sent: Json { explicitNulls = false }) ----

@Serializable
/** [identifier] = email, phone number or username (CR-25). */
data class LoginRequest(val identifier: String, val password: String)

// Forgot Password (CR-26)
@Serializable
data class ForgotPasswordRequest(val identifier: String)

@Serializable
data class ResetPasswordRequest(
    val identifier: String,
    val code: String,
    val newPassword: String,
    val confirmNewPassword: String,
)

@Serializable
data class RegisterRequest(
    val name: String,
    val username: String,
    val email: String,
    val password: String,
    val confirmPassword: String,
    val phoneNumber: String,
    val userType: String,
    val address: String? = null,
    val medicalNotes: String? = null,
    val emergencyContactName: String? = null,
    val emergencyContactPhone: String? = null,
    val experienceYears: Int? = null,
    val specialization: String? = null,
)

/** Used both by the user (UC014) and by the admin (UC010; admin may also send email and username). */
@Serializable
data class UpdateProfileRequest(
    val name: String? = null,
    val username: String? = null,
    val email: String? = null,
    val phoneNumber: String? = null,
    val address: String? = null,
    val medicalNotes: String? = null,
    val emergencyContactName: String? = null,
    val emergencyContactPhone: String? = null,
    val experienceYears: Int? = null,
    val specialization: String? = null,
)

@Serializable
data class ChangePasswordRequest(
    val currentPassword: String,
    val newPassword: String,
    val confirmNewPassword: String,
)

@Serializable
data class ApprovalRequest(val decision: String, val reason: String? = null)

// ---- Responses ----

@Serializable
data class LoginResponse(val token: String, val user: User)

@Serializable
data class UserResponse(val user: User, val message: String? = null)

@Serializable
data class MessageResponse(val message: String)

@Serializable
data class UsersResponse(val users: List<User>, val pagination: Pagination)

@Serializable
data class CaregiversResponse(val caregivers: List<User>)

@Serializable
data class CaregiverResponse(val caregiver: User, val message: String? = null)

@Serializable
data class NotificationsResponse(val notifications: List<AppNotification>)

/** Backend error body: { "error": { "code", "message", "details": [ { "field", "message" } ] } } */
@Serializable
data class ErrorEnvelope(val error: ErrorBody)

@Serializable
data class ErrorBody(val code: String, val message: String, val details: List<FieldErrorDto>? = null)

@Serializable
data class FieldErrorDto(val field: String, val message: String)
