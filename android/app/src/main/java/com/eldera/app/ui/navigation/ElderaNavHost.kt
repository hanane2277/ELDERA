package com.eldera.app.ui.navigation

import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.rememberCoroutineScope
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.navigation.NavController
import androidx.navigation.NavHostController
import com.eldera.app.util.LocalSpeaker
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.compose.runtime.getValue
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.eldera.app.data.model.UserRole
import com.eldera.app.notify.NotificationHelper
import com.eldera.app.notify.OpenTarget
import com.eldera.app.ui.screens.care.ChatContactsScreen
import com.eldera.app.ui.screens.care.ChatScreen
import com.eldera.app.ui.screens.care.MedicationFormScreen
import com.eldera.app.ui.screens.care.MedicationListScreen
import com.eldera.app.ui.screens.care.SosAlertScreen
import com.eldera.app.ui.screens.care.SosScreen
import com.eldera.app.ui.screens.family.FamilyDashboardScreen
import com.eldera.app.ui.screens.family.LinkElderlyScreen
import com.eldera.app.ui.screens.family.MyFamilyScreen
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
import com.eldera.app.ui.screens.requests.AvailabilityScreen
import com.eldera.app.ui.screens.requests.NewRequestScreen
import com.eldera.app.ui.screens.requests.RecommendationsScreen
import com.eldera.app.ui.screens.requests.RequestDetailScreen
import com.eldera.app.ui.screens.requests.RequestListMode
import com.eldera.app.ui.screens.requests.RequestListScreen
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

    /**
     * Back from a page. If nothing is left under it (e.g. the page was opened from a phone notification), go to the
     * user's dashboard instead of leaving an empty white screen.
     */
    fun back() {
        navController.popBackStack()
        if (navController.currentBackStackEntry == null) container.sessionManager.currentUser.value?.let(::goHome) ?: goToLogin()
    }

    // CR-29 fix: leaving a page (or putting the app in the background) stops anything being read aloud.
    val speaker = LocalSpeaker.current
    DisposableEffect(navController, speaker) {
        val listener = NavController.OnDestinationChangedListener { _, _, _ -> speaker?.stop() }
        navController.addOnDestinationChangedListener(listener)
        onDispose { navController.removeOnDestinationChangedListener(listener) }
    }
    val lifecycleOwner = LocalLifecycleOwner.current
    DisposableEffect(lifecycleOwner, speaker) {
        val observer = LifecycleEventObserver { _, event -> if (event == Lifecycle.Event.ON_STOP) speaker?.stop() }
        lifecycleOwner.lifecycle.addObserver(observer)
        onDispose { lifecycleOwner.lifecycle.removeObserver(observer) }
    }

    // Sprint 3: where a notification should take the user (SOS, chat, medicine, request…).
    fun open(type: String, relatedId: Int?) {
        val role = container.sessionManager.currentUser.value?.role ?: return
        val route: Any = when (type) {
            "sos", "sos_update" -> if (role == UserRole.ELDERLY) SosRoute(raise = false) else relatedId?.let { SosAlertRoute(it) } ?: NotificationsRoute
            "chat" -> relatedId?.let { ChatRoute(it) } ?: ChatContactsRoute
            "medication" -> if (role == UserRole.ELDERLY) MedicationsRoute() else NotificationsRoute
            "assignment", "request_update", "rating" ->
                relatedId?.let { RequestDetailRoute(it, caregiverView = role == UserRole.CAREGIVER, readOnly = role == UserRole.FAMILY) } ?: NotificationsRoute
            "link_request" -> MyFamilyRoute
            // CR-35 / CR-39: news about the relative opens their page (the name is loaded there).
            "wellbeing", "no_news", "mood", "mood_alert", "health_alert" ->
                if (role == UserRole.FAMILY && relatedId != null) FamilyDashboardRoute(relatedId, "Your relative") else NotificationsRoute
            "link_update" -> if (role == UserRole.FAMILY) LinkElderlyRoute else MyFamilyRoute
            else -> NotificationsRoute
        }
        // The dashboard must stay under the opened page, so Back returns to it.
        val home = homeRouteFor(role)
        if (runCatching { navController.getBackStackEntry(home) }.isFailure) {
            navController.navigate(home) { popUpTo(0) { inclusive = true } }
        }
        navController.navigate(route) { launchSingleTop = true }
    }

    // Opened from a phone notification: go there once a user is logged in and a dashboard is shown.
    val pending by container.pendingOpen.collectAsStateWithLifecycle()
    val user by container.sessionManager.currentUser.collectAsStateWithLifecycle()
    val entry by navController.currentBackStackEntryAsState()
    LaunchedEffect(pending, user, entry?.destination?.route) {
        val target: OpenTarget = pending ?: return@LaunchedEffect
        val here = entry?.destination?.route ?: return@LaunchedEffect
        if (user == null || here.contains("SplashRoute") || here.contains("LoginRoute")) return@LaunchedEffect
        container.pendingOpen.value = null
        open(target.type, target.relatedId)
    }

    // Android 13+: ask once after login whether ELDERA may show notifications (UC017).
    val context = LocalContext.current
    val askNotifications = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { }
    LaunchedEffect(user?.userId) {
        if (user != null && android.os.Build.VERSION.SDK_INT >= 33 && !NotificationHelper.canNotify(context)) {
            askNotifications.launch(android.Manifest.permission.POST_NOTIFICATIONS)
        }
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
                onBack = { back() },
                onDone = { message -> goToLogin(message) }, // back to Login with "Your password has been changed"
            )
        }
        composable<RegisterRoute> {
            RegisterScreen(
                onBack = { back() },
                onRegistered = { message -> goToLogin(message) }, // UC001 step 5: back to the Login screen
            )
        }

        // Dashboards
        composable<ElderlyHomeRoute> {
            ElderlyHomeScreen(
                onNotifications = { navController.navigate(NotificationsRoute) },
                onProfile = { navController.navigate(ProfileRoute) },
                onRequestService = { navController.navigate(NewRequestRoute(companionship = false)) },
                onCompanionship = { navController.navigate(NewRequestRoute(companionship = true)) },
                onMyRequests = { navController.navigate(MyRequestsRoute) },
                onSos = { navController.navigate(SosRoute(raise = true)) },
                onActiveSos = { navController.navigate(SosRoute(raise = false)) },
                onMedication = { navController.navigate(MedicationsRoute()) },
                onHealth = { navController.navigate(HealthRoute()) },
                onChat = { navController.navigate(ChatContactsRoute) },
                onFamily = { navController.navigate(MyFamilyRoute) },
            )
        }
        composable<CaregiverHomeRoute> {
            CaregiverHomeScreen(
                onNotifications = { navController.navigate(NotificationsRoute) },
                onProfile = { navController.navigate(ProfileRoute) },
                onAvailability = { navController.navigate(AvailabilityRoute) },
                onOffers = { navController.navigate(OffersRoute) },
                onSchedule = { navController.navigate(ScheduleRoute) },
                onChat = { navController.navigate(ChatContactsRoute) },
                onAlert = { id -> navController.navigate(SosAlertRoute(id)) },
                onLogout = { scope.launch { container.authRepository.logout(); goToLogin() } },
            )
        }
        composable<FamilyHomeRoute> {
            FamilyHomeScreen(
                onNotifications = { navController.navigate(NotificationsRoute) },
                onProfile = { navController.navigate(ProfileRoute) },
                onChat = { navController.navigate(ChatContactsRoute) },
                onAlert = { id -> navController.navigate(SosAlertRoute(id)) },
                onLink = { navController.navigate(LinkElderlyRoute) },
                onOpenRelative = { id, name -> navController.navigate(FamilyDashboardRoute(id, name)) },
            )
        }
        composable<AdminHomeRoute> {
            AdminHomeScreen(
                onRequestClick = { id -> navController.navigate(RequestDetailRoute(id, readOnly = true)) },
                onUserClick = { id -> navController.navigate(AdminUserDetailRoute(id)) },
                onProfile = { navController.navigate(ProfileRoute) },
            )
        }

        // Sprint 2: care requests
        composable<NewRequestRoute> { entry ->
            val route = entry.toRoute<NewRequestRoute>()
            NewRequestScreen(
                companionship = route.companionship,
                onBack = { back() },
                // the form is replaced by the recommendations, so Back from there returns to the dashboard
                onCreated = { id -> navController.navigate(RecommendationsRoute(id)) { popUpTo<NewRequestRoute> { inclusive = true } } },
            )
        }
        composable<RecommendationsRoute> { entry ->
            val route = entry.toRoute<RecommendationsRoute>()
            RecommendationsScreen(
                requestId = route.requestId,
                onBack = { back() },
                onDone = { id -> navController.navigate(RequestDetailRoute(id)) { popUpTo<RecommendationsRoute> { inclusive = true } } },
            )
        }
        composable<MyRequestsRoute> {
            RequestListScreen(
                mode = RequestListMode.MY_REQUESTS,
                onBack = { back() },
                onOpen = { id -> navController.navigate(RequestDetailRoute(id)) },
                onNew = { navController.navigate(NewRequestRoute(companionship = false)) },
            )
        }
        composable<RequestDetailRoute> { entry ->
            val route = entry.toRoute<RequestDetailRoute>()
            RequestDetailScreen(
                requestId = route.requestId,
                caregiverView = route.caregiverView,
                onBack = { back() },
                onChooseCaregiver = { id -> navController.navigate(RecommendationsRoute(id)) },
                onChat = { id -> navController.navigate(ChatRoute(id)) },
                onMedicines = { id, name -> navController.navigate(MedicationsRoute(id, name)) },
                onHealth = { id, name -> navController.navigate(HealthRoute(id, name)) },
                readOnly = route.readOnly,
            )
        }

        // Sprint 4: family linking (UC018 / UC024) and the family dashboard (UC008)
        composable<LinkElderlyRoute> {
            LinkElderlyScreen(onBack = { back() }, onOpenRelative = { id, name -> navController.navigate(FamilyDashboardRoute(id, name)) })
        }
        composable<MyFamilyRoute> { MyFamilyScreen(onBack = { back() }, onChat = { id -> navController.navigate(ChatRoute(id)) }) }
        composable<FamilyDashboardRoute> { e ->
            val route = e.toRoute<FamilyDashboardRoute>()
            FamilyDashboardScreen(
                elderlyId = route.elderlyId,
                name = route.name,
                onBack = { back() },
                onAlert = { id -> navController.navigate(SosAlertRoute(id)) },
                onRequest = { id -> navController.navigate(RequestDetailRoute(id, readOnly = true)) },
                onMedicines = { navController.navigate(MedicationsRoute(route.elderlyId, route.name)) },
                onHealth = { name -> navController.navigate(HealthRoute(route.elderlyId, name)) },
                onChat = { navController.navigate(ChatRoute(route.elderlyId)) },
            )
        }

        // Sprint 3: SOS (UC003), medicines (UC023 / UC004), chat (UC011)
        composable<SosRoute> { e -> SosScreen(raise = e.toRoute<SosRoute>().raise, onBack = { back() }) }
        composable<SosAlertRoute> { e -> SosAlertScreen(e.toRoute<SosAlertRoute>().alertId, onBack = { back() }) }
        composable<HealthRoute> { e ->
            val route = e.toRoute<HealthRoute>()
            com.eldera.app.ui.screens.care.HealthScreen(route.elderlyId, route.elderlyName, onBack = { back() })
        }
        composable<MedicationsRoute> { e ->
            val route = e.toRoute<MedicationsRoute>()
            MedicationListScreen(
                elderlyId = route.elderlyId,
                elderlyName = route.elderlyName,
                onBack = { back() },
                onAdd = { navController.navigate(MedicationFormRoute(elderlyId = route.elderlyId)) },
                onEdit = { id -> navController.navigate(MedicationFormRoute(medicationId = id, elderlyId = route.elderlyId)) },
            )
        }
        composable<MedicationFormRoute> { e ->
            val route = e.toRoute<MedicationFormRoute>()
            MedicationFormScreen(route.medicationId, route.elderlyId, onBack = { back() }, onSaved = { back() })
        }
        composable<ChatContactsRoute> { ChatContactsScreen(onBack = { back() }, onOpen = { id -> navController.navigate(ChatRoute(id)) }) }
        composable<ChatRoute> { e -> ChatScreen(e.toRoute<ChatRoute>().userId, onBack = { back() }) }
        composable<AvailabilityRoute> { AvailabilityScreen(onBack = { back() }) }
        composable<OffersRoute> {
            RequestListScreen(RequestListMode.OFFERS, onBack = { back() },
                onOpen = { id -> navController.navigate(RequestDetailRoute(id, caregiverView = true)) })
        }
        composable<ScheduleRoute> {
            RequestListScreen(RequestListMode.SCHEDULE, onBack = { back() },
                onOpen = { id -> navController.navigate(RequestDetailRoute(id, caregiverView = true)) })
        }

        // Profile (all roles)
        composable<ProfileRoute> {
            ProfileScreen(
                onBack = { back() },
                onEdit = { navController.navigate(EditProfileRoute) },
                onChangePassword = { navController.navigate(ChangePasswordRoute) },
                onLoggedOut = { goToLogin("You have been logged out.") },
            )
        }
        composable<EditProfileRoute> {
            EditProfileScreen(onBack = { back() }, onSaved = { back() })
        }
        composable<ChangePasswordRoute> { ChangePasswordScreen(onBack = { back() }) }
        composable<NotificationsRoute> { NotificationsScreen(onBack = { back() }, onOpen = ::open) }

        // Admin
        composable<AdminUserDetailRoute> { entry ->
            val route = entry.toRoute<AdminUserDetailRoute>()
            AdminUserDetailScreen(
                userId = route.userId,
                onBack = { back() },
                onEdit = { id -> navController.navigate(AdminEditUserRoute(id)) },
            )
        }
        composable<AdminEditUserRoute> { entry ->
            val route = entry.toRoute<AdminEditUserRoute>()
            EditProfileScreen(
                adminTargetUserId = route.userId,
                onBack = { back() },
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
