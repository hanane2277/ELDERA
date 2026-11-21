package com.eldera.app.ui.navigation

import com.eldera.app.data.model.UserRole
import kotlinx.serialization.Serializable

// Type-safe navigation destinations (Navigation Compose + kotlinx.serialization).

@Serializable object SplashRoute
@Serializable data class LoginRoute(val message: String? = null, val isError: Boolean = false)
@Serializable object RegisterRoute
@Serializable object ForgotPasswordRoute

@Serializable object ElderlyHomeRoute
@Serializable object CaregiverHomeRoute
@Serializable object FamilyHomeRoute
@Serializable object AdminHomeRoute

@Serializable object ProfileRoute
@Serializable object EditProfileRoute
@Serializable object ChangePasswordRoute
@Serializable object NotificationsRoute

// Sprint 2
@Serializable data class NewRequestRoute(val companionship: Boolean)
@Serializable data class RecommendationsRoute(val requestId: Int)
@Serializable object MyRequestsRoute
@Serializable data class RequestDetailRoute(val requestId: Int, val caregiverView: Boolean = false, val readOnly: Boolean = false)
@Serializable object AvailabilityRoute
@Serializable object OffersRoute
@Serializable object ScheduleRoute

// Sprint 3
@Serializable data class SosRoute(val raise: Boolean)
@Serializable data class SosAlertRoute(val alertId: Int)
@Serializable data class HealthRoute(val elderlyId: Int? = null, val elderlyName: String? = null) // CR-41
@Serializable data class MedicationsRoute(val elderlyId: Int? = null, val elderlyName: String? = null)
@Serializable data class MedicationFormRoute(val medicationId: Int? = null, val elderlyId: Int? = null)
@Serializable object ChatContactsRoute
@Serializable data class ChatRoute(val userId: Int)

// Sprint 4
@Serializable object LinkElderlyRoute
@Serializable object MyFamilyRoute
@Serializable data class FamilyDashboardRoute(val elderlyId: Int, val name: String)

@Serializable data class AdminUserDetailRoute(val userId: Int)
@Serializable data class AdminEditUserRoute(val userId: Int)

/** RBAC on the client: each role lands on its own dashboard after login (UC002 step 4). */
fun homeRouteFor(role: UserRole): Any = when (role) {
    UserRole.ELDERLY -> ElderlyHomeRoute
    UserRole.CAREGIVER -> CaregiverHomeRoute
    UserRole.FAMILY -> FamilyHomeRoute
    UserRole.ADMIN -> AdminHomeRoute
}
