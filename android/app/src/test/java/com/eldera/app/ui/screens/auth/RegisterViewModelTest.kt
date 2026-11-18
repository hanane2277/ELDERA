package com.eldera.app.ui.screens.auth

import com.eldera.app.data.model.UserRole
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.AppError
import com.eldera.app.testutil.FakeAuthRepository
import com.eldera.app.testutil.MainDispatcherRule
import com.eldera.app.ui.screens.profile.ProfileFormState
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test

class RegisterViewModelTest {
    @get:Rule val mainRule = MainDispatcherRule()

    private val repo = FakeAuthRepository()
    private val vm = RegisterViewModel(repo)

    private fun fillValid(role: UserRole) {
        vm.selectRole(role)
        vm.onFormChange(
            ProfileFormState(
                name = "Margaret Wilson", email = "margaret@email.com", phoneNumber = "012 345 6789",
                medicalNotes = "Diabetes", experienceYears = "5", specialization = "Dementia care",
            ),
        )
        vm.onPasswordChange("Test@1234")
        vm.onConfirmChange("Test@1234")
    }

    @Test fun `TC001_01 valid elderly registration sends only elderly fields`() {
        fillValid(UserRole.ELDERLY)
        vm.register()
        val req = repo.lastRegister!!
        assertEquals("elderly", req.userType)
        assertEquals("0123456789", req.phoneNumber)          // normalised
        assertEquals("Diabetes", req.medicalNotes)
        assertNull(req.experienceYears)                       // caregiver field not sent
        assertNotNull(vm.state.value.registeredMessage)
    }

    @Test fun `caregiver registration sends caregiver fields and mentions admin review`() {
        fillValid(UserRole.CAREGIVER)
        vm.register()
        val req = repo.lastRegister!!
        assertEquals("caregiver", req.userType)
        assertEquals(5, req.experienceYears)
        assertNull(req.medicalNotes)
        assertTrue(vm.state.value.registeredMessage!!.contains("administrator"))
    }

    @Test fun `TC001_02 invalid input is caught before calling the server`() {
        vm.selectRole(UserRole.ELDERLY)
        vm.onFormChange(ProfileFormState(name = "M", email = "margaret", phoneNumber = "abc"))
        vm.onPasswordChange("123")
        vm.onConfirmChange("456")
        vm.register()
        val s = vm.state.value
        assertEquals(0, repo.registerCalls)
        assertEquals("Name must be at least 2 characters", s.form.errors["name"])
        assertEquals("Email address is not valid", s.form.errors["email"])
        assertEquals("Phone number must contain 7 to 15 digits", s.form.errors["phoneNumber"])
        assertEquals("Password must be at least 8 characters", s.passwordError)
        assertEquals("Passwords do not match", s.confirmError)
    }

    @Test fun `UC001 AF duplicate email from server is shown under the email field`() {
        repo.registerResult = ApiResult.Failure(AppError("EMAIL_TAKEN", "An account with this email already exists", 409))
        fillValid(UserRole.FAMILY)
        vm.register()
        val s = vm.state.value
        assertEquals("An account with this email already exists", s.form.errors["email"])
        assertNull(s.registeredMessage)
    }
}
