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
