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

@Serializable data class AdminUserDetailRoute(val userId: Int)
@Serializable data class AdminEditUserRoute(val userId: Int)

/** RBAC on the client: each role lands on its own dashboard after login (UC002 step 4). */
fun homeRouteFor(role: UserRole): Any = when (role) {
    UserRole.ELDERLY -> ElderlyHomeRoute
    UserRole.CAREGIVER -> CaregiverHomeRoute
    UserRole.FAMILY -> FamilyHomeRoute
    UserRole.ADMIN -> AdminHomeRoute
}
