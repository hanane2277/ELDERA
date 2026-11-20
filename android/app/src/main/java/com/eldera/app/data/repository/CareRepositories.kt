package com.eldera.app.data.repository

import com.eldera.app.data.local.SessionManager
import com.eldera.app.data.model.ChatContact
import com.eldera.app.data.model.ChatMessage
import com.eldera.app.data.model.DoseLog
import com.eldera.app.data.model.Medication
import com.eldera.app.data.model.SosAlert
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.DoseLogBody
import com.eldera.app.data.remote.ElderaApi
import com.eldera.app.data.remote.MedicationBody
import com.eldera.app.data.remote.SendMessageBody
import com.eldera.app.data.remote.SosBody
import com.eldera.app.data.remote.SosResponse
import com.eldera.app.data.remote.safeApiCall
import kotlinx.serialization.json.Json

// ---------------------------------------------------------------- UC003 Emergency SOS

interface SosRepository {
    suspend fun raise(latitude: Double?, longitude: Double?): ApiResult<SosResponse>
    suspend fun active(): ApiResult<List<SosAlert>>
    suspend fun get(alertId: Int): ApiResult<SosResponse>
    suspend fun cancel(alertId: Int): ApiResult<SosAlert>
    suspend fun resolve(alertId: Int): ApiResult<SosAlert>
}

class SosRepositoryImpl(private val api: ElderaApi, session: SessionManager, private val json: Json) : SosRepository {
    private val onEnded = sessionEndedHandler(session)
    private suspend fun <T> call(block: suspend () -> T) = safeApiCall(json, onEnded, block)

    override suspend fun raise(latitude: Double?, longitude: Double?) = call { api.raiseSos(SosBody(latitude, longitude)) }
    override suspend fun active() = call { api.activeSos().alerts }
    override suspend fun get(alertId: Int) = call { api.sos(alertId) }
    override suspend fun cancel(alertId: Int) = call { api.cancelSos(alertId).alert }
    override suspend fun resolve(alertId: Int) = call { api.resolveSos(alertId).alert }
}

// ---------------------------------------------------------------- UC023 / UC004 medication

interface MedicationRepository {
    /** [elderlyId] = null for the elderly user's own list; family / caregiver pass the elderly user. */
    suspend fun list(elderlyId: Int?): ApiResult<List<Medication>>
    suspend fun history(elderlyId: Int?, days: Int = 7): ApiResult<List<DoseLog>>
    suspend fun add(elderlyId: Int?, name: String, dosage: String, instructions: String?, times: List<String>): ApiResult<Medication>
    suspend fun update(medicationId: Int, name: String, dosage: String, instructions: String?, times: List<String>): ApiResult<Medication>
    suspend fun delete(medicationId: Int): ApiResult<String>
    suspend fun logDose(body: DoseLogBody): ApiResult<DoseLog>
}

class MedicationRepositoryImpl(private val api: ElderaApi, session: SessionManager, private val json: Json) : MedicationRepository {
    private val onEnded = sessionEndedHandler(session)
    private suspend fun <T> call(block: suspend () -> T) = safeApiCall(json, onEnded, block)

    override suspend fun list(elderlyId: Int?) = call { api.medications(elderlyId).medications }
    override suspend fun history(elderlyId: Int?, days: Int) = call { api.medicationHistory(elderlyId, days).history }
    override suspend fun add(elderlyId: Int?, name: String, dosage: String, instructions: String?, times: List<String>) =
        call { api.addMedication(MedicationBody(elderlyId, name.trim(), dosage.trim(), instructions?.trim()?.ifBlank { null }, times)).medication }
    override suspend fun update(medicationId: Int, name: String, dosage: String, instructions: String?, times: List<String>) =
        call { api.updateMedication(medicationId, MedicationBody(null, name.trim(), dosage.trim(), instructions?.trim()?.ifBlank { null }, times)).medication }
    override suspend fun delete(medicationId: Int) = call { api.deleteMedication(medicationId).message }
    override suspend fun logDose(body: DoseLogBody) = call { api.logDose(body).log }
}

// ---------------------------------------------------------------- UC011 chat

data class Conversation(val contact: ChatContact, val messages: List<ChatMessage>)

interface ChatRepository {
    suspend fun contacts(): ApiResult<List<ChatContact>>
    suspend fun conversation(userId: Int, beforeId: Int? = null): ApiResult<Conversation>
    /** Sends over REST (used when the real-time connection is not available). */
    suspend fun send(userId: Int, content: String): ApiResult<ChatMessage>
    suspend fun markRead(userId: Int): ApiResult<String>
}

class ChatRepositoryImpl(private val api: ElderaApi, session: SessionManager, private val json: Json) : ChatRepository {
    private val onEnded = sessionEndedHandler(session)
    private suspend fun <T> call(block: suspend () -> T) = safeApiCall(json, onEnded, block)

    override suspend fun contacts() = call { api.chatContacts().contacts }
    override suspend fun conversation(userId: Int, beforeId: Int?) =
        call { api.conversation(userId, beforeId).let { Conversation(it.contact, it.messages) } }
    override suspend fun send(userId: Int, content: String) = call { api.sendMessage(userId, SendMessageBody(content)).message }
    override suspend fun markRead(userId: Int) = call { api.markChatRead(userId).message }
}
