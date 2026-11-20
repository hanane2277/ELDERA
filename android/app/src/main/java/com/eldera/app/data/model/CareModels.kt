package com.eldera.app.data.model

import kotlinx.serialization.Serializable

// ---------------------------------------------------------------- Sprint 3: SOS (UC003, CR-06)

@Serializable
data class SosPerson(
    val userId: Int,
    val name: String,
    val phoneNumber: String? = null,
    val medicalNotes: String? = null,
    val emergencyContactName: String? = null,
    val emergencyContactPhone: String? = null,
)

@Serializable
data class SosAlert(
    val alertId: Int,
    val status: String,
    val alertTime: String? = null,
    val latitude: Double? = null,
    val longitude: Double? = null,
    val address: String? = null,
    val resolvedAt: String? = null,
    val resolvedBy: String? = null,
    val cancelledAt: String? = null,
    val elderly: SosPerson,
) {
    val isActive: Boolean get() = status == "active"
}

/** Somebody who was told about the alert, and why (e.g. "family", "caregiver nearby"). */
@Serializable
data class SosRecipient(val userId: Int, val name: String, val role: String, val reason: String? = null) {
    val roleLabel: String get() = when (role) {
        "family" -> "Family"
        "caregiver" -> "Caregiver"
        else -> role.replaceFirstChar { it.uppercase() }
    }
}

// ---------------------------------------------------------------- Sprint 3: medication (UC004, UC023, CR-07)

@Serializable
data class MedicineTime(val scheduleId: Int, val time: String)

@Serializable
data class Medication(
    val medicationId: Int,
    val elderlyId: Int,
    val name: String,
    val dosage: String,
    val instructions: String? = null,
    val times: List<MedicineTime> = emptyList(),
    val addedBy: String? = null,
)

@Serializable
data class DoseLog(
    val medicationId: Int? = null,
    val scheduleId: Int,
    val name: String? = null,
    val dosage: String? = null,
    val time: String? = null,
    val scheduledFor: String,
    val status: String,
    val reminderCount: Int = 1,
    val snoozeCount: Int = 0,
    val acknowledgedAt: String? = null,
) {
    val taken: Boolean get() = status == "taken"
}

// ---------------------------------------------------------------- Sprint 3: chat (UC011, CR-09)

@Serializable
data class ChatContact(
    val userId: Int,
    val name: String,
    val role: String,
    val relation: String? = null,
    val lastMessage: String? = null,
    val lastMessageAt: String? = null,
    val lastFromMe: Boolean = false,
    val unread: Int = 0,
)

@Serializable
data class ChatMessage(
    val messageId: Int,
    val senderId: Int,
    val receiverId: Int,
    val content: String,
    val sentAt: String? = null,
    val isRead: Boolean = false,
)
