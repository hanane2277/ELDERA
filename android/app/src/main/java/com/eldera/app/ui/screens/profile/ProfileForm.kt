package com.eldera.app.ui.screens.profile

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import com.eldera.app.data.model.User
import com.eldera.app.data.model.UserRole
import com.eldera.app.data.remote.UpdateProfileRequest
import com.eldera.app.ui.components.ElderaTextField
import com.eldera.app.util.Validators

/**
 * Profile fields shared by Register (UC001), Edit Profile (UC014) and Admin Edit User (UC010).
 * Which fields are shown depends on the role (elderly / caregiver / family / admin).
 * Every field is required except the elderly user's emergency contact name (CR-27).
 * The login fields (username + email) are shown only on Register and Admin Edit User.
 */
data class ProfileFormState(
    val name: String = "",
    val username: String = "",
    val email: String = "",
    val phoneNumber: String = "",
    val address: String = "",
    val medicalNotes: String = "",
    val emergencyContactName: String = "",
    val emergencyContactPhone: String = "",
    val experienceYears: String = "",
    val specialization: String = "",
    val errors: Map<String, String> = emptyMap(),
) {
    /** Client-side validation; returns a copy with [errors] filled in. */
    fun validated(role: UserRole, includeLogin: Boolean): ProfileFormState {
        val e = mutableMapOf<String, String>()
        Validators.name(name)?.let { e["name"] = it }
        if (includeLogin) {
            Validators.username(username)?.let { e["username"] = it }
            Validators.email(email)?.let { e["email"] = it }
        }
        Validators.phone(phoneNumber)?.let { e["phoneNumber"] = it }
        // The admin account has no address; every other role must give one.
        if (role != UserRole.ADMIN) Validators.required(address, "Home address")?.let { e["address"] = it }
        Validators.maxLength(address, 255, "Address")?.let { e["address"] = it }
        when (role) {
            UserRole.ELDERLY -> {
                (Validators.required(medicalNotes, "Medical notes")
                    ?: Validators.maxLength(medicalNotes, 2000, "Medical notes"))?.let { e["medicalNotes"] = it }
                Validators.maxLength(emergencyContactName, 100, "Emergency contact name")?.let { e["emergencyContactName"] = it }
                Validators.phone(emergencyContactPhone, "Emergency contact phone")?.let { e["emergencyContactPhone"] = it }
            }
            UserRole.CAREGIVER -> {
                Validators.experienceYears(experienceYears)?.let { e["experienceYears"] = it }
                (Validators.required(specialization, "Specialization")
                    ?: Validators.maxLength(specialization, 100, "Specialization"))?.let { e["specialization"] = it }
            }
            else -> Unit
        }
        return copy(errors = e)
    }

    /** Builds the request with only the fields that belong to [role]. Blank optional fields clear the value. */
    fun toRequest(role: UserRole, includeLogin: Boolean) = UpdateProfileRequest(
        name = name.trim(),
        username = if (includeLogin) username.trim().lowercase() else null,
        email = if (includeLogin) email.trim() else null,
        phoneNumber = Validators.normalizePhone(phoneNumber),
        // The admin's own profile has no address; an empty value would be refused.
        address = if (role == UserRole.ADMIN) address.trim().ifBlank { null } else address.trim(),
        medicalNotes = if (role == UserRole.ELDERLY) medicalNotes.trim() else null,
        emergencyContactName = if (role == UserRole.ELDERLY) emergencyContactName.trim() else null,
        emergencyContactPhone = if (role == UserRole.ELDERLY) emergencyContactPhone.trim() else null,
        experienceYears = if (role == UserRole.CAREGIVER) experienceYears.trim().toIntOrNull() ?: 0 else null,
        specialization = if (role == UserRole.CAREGIVER) specialization.trim() else null,
    )

    companion object {
        fun from(user: User) = ProfileFormState(
            name = user.name,
            username = user.username,
            email = user.email,
            phoneNumber = user.phoneNumber,
            address = user.address.orEmpty(),
            medicalNotes = user.medicalNotes.orEmpty(),
            emergencyContactName = user.emergencyContactName.orEmpty(),
            emergencyContactPhone = user.emergencyContactPhone.orEmpty(),
            experienceYears = user.experienceYears?.toString().orEmpty(),
            specialization = user.specialization.orEmpty(),
        )
    }
}

@Composable
fun ProfileFormFields(
    state: ProfileFormState,
    role: UserRole,
    showLoginFields: Boolean,
    onChange: (ProfileFormState) -> Unit,
    modifier: Modifier = Modifier,
) {
    val err = state.errors
    // Editing a field removes its error message.
    fun update(field: String, newState: ProfileFormState) = onChange(newState.copy(errors = err - field))

    Column(modifier, verticalArrangement = Arrangement.spacedBy(4.dp)) {
        ElderaTextField(state.name, { update("name", state.copy(name = it)) }, "Full name",
            error = err["name"], capitalization = KeyboardCapitalization.Words)
        if (showLoginFields) {
            ElderaTextField(state.username, { update("username", state.copy(username = it.trim().lowercase())) }, "Username",
                error = err["username"], hint = "You can log in with it, e.g. zahra.k")
            ElderaTextField(state.email, { update("email", state.copy(email = it)) }, "Email",
                error = err["email"], keyboardType = KeyboardType.Email)
        }
        ElderaTextField(state.phoneNumber, { update("phoneNumber", state.copy(phoneNumber = it)) }, "Phone number",
            error = err["phoneNumber"], keyboardType = KeyboardType.Phone)
        ElderaTextField(state.address, { update("address", state.copy(address = it)) }, if (role == UserRole.ADMIN) "Home address (optional)" else "Home address",
            error = err["address"], singleLine = false)

        when (role) {
            UserRole.ELDERLY -> {
                SectionLabel("Health & emergency")
                ElderaTextField(state.medicalNotes, { update("medicalNotes", state.copy(medicalNotes = it)) },
                    "Medical notes", error = err["medicalNotes"], singleLine = false, minLines = 2,
                    hint = "e.g. diabetes, allergies, medicines. Write \"None\" if there are none")
                ElderaTextField(state.emergencyContactName, { update("emergencyContactName", state.copy(emergencyContactName = it)) },
                    "Emergency contact name (optional)", error = err["emergencyContactName"], capitalization = KeyboardCapitalization.Words)
                ElderaTextField(state.emergencyContactPhone, { update("emergencyContactPhone", state.copy(emergencyContactPhone = it)) },
                    "Emergency contact phone", error = err["emergencyContactPhone"], keyboardType = KeyboardType.Phone)
            }
            UserRole.CAREGIVER -> {
                SectionLabel("Caregiving experience")
                ElderaTextField(state.experienceYears, { update("experienceYears", state.copy(experienceYears = it.filter(Char::isDigit).take(2))) },
                    "Years of experience", error = err["experienceYears"], keyboardType = KeyboardType.Number)
                ElderaTextField(state.specialization, { update("specialization", state.copy(specialization = it)) },
                    "Specialization", error = err["specialization"], hint = "e.g. dementia care, nursing")
            }
            else -> Unit
        }
    }
}

@Composable
private fun SectionLabel(text: String) {
    Text(text, style = MaterialTheme.typography.titleSmall, color = MaterialTheme.colorScheme.primary,
        modifier = Modifier.padding(top = 8.dp))
}
