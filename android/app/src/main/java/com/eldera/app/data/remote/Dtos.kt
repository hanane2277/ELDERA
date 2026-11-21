package com.eldera.app.data.remote

import com.eldera.app.data.model.AppNotification
import com.eldera.app.data.model.ChatContact
import com.eldera.app.data.model.ChatMessage
import com.eldera.app.data.model.DoseLog
import com.eldera.app.data.model.FamilyLink
import com.eldera.app.data.model.FamilyOverview
import com.eldera.app.data.model.Medication
import com.eldera.app.data.model.SosAlert
import com.eldera.app.data.model.SosRecipient
import com.eldera.app.data.model.Pagination
import com.eldera.app.data.model.Recommendation
import com.eldera.app.data.model.ServiceRequest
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

// ---- Sprint 2 requests ----

/** UC005 / UC006: `serviceCategory` for a service, `activity` for companionship. */
@Serializable
data class CreateRequestBody(
    val requestType: String,
    val serviceCategory: String? = null,
    val activity: String? = null,
    val scheduledAt: String,
    val durationMinutes: Int,
    val address: String,
    val latitude: Double,
    val longitude: Double,
    val description: String? = null,
)

@Serializable
data class SelectCaregiverBody(val caregiverId: Int)

@Serializable
data class RatingBody(val stars: Int, val comment: String? = null)

@Serializable
data class AvailabilityBody(val isAvailable: Boolean, val latitude: Double? = null, val longitude: Double? = null)

@Serializable
data class CreateRequestResponse(val request: ServiceRequest, val recommendations: List<Recommendation>, val message: String? = null)

@Serializable
data class RecommendationsResponse(val recommendations: List<Recommendation>, val message: String? = null)

@Serializable
data class RequestsResponse(val requests: List<ServiceRequest>)

@Serializable
data class RequestResponse(val request: ServiceRequest, val message: String? = null)

// ---- Sprint 3 ----

@Serializable
data class SosBody(val latitude: Double? = null, val longitude: Double? = null, val address: String? = null)

/** CR-36: who would be told, shown on the SOS screen before the button is held. */
@Serializable
data class SosPreview(val address: String? = null, val recipients: List<com.eldera.app.data.model.SosRecipient> = emptyList())

@Serializable
data class SosResponse(
    val alert: SosAlert,
    val recipients: List<SosRecipient> = emptyList(),
    val alreadyActive: Boolean = false,
    val message: String? = null,
)

@Serializable
data class SosAlertsResponse(val alerts: List<SosAlert>)

@Serializable
data class MedicationBody(
    val elderlyId: Int? = null,
    val name: String,
    val dosage: String,
    val instructions: String? = null,
    val times: List<String>,
)

@Serializable
data class MedicationsResponse(val medications: List<Medication>)

@Serializable
data class MedicationResponse(val medication: Medication, val message: String? = null)

@Serializable
data class DoseLogBody(val scheduleId: Int, val scheduledFor: String, val status: String, val reminderCount: Int, val snoozeCount: Int)

@Serializable
data class DoseLogResponse(val log: DoseLog)

@Serializable
data class HistoryResponse(val history: List<DoseLog>)

@Serializable
data class ContactsResponse(val contacts: List<ChatContact>)

@Serializable
data class ConversationResponse(val contact: ChatContact, val messages: List<ChatMessage>)

@Serializable
data class SendMessageBody(val content: String)

@Serializable
data class ChatMessageResponse(val message: ChatMessage)

@Serializable
data class UnreadResponse(val unread: Int)

@Serializable
data class DeviceTokenBody(val token: String)

// ---- Sprint 4 ----

@Serializable
data class LinkBody(val identifier: String, val relationship: String)

@Serializable
data class LinkAnswerBody(val decision: String)

@Serializable
data class LinkResponse(val link: FamilyLink, val message: String? = null)

@Serializable
data class LinksResponse(val links: List<FamilyLink>)

@Serializable
data class AdminRequestsResponse(
    val requests: List<ServiceRequest>,
    val pagination: Pagination,
    val counts: Map<String, Int> = emptyMap(),
)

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
