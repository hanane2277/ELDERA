package com.eldera.app.ui.screens.family

import com.eldera.app.data.model.FamilyLink
import com.eldera.app.data.model.FamilyOverview
import com.eldera.app.data.model.LinkPerson
import com.eldera.app.data.model.MonitoredElderly
import com.eldera.app.data.model.User
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.AppError
import com.eldera.app.data.remote.LinkResponse
import com.eldera.app.data.remote.UpdateProfileRequest
import com.eldera.app.data.model.UserPage
import com.eldera.app.data.repository.AdminRepository
import com.eldera.app.data.repository.FamilyRepository
import com.eldera.app.data.repository.RequestPage
import com.eldera.app.testutil.MainDispatcherRule
import com.eldera.app.testutil.sampleRequest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test

private fun link(id: Int, status: String, name: String = "Zahra Ahmed", relationship: String = "Daughter") =
    FamilyLink(id, status, relationship, person = LinkPerson(10 + id, name))

private class FakeFamilyRepository : FamilyRepository {
    var links = mutableListOf(link(1, "pending"), link(2, "approved", "Karim Aziz", "Son"))
    var lastRequest: Pair<String, String>? = null
    var requestResult: ApiResult<LinkResponse>? = null
    var answered: Pair<Int, Boolean>? = null
    var removed: Int? = null

    override suspend fun requestLink(identifier: String, relationship: String): ApiResult<LinkResponse> {
        lastRequest = identifier to relationship
        return requestResult ?: ApiResult.Success(LinkResponse(link(3, "pending", "Amina Saleh", relationship)))
    }
    override suspend fun links() = ApiResult.Success(links.toList())
    override suspend fun answer(linkId: Int, approve: Boolean): ApiResult<LinkResponse> {
        answered = linkId to approve
        val l = links.first { it.linkId == linkId }.copy(status = if (approve) "approved" else "rejected")
        links = links.map { if (it.linkId == linkId) l else it }.toMutableList()
        return ApiResult.Success(LinkResponse(l))
    }
    override suspend fun remove(linkId: Int): ApiResult<String> { removed = linkId; links.removeAll { it.linkId == linkId }; return ApiResult.Success("Link removed") }
    override suspend fun overview(elderlyId: Int) =
        if (elderlyId == 99) ApiResult.Failure(AppError("NOT_FOUND", "You are not linked to this elderly user", 404))
        else ApiResult.Success(FamilyOverview(MonitoredElderly(elderlyId, "Zahra Ahmed")))
}

private class FakeAdminRepository : AdminRepository {
    val calls = mutableListOf<Triple<String?, String?, String?>>()
    override suspend fun requests(status: String?, requestType: String?, search: String?, page: Int): ApiResult<RequestPage> {
        calls += Triple(status, requestType, search)
        return ApiResult.Success(RequestPage(listOf(sampleRequest(status = status ?: "pending")), 1, mapOf("pending" to 1, "assigned" to 2)))
    }
    override suspend fun listUsers(userType: String?, search: String?, page: Int): ApiResult<UserPage> = error("not used")
    override suspend fun getUser(userId: Int): ApiResult<User> = error("not used")
    override suspend fun updateUser(userId: Int, request: UpdateProfileRequest): ApiResult<User> = error("not used")
    override suspend fun setActive(userId: Int, active: Boolean): ApiResult<User> = error("not used")
    override suspend fun pendingCaregivers(): ApiResult<List<User>> = error("not used")
    override suspend fun decideCaregiver(userId: Int, approve: Boolean, reason: String?): ApiResult<User> = error("not used")
}

/** Sprint 4 ViewModels: UC018 link request, UC024 answer, UC008 dashboard, UC020 admin monitoring. */
class FamilyViewModelsTest {
    @get:Rule val mainRule = MainDispatcherRule()

    @Test fun `UC018 empty form shows what is missing and sends nothing`() {
        val repo = FakeFamilyRepository()
        val vm = LinksViewModel(repo)
        vm.send()
        assertEquals(setOf("identifier", "relationship"), vm.state.value.errors.keys)
        assertNull(repo.lastRequest)
    }

    @Test fun `UC018 chosen or typed relationship is sent, form is cleared, success message`() {
        val repo = FakeFamilyRepository()
        val vm = LinksViewModel(repo)
        vm.onIdentifier(" zahra.a "); vm.onRelationship(LinksState.OTHER); vm.send()
        assertEquals("Please write how you are related", vm.state.value.errors["relationship"])
        vm.onOtherRelationship("Nephew"); vm.send()
        assertEquals(" zahra.a " to "Nephew", repo.lastRequest)
        assertEquals("Request sent to Amina Saleh. You will be told when they answer.", vm.state.value.successMessage)
        assertEquals("", vm.state.value.identifier)
        assertNull(vm.state.value.relationship)
    }

    @Test fun `UC018 EF1 and AF1 server answers are shown`() {
        val repo = FakeFamilyRepository().apply {
            requestResult = ApiResult.Failure(AppError("ALREADY_LINKED", "You are already linked to Zahra Ahmed", 409))
        }
        val vm = LinksViewModel(repo)
        vm.onIdentifier("zahra.a"); vm.onRelationship("Daughter"); vm.send()
        assertEquals("You are already linked to Zahra Ahmed", vm.state.value.errorMessage)
        assertEquals("zahra.a", vm.state.value.identifier) // kept, so it can be corrected
    }

    @Test fun `UC024 accept moves the request to the family list, remove takes it away`() {
        val repo = FakeFamilyRepository()
        val vm = LinksViewModel(repo)
        vm.load()
        assertEquals(1, vm.state.value.pending.size)
        vm.answer(vm.state.value.pending.first(), approve = true)
        assertEquals(1 to true, repo.answered)
        assertEquals("Zahra Ahmed can now follow your care", vm.state.value.successMessage)
        assertTrue(vm.state.value.pending.isEmpty())
        assertEquals(2, vm.state.value.approved.size)
        vm.remove(vm.state.value.approved.first { it.linkId == 2 })
        assertEquals(2, repo.removed)
        assertEquals("Karim Aziz was removed", vm.state.value.successMessage)
    }

    @Test fun `UC008 dashboard loads, not linked gives the server message`() {
        val ok = FamilyDashboardViewModel(5, FakeFamilyRepository()).apply { load() }
        assertEquals("Zahra Ahmed", ok.state.value.overview?.elderly?.name)
        val no = FamilyDashboardViewModel(99, FakeFamilyRepository()).apply { load() }
        assertEquals("You are not linked to this elderly user", no.state.value.errorMessage)
    }

    @Test fun `UC020 status filter, tapping it again shows all (AF1), counts and type filter`() {
        val repo = FakeAdminRepository()
        val vm = AdminRequestsViewModel(repo)
        vm.load()
        vm.onStatus("assigned")
        assertEquals("assigned", vm.state.value.status)
        assertEquals(mapOf("pending" to 1, "assigned" to 2), vm.state.value.counts)
        vm.onStatus("assigned")
        assertNull(vm.state.value.status)
        vm.onType("companionship")
        assertEquals(listOf<Triple<String?, String?, String?>>(Triple(null, null, ""), Triple("assigned", null, ""), Triple(null, null, ""), Triple(null, "companionship", "")), repo.calls)
    }
}
