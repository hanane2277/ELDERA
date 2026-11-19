package com.eldera.app.ui.screens.profile

import com.eldera.app.data.model.UserRole
import com.eldera.app.testutil.sampleUser
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class ProfileFormStateTest {

    @Test fun `request contains only the fields of the role (RBAC on data)`() {
        val form = ProfileFormState(name = "Sarah", phoneNumber = "0770 111 2222", medicalNotes = "x", experienceYears = "8", specialization = "Nursing")
        val caregiver = form.toRequest(UserRole.CAREGIVER, includeLogin = false)
        assertEquals(8, caregiver.experienceYears)
        assertNull(caregiver.medicalNotes)
        assertNull(caregiver.email)
        assertEquals("07701112222", caregiver.phoneNumber)

        val elderly = form.toRequest(UserRole.ELDERLY, includeLogin = false)
        assertEquals("x", elderly.medicalNotes)
        assertNull(elderly.experienceYears)
    }

    @Test fun `admin edit includes email and username, self edit does not validate them`() {
        val form = ProfileFormState(name = "Sarah", username = "1x", email = "bad", phoneNumber = "07701112222", address = "A street")
        assertTrue(form.validated(UserRole.FAMILY, includeLogin = false).errors.isEmpty())
        val admin = form.validated(UserRole.FAMILY, includeLogin = true).errors
        assertEquals("Email address is not valid", admin["email"])
        assertTrue(admin["username"]!!.startsWith("Use 3 to 30"))
        val req = form.copy(username = "New.Name").toRequest(UserRole.FAMILY, includeLogin = true)
        assertEquals("new.name", req.username)
        assertNull(form.toRequest(UserRole.FAMILY, includeLogin = false).username)
    }

    @Test fun `CR-27 required fields cannot be emptied on edit, admin has no address`() {
        val empty = ProfileFormState(name = "Sarah", phoneNumber = "07701112222")
        assertEquals("Home address is required", empty.validated(UserRole.FAMILY, false).errors["address"])
        assertTrue(empty.validated(UserRole.ADMIN, false).errors.isEmpty())
        assertNull(empty.toRequest(UserRole.ADMIN, false).address)
    }

    @Test fun `form is pre-filled from the user`() {
        val f = ProfileFormState.from(sampleUser().copy(address = "123 Main Street", experienceYears = null))
        assertEquals("Margaret Wilson", f.name)
        assertEquals("123 Main Street", f.address)
        assertEquals("", f.experienceYears)
    }

    @Test fun `elderly emergency phone is required, the contact name is optional`() {
        val ok = ProfileFormState(name = "Ma", phoneNumber = "0123456789", address = "A street", medicalNotes = "None",
            emergencyContactPhone = "0770 111 3333", emergencyContactName = "")
        assertTrue(ok.validated(UserRole.ELDERLY, false).errors.isEmpty())
        assertEquals("Emergency contact phone is required",
            ok.copy(emergencyContactPhone = "").validated(UserRole.ELDERLY, false).errors["emergencyContactPhone"])
        assertEquals("Emergency contact phone must contain 7 to 15 digits",
            ok.copy(emergencyContactPhone = "12").validated(UserRole.ELDERLY, false).errors["emergencyContactPhone"])
    }
}
