package com.eldera.app.ui.screens.requests

import com.eldera.app.data.model.ServiceCategory
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.testutil.FakeRequestRepository
import com.eldera.app.testutil.MainDispatcherRule
import com.eldera.app.testutil.sampleRequest
import com.eldera.app.testutil.sampleUser
import com.eldera.app.util.GeoPoint
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import java.time.Instant
import java.time.LocalDate
import java.time.LocalTime
import java.time.ZoneId
import java.time.ZonedDateTime

/** Sprint 2 ViewModels: UC005/UC006 form, UC007 choice, UC009/UC013/UC021/UC022 actions, availability. */
class RequestViewModelsTest {
    @get:Rule val mainRule = MainDispatcherRule()

    private val repo = FakeRequestRepository()
    private val zone = ZoneId.of("Asia/Baghdad")
    private val now = ZonedDateTime.of(2026, 11, 20, 10, 0, 0, 0, zone)
    private val here = GeoPoint(35.5617, 45.4329)

    private fun formVm(companionship: Boolean = false, gps: GeoPoint? = here) =
        NewRequestViewModel(companionship, sampleUser().copy(address = "12 Rose Street"), repo, { gps }, { now })

    private fun NewRequestViewModel.fillValid() {
        chooseCategory(ServiceCategory.HOME_CLEANING)
        chooseDate(LocalDate.of(2026, 11, 21)); chooseTime(LocalTime.of(9, 0))
        useCurrentLocation()
    }

    @Test fun `UC005 empty form shows what is missing and does not call the server`() {
        val vm = formVm()
        vm.onAddress("")
        vm.submit()
        val e = vm.state.value.errors
        assertEquals("Please choose a type of service", e["serviceCategory"])
        assertEquals("Please choose a day and a time", e["scheduledAt"])
        assertEquals("Please enter the address where help is needed", e["address"])
        assertEquals("Please share your location so we can find caregivers near you", e["latitude"])
        assertTrue(repo.calls.isEmpty())
    }

    @Test fun `UC005 valid form sends the request in UTC with the GPS position`() {
        val vm = formVm()
        vm.fillValid()
        vm.chooseDuration(120)
        vm.onDescription("  Kitchen please  ")
        vm.submit()
        val body = repo.lastCreate!!
        assertEquals("service", body.requestType)
        assertEquals("home_cleaning", body.serviceCategory)
        assertEquals(Instant.parse("2026-11-21T06:00:00Z").toString(), body.scheduledAt) // 09:00 Baghdad = 06:00 UTC
        assertEquals(120, body.durationMinutes)
        assertEquals(35.5617, body.latitude, 0.0)
        assertEquals("Kitchen please", body.description)
        assertEquals(5, vm.state.value.createdRequestId)
    }

    @Test fun `a time less than 15 minutes from now is refused (BVA)`() {
        val vm = formVm()
        vm.fillValid()
        vm.chooseDate(now.toLocalDate()); vm.chooseTime(LocalTime.of(10, 14))
        assertEquals("Please choose a time at least 15 minutes from now", vm.validated()["scheduledAt"])
        vm.chooseTime(LocalTime.of(10, 15))
        assertNull(vm.validated()["scheduledAt"])
    }

    @Test fun `Today - a time that has passed is cleared and explained, In 1 hour is rounded to a quarter`() {
        val vm = formVm()
        vm.chooseTime(LocalTime.of(9, 0))            // 09:00, but it is already 10:00
        vm.chooseDate(now.toLocalDate())             // choosing Today removes the impossible time
        assertNull(vm.state.value.time)
        assertFalse(vm.isTimeAllowed(now.toLocalDate(), LocalTime.of(9, 0)))
        assertTrue(vm.isTimeAllowed(now.toLocalDate(), LocalTime.of(12, 0)))
        assertEquals(LocalTime.of(11, 0), vm.soonestTime())  // 10:00 + 1 h
        vm.chooseTime(LocalTime.of(9, 30))
        assertEquals("That time has already passed. Please choose a later time.", vm.validated()["scheduledAt"])
    }

    @Test fun `UC006 companionship needs an activity, Something else uses the typed text`() {
        val vm = formVm(companionship = true)
        vm.chooseDate(LocalDate.of(2026, 11, 21)); vm.chooseTime(LocalTime.of(15, 0)); vm.useCurrentLocation()
        assertEquals("Please choose an activity", vm.validated()["activity"])
        vm.chooseActivity(NewRequestViewModel.OTHER); vm.onOtherActivity("Go to the market")
        vm.submit()
        assertEquals("companionship", repo.lastCreate!!.requestType)
        assertEquals("Go to the market", repo.lastCreate!!.activity)
        assertNull(repo.lastCreate!!.serviceCategory)
    }

    @Test fun `no GPS gives a clear message instead of a location`() {
        val vm = formVm(gps = null)
        vm.useCurrentLocation()
        assertNull(vm.state.value.location)
        assertTrue(vm.state.value.locationMessage!!.contains("turn on location"))
    }

    @Test fun `server field errors are shown under the fields`() {
        repo.createResult = repo.fail("VALIDATION_ERROR", "Please choose a time at least 15 minutes from now", 400,
            mapOf("scheduledAt" to "Please choose a time at least 15 minutes from now"))
        val vm = formVm(); vm.fillValid(); vm.submit()
        assertEquals("Please choose a time at least 15 minutes from now", vm.state.value.errors["scheduledAt"])
        assertNull(vm.state.value.createdRequestId)
    }

    @Test fun `UC007 only caregivers who have not answered yet are offered, choosing one sends it`() {
        val vm = RecommendationsViewModel(5, repo)
        assertEquals(listOf(10, 11), vm.state.value.recommendations.map { it.caregiverId })
        vm.choose(11)
        assertEquals(5 to 11, repo.lastSelected)
        assertEquals(5, vm.state.value.doneRequestId)
    }

    @Test fun `UC007 AF1 no caregivers gives the no-caregiver message`() {
        repo.recommendationsResult = ApiResult.Success(com.eldera.app.data.repository.RecommendationList(emptyList(), null))
        val vm = RecommendationsViewModel(5, repo)
        assertEquals(RecommendationsViewModel.NO_CAREGIVER, vm.state.value.message)
    }

    @Test fun `caregiver decline closes the details screen, accept shows a success message`() {
        repo.requestResult = ApiResult.Success(sampleRequest(status = "assigned"))
        val vm = RequestDetailViewModel(5, repo)
        vm.accept()
        assertEquals("assigned", vm.state.value.request!!.status)
        assertTrue(vm.state.value.successMessage!!.startsWith("You accepted"))
        vm.decline()
        assertTrue(vm.state.value.closed)
    }

    @Test fun `UC022 rating passes stars and comment`() {
        val vm = RequestDetailViewModel(5, repo)
        vm.rate(4, "Very kind")
        assertEquals(Triple(5, 4, "Very kind"), repo.lastRating)
    }

    @Test fun `CR-29 the request is read back as one sentence`() {
        val vm = formVm()
        vm.fillValid()
        assertEquals("Home cleaning, tomorrow, Saturday 21 November, at 9:00 AM, for 1 hour, at 12 Rose Street.", vm.summary())
        val c = formVm(companionship = true)
        c.chooseActivity("Walk together"); c.chooseDate(LocalDate.of(2026, 11, 25)); c.chooseTime(LocalTime.of(15, 0)); c.chooseDuration(120)
        assertEquals("Companionship: Walk together, Wednesday 25 November, at 3:00 PM, for 2 hours, at 12 Rose Street.", c.summary())
    }

    @Test fun `CR-29 caregiver card and spoken notes`() {
        val text = describe(com.eldera.app.testutil.sampleRecommendation(4, 1).copy(name = "Shilan Rauf", ratingAvg = 4.9, experienceYears = 12, distanceKm = 0.67))
        assertEquals("Best match. Shilan Rauf. 0.7 kilometres away. Rating 4.9 out of 5 stars. 12 years of experience.", text)
        assertEquals("Please bring gloves", com.eldera.app.util.appendSpoken("", "please bring gloves"))
        assertEquals("I use a wheelchair. Please be early", com.eldera.app.util.appendSpoken("I use a wheelchair. ", "please be early"))
    }

    @Test fun `request status helpers (CR-01, CR-03)`() {
        val pending = sampleRequest(status = "pending")
        assertTrue(pending.statusEnum.cancellable)
        assertFalse(sampleRequest(status = "in_progress").statusEnum.cancellable)
        assertEquals("Home cleaning", pending.title)
        assertEquals("Companionship: Walk together", sampleRequest(type = "companionship").title)
        assertEquals("1 hour", formatDuration(60))
        assertEquals("2 h 30 min", formatDuration(150))
    }
}
