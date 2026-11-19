package com.eldera.app.ui.screens.auth

import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.AppError
import com.eldera.app.testutil.FakeAuthRepository
import com.eldera.app.testutil.MainDispatcherRule
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test

/** CR-26 Forgot Password: two steps (send code, then code + new password). */
class ForgotPasswordViewModelTest {
    @get:Rule val mainRule = MainDispatcherRule()

    private val repo = FakeAuthRepository()
    private val vm = ForgotPasswordViewModel(repo)

    private fun goToStep2() {
        vm.onIdentifierChange(" margaret ")
        vm.sendCode()
    }

    @Test fun `empty identifier is caught before calling the server`() {
        vm.sendCode()
        assertEquals("Please enter your email, phone number or username", vm.state.value.errors["identifier"])
        assertEquals(0, repo.forgotCalls)
        assertFalse(vm.state.value.codeSent)
    }

    @Test fun `sending the code moves to step 2 and shows the server message`() {
        goToStep2()
        val s = vm.state.value
        assertEquals("margaret", repo.lastForgot)
        assertTrue(s.codeSent)
        assertTrue(s.infoMessage!!.contains("6-digit code"))
    }

    @Test fun `code accepts digits only, at most 6`() {
        goToStep2()
        vm.onCodeChange("12a34 5678")
        assertEquals("123456", vm.state.value.code)
    }

    @Test fun `step 2 validates code and new password before calling the server`() {
        goToStep2()
        vm.onCodeChange("12")
        vm.onNewPasswordChange("short")
        vm.onConfirmChange("other")
        vm.resetPassword()
        val e = vm.state.value.errors
        assertEquals("The code has 6 digits", e["code"])
        assertEquals("Password must be at least 8 characters", e["newPassword"])
        assertEquals("Passwords do not match", e["confirmNewPassword"])
        assertEquals(0, repo.resetCalls)
    }

    @Test fun `correct code changes the password and finishes with the server message`() {
        goToStep2()
        vm.onCodeChange("123456")
        vm.onNewPasswordChange("NewPass123")
        vm.onConfirmChange("NewPass123")
        vm.resetPassword()
        val req = repo.lastReset!!
        assertEquals("margaret", req.identifier)
        assertEquals("123456", req.code)
        assertEquals("NewPass123", req.newPassword)
        assertNotNull(vm.state.value.doneMessage)
    }

    @Test fun `wrong code from the server is shown under the code field`() {
        repo.resetResult = ApiResult.Failure(AppError("VALIDATION_ERROR", "The code is wrong or has expired. Please check it or request a new code.", 400,
            mapOf("code" to "The code is wrong or has expired")))
        goToStep2()
        vm.onCodeChange("000000"); vm.onNewPasswordChange("NewPass123"); vm.onConfirmChange("NewPass123")
        vm.resetPassword()
        val s = vm.state.value
        assertEquals("The code is wrong or has expired", s.errors["code"])
        assertNotNull(s.errorMessage)
        assertNull(s.doneMessage)
    }

    @Test fun `going back from step 2 keeps what the user typed`() {
        goToStep2()
        vm.startAgain()
        assertFalse(vm.state.value.codeSent)
        assertEquals(" margaret ", vm.state.value.identifier)
    }
}
