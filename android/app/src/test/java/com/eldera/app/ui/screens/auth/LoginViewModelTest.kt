package com.eldera.app.ui.screens.auth

import com.eldera.app.testutil.FakeAuthRepository
import com.eldera.app.testutil.MainDispatcherRule
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Rule
import org.junit.Test

class LoginViewModelTest {
    @get:Rule val mainRule = MainDispatcherRule()

    private val repo = FakeAuthRepository()
    private val vm = LoginViewModel(repo)

    @Test fun `empty fields show errors and do not call the server`() {
        vm.login()
        val s = vm.state.value
        assertEquals("Email is required", s.emailError)
        assertEquals("Password is required", s.passwordError)
        assertEquals(0, repo.loginCalls)
    }

    @Test fun `TC001_03 valid login exposes the logged-in user`() {
        vm.onEmailChange("  margaret@email.com ")
        vm.onPasswordChange("Test@1234")
        vm.login()
        val s = vm.state.value
        assertNotNull(s.loggedInUser)
        assertFalse(s.isLoading)
        assertEquals("margaret@email.com" to "Test@1234", repo.lastLogin)
    }

    @Test fun `TC001_04 wrong credentials show the server message and clear the password`() {
        repo.failLogin("INVALID_CREDENTIALS", "Invalid email or password", 401)
        vm.onEmailChange("margaret@email.com")
        vm.onPasswordChange("WrongPass123")
        vm.login()
        val s = vm.state.value
        assertEquals("Invalid email or password", s.errorMessage)
        assertEquals("", s.password)
        assertNull(s.loggedInUser)
    }

    @Test fun `typing again removes the error message`() {
        repo.failLogin("NETWORK_ERROR", "Cannot reach the ELDERA server.", 0)
        vm.onEmailChange("a@b.com"); vm.onPasswordChange("x"); vm.login()
        assertNotNull(vm.state.value.errorMessage)
        vm.onPasswordChange("y")
        assertNull(vm.state.value.errorMessage)
    }
}
