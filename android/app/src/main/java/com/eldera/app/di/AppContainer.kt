package com.eldera.app.di

import android.content.Context
import com.eldera.app.BuildConfig
import com.eldera.app.data.local.DataStoreTokenStorage
import com.eldera.app.data.local.SessionManager
import com.eldera.app.data.remote.AuthInterceptor
import com.eldera.app.data.remote.ElderaApi
import com.eldera.app.data.repository.AdminRepository
import com.eldera.app.data.repository.AdminRepositoryImpl
import com.eldera.app.data.repository.AuthRepository
import com.eldera.app.data.repository.AuthRepositoryImpl
import com.eldera.app.data.repository.ProfileRepository
import com.eldera.app.data.repository.ProfileRepositoryImpl
import com.eldera.app.data.repository.RequestRepository
import com.eldera.app.data.repository.RequestRepositoryImpl
import com.eldera.app.util.LocationProvider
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

    val json = Json {
        ignoreUnknownKeys = true   // the backend may add fields later
        explicitNulls = false      // null request fields are not sent
        coerceInputValues = true
    }

    val sessionManager = SessionManager(DataStoreTokenStorage(context.applicationContext))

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

    val authRepository: AuthRepository = AuthRepositoryImpl(api, sessionManager, json)
    val profileRepository: ProfileRepository = ProfileRepositoryImpl(api, sessionManager, json)
    val adminRepository: AdminRepository = AdminRepositoryImpl(api, sessionManager, json)
    val requestRepository: RequestRepository = RequestRepositoryImpl(api, sessionManager, json)
    val locationProvider = LocationProvider(context.applicationContext)
}
