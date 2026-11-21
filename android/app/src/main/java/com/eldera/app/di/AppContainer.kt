package com.eldera.app.di

import android.content.Context
import com.eldera.app.BuildConfig
import com.eldera.app.data.local.DataStoreTokenStorage
import com.eldera.app.data.local.SessionManager
import com.eldera.app.data.model.UserRole
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.AuthInterceptor
import com.eldera.app.data.remote.ElderaApi
import com.eldera.app.data.repository.AdminRepository
import com.eldera.app.data.repository.AdminRepositoryImpl
import com.eldera.app.data.repository.AuthRepository
import com.eldera.app.data.repository.AuthRepositoryImpl
import com.eldera.app.data.repository.ChatRepository
import com.eldera.app.data.repository.ChatRepositoryImpl
import com.eldera.app.data.repository.FamilyRepository
import com.eldera.app.data.repository.FamilyRepositoryImpl
import com.eldera.app.data.repository.MedicationRepository
import com.eldera.app.data.repository.MedicationRepositoryImpl
import com.eldera.app.data.repository.ProfileRepository
import com.eldera.app.data.repository.ProfileRepositoryImpl
import com.eldera.app.data.repository.RequestRepository
import com.eldera.app.data.repository.RequestRepositoryImpl
import com.eldera.app.data.repository.SosRepository
import com.eldera.app.data.repository.SosRepositoryImpl
import com.eldera.app.notify.NotificationHelper
import com.eldera.app.notify.OpenTarget
import com.eldera.app.notify.Push
import com.eldera.app.realtime.RealtimeClient
import com.eldera.app.reminders.ReminderActions
import com.eldera.app.reminders.ReminderScheduler
import com.eldera.app.reminders.toReminderItems
import com.eldera.app.util.LocationProvider
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.distinctUntilChangedBy
import kotlinx.coroutines.launch
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory
import java.util.concurrent.TimeUnit

/**
 * Manual dependency injection: creates the single instances used by the whole app
 * (network client, session, repositories). ViewModels receive repositories from here.
 */
class AppContainer(context: Context, baseUrl: String = BuildConfig.API_BASE_URL) {

    private val appContext = context.applicationContext

    val json = Json {
        ignoreUnknownKeys = true   // the backend may add fields later
        explicitNulls = false      // null request fields are not sent
        coerceInputValues = true
    }

    val sessionManager = SessionManager(DataStoreTokenStorage(appContext))

    private val okHttp = OkHttpClient.Builder()
        .addInterceptor(AuthInterceptor(sessionManager))
        .apply {
            if (BuildConfig.DEBUG) {
                addInterceptor(HttpLoggingInterceptor().apply { level = HttpLoggingInterceptor.Level.BASIC })
            }
        }
        .connectTimeout(10, TimeUnit.SECONDS)
        .readTimeout(15, TimeUnit.SECONDS)
        .build()

    private val api: ElderaApi = Retrofit.Builder()
        .baseUrl(baseUrl)
        .client(okHttp)
        .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
        .build()
        .create(ElderaApi::class.java)

    val reminderScheduler = ReminderScheduler(appContext)

    val authRepository: AuthRepository = AuthRepositoryImpl(api, sessionManager, json, beforeLogout = {
        Push.unregister(appContext)
        reminderScheduler.clear()
    })
    val profileRepository: ProfileRepository = ProfileRepositoryImpl(api, sessionManager, json)
    val adminRepository: AdminRepository = AdminRepositoryImpl(api, sessionManager, json)
    val requestRepository: RequestRepository = RequestRepositoryImpl(api, sessionManager, json)
    val sosRepository: SosRepository = SosRepositoryImpl(api, sessionManager, json)
    val medicationRepository: MedicationRepository = MedicationRepositoryImpl(api, sessionManager, json)
    val chatRepository: ChatRepository = ChatRepositoryImpl(api, sessionManager, json)
    val familyRepository: FamilyRepository = FamilyRepositoryImpl(api, sessionManager, json)
    val healthRepository: com.eldera.app.data.repository.HealthRepository = com.eldera.app.data.repository.HealthRepositoryImpl(api, sessionManager, json)
    val moodRepository: com.eldera.app.data.repository.MoodRepository = com.eldera.app.data.repository.MoodRepositoryImpl(api, sessionManager, json)
    val locationProvider = LocationProvider(appContext)

    // ---------------------------------------------------------------- Sprint 3: real time, notifications, reminders
    val realtime = RealtimeClient(baseUrl, json)

    /** The chat partner whose conversation is on screen (their messages need no notification). */
    @Volatile var openChatUserId: Int? = null

    /** Set when the app is opened from a notification; the navigation consumes it. */
    val pendingOpen = MutableStateFlow<OpenTarget?>(null)

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)

    /** Called once by the Application: connects / disconnects with the session and shows live notifications. */
    fun start() {
        NotificationHelper.createChannels(appContext)
        scope.launch {
            var wasLoggedIn = false
            sessionManager.currentUser.distinctUntilChangedBy { it?.userId }.collect { user ->
                val token = sessionManager.token
                if (user != null && token != null) {
                    wasLoggedIn = true
                    realtime.connect(token)
                    Push.register(appContext)
                    if (user.role == UserRole.ELDERLY) {
                        refreshReminders()
                        ReminderActions.flush(appContext)
                    }
                } else {
                    realtime.disconnect()
                    // Session ended by the server (or logout): this phone stops reminding that user.
                    if (wasLoggedIn) reminderScheduler.clear()
                    wasLoggedIn = false
                }
            }
        }
        scope.launch {
            realtime.notifications.collect { n ->
                if (n.type == "chat" && openChatUserId == n.relatedId) return@collect
                NotificationHelper.show(appContext, n)
            }
        }
        scope.launch { realtime.medicationsChanged.collect { refreshReminders() } }
        scope.launch {
            // Back online: send dose results that were saved while offline.
            realtime.connected.collect { if (it && sessionManager.currentUser.value?.role == UserRole.ELDERLY) ReminderActions.flush(appContext) }
        }
    }

    /** Elderly user: reload the medicines and set the phone's alarms again (CR-07). */
    suspend fun refreshReminders() {
        if (sessionManager.currentUser.value?.role != UserRole.ELDERLY) return
        val r = medicationRepository.list(null)
        if (r is ApiResult.Success) reminderScheduler.sync(r.data.flatMap { it.toReminderItems() })
    }
}
