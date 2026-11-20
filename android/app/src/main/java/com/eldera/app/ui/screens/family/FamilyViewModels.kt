package com.eldera.app.ui.screens.family

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.eldera.app.data.model.FamilyLink
import com.eldera.app.data.model.FamilyOverview
import com.eldera.app.data.model.ServiceRequest
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.repository.AdminRepository
import com.eldera.app.data.repository.FamilyRepository
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

/** Relationship choices for a link request (UC018); "Other" lets the family member type it. */
val RELATIONSHIPS = listOf("Son", "Daughter", "Grandson", "Granddaughter", "Husband", "Wife", "Brother", "Sister")

// ================================================================== UC018 (family) and UC024 (elderly)

data class LinksState(
    val isLoading: Boolean = true,
    val links: List<FamilyLink> = emptyList(),
    // UC018 form (family member only)
    val identifier: String = "",
    val relationship: String? = null,
    val otherRelationship: String = "",
    val errors: Map<String, String> = emptyMap(),
    val sending: Boolean = false,
    val busyLinkId: Int? = null,
    val errorMessage: String? = null,
    val successMessage: String? = null,
) {
    val approved: List<FamilyLink> get() = links.filter { it.isApproved }
    val pending: List<FamilyLink> get() = links.filter { it.isPending }
    /** The relationship that will be sent: a chosen word, or the typed one for "Other". */
    val relationshipText: String get() = if (relationship == OTHER) otherRelationship.trim() else relationship.orEmpty()

    companion object { const val OTHER = "Other" }
}

class LinksViewModel(private val repository: FamilyRepository) : ViewModel() {
    private val _state = MutableStateFlow(LinksState())
    val state: StateFlow<LinksState> = _state

    fun load() {
        viewModelScope.launch {
            when (val r = repository.links()) {
                is ApiResult.Success -> _state.update { it.copy(isLoading = false, links = r.data) }
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = r.error.message) }
            }
        }
    }

    fun onIdentifier(v: String) = _state.update { it.copy(identifier = v, errors = it.errors - "identifier", errorMessage = null) }
    fun onRelationship(v: String) = _state.update { it.copy(relationship = v, errors = it.errors - "relationship") }
    fun onOtherRelationship(v: String) = _state.update { it.copy(otherRelationship = v, errors = it.errors - "relationship") }

    fun validated(s: LinksState = _state.value): Map<String, String> = buildMap {
        if (s.identifier.isBlank()) put("identifier", "Please write your relative's email, phone number or username")
        if (s.relationship == null) put("relationship", "Please choose how you are related")
        else if (s.relationshipText.length < 2) put("relationship", "Please write how you are related")
    }

    /** UC018: send the request; the elderly user has to accept it (UC024). */
    fun send() {
        val s = _state.value
        val errors = validated(s)
        if (errors.isNotEmpty()) { _state.update { it.copy(errors = errors, successMessage = null) }; return }
        _state.update { it.copy(sending = true, errorMessage = null, successMessage = null) }
        viewModelScope.launch {
            when (val r = repository.requestLink(s.identifier, s.relationshipText)) {
                is ApiResult.Success -> {
                    _state.update {
                        it.copy(sending = false, identifier = "", relationship = null, otherRelationship = "",
                            successMessage = "Request sent to ${r.data.link.person.name}. You will be told when they answer.")
                    }
                    load()
                }
                is ApiResult.Failure -> _state.update {
                    it.copy(sending = false, errorMessage = r.error.message, errors = r.error.fieldErrors)
                }
            }
        }
    }

    /** UC024: the elderly user accepts or declines. */
    fun answer(link: FamilyLink, approve: Boolean) = act(link, if (approve) "${link.person.name} can now follow your care" else "Request declined") {
        repository.answer(link.linkId, approve).let { if (it is ApiResult.Success) ApiResult.Success(Unit) else it as ApiResult.Failure }
    }

    fun remove(link: FamilyLink) = act(link, if (link.isPending) "Request withdrawn" else "${link.person.name} was removed") {
        repository.remove(link.linkId).let { if (it is ApiResult.Success) ApiResult.Success(Unit) else it as ApiResult.Failure }
    }

    private fun act(link: FamilyLink, success: String, call: suspend () -> ApiResult<Unit>) {
        _state.update { it.copy(busyLinkId = link.linkId, errorMessage = null, successMessage = null) }
        viewModelScope.launch {
            when (val r = call()) {
                is ApiResult.Success -> { _state.update { it.copy(busyLinkId = null, successMessage = success) }; load() }
                is ApiResult.Failure -> { _state.update { it.copy(busyLinkId = null, errorMessage = r.error.message) }; load() }
            }
        }
    }
}

// ================================================================== UC008 family dashboard

data class DashboardState(val isLoading: Boolean = true, val overview: FamilyOverview? = null, val errorMessage: String? = null)

class FamilyDashboardViewModel(private val elderlyId: Int, private val repository: FamilyRepository) : ViewModel() {
    private val _state = MutableStateFlow(DashboardState())
    val state: StateFlow<DashboardState> = _state

    fun load() {
        viewModelScope.launch {
            _state.value = when (val r = repository.overview(elderlyId)) {
                is ApiResult.Success -> DashboardState(false, r.data)
                is ApiResult.Failure -> _state.value.copy(isLoading = false, errorMessage = r.error.message)
            }
        }
    }
}

// ================================================================== UC020 admin request monitoring

data class AdminRequestsState(
    val isLoading: Boolean = true,
    val requests: List<ServiceRequest> = emptyList(),
    val total: Int = 0,
    val counts: Map<String, Int> = emptyMap(),
    val status: String? = null,
    val requestType: String? = null,
    val search: String = "",
    val errorMessage: String? = null,
)

class AdminRequestsViewModel(private val repository: AdminRepository) : ViewModel() {
    private val _state = MutableStateFlow(AdminRequestsState())
    val state: StateFlow<AdminRequestsState> = _state
    private var searchJob: Job? = null

    fun load() {
        val s = _state.value
        viewModelScope.launch {
            when (val r = repository.requests(s.status, s.requestType, s.search)) {
                is ApiResult.Success -> _state.update { it.copy(isLoading = false, requests = r.data.requests, total = r.data.total, counts = r.data.counts, errorMessage = null) }
                is ApiResult.Failure -> _state.update { it.copy(isLoading = false, errorMessage = r.error.message) }
            }
        }
    }

    /** NF3: filter by status; tapping the chosen status again shows all requests (AF1). */
    fun onStatus(status: String?) { _state.update { it.copy(status = if (it.status == status) null else status) }; load() }
    fun onType(type: String?) { _state.update { it.copy(requestType = if (it.requestType == type) null else type) }; load() }

    /** Waits until the admin stops typing, then searches. */
    fun onSearch(v: String) {
        _state.update { it.copy(search = v) }
        searchJob?.cancel()
        searchJob = viewModelScope.launch { delay(400); load() }
    }
}
