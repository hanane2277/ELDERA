package com.eldera.app.ui.navigation

import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.rememberCoroutineScope
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.toRoute
import com.eldera.app.data.model.User
import com.eldera.app.ui.appContainer
import com.eldera.app.ui.screens.admin.AdminHomeScreen
import com.eldera.app.ui.screens.admin.AdminUserDetailScreen
import com.eldera.app.ui.screens.auth.ForgotPasswordScreen
import com.eldera.app.ui.screens.auth.LoginScreen
import com.eldera.app.ui.screens.auth.RegisterScreen
import com.eldera.app.ui.screens.auth.SplashScreen
import com.eldera.app.ui.screens.home.CaregiverHomeScreen
import com.eldera.app.ui.screens.home.ElderlyHomeScreen
import com.eldera.app.ui.screens.home.FamilyHomeScreen
import com.eldera.app.ui.screens.profile.ChangePasswordScreen
import com.eldera.app.ui.screens.profile.EditProfileScreen
import com.eldera.app.ui.screens.profile.NotificationsScreen
import com.eldera.app.ui.screens.profile.ProfileScreen
import kotlinx.coroutines.launch

/** Page navigation (PSM 1 §4.6): every role starts at Splash → Login → its own dashboard. */
@Composable
fun ElderaNavHost(navController: NavHostController = rememberNavController()) {
    val container = appContainer()
    val scope = rememberCoroutineScope()

    fun goHome(user: User) = navController.navigate(homeRouteFor(user.role)) {
        popUpTo(0) { inclusive = true }   // the back button must not return to login
    }
    fun goToLogin(message: String? = null, isError: Boolean = false) = navController.navigate(LoginRoute(message, isError)) {
        popUpTo(0) { inclusive = true }
    }

    // Server ended the session (token expired / account deactivated) → back to login with the reason.
    LaunchedEffect(Unit) {
        container.sessionManager.sessionEnded.collect { message -> goToLogin(message, isError = true) }
    }

    NavHost(navController = navController, startDestination = SplashRoute) {
        composable<SplashRoute> {
            SplashScreen(onNoSession = { goToLogin() }, onLoggedIn = ::goHome)
        }
        composable<LoginRoute> { entry ->
            val route = entry.toRoute<LoginRoute>()
            LoginScreen(
                message = route.message,
                messageIsError = route.isError,
                onLoggedIn = ::goHome,
                onRegister = { navController.navigate(RegisterRoute) },
                onForgotPassword = { navController.navigate(ForgotPasswordRoute) },
            )
        }
        composable<ForgotPasswordRoute> {
            ForgotPasswordScreen(
                onBack = { navController.popBackStack() },
                onDone = { message -> goToLogin(message) }, // back to Login with "Your password has been changed"
            )
        }
        composable<RegisterRoute> {
            RegisterScreen(
                onBack = { navController.popBackStack() },
                onRegistered = { message -> goToLogin(message) }, // UC001 step 5: back to the Login screen
            )
        }

        // Dashboards
        composable<ElderlyHomeRoute> {
            ElderlyHomeScreen(onNotifications = { navController.navigate(NotificationsRoute) }, onProfile = { navController.navigate(ProfileRoute) })
        }
        composable<CaregiverHomeRoute> {
            CaregiverHomeScreen(
                onNotifications = { navController.navigate(NotificationsRoute) },
                onProfile = { navController.navigate(ProfileRoute) },
                onLogout = { scope.launch { container.authRepository.logout(); goToLogin() } },
            )
        }
        composable<FamilyHomeRoute> {
            FamilyHomeScreen(onNotifications = { navController.navigate(NotificationsRoute) }, onProfile = { navController.navigate(ProfileRoute) })
        }
        composable<AdminHomeRoute> {
            AdminHomeScreen(
                onUserClick = { id -> navController.navigate(AdminUserDetailRoute(id)) },
                onProfile = { navController.navigate(ProfileRoute) },
            )
        }

        // Profile (all roles)
        composable<ProfileRoute> {
            ProfileScreen(
                onBack = { navController.popBackStack() },
                onEdit = { navController.navigate(EditProfileRoute) },
                onChangePassword = { navController.navigate(ChangePasswordRoute) },
                onLoggedOut = { goToLogin("You have been logged out.") },
            )
        }
        composable<EditProfileRoute> {
            EditProfileScreen(onBack = { navController.popBackStack() }, onSaved = { navController.popBackStack() })
        }
        composable<ChangePasswordRoute> { ChangePasswordScreen(onBack = { navController.popBackStack() }) }
        composable<NotificationsRoute> { NotificationsScreen(onBack = { navController.popBackStack() }) }

        // Admin
        composable<AdminUserDetailRoute> { entry ->
            val route = entry.toRoute<AdminUserDetailRoute>()
            AdminUserDetailScreen(
                userId = route.userId,
                onBack = { navController.popBackStack() },
                onEdit = { id -> navController.navigate(AdminEditUserRoute(id)) },
            )
        }
        composable<AdminEditUserRoute> { entry ->
            val route = entry.toRoute<AdminEditUserRoute>()
            EditProfileScreen(
                adminTargetUserId = route.userId,
                onBack = { navController.popBackStack() },
                // Re-open the details screen so it shows the saved data.
                onSaved = {
                    navController.navigate(AdminUserDetailRoute(route.userId)) {
                        popUpTo<AdminUserDetailRoute> { inclusive = true }
                    }
                },
            )
        }
    }
}
