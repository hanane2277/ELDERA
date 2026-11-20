package com.eldera.app.ui.screens.requests

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.eldera.app.data.local.SessionManager
import com.eldera.app.data.model.Recommendation
import com.eldera.app.data.model.ServiceCategory
import com.eldera.app.data.model.ServiceRequest
import com.eldera.app.data.model.User
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.CreateRequestBody
import com.eldera.app.data.repository.RequestRepository
import com.eldera.app.util.GeoPoint
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.time.LocalDate
import java.time.LocalTime
import java.time.ZonedDateTime
import java.time.format.DateTimeFormatter
import java.util.Locale

// ================================================================== UC005 / UC006 new request

/** Ready-made companionship activities with pictures (UC006); "Other" lets the user type one. */
val COMPANION_ACTIVITIES = listOf("Walk together", "Tea and a chat", "Read together", "Play games")

data class NewRequestState(
    val companionship: Boolean = false,
    val category: ServiceCategory? = null,
    val activity: String? = null,
    val otherActivity: String = "",
    val date: LocalDate? = null,
    val time: LocalTime? = null,
    val durationMinutes: Int = 60,
    val address: String = "",
    val location: GeoPoint? = null,
    val locating: Boolean = false,
    val locationMessage: String? = null,
    val description: String = "",
    val errors: Map<String, String> = emptyMap(),
    val isSubmitting: Boolean = false,
    val errorMessage: String? = null,
    val errorCount: Int = 0,
    /** Set after the request was saved: the screen moves on to the recommendations. */
    val createdRequestId: Int? = null,
)

/**
 * UC005 Request Service / UC006 Request Companionship: collects the details, checks them, sends
 * them to the server, which saves the request and calculates the Top-5 caregivers (UC007).
 */
class NewRequestViewModel(
    companionship: Boolean,
    user: User?,
    private val repository: RequestRepository,
    private val locate: suspend () -> GeoPoint?,
    private val now: () -> ZonedDateTime = { ZonedDateTime.now() },
) : ViewModel() {

    private val _state = MutableStateFlow(
        NewRequestState(
            companionship = companionship,
            address = user?.address.orEmpty(),
            location = if (user?.latitude != null && user.longitude != null) GeoPoint(user.latitude, user.longitude) else null,
        ),
    )
    val state: StateFlow<NewRequestState> = _state

    private fun edit(field: String, change: (NewRequestState) -> NewRequestState) =
        _state.update { change(it).copy(errors = it.errors - field, errorMessage = null) }

    fun chooseCategory(c: ServiceCategory) = edit("serviceCategory") { it.copy(category = c) }
    fun chooseActivity(a: String?) = edit("activity") { it.copy(activity = a) }
    fun onOtherActivity(v: String) = edit("activity") { it.copy(otherActivity = v) }
    /** Choosing a day also clears a time that is no longer possible on that day (e.g. 9:00 today at 10:00). */
    fun chooseDate(d: LocalDate) = edit("scheduledAt") {
        it.copy(date = d, time = it.time?.takeIf { t -> isTimeAllowed(d, t) })
    }

    /** A time is possible if it is at least 15 minutes from now (same rule as the server). */
    fun isTimeAllowed(date: LocalDate, time: LocalTime): Boolean =
        !ZonedDateTime.of(date, time, now().zone).isBefore(now().plusMinutes(15))

    /** "In 1 hour" choice for today: one hour from now, rounded up to the next quarter hour. */
    fun soonestTime(): LocalTime {
        val t = now().plusHours(1).toLocalTime().withSecond(0).withNano(0)
        val extra = (15 - t.minute % 15) % 15
        return t.plusMinutes(extra.toLong())
    }

    fun today(): LocalDate = now().toLocalDate()
    fun chooseTime(t: LocalTime) = edit("scheduledAt") { it.copy(time = t) }
    fun chooseDuration(m: Int) = edit("durationMinutes") { it.copy(durationMinutes = m) }
    fun onAddress(v: String) = edit("address") { it.copy(address = v) }
    fun onDescription(v: String) = edit("description") { it.copy(description = v) }

    /** Reads the phone's GPS (permission is asked by the screen first). */
    fun useCurrentLocation() {
        _state.update { it.copy(locating = true, locationMessage = null) }
        viewModelScope.launch {
            val point = locate()
            _state.update {
                if (point != null) it.copy(locating = false, location = point, errors = it.errors - "latitude", locationMessage = "Your current location will be used")
                else it.copy(locating = false, locationMessage = "We could not read your location. Please turn on location and try again.")
            }
        }
    }

    fun locationDenied() = _state.update { it.copy(locationMessage = "Please allow location so a caregiver near you can be found.") }

    private fun activityValue(s: NewRequestState) = if (s.activity == OTHER) s.otherActivity.trim() else s.activity

    /** Client-side checks; mirrors the backend rules (backend/API.md). */
    fun validated(s: NewRequestState = _state.value): Map<String, String> = buildMap {
        if (s.companionship) {
            val a = activityValue(s)
            if (a.isNullOrBlank()) put("activity", "Please choose an activity")
            else if (a.length < 2) put("activity", "Activity must be at least 2 characters")
        } else if (s.category == null) {
            put("serviceCategory", "Please choose a type of service")
        }
        val at = scheduledAt(s)
        when {
            s.date == null || s.time == null -> put("scheduledAt", "Please choose a day and a time")
            at!!.isBefore(now()) -> put("scheduledAt", "That time has already passed. Please choose a later time.")
            at.isBefore(now().plusMinutes(15)) -> put("scheduledAt", "Please choose a time at least 15 minutes from now")
            at.isAfter(now().plusDays(60)) -> put("scheduledAt", "Please choose a date within 60 days")
        }
        if (s.address.trim().length < 3) put("address", "Please enter the address where help is needed")
        if (s.location == null) put("latitude", "Please share your location so we can find caregivers near you")
    }

    private fun scheduledAt(s: NewRequestState): ZonedDateTime? =
        if (s.date != null && s.time != null) ZonedDateTime.of(s.date, s.time, now().zone) else null

    /**
     * CR-29: one sentence that describes the request, read aloud (and shown) before it is sent, so a
     * user who cannot read can still check it, e.g. "Home cleaning, tomorrow, Saturday 21 November, at 9:00 AM, for 1 hour, at 12 Rose Street."
     */
    fun summary(s: NewRequestState = _state.value): String {
        val what = if (s.companionship) "Companionship: ${activityValue(s).orEmpty()}" else s.category?.label.orEmpty()
        val today = now().toLocalDate()
        val day = when (s.date) {
            today -> "today, "
            today.plusDays(1) -> "tomorrow, "
            else -> ""
        } + (s.date?.format(DateTimeFormatter.ofPattern("EEEE d MMMM", Locale.ENGLISH)) ?: "")
        val time = s.time?.format(DateTimeFormatter.ofPattern("h:mm a", Locale.ENGLISH)).orEmpty()
        val long = when {
            s.durationMinutes < 60 -> "${s.durationMinutes} minutes"
            s.durationMinutes == 60 -> "1 hour"
            s.durationMinutes % 60 == 0 -> "${s.durationMinutes / 60} hours"
            else -> "${s.durationMinutes / 60} hours ${s.durationMinutes % 60} minutes"
        }
        return "$what, $day, at $time, for $long, at ${s.address.trim()}."
    }

    fun submit() {
        val s = _state.value
        val errors = validated(s)
        if (errors.isNotEmpty()) {
            _state.update { it.copy(errors = errors, errorMessage = "Please complete the highlighted parts", errorCount = it.errorCount + 1) }
            return
        }
        val body = CreateRequestBody(
            requestType = if (s.companionship) "companionship" else "service",
            serviceCategory = if (s.companionship) null else s.category!!.apiValue,
            activity = if (s.companionship) activityValue(s) else null,
            scheduledAt = scheduledAt(s)!!.toInstant().toString(),
            durationMinutes = s.durationMinutes,
            address = s.address.trim(),
            latitude = s.location!!.latitude,
            longitude = s.location.longitude,
            description = s.description.trim().ifBlank { null },
        )
        _state.update { it.copy(isSubmitting = true, errorMessage = null) }
        viewModelScope.launch {
            when (val r = repository.create(body)) {
                is ApiResult.Success -> _state.update { it.copy(isSubmitting = false, createdRequestId = r.data.request.requestId) }
                is ApiResult.Failure -> _state.update {
                    it.copy(isSubmitting = false, errorMessage = r.error.message, errors = r.error.fieldErrors, errorCount = it.errorCount + 1)
                }
            }
        }
    }

    companion object {
        const val OTHER = "Other"
    }
}

// ================================================================== UC007 recommendations

data class RecommendationsState(
    val isLoading: Boolean = true,
    val recommendations: List<Recommendation> = emptyList(),
    val message: String? = null,
    val errorMessage: String? = null,
    val busy: Boolean = false,
    /** After the elderly user chose a caregiver: move to the request details. */
    val doneRequestId: Int? = null,
)

class RecommendationsViewModel(private val requestId: Int, private val repository: RequestRepository) : ViewModel() {
    private val _state = MutableStateFlow(RecommendationsState())
    val state: StateFlow<RecommendationsState> = _state

    init { load() }

    fun load() {
        _state.update { it.copy(isLoading = true, errorMessage = null) }
        viewModelScope.launch {
            when (val r = repository.recommendations(requestId)) {
                is ApiResult.Success -> _state.update {
                    val open = r.data.recommendations.filter { rec -> rec.offerStatus == "waiting" }
                    it.copy(isLoading = false, recommendations = open, message = if (open.isEmpty()) NO_CAREGIVER else null)
                }
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = r.error.message) }
            }
        }
    }

    fun searchAgain() {
        _state.update { it.copy(isLoading = true, errorMessage = null) }
        viewModelScope.launch {
            when (val r = repository.searchAgain(requestId)) {
                is ApiResult.Success -> _state.update {
                    it.copy(isLoading = false, recommendations = r.data.recommendations, message = if (r.data.recommendations.isEmpty()) r.data.message else null)
                }
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = r.error.message) }
            }
        }
    }

    fun choose(caregiverId: Int) {
        _state.update { it.copy(busy = true, errorMessage = null) }
        viewModelScope.launch {
            when (val r = repository.select(requestId, caregiverId)) {
                is ApiResult.Success -> _state.update { it.copy(busy = false, doneRequestId = requestId) }
                is ApiResult.Failure -> { _state.update { it.copy(busy = false, errorMessage = r.error.message) }; load() }
            }
        }
    }

    fun cancelRequest() {
        _state.update { it.copy(busy = true) }
        viewModelScope.launch {
            when (val r = repository.cancel(requestId)) {
                is ApiResult.Success -> _state.update { it.copy(busy = false, doneRequestId = requestId) }
                is ApiResult.Failure -> _state.update { it.copy(busy = false, errorMessage = r.error.message) }
            }
        }
    }

    companion object {
        const val NO_CAREGIVER = "No caregivers are available near you at that time. Please try again later or choose another time."
    }
}

// ================================================================== lists (UC012 / UC009 / UC021)

enum class RequestListMode { MY_REQUESTS, OFFERS, SCHEDULE }

data class RequestListState(
    val isLoading: Boolean = true,
    val items: List<ServiceRequest> = emptyList(),
    val errorMessage: String? = null,
)

class RequestListViewModel(private val mode: RequestListMode, private val repository: RequestRepository) : ViewModel() {
    private val _state = MutableStateFlow(RequestListState())
    val state: StateFlow<RequestListState> = _state

    fun load() {
        _state.update { it.copy(isLoading = it.items.isEmpty(), errorMessage = null) }
        viewModelScope.launch {
            val r = if (mode == RequestListMode.OFFERS) repository.offers() else repository.mine()
            when (r) {
                is ApiResult.Success -> _state.update { it.copy(isLoading = false, items = r.data) }
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = r.error.message) }
            }
        }
    }
}

// ================================================================== details + actions

data class RequestDetailState(
    val isLoading: Boolean = true,
    val request: ServiceRequest? = null,
    val errorMessage: String? = null,
    val successMessage: String? = null,
    val busy: Boolean = false,
    /** The caregiver declined, or the request disappeared: go back to the list. */
    val closed: Boolean = false,
)

/** UC012 details; UC013 cancel and UC022 rate (elderly); UC009 accept/decline and UC021 start/complete (caregiver). */
class RequestDetailViewModel(private val requestId: Int, private val repository: RequestRepository) : ViewModel() {
    private val _state = MutableStateFlow(RequestDetailState())
    val state: StateFlow<RequestDetailState> = _state

    fun load() {
        _state.update { it.copy(isLoading = it.request == null, errorMessage = null) }
        viewModelScope.launch {
            when (val r = repository.get(requestId)) {
                is ApiResult.Success -> _state.update { it.copy(isLoading = false, request = r.data) }
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = r.error.message) }
            }
        }
    }

    private fun act(success: String, call: suspend () -> ApiResult<ServiceRequest>) {
        _state.update { it.copy(busy = true, errorMessage = null, successMessage = null) }
        viewModelScope.launch {
            when (val r = call()) {
                is ApiResult.Success -> _state.update { it.copy(busy = false, request = r.data, successMessage = success) }
                is ApiResult.Failure -> { _state.update { it.copy(busy = false, errorMessage = r.error.message) }; load() }
            }
        }
    }

    fun cancel() = act("Your request was cancelled") { repository.cancel(requestId) }
    fun rate(stars: Int, comment: String?) = act("Thank you for your rating") { repository.rate(requestId, stars, comment) }
    fun accept() = act("You accepted the request. The elderly user has been told.") { repository.accept(requestId) }
    fun start() = act("Service started") { repository.start(requestId) }
    fun complete() = act("Service completed. Thank you!") { repository.complete(requestId) }

    fun decline() {
        _state.update { it.copy(busy = true, errorMessage = null) }
        viewModelScope.launch {
            when (val r = repository.decline(requestId)) {
                is ApiResult.Success -> _state.update { it.copy(busy = false, closed = true) }
                is ApiResult.Failure -> _state.update { it.copy(busy = false, errorMessage = r.error.message) }
            }
        }
    }
}

// ================================================================== caregiver availability

data class AvailabilityState(val busy: Boolean = false, val errorMessage: String? = null, val successMessage: String? = null)

/** Caregiver "Availability" switch; turning it on also sends the phone's position (CR-04 filter, CR-05). */
class AvailabilityViewModel(
    session: SessionManager,
    private val repository: RequestRepository,
    private val locate: suspend () -> GeoPoint?,
) : ViewModel() {
    val user: StateFlow<User?> = session.currentUser
    private val _state = MutableStateFlow(AvailabilityState())
    val state: StateFlow<AvailabilityState> = _state

    fun set(available: Boolean) {
        _state.update { it.copy(busy = true, errorMessage = null, successMessage = null) }
        viewModelScope.launch {
            val point = if (available) locate() else null
            if (available && point == null && user.value?.latitude == null) {
                _state.update { it.copy(busy = false, errorMessage = "We could not read your location. Please turn on location and try again.") }
                return@launch
            }
            when (val r = repository.setAvailability(available, point?.latitude, point?.longitude)) {
                is ApiResult.Success -> _state.update {
                    it.copy(busy = false, successMessage = if (available) "You are available. Elderly users near you can now choose you." else "You are not available. You will not get new requests.")
                }
                is ApiResult.Failure -> _state.update { it.copy(busy = false, errorMessage = r.error.message) }
            }
        }
    }

    fun locationDenied() = _state.update { it.copy(errorMessage = "Please allow location so elderly users near you can find you.") }
}
