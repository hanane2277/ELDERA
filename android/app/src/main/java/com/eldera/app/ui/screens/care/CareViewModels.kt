package com.eldera.app.ui.screens.care

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.eldera.app.data.model.ChatContact
import com.eldera.app.data.model.ChatMessage
import com.eldera.app.data.model.DoseLog
import com.eldera.app.data.model.Medication
import com.eldera.app.data.model.SosAlert
import com.eldera.app.data.model.SosRecipient
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.repository.ChatRepository
import com.eldera.app.data.repository.MedicationRepository
import com.eldera.app.data.repository.ProfileRepository
import com.eldera.app.data.repository.SosRepository
import com.eldera.app.realtime.LiveNotification
import com.eldera.app.reminders.doseInstantToday
import com.eldera.app.util.GeoPoint
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.time.Instant
import java.time.LocalTime

// ================================================================== UC003 SOS — elderly user

/** READY = the red "press and hold" screen (CR-36), shown before anything is sent. */
/** OFFLINE = the server could not be reached, so a text message was sent instead (CR-40). */
enum class SosPhase { CHECKING, READY, SENDING, ACTIVE, OFFLINE, CANCELLED, RESOLVED, NONE }

data class SosState(
    val phase: SosPhase = SosPhase.CHECKING,
    val alert: SosAlert? = null,
    val recipients: List<SosRecipient> = emptyList(),
    val message: String? = null,
    val errorMessage: String? = null,
    val busy: Boolean = false,
    /** CR-36 hold screen: where the phone is and who would be told. */
    val location: GeoPoint? = null,
    val place: String? = null,
    val liveLocation: Boolean = false,
    val preview: List<SosRecipient> = emptyList(),
    val previewLoaded: Boolean = false,
    /** CR-40: what happened to the offline text message. */
    val sms: com.eldera.app.util.SmsOutcome? = null,
) {
    /** Nobody could be told: the screen shows the "call now" warning (CR-06). */
    val nobodyTold: Boolean get() = phase == SosPhase.ACTIVE && recipients.isEmpty()
}

class SosViewModel(
    private val repository: SosRepository,
    /** CR-40: sends the alert as an SMS when the server cannot be reached (null = no fallback). */
    private val offlineSms: (suspend (GeoPoint?, String?) -> com.eldera.app.util.SmsOutcome)? = null,
) : ViewModel() {
    private val _state = MutableStateFlow(SosState())
    val state: StateFlow<SosState> = _state

    /** CR-36: open the hold screen; nothing is sent until the button is held for 3 seconds. */
    fun prepare() {
        if (_state.value.phase == SosPhase.CHECKING) _state.update { it.copy(phase = SosPhase.READY) }
        if (!_state.value.previewLoaded) loadPreview()
    }

    /** The phone's position (and street, if the phone could find it) arrived: show it and who would be told there. */
    fun onLocation(location: GeoPoint?, place: String?) {
        _state.update { it.copy(location = location, liveLocation = location != null, place = place ?: it.place) }
        loadPreview()
    }

    private fun loadPreview() {
        val loc = _state.value.location
        viewModelScope.launch {
            (repository.preview(loc?.latitude, loc?.longitude) as? ApiResult.Success)?.let { r ->
                _state.update { it.copy(preview = r.data.recipients, previewLoaded = true, place = it.place ?: r.data.address) }
            }
        }
    }

    /** UC003: send the alert (the location is optional; without it the server uses the home location). */
    fun raise(location: GeoPoint? = _state.value.location, address: String? = _state.value.place.takeIf { _state.value.liveLocation }) {
        // Only once (the screen may be rebuilt, e.g. when the phone is turned); again only after a failure.
        val phase = _state.value.phase
        if (phase != SosPhase.CHECKING && phase != SosPhase.READY && phase != SosPhase.NONE && phase != SosPhase.OFFLINE) return
        _state.update { it.copy(phase = SosPhase.SENDING, errorMessage = null) }
        viewModelScope.launch {
            when (val r = repository.raise(location?.latitude, location?.longitude, address)) {
                is ApiResult.Success -> _state.update {
                    it.copy(phase = SosPhase.ACTIVE, alert = r.data.alert, recipients = r.data.recipients, message = r.data.message)
                }
                // CR-40: no internet -> send a text message to the emergency contact instead.
                is ApiResult.Failure -> if (r.error.code == com.eldera.app.data.remote.AppError.NETWORK && offlineSms != null) {
                    val sms = offlineSms.invoke(location, _state.value.place)
                    _state.update { it.copy(phase = SosPhase.OFFLINE, sms = sms, errorMessage = null) }
                } else {
                    // Back to the hold screen so the user can try again.
                    _state.update { it.copy(phase = SosPhase.READY, errorMessage = r.error.message) }
                }
            }
        }
    }

    /** Opened from the dashboard banner / a notification: show the alert that is already active. */
    fun showActive() {
        if (_state.value.phase != SosPhase.CHECKING) return
        viewModelScope.launch {
            val active = (repository.active() as? ApiResult.Success)?.data?.firstOrNull()
            if (active == null) { _state.update { it.copy(phase = SosPhase.NONE) }; return@launch }
            when (val r = repository.get(active.alertId)) {
                is ApiResult.Success -> _state.value = SosState(SosPhase.ACTIVE, r.data.alert, r.data.recipients,
                    if (r.data.recipients.isEmpty()) NOBODY else "Help is on the way. We told ${r.data.recipients.size} ${if (r.data.recipients.size == 1) "person" else "people"}.")
                is ApiResult.Failure -> _state.update { it.copy(phase = SosPhase.NONE, errorMessage = r.error.message) }
            }
        }
    }

    /** Someone else closed it (live update): show who. */
    fun refresh() {
        val id = _state.value.alert?.alertId ?: return
        viewModelScope.launch {
            val r = repository.get(id) as? ApiResult.Success ?: return@launch
            if (r.data.alert.status == "resolved") _state.update { it.copy(phase = SosPhase.RESOLVED, alert = r.data.alert) }
        }
    }

    /** UC003 AF2: false alarm. */
    fun cancel() {
        val id = _state.value.alert?.alertId ?: return
        _state.update { it.copy(busy = true, errorMessage = null) }
        viewModelScope.launch {
            when (val r = repository.cancel(id)) {
                is ApiResult.Success -> _state.update { it.copy(busy = false, phase = SosPhase.CANCELLED, alert = r.data) }
                is ApiResult.Failure -> _state.update { it.copy(busy = false, errorMessage = r.error.message) }
            }
        }
    }

    companion object {
        const val NOBODY = "We could not reach anyone. Please call emergency services or your emergency contact now."
    }
}

// ================================================================== UC003 SOS — caregiver / family member

data class SosAlertState(
    val isLoading: Boolean = true,
    val alert: SosAlert? = null,
    val busy: Boolean = false,
    val errorMessage: String? = null,
    val successMessage: String? = null,
)

class SosAlertViewModel(private val alertId: Int, private val repository: SosRepository) : ViewModel() {
    private val _state = MutableStateFlow(SosAlertState())
    val state: StateFlow<SosAlertState> = _state

    fun load() {
        viewModelScope.launch {
            when (val r = repository.get(alertId)) {
                is ApiResult.Success -> _state.update { it.copy(isLoading = false, alert = r.data.alert) }
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = r.error.message) }
            }
        }
    }

    fun resolve() {
        _state.update { it.copy(busy = true, errorMessage = null) }
        viewModelScope.launch {
            when (val r = repository.resolve(alertId)) {
                is ApiResult.Success -> _state.update { it.copy(busy = false, alert = r.data, successMessage = "Marked as handled. Thank you!") }
                is ApiResult.Failure -> { _state.update { it.copy(busy = false, errorMessage = r.error.message) }; load() }
            }
        }
    }
}

// ================================================================== dashboards: active alerts + unread count

data class HomeLiveState(
    val alerts: List<SosAlert> = emptyList(),
    val unread: Int = 0,
    /** CR-35 row subtitles: unread chat messages and the next medicine today ("Metformin, 8:00 PM"). */
    val unreadChats: Int = 0,
    val nextDose: TodayDose? = null,
    /** CR-41: latest readings for the "My Health" row (elderly users). */
    val vitals: com.eldera.app.data.model.VitalsLatest? = null,
)

/**
 * Live part of every dashboard: active SOS alerts (UC003), the unread notification badge (UC017) and, for the
 * design-A rows (CR-35), unread chats and the next medicine. [medication] is given for elderly users only.
 */
class HomeLiveViewModel(
    private val sos: SosRepository,
    private val profile: ProfileRepository,
    live: Flow<LiveNotification>,
    private val chat: ChatRepository? = null,
    private val medication: MedicationRepository? = null,
    private val health: com.eldera.app.data.repository.HealthRepository? = null,
) : ViewModel() {
    private val _state = MutableStateFlow(HomeLiveState())
    val state: StateFlow<HomeLiveState> = _state

    init {
        viewModelScope.launch {
            live.collect { n ->
                if (n.notificationId != null) _state.update { it.copy(unread = it.unread + 1) }
                if (n.type == "sos" || n.type == "sos_update" || n.type == "chat") refresh()
            }
        }
    }

    fun refresh() {
        viewModelScope.launch {
            (sos.active() as? ApiResult.Success)?.let { r -> _state.update { it.copy(alerts = r.data) } }
            (profile.unreadCount() as? ApiResult.Success)?.let { r -> _state.update { it.copy(unread = r.data) } }
            (chat?.contacts() as? ApiResult.Success)?.let { r -> _state.update { it.copy(unreadChats = r.data.sumOf { c -> c.unread }) } }
            (health?.readings(null, 7) as? ApiResult.Success)?.let { r -> _state.update { it.copy(vitals = r.data.latest) } }
            medication?.let { repo ->
                val meds = (repo.list(null) as? ApiResult.Success)?.data ?: return@let
                val history = (repo.history(null, 1) as? ApiResult.Success)?.data.orEmpty()
                _state.update { it.copy(nextDose = nextDose(MedicationListViewModel.todayDoses(meds, history))) }
            }
        }
    }

    companion object {
        /** The dose to show on the Medication row: one ringing now, else the next one later today. */
        fun nextDose(doses: List<TodayDose>): TodayDose? =
            doses.firstOrNull { it.status == DoseStatus.NOW } ?: doses.firstOrNull { it.status == DoseStatus.LATER }
    }
}

// ================================================================== CR-35 "How do you feel today?"

data class MoodState(val mood: String? = null, val message: String? = null, val saving: Boolean = false)

class MoodViewModel(
    private val repository: com.eldera.app.data.repository.MoodRepository,
    private val today: () -> String = { java.time.LocalDate.now().toString() },
) : ViewModel() {
    private val _state = MutableStateFlow(MoodState())
    val state: StateFlow<MoodState> = _state

    init { load() }

    fun load() {
        viewModelScope.launch {
            (repository.today(today()) as? ApiResult.Success)?.let { r -> _state.update { it.copy(mood = r.data?.mood) } }
        }
    }

    fun pick(mood: String) {
        val before = _state.value.mood
        _state.update { it.copy(mood = mood, saving = true, message = null) } // show the choice at once
        viewModelScope.launch {
            when (val r = repository.save(mood, today())) {
                is ApiResult.Success -> _state.update { it.copy(saving = false, message = r.data.message) }
                is ApiResult.Failure -> _state.update { it.copy(mood = before, saving = false, message = r.error.message) }
            }
        }
    }
}

// ================================================================== UC023 / UC004 medicines

enum class DoseStatus(val label: String) { TAKEN("Taken"), MISSED("Missed"), NOW("Now"), LATER("Later today"), EARLIER("Earlier") }

/** A dose with no answer yet is "Now" while its reminders are still ringing (2 × 15 minutes, CR-07). */
const val DUE_WINDOW_MINUTES = 30L

data class TodayDose(val medicine: Medication, val time: String, val status: DoseStatus)

data class MedicationListState(
    val isLoading: Boolean = true,
    val medicines: List<Medication> = emptyList(),
    val today: List<TodayDose> = emptyList(),
    val history: List<DoseLog> = emptyList(),
    val errorMessage: String? = null,
    val successMessage: String? = null,
)

/**
 * The medicine list. [elderlyId] = null: the elderly user's own list (their phone sets the reminders);
 * otherwise a family member / caregiver managing an elderly user's medicines.
 */
class MedicationListViewModel(
    private val elderlyId: Int?,
    private val repository: MedicationRepository,
    /** Elderly user's own list: set the phone's alarms again after every change (CR-07). */
    private val onListLoaded: (List<Medication>) -> Unit = {},
) : ViewModel() {
    private val _state = MutableStateFlow(MedicationListState())
    val state: StateFlow<MedicationListState> = _state

    fun load(message: String? = null) {
        viewModelScope.launch {
            when (val r = repository.list(elderlyId)) {
                is ApiResult.Success -> {
                    val history = (repository.history(elderlyId, if (elderlyId == null) 1 else 7) as? ApiResult.Success)?.data.orEmpty()
                    if (elderlyId == null) onListLoaded(r.data)
                    _state.value = MedicationListState(false, r.data, todayDoses(r.data, history), history, successMessage = message)
                }
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = r.error.message) }
            }
        }
    }

    fun delete(medicine: Medication) {
        viewModelScope.launch {
            when (val r = repository.delete(medicine.medicationId)) {
                is ApiResult.Success -> load("${medicine.name} was removed")
                is ApiResult.Failure -> _state.update { it.copy(errorMessage = r.error.message, successMessage = null) }
            }
        }
    }

    companion object {
        /** Today's doses in time order, with what happened to each (CR-07). */
        fun todayDoses(medicines: List<Medication>, history: List<DoseLog>, now: LocalTime = LocalTime.now()): List<TodayDose> =
            medicines.flatMap { m -> m.times.map { t -> m to t } }
                .sortedBy { (_, t) -> t.time }
                .map { (m, t) ->
                    val at = doseInstantToday(t.time)
                    val log = history.firstOrNull { it.scheduleId == t.scheduleId && runCatching { Instant.parse(it.scheduledFor) }.getOrNull() == at }
                    val status = when {
                        log?.taken == true -> DoseStatus.TAKEN
                        log != null -> DoseStatus.MISSED
                        LocalTime.parse(t.time).isAfter(now) -> DoseStatus.LATER
                        // Older and never answered: the medicine was added later that day (or the phone was off).
                        LocalTime.parse(t.time).plusMinutes(DUE_WINDOW_MINUTES).isBefore(now) -> DoseStatus.EARLIER
                        else -> DoseStatus.NOW
                    }
                    TodayDose(m, t.time, status)
                }
    }
}

data class MedicationFormState(
    val name: String = "",
    val dosage: String = "",
    val instructions: String = "",
    val times: List<String> = emptyList(),
    val errors: Map<String, String> = emptyMap(),
    val saving: Boolean = false,
    val loading: Boolean = false,
    val errorMessage: String? = null,
    val saved: String? = null,
)

/** UC023: add or change a medicine with its daily times. */
class MedicationFormViewModel(
    private val medicationId: Int?,
    private val elderlyId: Int?,
    private val repository: MedicationRepository,
) : ViewModel() {
    private val _state = MutableStateFlow(MedicationFormState(loading = medicationId != null))
    val state: StateFlow<MedicationFormState> = _state

    init {
        if (medicationId != null) viewModelScope.launch {
            val m = (repository.list(elderlyId) as? ApiResult.Success)?.data?.firstOrNull { it.medicationId == medicationId }
            _state.update {
                if (m == null) it.copy(loading = false, errorMessage = "This medicine was not found")
                else it.copy(loading = false, name = m.name, dosage = m.dosage, instructions = m.instructions.orEmpty(), times = m.times.map { t -> t.time })
            }
        }
    }

    fun onName(v: String) = _state.update { it.copy(name = v, errors = it.errors - "name") }
    fun onDosage(v: String) = _state.update { it.copy(dosage = v, errors = it.errors - "dosage") }
    fun onInstructions(v: String) = _state.update { it.copy(instructions = v) }

    /** Picture buttons toggle a time; "Other time" adds one. Times stay sorted. */
    fun toggleTime(time: String) = _state.update {
        val times = if (time in it.times) it.times - time else (it.times + time).sorted()
        it.copy(times = times, errors = it.errors - "times")
    }

    fun validated(s: MedicationFormState = _state.value): Map<String, String> = buildMap {
        if (s.name.trim().length < 2) put("name", "Please write the name of the medicine")
        if (s.dosage.isBlank()) put("dosage", "Please write how much to take, e.g. 1 tablet or 500 mg")
        if (s.times.isEmpty()) put("times", "Please choose at least one time")
        if (s.times.size > MAX_TIMES) put("times", "At most $MAX_TIMES times a day")
    }

    fun save() {
        val s = _state.value
        val errors = validated(s)
        if (errors.isNotEmpty()) { _state.update { it.copy(errors = errors, errorMessage = "Please complete the highlighted parts") }; return }
        _state.update { it.copy(saving = true, errorMessage = null) }
        viewModelScope.launch {
            val r = if (medicationId == null) repository.add(elderlyId, s.name, s.dosage, s.instructions, s.times)
                else repository.update(medicationId, s.name, s.dosage, s.instructions, s.times)
            when (r) {
                is ApiResult.Success -> _state.update { it.copy(saving = false, saved = if (medicationId == null) "${r.data.name} was added" else "${r.data.name} was saved") }
                is ApiResult.Failure -> _state.update { it.copy(saving = false, errorMessage = r.error.message, errors = r.error.fieldErrors) }
            }
        }
    }

    companion object {
        const val MAX_TIMES = 6
    }
}

// ================================================================== UC011 chat

data class ContactsState(val isLoading: Boolean = true, val contacts: List<ChatContact> = emptyList(), val errorMessage: String? = null)

class ContactsViewModel(private val repository: ChatRepository, live: Flow<ChatMessage>) : ViewModel() {
    private val _state = MutableStateFlow(ContactsState())
    val state: StateFlow<ContactsState> = _state

    init { viewModelScope.launch { live.collect { load() } } }

    fun load() {
        viewModelScope.launch {
            _state.value = when (val r = repository.contacts()) {
                is ApiResult.Success -> ContactsState(false, r.data)
                is ApiResult.Failure -> _state.value.copy(isLoading = false, errorMessage = r.error.message)
            }
        }
    }
}

data class ChatState(
    val isLoading: Boolean = true,
    val contact: ChatContact? = null,
    val messages: List<ChatMessage> = emptyList(),
    val input: String = "",
    val sending: Boolean = false,
    val errorMessage: String? = null,
    /** The other person has read my messages up to now. */
    val readByOther: Boolean = false,
)

/** One conversation (UC011): history over REST, new messages live over Socket.IO. */
class ChatViewModel(
    private val otherId: Int,
    private val myId: Int,
    private val repository: ChatRepository,
    private val sendLive: suspend (Int, String) -> Result<ChatMessage>?,
    liveMessages: Flow<ChatMessage>,
    liveRead: Flow<Int>,
) : ViewModel() {
    private val _state = MutableStateFlow(ChatState())
    val state: StateFlow<ChatState> = _state

    init {
        load()
        viewModelScope.launch {
            liveMessages.collect { m ->
                val mine = m.senderId == myId && m.receiverId == otherId
                val theirs = m.senderId == otherId && m.receiverId == myId
                if (!mine && !theirs) return@collect
                _state.update { s -> if (s.messages.any { it.messageId == m.messageId }) s else s.copy(messages = s.messages + m, readByOther = s.readByOther && !mine) }
                if (theirs) repository.markRead(otherId)
            }
        }
        viewModelScope.launch { liveRead.collect { reader -> if (reader == otherId) _state.update { it.copy(readByOther = true) } } }
    }

    fun load() {
        viewModelScope.launch {
            when (val r = repository.conversation(otherId)) {
                is ApiResult.Success -> _state.update {
                    it.copy(isLoading = false, contact = r.data.contact, messages = r.data.messages,
                        readByOther = r.data.messages.lastOrNull { m -> m.senderId == myId }?.isRead == true)
                }
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = r.error.message) }
            }
        }
    }

    fun onInput(v: String) = _state.update { it.copy(input = v, errorMessage = null) }

    /** Adds spoken words to what is already written (CR-29 voice typing). */
    fun onSpoken(v: String) = _state.update { it.copy(input = if (it.input.isBlank()) v else "${it.input.trimEnd()} $v", errorMessage = null) }

    fun send(text: String = _state.value.input) {
        val content = text.trim()
        if (content.isEmpty() || _state.value.sending) return
        if (content.length > MAX_LENGTH) { _state.update { it.copy(errorMessage = "A message can have at most $MAX_LENGTH characters") }; return }
        _state.update { it.copy(sending = true, errorMessage = null) }
        viewModelScope.launch {
            // Real time first; if the live connection is down, the same message goes over REST.
            val live = sendLive(otherId, content)
            val result: Result<ChatMessage> = live ?: when (val r = repository.send(otherId, content)) {
                is ApiResult.Success -> Result.success(r.data)
                is ApiResult.Failure -> Result.failure(IllegalStateException(r.error.message))
            }
            result.onSuccess { m ->
                _state.update { s ->
                    val messages = if (s.messages.any { it.messageId == m.messageId }) s.messages else s.messages + m
                    s.copy(sending = false, input = if (text == s.input) "" else s.input, messages = messages, readByOther = false)
                }
            }.onFailure { e -> _state.update { it.copy(sending = false, errorMessage = e.message ?: "Message not sent") } }
        }
    }

    companion object {
        const val MAX_LENGTH = 1000
    }
}

// ================================================================== CR-41 blood pressure and blood sugar

data class HealthState(
    val isLoading: Boolean = true,
    val readings: List<com.eldera.app.data.model.HealthReading> = emptyList(),
    val latest: com.eldera.app.data.model.VitalsLatest = com.eldera.app.data.model.VitalsLatest(),
    val saving: Boolean = false,
    val errors: Map<String, String> = emptyMap(),
    val errorMessage: String? = null,
    val successMessage: String? = null,
    /** Closes the "add" dialog after a successful save. */
    val saved: Int = 0,
)

/** CR-41: readings of the elderly user themselves ([elderlyId] null) or of a relative / the person cared for. */
class HealthViewModel(
    private val elderlyId: Int?,
    private val repository: com.eldera.app.data.repository.HealthRepository,
) : ViewModel() {
    private val _state = MutableStateFlow(HealthState())
    val state: StateFlow<HealthState> = _state

    init { load() }

    fun load() {
        viewModelScope.launch {
            when (val r = repository.readings(elderlyId, 30)) {
                is ApiResult.Success -> _state.update { it.copy(isLoading = false, readings = r.data.readings, latest = r.data.latest) }
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = r.error.message) }
            }
        }
    }

    /** Blood pressure from the two typed numbers. */
    fun addBloodPressure(systolic: String, diastolic: String, note: String?) {
        val errors = buildMap {
            val s = systolic.trim().toIntOrNull(); val d = diastolic.trim().toIntOrNull()
            if (s == null || s !in 50..260) put("systolic", "Top number: 50 to 260")
            if (d == null || d !in 30..160) put("diastolic", "Bottom number: 30 to 160")
            if (s != null && d != null && isEmpty() && s <= d) put("systolic", "The top number must be bigger")
        }
        if (errors.isNotEmpty()) { _state.update { it.copy(errors = errors) }; return }
        save(com.eldera.app.data.model.ReadingBody("blood_pressure", elderlyId, systolic = systolic.trim().toInt(),
            diastolic = diastolic.trim().toInt(), note = note?.trim()?.takeIf { it.isNotEmpty() }))
    }

    fun addBloodSugar(sugar: String, context: String, note: String?) {
        val v = sugar.trim().toIntOrNull()
        if (v == null || v !in 20..600) { _state.update { it.copy(errors = mapOf("sugar" to "Blood sugar: 20 to 600")) }; return }
        save(com.eldera.app.data.model.ReadingBody("blood_sugar", elderlyId, sugar = v, sugarContext = context,
            note = note?.trim()?.takeIf { it.isNotEmpty() }))
    }

    fun clearErrors() = _state.update { it.copy(errors = emptyMap()) }

    private fun save(body: com.eldera.app.data.model.ReadingBody) {
        _state.update { it.copy(saving = true, errors = emptyMap(), errorMessage = null, successMessage = null) }
        viewModelScope.launch {
            when (val r = repository.add(body)) {
                is ApiResult.Success -> { _state.update { it.copy(saving = false, successMessage = r.data.message, saved = it.saved + 1) }; load() }
                is ApiResult.Failure -> _state.update { it.copy(saving = false, errors = r.error.fieldErrors, errorMessage = r.error.message) }
            }
        }
    }

    fun delete(readingId: Int) {
        viewModelScope.launch {
            when (val r = repository.delete(readingId)) {
                is ApiResult.Success -> { _state.update { it.copy(successMessage = r.data) }; load() }
                is ApiResult.Failure -> _state.update { it.copy(errorMessage = r.error.message) }
            }
        }
    }
}
