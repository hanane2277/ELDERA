package com.eldera.app.ui.screens.care

import com.eldera.app.data.model.DoseLog
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.AppError
import com.eldera.app.reminders.doseInstantToday
import com.eldera.app.reminders.nextOccurrence
import com.eldera.app.testutil.FakeChatRepository
import com.eldera.app.testutil.FakeMedicationRepository
import com.eldera.app.testutil.FakeSosRepository
import com.eldera.app.testutil.MainDispatcherRule
import com.eldera.app.testutil.message
import com.eldera.app.testutil.sampleAlert
import com.eldera.app.testutil.sampleMedication
import com.eldera.app.util.GeoPoint
import kotlinx.coroutines.flow.MutableSharedFlow
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import java.time.LocalTime
import java.time.ZoneId
import java.time.ZonedDateTime

/** Sprint 3 ViewModels: UC003 SOS, UC023/UC004 medicines and reminders, UC011 chat. */
class CareViewModelsTest {
    @get:Rule val mainRule = MainDispatcherRule()

    // ------------------------------------------------------------------ SOS
    @Test fun `UC003 SOS sends the GPS position once and shows who was told`() {
        val repo = FakeSosRepository()
        val vm = SosViewModel(repo)
        vm.raise(GeoPoint(35.56, 45.43))
        vm.raise(GeoPoint(35.56, 45.43)) // screen rebuilt (e.g. phone turned): no second alert
        assertEquals(1, repo.raised)
        assertEquals(35.56 to 45.43, repo.lastLocation)
        val s = vm.state.value
        assertEquals(SosPhase.ACTIVE, s.phase)
        assertEquals("Sara Ahmed", s.recipients.single().name)
        assertFalse(s.nobodyTold)
    }

    @Test fun `UC003 without GPS and nobody to tell, the call-now warning is shown`() {
        val repo = FakeSosRepository().apply {
            raiseResult = ApiResult.Success(com.eldera.app.data.remote.SosResponse(sampleAlert(), emptyList(), message = SosViewModel.NOBODY))
        }
        val vm = SosViewModel(repo)
        vm.raise(null)
        assertEquals(null to null, repo.lastLocation)
        assertTrue(vm.state.value.nobodyTold)
    }

    @Test fun `UC003 a failed alert can be sent again, AF2 cancel`() {
        val repo = FakeSosRepository().apply { raiseResult = ApiResult.Failure(AppError.network) }
        val vm = SosViewModel(repo)
        vm.raise(null)
        assertEquals(SosPhase.READY, vm.state.value.phase) // back on the hold screen to try again
        assertEquals(AppError.network.message, vm.state.value.errorMessage)
        repo.raiseResult = FakeSosRepository().raiseResult
        vm.raise(null)
        assertEquals(2, repo.raised)
        vm.cancel()
        assertEquals(SosPhase.CANCELLED, vm.state.value.phase)
    }

    @Test fun `CR-36 hold screen shows who would be told, nothing is sent until the hold ends`() {
        val repo = FakeSosRepository()
        val vm = SosViewModel(repo)
        vm.prepare()
        assertEquals(SosPhase.READY, vm.state.value.phase)
        assertEquals("Sara Ahmed", vm.state.value.preview.single().name)
        assertEquals("12 Rose Street", vm.state.value.place) // home address until the phone finds a street
        assertFalse(vm.state.value.liveLocation)
        vm.onLocation(GeoPoint(35.56, 45.43), "5 Salim Street")
        assertTrue(vm.state.value.liveLocation)
        assertEquals(0, repo.raised)
        vm.raise() // the 3-second hold finished
        assertEquals(35.56 to 45.43, repo.lastLocation)
        assertEquals("5 Salim Street", repo.lastAddress)
        assertEquals(SosPhase.ACTIVE, vm.state.value.phase)
    }

    @Test fun `CR-40 no internet - the alert goes out as a text message, other errors do not`() {
        val repo = FakeSosRepository().apply { raiseResult = ApiResult.Failure(AppError.network) }
        var texted: Pair<GeoPoint?, String?>? = null
        val vm = SosViewModel(repo) { loc, place -> texted = loc to place; com.eldera.app.util.SmsOutcome(true, "07709998888", "John") }
        vm.prepare()
        vm.onLocation(GeoPoint(35.56, 45.43), "5 Salim Street")
        vm.raise()
        assertEquals(SosPhase.OFFLINE, vm.state.value.phase)
        assertEquals(GeoPoint(35.56, 45.43) to "5 Salim Street", texted)
        assertEquals("John", vm.state.value.sms?.contactName)
        // "Try again with internet" works once the server answers again.
        repo.raiseResult = FakeSosRepository().raiseResult
        vm.raise()
        assertEquals(SosPhase.ACTIVE, vm.state.value.phase)

        val server = FakeSosRepository().apply { raiseResult = ApiResult.Failure(AppError.unknown(500)) }
        var called = false
        val vm2 = SosViewModel(server) { _, _ -> called = true; com.eldera.app.util.SmsOutcome(true) }
        vm2.raise(null)
        assertEquals(SosPhase.READY, vm2.state.value.phase) // the server answered with an error: no SMS
        assertFalse(called)
    }

    @Test fun `CR-40 the emergency text has the name, the place and a map link`() {
        val text = com.eldera.app.util.EmergencySms.message("Zahra Ahmed", GeoPoint(35.561712, 45.432911), "5 Salim Street")
        assertEquals("EMERGENCY (ELDERA): Zahra Ahmed needs help now. Place: 5 Salim Street. " +
            "Map: https://maps.google.com/?q=35.56171,45.43291 Please call or go there. (Sent by SMS: no internet.)", text)
        assertTrue(text.length <= 2 * 153) // at most two SMS
        assertEquals("EMERGENCY (ELDERA): Zahra Ahmed needs help now. Please call or go there. (Sent by SMS: no internet.)",
            com.eldera.app.util.EmergencySms.message("Zahra Ahmed", null, null))
    }

    @Test fun `CR-41 health form - BVA on the numbers, top bigger than bottom, then saved`() {
        val sent = mutableListOf<com.eldera.app.data.model.ReadingBody>()
        val repo = object : com.eldera.app.data.repository.HealthRepository {
            override suspend fun readings(elderlyId: Int?, days: Int) = ApiResult.Success(com.eldera.app.data.model.ReadingsResponse())
            override suspend fun add(body: com.eldera.app.data.model.ReadingBody): ApiResult<com.eldera.app.data.model.ReadingSaved> {
                sent += body
                return ApiResult.Success(com.eldera.app.data.model.ReadingSaved("Saved.",
                    com.eldera.app.data.model.HealthReading(1, 1, body.type, body.systolic, body.diastolic, body.sugar, body.sugarContext, "normal")))
            }
            override suspend fun delete(readingId: Int) = ApiResult.Success("Reading removed")
        }
        val vm = HealthViewModel(null, repo)
        vm.addBloodPressure("49", "30", null)
        assertEquals("Top number: 50 to 260", vm.state.value.errors["systolic"])
        vm.addBloodPressure("80", "90", null)
        assertEquals("The top number must be bigger", vm.state.value.errors["systolic"])
        vm.addBloodSugar("601", "fasting", null)
        assertEquals("Blood sugar: 20 to 600", vm.state.value.errors["sugar"])
        assertTrue(sent.isEmpty())
        vm.addBloodPressure("50", "30", "  ")
        vm.addBloodSugar("600", "after_meal", " after lunch ")
        assertEquals(listOf(50 to 30, null to null), sent.map { it.systolic to it.diastolic })
        assertEquals("after lunch", sent[1].note)
        assertEquals(null, sent[0].note)
        assertEquals(2, vm.state.value.saved)
    }

    @Test fun `helper marks the alert as handled`() {
        val vm = SosAlertViewModel(7, FakeSosRepository())
        vm.load(); vm.resolve()
        assertEquals("resolved", vm.state.value.alert?.status)
        assertEquals("Shilan Rauf", vm.state.value.alert?.resolvedBy)
    }

    // ------------------------------------------------------------------ medicines
    @Test fun `UC023 form - empty form shows what is missing and does not save`() {
        val repo = FakeMedicationRepository()
        val vm = MedicationFormViewModel(null, null, repo)
        vm.save()
        val e = vm.state.value.errors
        assertEquals(setOf("name", "dosage", "times"), e.keys)
        assertNull(repo.lastAdd)
    }

    @Test fun `UC023 form - picture times toggle and stay sorted, other time is added, save sends them`() {
        val repo = FakeMedicationRepository()
        val vm = MedicationFormViewModel(null, 42, repo)
        vm.onName("Aspirin"); vm.onDosage("100 mg")
        vm.toggleTime("21:00"); vm.toggleTime("08:00"); vm.toggleTime("14:30"); vm.toggleTime("21:00")
        assertEquals(listOf("08:00", "14:30"), vm.state.value.times)
        vm.save()
        assertEquals(listOf(42, "Aspirin", "100 mg", "", listOf("08:00", "14:30")), repo.lastAdd)
        assertEquals("Aspirin was added", vm.state.value.saved)
    }

    @Test fun `UC023 form - editing loads the medicine and BVA 6 times allowed, 7 refused`() {
        val repo = FakeMedicationRepository()
        val vm = MedicationFormViewModel(3, null, repo)
        assertEquals("Metformin", vm.state.value.name)
        assertEquals(listOf("08:00", "20:00"), vm.state.value.times)
        listOf("06:00", "10:00", "12:00", "14:00").forEach(vm::toggleTime)
        assertTrue(vm.validated().isEmpty()) // 6 times
        vm.toggleTime("16:00")
        assertEquals("At most 6 times a day", vm.validated()["times"])
    }

    @Test fun `UC004 today list - taken, missed, due now and later, in time order`() {
        val med = sampleMedication(times = listOf(31 to "08:00", 32 to "13:00", 33 to "20:00", 34 to "11:00", 35 to "09:30"))
        val history = listOf(
            DoseLog(scheduleId = 31, scheduledFor = doseInstantToday("08:00").toString(), status = "taken"),
            DoseLog(scheduleId = 34, scheduledFor = doseInstantToday("11:00").toString(), status = "missed"),
        )
        val today = MedicationListViewModel.todayDoses(listOf(med), history, now = LocalTime.of(13, 30))
        assertEquals(listOf("08:00", "09:30", "11:00", "13:00", "20:00"), today.map { it.time })
        // 09:30 never answered and long past (added later that day) -> "Earlier"; 13:00 is still ringing (BVA: 30 min) -> "Now"
        assertEquals(listOf(DoseStatus.TAKEN, DoseStatus.EARLIER, DoseStatus.MISSED, DoseStatus.NOW, DoseStatus.LATER), today.map { it.status })
    }

    @Test fun `CR-35 dashboard shows the dose ringing now, else the next one, else nothing`() {
        val med = sampleMedication(times = listOf(31 to "08:00", 32 to "13:00", 33 to "20:00"))
        val at = { h: Int, m: Int -> MedicationListViewModel.todayDoses(listOf(med), emptyList(), now = LocalTime.of(h, m)) }
        assertEquals("13:00", HomeLiveViewModel.nextDose(at(13, 10))?.time) // still ringing
        assertEquals("20:00", HomeLiveViewModel.nextDose(at(14, 0))?.time)
        assertNull(HomeLiveViewModel.nextDose(at(21, 0)))
    }

    @Test fun `CR-35 mood is shown at once and saved, a failure puts the old answer back`() {
        val repo = object : com.eldera.app.data.repository.MoodRepository {
            var result: ApiResult<com.eldera.app.data.model.MoodSaveResponse> =
                ApiResult.Success(com.eldera.app.data.model.MoodSaveResponse("Thank you."))
            val saved = mutableListOf<Pair<String, String>>()
            override suspend fun today(date: String) = ApiResult.Success(com.eldera.app.data.model.MoodCheckin("okay", date))
            override suspend fun save(mood: String, date: String) = result.also { saved += mood to date }
        }
        val vm = MoodViewModel(repo) { "2026-11-21" }
        assertEquals("okay", vm.state.value.mood)
        vm.pick("good")
        assertEquals("good" to "2026-11-21", repo.saved.single())
        assertEquals("good", vm.state.value.mood)
        assertEquals("Thank you.", vm.state.value.message)
        repo.result = ApiResult.Failure(AppError.network)
        vm.pick("not_well")
        assertEquals("good", vm.state.value.mood)
        assertEquals(AppError.network.message, vm.state.value.message)
    }

    @Test fun `elderly list sets the phone reminders, delete reloads`() {
        val repo = FakeMedicationRepository()
        var scheduled = emptyList<Int>()
        val vm = MedicationListViewModel(null, repo) { list -> scheduled = list.flatMap { m -> m.times.map { it.scheduleId } } }
        vm.load()
        assertEquals(listOf(31, 32), scheduled)
        vm.delete(repo.medicines.first())
        assertEquals(3, repo.deleted)
        assertEquals("Metformin was removed", vm.state.value.successMessage)
        assertEquals(emptyList<Int>(), scheduled)
    }

    @Test fun `CR-07 next reminder is today if the time is still to come, otherwise tomorrow`() {
        val zone = ZoneId.of("Asia/Baghdad")
        val now = ZonedDateTime.of(2026, 11, 20, 10, 0, 0, 0, zone)
        assertEquals(ZonedDateTime.of(2026, 11, 20, 20, 0, 0, 0, zone), nextOccurrence("20:00", now))
        assertEquals(ZonedDateTime.of(2026, 11, 21, 8, 0, 0, 0, zone), nextOccurrence("08:00", now))
        assertEquals(ZonedDateTime.of(2026, 11, 21, 10, 0, 0, 0, zone), nextOccurrence("10:00", now)) // exactly now -> tomorrow
    }

    // ------------------------------------------------------------------ chat
    private fun chatVm(repo: FakeChatRepository, live: MutableSharedFlow<com.eldera.app.data.model.ChatMessage>, sendLive: suspend (Int, String) -> Result<com.eldera.app.data.model.ChatMessage>?) =
        ChatViewModel(5, 1, repo, sendLive, live, MutableSharedFlow())

    @Test fun `UC011 sends in real time, when not connected the message goes over REST`() {
        val repo = FakeChatRepository()
        val live = MutableSharedFlow<com.eldera.app.data.model.ChatMessage>(extraBufferCapacity = 8)
        var connected = true
        val vm = chatVm(repo, live) { to, text -> if (connected) Result.success(message(50, 1, to, text)) else null }
        vm.onInput("Thank you"); vm.send()
        assertEquals(listOf("Hello Zahra", "Thank you"), vm.state.value.messages.map { it.content })
        assertEquals("", vm.state.value.input)
        assertTrue(repo.sentOverRest.isEmpty())
        connected = false
        vm.send("Please call me") // quick reply
        assertEquals(listOf("Please call me"), repo.sentOverRest)
        assertEquals(3, vm.state.value.messages.size)
    }

    @Test fun `UC011 live messages of this conversation are added once and marked read, others are ignored`() {
        val repo = FakeChatRepository()
        val live = MutableSharedFlow<com.eldera.app.data.model.ChatMessage>(extraBufferCapacity = 8)
        val vm = chatVm(repo, live) { _, _ -> null }
        live.tryEmit(message(2, 5, 1, "Are you ok?"))
        live.tryEmit(message(2, 5, 1, "Are you ok?")) // same message twice (two devices)
        live.tryEmit(message(3, 9, 1, "From someone else"))
        assertEquals(listOf("Hello Zahra", "Are you ok?"), vm.state.value.messages.map { it.content })
        assertEquals(2, repo.markedRead)
    }

    @Test fun `UC011 empty message is not sent, too long is refused, a failure keeps the text`() {
        val repo = FakeChatRepository().apply { sendFails = true }
        val vm = chatVm(repo, MutableSharedFlow()) { _, _ -> null }
        vm.send("   ")
        assertTrue(repo.sentOverRest.isEmpty())
        vm.send("x".repeat(1001))
        assertEquals("A message can have at most 1000 characters", vm.state.value.errorMessage)
        vm.onInput("Hello"); vm.send()
        assertEquals("Hello", vm.state.value.input)
        assertEquals(AppError.network.message, vm.state.value.errorMessage)
        vm.onSpoken("how are you")
        assertEquals("Hello how are you", vm.state.value.input)
    }
}
