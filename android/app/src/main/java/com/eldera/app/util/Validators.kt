package com.eldera.app.util

/**
 * Client-side validation. The rules mirror the backend (backend/API.md) so users get
 * instant feedback; the backend still validates everything again.
 * Each function returns null when valid, otherwise the message shown under the field.
 */
object Validators {
    const val PASSWORD_MIN = 8
    const val PASSWORD_MAX = 72
    private val EMAIL = Regex("^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$")
    private val PHONE = Regex("^\\+?[0-9]{7,15}$")

    fun name(value: String): String? {
        val v = value.trim()
        return when {
            v.isEmpty() -> "Name is required"
            v.length < 2 -> "Name must be at least 2 characters"
            v.length > 100 -> "Name must be at most 100 characters"
            else -> null
        }
    }

    fun email(value: String): String? {
        val v = value.trim()
        return when {
            v.isEmpty() -> "Email is required"
            v.length > 100 -> "Email must be at most 100 characters"
            !EMAIL.matches(v) -> "Email address is not valid"
            else -> null
        }
    }

    fun password(value: String): String? = when {
        // A hidden leading/trailing space made "Passwords do not match" confusing in user testing.
        value.isNotEmpty() && value != value.trim() -> "Password cannot start or end with a space"
        value.length < PASSWORD_MIN -> "Password must be at least $PASSWORD_MIN characters"
        value.toByteArray().size > PASSWORD_MAX -> "Password must be at most $PASSWORD_MAX characters"
        value.none { it.isLetter() } -> "Password must contain at least one letter"
        value.none { it.isDigit() } -> "Password must contain at least one digit"
        else -> null
    }

    fun confirmPassword(password: String, confirm: String): String? = when {
        confirm.isEmpty() -> "Please confirm your password"
        password == confirm -> null
        // Same text apart from a space at the start/end: say exactly what is wrong (found in user testing).
        password.trim() == confirm.trim() -> "Remove the extra space at the start or end"
        else -> "Passwords do not match"
    }

    /** Login name (CR-25): same rule as the backend. */
    private val USERNAME = Regex("^[a-z][a-z0-9._]{2,29}$")

    fun username(value: String): String? {
        val v = value.trim().lowercase()
        return when {
            v.isEmpty() -> "Username is required"
            !USERNAME.matches(v) -> "Use 3 to 30 letters, numbers, \".\" or \"_\", starting with a letter"
            else -> null
        }
    }

    /** Login / Forgot Password: email, phone number or username. */
    fun loginIdentifier(value: String): String? =
        if (value.isBlank()) "Please enter your email, phone number or username" else null

    fun resetCode(value: String): String? = when {
        value.isBlank() -> "Please enter the 6-digit code"
        !Regex("^[0-9]{6}$").matches(value.trim()) -> "The code has 6 digits"
        else -> null
    }

    fun required(value: String, label: String): String? = if (value.isBlank()) "$label is required" else null

    fun normalizePhone(value: String): String = value.replace(Regex("[\\s\\-()]"), "")

    fun phone(value: String, label: String = "Phone number", required: Boolean = true): String? {
        val v = normalizePhone(value)
        return when {
            v.isEmpty() -> if (required) "$label is required" else null
            !PHONE.matches(v) -> "$label must contain 7 to 15 digits"
            else -> null
        }
    }

    fun experienceYears(value: String): String? {
        if (value.isBlank()) return "Years of experience is required"
        val n = value.trim().toIntOrNull() ?: return "Experience must be a whole number of years"
        return when {
            n < 0 -> "Experience cannot be negative"
            n > 60 -> "Experience must be at most 60 years"
            else -> null
        }
    }

    fun maxLength(value: String, max: Int, label: String): String? =
        if (value.trim().length > max) "$label must be at most $max characters" else null
}
