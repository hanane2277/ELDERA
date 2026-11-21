package com.eldera.app.testutil

import com.eldera.app.data.model.ChatContact
import com.eldera.app.data.model.ChatMessage
import com.eldera.app.data.model.DoseLog
import com.eldera.app.data.model.Medication
import com.eldera.app.data.model.MedicineTime
import com.eldera.app.data.model.SosAlert
import com.eldera.app.data.model.SosPerson
import com.eldera.app.data.model.SosRecipient
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.AppError
import com.eldera.app.data.remote.DoseLogBody
import com.eldera.app.data.remote.SosResponse
import com.eldera.app.data.repository.ChatRepository
import com.eldera.app.data.repository.Conversation
import com.eldera.app.data.repository.MedicationRepository
import com.eldera.app.data.repository.SosRepository

fun sampleAlert(id: Int = 7, status: String = "active") =
    SosAlert(alertId = id, status = status, alertTime = "2026-11-20T08:00:00Z", latitude = 35.56, longitude = 45.43, address = "12 Rose Street", elderly = SosPerson(1, "Zahra Ahmed"))

class FakeSosRepository : SosRepository {
    var raised = 0
    var lastLocation: Pair<Double?, Double?>? = null
    var raiseResult: ApiResult<SosResponse> = ApiResult.Success(
        SosResponse(sampleAlert(), listOf(SosRecipient(20, "Sara Ahmed", "family", "family")), message = "Help is on the way. We told 1 person."),
    )
    var activeAlerts: List<SosAlert> = emptyList()
    var cancelResult: ApiResult<SosAlert> = ApiResult.Success(sampleAlert(status = "cancelled"))

    var lastAddress: String? = null
    override suspend fun raise(latitude: Double?, longitude: Double?, address: String?): ApiResult<SosResponse> {
        raised++; lastLocation = latitude to longitude; lastAddress = address; return raiseResult
    }
    var previewCalls = 0
    override suspend fun preview(latitude: Double?, longitude: Double?): ApiResult<com.eldera.app.data.remote.SosPreview> {
        previewCalls++
        return ApiResult.Success(com.eldera.app.data.remote.SosPreview("12 Rose Street", listOf(SosRecipient(20, "Sara Ahmed", "family", "family"))))
    }
    override suspend fun active() = ApiResult.Success(activeAlerts)
    override suspend fun get(alertId: Int): ApiResult<SosResponse> = ApiResult.Success(SosResponse(activeAlerts.firstOrNull { it.alertId == alertId } ?: sampleAlert(alertId)))
    override suspend fun cancel(alertId: Int) = cancelResult
    override suspend fun resolve(alertId: Int): ApiResult<SosAlert> = ApiResult.Success(sampleAlert(alertId, "resolved").copy(resolvedBy = "Shilan Rauf"))
}

fun sampleMedication(id: Int = 3, times: List<Pair<Int, String>> = listOf(31 to "08:00", 32 to "20:00")) =
    Medication(id, 1, "Metformin", "500 mg", "Take with food", times.map { MedicineTime(it.first, it.second) })

class FakeMedicationRepository : MedicationRepository {
    var medicines = listOf(sampleMedication())
    var history: List<DoseLog> = emptyList()
    var lastAdd: List<Any?>? = null
    var lastUpdate: List<Any?>? = null
    var deleted: Int? = null
    var saveResult: ApiResult<Medication>? = null

    override suspend fun list(elderlyId: Int?) = ApiResult.Success(medicines)
    override suspend fun history(elderlyId: Int?, days: Int) = ApiResult.Success(history)
    override suspend fun add(elderlyId: Int?, name: String, dosage: String, instructions: String?, times: List<String>): ApiResult<Medication> {
        lastAdd = listOf(elderlyId, name, dosage, instructions, times)
        return saveResult ?: ApiResult.Success(Medication(9, elderlyId ?: 1, name, dosage, instructions, times.mapIndexed { i, t -> MedicineTime(90 + i, t) }))
    }
    override suspend fun update(medicationId: Int, name: String, dosage: String, instructions: String?, times: List<String>): ApiResult<Medication> {
        lastUpdate = listOf(medicationId, name, dosage, instructions, times)
        return ApiResult.Success(Medication(medicationId, 1, name, dosage, instructions, times.mapIndexed { i, t -> MedicineTime(90 + i, t) }))
    }
    override suspend fun delete(medicationId: Int): ApiResult<String> { deleted = medicationId; medicines = medicines.filter { it.medicationId != medicationId }; return ApiResult.Success("Medicine removed") }
    override suspend fun logDose(body: DoseLogBody) = ApiResult.Success(DoseLog(scheduleId = body.scheduleId, scheduledFor = body.scheduledFor, status = body.status))
}

fun message(id: Int, from: Int, to: Int, text: String) = ChatMessage(id, from, to, text, "2026-11-20T08:00:00Z")

class FakeChatRepository : ChatRepository {
    var contact = ChatContact(5, "Nasreen Kareem", "caregiver", "Your caregiver")
    var messages = listOf(message(1, 5, 1, "Hello Zahra"))
    val sentOverRest = mutableListOf<String>()
    var markedRead = 0
    var sendFails = false

    override suspend fun contacts() = ApiResult.Success(listOf(contact))
    override suspend fun conversation(userId: Int, beforeId: Int?) = ApiResult.Success(Conversation(contact, messages))
    override suspend fun send(userId: Int, content: String): ApiResult<ChatMessage> {
        if (sendFails) return ApiResult.Failure(AppError.network)
        sentOverRest += content
        return ApiResult.Success(message(100 + sentOverRest.size, 1, userId, content))
    }
    override suspend fun markRead(userId: Int): ApiResult<String> { markedRead++; return ApiResult.Success("ok") }
}
