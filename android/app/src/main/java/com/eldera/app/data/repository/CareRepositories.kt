package com.eldera.app.data.repository

import com.eldera.app.data.local.SessionManager
import com.eldera.app.data.model.ChatContact
import com.eldera.app.data.model.ChatMessage
import com.eldera.app.data.model.DoseLog
import com.eldera.app.data.model.FamilyLink
import com.eldera.app.data.model.FamilyOverview
import com.eldera.app.data.remote.LinkAnswerBody
import com.eldera.app.data.remote.LinkBody
import com.eldera.app.data.remote.LinkResponse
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
    suspend fun raise(latitude: Double?, longitude: Double?, address: String? = null): ApiResult<SosResponse>
    /** CR-36: who would be told (nothing is sent). */
    suspend fun preview(latitude: Double?, longitude: Double?): ApiResult<com.eldera.app.data.remote.SosPreview>
    suspend fun active(): ApiResult<List<SosAlert>>
    suspend fun get(alertId: Int): ApiResult<SosResponse>
    suspend fun cancel(alertId: Int): ApiResult<SosAlert>
    suspend fun resolve(alertId: Int): ApiResult<SosAlert>
}

class SosRepositoryImpl(private val api: ElderaApi, session: SessionManager, private val json: Json) : SosRepository {
    private val onEnded = sessionEndedHandler(session)
    private suspend fun <T> call(block: suspend () -> T) = safeApiCall(json, onEnded, block)

    override suspend fun raise(latitude: Double?, longitude: Double?, address: String?) = call { api.raiseSos(SosBody(latitude, longitude, address)) }
    override suspend fun preview(latitude: Double?, longitude: Double?) = call { api.sosPreview(latitude, longitude) }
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

// ---------------------------------------------------------------- UC018 / UC024 family linking, UC008 dashboard

interface FamilyRepository {
    /** UC018: [identifier] = the elderly user's email, phone number or username. */
    suspend fun requestLink(identifier: String, relationship: String): ApiResult<LinkResponse>
    /** Family member: their relatives (any status). Elderly user: waiting requests and linked family. */
    suspend fun links(): ApiResult<List<FamilyLink>>
    /** UC024: the elderly user accepts or declines. */
    suspend fun answer(linkId: Int, approve: Boolean): ApiResult<LinkResponse>
    suspend fun remove(linkId: Int): ApiResult<String>
    suspend fun overview(elderlyId: Int): ApiResult<FamilyOverview>
}

class FamilyRepositoryImpl(private val api: ElderaApi, session: SessionManager, private val json: Json) : FamilyRepository {
    private val onEnded = sessionEndedHandler(session)
    private suspend fun <T> call(block: suspend () -> T) = safeApiCall(json, onEnded, block)

    override suspend fun requestLink(identifier: String, relationship: String) =
        call { api.requestLink(LinkBody(identifier.trim(), relationship.trim())) }
    override suspend fun links() = call { api.links().links }
    override suspend fun answer(linkId: Int, approve: Boolean) =
        call { api.answerLink(linkId, LinkAnswerBody(if (approve) "approved" else "rejected")) }
    override suspend fun remove(linkId: Int) = call { api.removeLink(linkId).message }
    override suspend fun overview(elderlyId: Int) = call { api.familyOverview(elderlyId) }
}

// ---------------------------------------------------------------- CR-35 daily mood check-in

interface MoodRepository {
    suspend fun today(date: String): ApiResult<com.eldera.app.data.model.MoodCheckin?>
    suspend fun save(mood: String, date: String): ApiResult<com.eldera.app.data.model.MoodSaveResponse>
}

class MoodRepositoryImpl(private val api: ElderaApi, session: SessionManager, private val json: Json) : MoodRepository {
    private val onEnded = sessionEndedHandler(session)
    private suspend fun <T> call(block: suspend () -> T) = safeApiCall(json, onEnded, block)

    override suspend fun today(date: String) = call { api.moodToday(date).checkin }
    override suspend fun save(mood: String, date: String) = call { api.saveMood(com.eldera.app.data.model.MoodBody(mood, date)) }
}

// ---------------------------------------------------------------- CR-41 blood pressure and blood sugar

interface HealthRepository {
    suspend fun readings(elderlyId: Int?, days: Int = 30): ApiResult<com.eldera.app.data.model.ReadingsResponse>
    suspend fun add(body: com.eldera.app.data.model.ReadingBody): ApiResult<com.eldera.app.data.model.ReadingSaved>
    suspend fun delete(readingId: Int): ApiResult<String>
}

class HealthRepositoryImpl(private val api: ElderaApi, session: SessionManager, private val json: Json) : HealthRepository {
    private val onEnded = sessionEndedHandler(session)
    private suspend fun <T> call(block: suspend () -> T) = safeApiCall(json, onEnded, block)

    override suspend fun readings(elderlyId: Int?, days: Int) = call { api.readings(elderlyId, days) }
    override suspend fun add(body: com.eldera.app.data.model.ReadingBody) = call { api.addReading(body) }
    override suspend fun delete(readingId: Int) = call { api.deleteReading(readingId).message }
}
