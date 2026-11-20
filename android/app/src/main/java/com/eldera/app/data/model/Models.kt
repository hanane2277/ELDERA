package com.eldera.app.data.model

import kotlinx.serialization.Serializable

/** The four roles of ELDERA (RBAC). Values match the backend's `userType`. */
enum class UserRole(val apiValue: String, val label: String) {
    ELDERLY("elderly", "Elderly User"),
    CAREGIVER("caregiver", "Caregiver"),
    FAMILY("family", "Family Member"),
    ADMIN("admin", "Administrator");

    companion object {
        fun from(value: String): UserRole = entries.firstOrNull { it.apiValue == value } ?: ELDERLY
        /** Roles a person can pick on the registration screen (admin is seeded only). */
        val registrable = listOf(ELDERLY, CAREGIVER, FAMILY)
    }
}

/** A user as returned by the backend (`toPublicUser`). Role-specific fields are null for other roles. */
@Serializable
data class User(
    val userId: Int,
    val name: String,
    /** Login name (CR-25); empty only for very old server versions. */
    val username: String = "",
    val email: String,
    val phoneNumber: String,
    val userType: String,
    val address: String? = null,
    val latitude: Double? = null,
    val longitude: Double? = null,
    val profilePhoto: String? = null,
    val isActive: Boolean = true,
    val createdAt: String? = null,
    // elderly
    val medicalNotes: String? = null,
    val emergencyContactName: String? = null,
    val emergencyContactPhone: String? = null,
    // caregiver
    val experienceYears: Int? = null,
    val specialization: String? = null,
    val isAvailable: Boolean? = null,
    val approvalStatus: String? = null,
    val ratingAvg: Double? = null,
    val ratingCount: Int? = null,
    // admin
    val adminPermissions: String? = null,
) {
    val role: UserRole get() = UserRole.from(userType)
    val firstName: String get() = name.trim().substringBefore(' ')
}

@Serializable
data class AppNotification(
    val notificationId: Int,
    val type: String,
    val title: String,
    val message: String,
    val relatedId: Int? = null,
    val isRead: Boolean = false,
    val sentAt: String? = null,
)

@Serializable
data class Pagination(val page: Int, val pageSize: Int, val total: Int, val totalPages: Int)

data class UserPage(val users: List<User>, val pagination: Pagination)

// ------------------------------------------------------------------ Sprint 2: care requests

/** Request lifecycle (CR-01): pending → recommended → assigned → in_progress → completed, or cancelled. */
enum class RequestStatus(val apiValue: String, val label: String) {
    PENDING("pending", "Choose a caregiver"),
    RECOMMENDED("recommended", "Waiting for caregiver"),
    ASSIGNED("assigned", "Caregiver confirmed"),
    IN_PROGRESS("in_progress", "In progress"),
    COMPLETED("completed", "Completed"),
    CANCELLED("cancelled", "Cancelled");

    val cancellable: Boolean get() = this == PENDING || this == RECOMMENDED || this == ASSIGNED

    companion object {
        fun from(value: String): RequestStatus = entries.firstOrNull { it.apiValue == value } ?: PENDING
    }
}

@Serializable
data class PersonRef(
    val userId: Int,
    val name: String,
    val phoneNumber: String? = null,
    val ratingAvg: Double? = null,
    val ratingCount: Int? = null,
    val experienceYears: Int? = null,
    val specialization: String? = null,
)

@Serializable
data class RequestRating(val stars: Int, val comment: String? = null)

/** For a caregiver: why this request was offered to them and until when they can answer (CR-02). */
@Serializable
data class OfferInfo(val distanceKm: Double, val score: Double, val offeredAt: String? = null, val respondBy: String? = null)

/** One caregiver of the Top-5 (UC007, CR-04). */
@Serializable
data class Recommendation(
    val caregiverId: Int,
    val name: String,
    val rank: Int,
    val score: Double,
    val distanceKm: Double,
    val ratingAvg: Double? = null,
    val ratingCount: Int? = null,
    val experienceYears: Int? = null,
    val specialization: String? = null,
    val offerStatus: String = "waiting",
)

@Serializable
data class ServiceRequest(
    val requestId: Int,
    val requestType: String,
    val serviceCategory: String? = null,
    val activity: String? = null,
    val description: String? = null,
    val scheduledAt: String,
    val durationMinutes: Int,
    val address: String,
    val latitude: Double? = null,
    val longitude: Double? = null,
    val status: String,
    val createdAt: String? = null,
    val startedAt: String? = null,
    val completedAt: String? = null,
    val cancelledAt: String? = null,
    val elderly: PersonRef,
    val caregiver: PersonRef? = null,
    val rating: RequestRating? = null,
    val offer: OfferInfo? = null,
    val recommendations: List<Recommendation>? = null,
) {
    val statusEnum: RequestStatus get() = RequestStatus.from(status)
    val isCompanionship: Boolean get() = requestType == "companionship"
    /** Short title shown on cards, e.g. "Home cleaning" or "Companionship: Walk in the park". */
    val title: String get() = if (isCompanionship) "Companionship: ${activity.orEmpty()}" else ServiceCategory.label(serviceCategory)
}

/** The four service types of UC005 (values match the backend). */
enum class ServiceCategory(val apiValue: String, val label: String) {
    HOME_CLEANING("home_cleaning", "Home cleaning"),
    MEDICAL_HELP("medical_help", "Medical help"),
    GROCERY_HELP("grocery_help", "Grocery help"),
    TRANSPORTATION("transportation", "Transportation");

    companion object {
        fun label(value: String?): String = entries.firstOrNull { it.apiValue == value }?.label ?: (value ?: "Service")
    }
}
