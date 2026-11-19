package com.eldera.app.util

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/** Client-side validation must match the backend rules (EP / BVA). */
class ValidatorsTest {

    @Test fun `password boundary values`() {
        assertEquals("Password must be at least 8 characters", Validators.password("abc1234"))   // 7
        assertNull(Validators.password("abcd1234"))                                                // 8
        assertNull(Validators.password("a1".repeat(36)))                                           // 72
        assertEquals("Password must be at most 72 characters", Validators.password("a1".repeat(36) + "a")) // 73
    }

    @Test fun `password needs a letter and a digit`() {
        assertEquals("Password must contain at least one digit", Validators.password("abcdefgh"))
        assertEquals("Password must contain at least one letter", Validators.password("12345678"))
        assertNull(Validators.password("Test@1234"))
    }

    @Test fun `password with leading or trailing space is rejected`() {
        assertEquals("Password cannot start or end with a space", Validators.password(" Test@1234"))
        assertEquals("Password cannot start or end with a space", Validators.password("Test@1234 "))
        assertNull(Validators.password("Test @1234"))   // a space inside is allowed
    }

    @Test fun `confirm password`() {
        assertEquals("Please confirm your password", Validators.confirmPassword("Secret123", ""))
        assertEquals("Passwords do not match", Validators.confirmPassword("Secret123", "Secret124"))
        assertNull(Validators.confirmPassword("Secret123", "Secret123"))
        // exact case from manual test 3.7: a hidden space in the confirmation field
        assertEquals("Remove the extra space at the start or end", Validators.confirmPassword("Test@5678", " Test@5678"))
    }

    @Test fun `email format`() {
        assertEquals("Email is required", Validators.email("  "))
        assertEquals("Email address is not valid", Validators.email("margaret"))
        assertEquals("Email address is not valid", Validators.email("margaret@email"))
        assertNull(Validators.email("margaret@email.com"))
        assertNull(Validators.email("  margaret@email.com  "))
    }

    @Test fun `name length boundaries`() {
        assertEquals("Name is required", Validators.name(""))
        assertEquals("Name must be at least 2 characters", Validators.name("A"))
        assertNull(Validators.name("Al"))
        assertNull(Validators.name("A".repeat(100)))
        assertEquals("Name must be at most 100 characters", Validators.name("A".repeat(101)))
    }

    @Test fun `phone digits boundaries and normalisation`() {
        assertEquals("Phone number must contain 7 to 15 digits", Validators.phone("123456"))       // 6
        assertNull(Validators.phone("1234567"))                                                    // 7
        assertNull(Validators.phone("123456789012345"))                                            // 15
        assertEquals("Phone number must contain 7 to 15 digits", Validators.phone("1234567890123456")) // 16
        assertNull(Validators.phone("+964 770-111 (2222)"))
        assertEquals("+9647701112222", Validators.normalizePhone("+964 770-111 (2222)"))
        assertEquals("Phone number must contain 7 to 15 digits", Validators.phone("07abc"))
        assertNull(Validators.phone("", required = false))
    }

    @Test fun `experience years boundaries`() {
        assertEquals("Years of experience is required", Validators.experienceYears(""))
        assertNull(Validators.experienceYears("0"))
        assertNull(Validators.experienceYears("60"))
        assertEquals("Experience must be at most 60 years", Validators.experienceYears("61"))
        assertEquals("Experience cannot be negative", Validators.experienceYears("-1"))
        assertEquals("Experience must be a whole number of years", Validators.experienceYears("2.5"))
    }

    @Test fun `CR-25 username rule matches the backend`() {
        assertNull(Validators.username("zahra.k_90"))
        assertNull(Validators.username("  Zahra  "))             // trimmed and lower-cased
        assertEquals("Username is required", Validators.username(" "))
        listOf("ab", "1zahra", "zahra k", "zahra@home", "a".repeat(31)).forEach {
            assertEquals("Use 3 to 30 letters, numbers, \".\" or \"_\", starting with a letter", Validators.username(it))
        }
    }

    @Test fun `CR-26 reset code has exactly 6 digits`() {
        assertNull(Validators.resetCode("012345"))
        assertEquals("Please enter the 6-digit code", Validators.resetCode(""))
        assertEquals("The code has 6 digits", Validators.resetCode("12345"))
        assertEquals("The code has 6 digits", Validators.resetCode("12345a"))
    }
}
