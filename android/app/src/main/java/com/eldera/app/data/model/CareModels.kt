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

// ---------------------------------------------------------------- Sprint 4: family linking (UC018, UC024, CR-08)

@Serializable
data class LinkPerson(val userId: Int, val name: String, val phoneNumber: String? = null)

@Serializable
data class FamilyLink(
    val linkId: Int,
    val status: String,
    val relationship: String,
    val requestedAt: String? = null,
    val respondedAt: String? = null,
    val person: LinkPerson,
) {
    val isApproved: Boolean get() = status == "approved"
    val isPending: Boolean get() = status == "pending"
}

// ---------------------------------------------------------------- Sprint 4: family dashboard (UC008)

@Serializable
data class MonitoredElderly(
    val userId: Int,
    val name: String,
    val phoneNumber: String? = null,
    val address: String? = null,
    val medicalNotes: String? = null,
    val relationship: String? = null,
)

@Serializable
data class ActiveSosSummary(val alertId: Int, val alertTime: String? = null, val address: String? = null)

@Serializable
data class MedicinesToday(val doses: Int = 0, val taken: Int = 0, val missed: Int = 0)

@Serializable
data class NextRequest(
    val requestId: Int,
    val title: String,
    val status: String,
    val statusLabel: String,
    val scheduledAt: String? = null,
    val caregiverName: String? = null,
)

/** One line of the updates list: a request, an SOS alert or a medicine dose. */
@Serializable
data class ElderlyUpdate(
    val kind: String,
    val id: Int,
    val title: String,
    val status: String,
    val statusLabel: String,
    val detail: String? = null,
    val `when`: String? = null,
    val at: String? = null,
)

@Serializable
data class FamilyOverview(
    val elderly: MonitoredElderly,
    val activeSos: ActiveSosSummary? = null,
    val medicinesToday: MedicinesToday = MedicinesToday(),
    val nextRequest: NextRequest? = null,
    val updates: List<ElderlyUpdate> = emptyList(),
    val days: Int = 14,
    /** CR-35: the latest "How do you feel today?" answer. */
    val mood: MoodCheckin? = null,
    /** CR-39: the wellbeing score and why. */
    val wellbeing: Wellbeing? = null,
    /** CR-41: latest blood pressure and blood sugar. */
    val health: VitalsLatest = VitalsLatest(),
)

// ---------------------------------------------------------------- CR-41 blood pressure and blood sugar

/** [type] blood_pressure (systolic/diastolic, mmHg) or blood_sugar (sugar, mg/dL); [status] low, normal or high. */
@Serializable
data class HealthReading(
    val readingId: Int,
    val elderlyId: Int,
    val type: String,
    val systolic: Int? = null,
    val diastolic: Int? = null,
    val sugar: Int? = null,
    val sugarContext: String? = null,
    val status: String,
    val note: String? = null,
    val measuredAt: String? = null,
    val recordedBy: String? = null,
) {
    val isBloodPressure: Boolean get() = type == "blood_pressure"
    val valueText: String get() = if (isBloodPressure) "$systolic/$diastolic" else "$sugar"
    val unit: String get() = if (isBloodPressure) "mmHg" else "mg/dL"
}

@Serializable
data class VitalsLatest(val bloodPressure: HealthReading? = null, val bloodSugar: HealthReading? = null)

@Serializable
data class ReadingsResponse(val readings: List<HealthReading> = emptyList(), val latest: VitalsLatest = VitalsLatest())

@Serializable
data class ReadingBody(
    val type: String,
    val elderlyId: Int? = null,
    val systolic: Int? = null,
    val diastolic: Int? = null,
    val sugar: Int? = null,
    val sugarContext: String? = null,
    val note: String? = null,
)

@Serializable
data class ReadingSaved(val message: String, val reading: HealthReading)

// ---------------------------------------------------------------- CR-39 wellbeing insight

/** One part of the score: [points] = [weight] x [value] (0..1). */
@Serializable
data class WellbeingFactor(val key: String, val weight: Int, val value: Double, val points: Int)

/** [level] is low, medium or high; [reasons] are plain sentences for the family. */
@Serializable
data class Wellbeing(
    val score: Int,
    val level: String,
    val factors: List<WellbeingFactor> = emptyList(),
    val reasons: List<String> = emptyList(),
)

// ---------------------------------------------------------------- CR-35 daily mood check-in

/** [mood] is good, okay or not_well; [date] is the elderly user's own day (yyyy-MM-dd). */
@Serializable
data class MoodCheckin(val mood: String, val date: String, val at: String? = null)

@Serializable
data class MoodTodayResponse(val checkin: MoodCheckin? = null)

@Serializable
data class MoodBody(val mood: String, val date: String)

@Serializable
data class MoodSaveResponse(val message: String, val checkin: MoodCheckin? = null)
