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
        val caregiver = form.toRequest(UserRole.CAREGIVER, includeEmail = false)
        assertEquals(8, caregiver.experienceYears)
        assertNull(caregiver.medicalNotes)
        assertNull(caregiver.email)
        assertEquals("07701112222", caregiver.phoneNumber)

        val elderly = form.toRequest(UserRole.ELDERLY, includeEmail = false)
        assertEquals("x", elderly.medicalNotes)
        assertNull(elderly.experienceYears)
    }

    @Test fun `admin edit includes email, self edit does not validate it`() {
        val form = ProfileFormState(name = "Sarah", email = "bad", phoneNumber = "07701112222")
        assertTrue(form.validated(UserRole.FAMILY, includeEmail = false).errors.isEmpty())
        assertEquals("Email address is not valid", form.validated(UserRole.FAMILY, includeEmail = true).errors["email"])
    }

    @Test fun `form is pre-filled from the user`() {
        val f = ProfileFormState.from(sampleUser().copy(address = "123 Main Street", experienceYears = null))
        assertEquals("Margaret Wilson", f.name)
        assertEquals("123 Main Street", f.address)
        assertEquals("", f.experienceYears)
    }

    @Test fun `optional elderly emergency phone is validated only when filled`() {
        val ok = ProfileFormState(name = "Ma", phoneNumber = "0123456789", emergencyContactPhone = "")
        assertTrue(ok.validated(UserRole.ELDERLY, false).errors.isEmpty())
        val bad = ok.copy(emergencyContactPhone = "12")
        assertEquals("Emergency contact phone must contain 7 to 15 digits", bad.validated(UserRole.ELDERLY, false).errors["emergencyContactPhone"])
    }
}
