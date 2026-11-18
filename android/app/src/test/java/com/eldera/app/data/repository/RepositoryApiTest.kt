package com.eldera.app.data.repository

import com.eldera.app.data.local.SessionManager
import com.eldera.app.data.remote.ApiResult
import com.eldera.app.data.remote.AppError
import com.eldera.app.data.remote.AuthInterceptor
import com.eldera.app.data.remote.ElderaApi
import com.eldera.app.data.remote.UpdateProfileRequest
import com.eldera.app.testutil.InMemoryTokenStorage
import kotlinx.coroutines.async
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.test.runTest
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory

/**
 * Integration tests of the data layer against a fake HTTP server (MockWebServer):
 * JSON parsing, JWT header, error mapping and session handling.
 */
class RepositoryApiTest {
    private lateinit var server: MockWebServer
    private lateinit var storage: InMemoryTokenStorage
    private lateinit var session: SessionManager
    private lateinit var auth: AuthRepository
    private lateinit var profile: ProfileRepository
    private val json = Json { ignoreUnknownKeys = true; explicitNulls = false }

    private val userJson = """{"userId":7,"name":"Margaret Wilson","email":"margaret@email.com","phoneNumber":"0123456789",
        "userType":"elderly","isActive":true,"medicalNotes":"Diabetes","someFutureField":123}"""

    @Before fun setUp() {
        server = MockWebServer().apply { start() }
        storage = InMemoryTokenStorage()
        session = SessionManager(storage)
        val client = OkHttpClient.Builder().addInterceptor(AuthInterceptor(session)).build()
        val api = Retrofit.Builder().baseUrl(server.url("/api/")).client(client)
            .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
            .build().create(ElderaApi::class.java)
        auth = AuthRepositoryImpl(api, session, json)
        profile = ProfileRepositoryImpl(api, session, json)
    }

    @After fun tearDown() = server.shutdown()

    private fun respond(code: Int, body: String) =
        server.enqueue(MockResponse().setResponseCode(code).setHeader("Content-Type", "application/json").setBody(body))

    @Test fun `login success stores the token and sends it on the next request`() = runTest {
        respond(200, """{"token":"jwt-abc","user":$userJson}""")
        respond(200, """{"user":$userJson}""")

        val r = auth.login("margaret@email.com", "Test@1234")
        assertTrue(r is ApiResult.Success)
        assertEquals("jwt-abc", storage.token)
        assertEquals("Diabetes", session.currentUser.value?.medicalNotes)

        val loginRequest = server.takeRequest()
        assertEquals("/api/auth/login", loginRequest.path)
        assertNull(loginRequest.getHeader("Authorization"))

        profile.refreshProfile()
        assertEquals("Bearer jwt-abc", server.takeRequest().getHeader("Authorization"))
    }

    @Test fun `wrong credentials do not end a session and map the server message`() = runTest {
        respond(401, """{"error":{"code":"INVALID_CREDENTIALS","message":"Invalid email or password"}}""")
        val r = auth.login("margaret@email.com", "nope") as ApiResult.Failure
        assertEquals("INVALID_CREDENTIALS", r.error.code)
        assertEquals("Invalid email or password", r.error.message)
        assertEquals(401, r.error.httpStatus)
        assertNull(storage.token)
    }

    @Test fun `validation errors are mapped per field`() = runTest {
        respond(400, """{"error":{"code":"VALIDATION_ERROR","message":"Email address is not valid",
            "details":[{"field":"email","message":"Email address is not valid"},{"field":"password","message":"Password must be at least 8 characters"}]}}""")
        val r = auth.register(
            com.eldera.app.data.remote.RegisterRequest("M", "x", "1", "1", "1", "elderly"),
        ) as ApiResult.Failure
        assertEquals("Email address is not valid", r.error.fieldErrors["email"])
        assertEquals("Password must be at least 8 characters", r.error.fieldErrors["password"])
    }

    @Test fun `null fields are not sent to the server`() = runTest {
        session.start("jwt", com.eldera.app.testutil.sampleUser())
        respond(200, """{"message":"Profile updated successfully","user":$userJson}""")
        profile.updateProfile(UpdateProfileRequest(name = "New Name"))
        val body = server.takeRequest().body.readUtf8()
        assertEquals("""{"name":"New Name"}""", body)
    }

    @Test fun `expired token ends the session and emits the reason`() = runTest {
        session.start("old-jwt", com.eldera.app.testutil.sampleUser())
        respond(401, """{"error":{"code":"UNAUTHORIZED","message":"Session expired, please log in again"}}""")

        val event = async { session.sessionEnded.first() }
        val r = profile.refreshProfile() as ApiResult.Failure
        assertTrue(r.error.endsSession)
        assertEquals("Session expired, please log in again", event.await())
        assertNull(storage.token)
        assertNull(session.currentUser.value)
    }

    @Test fun `deactivated account (403) also ends the session`() = runTest {
        session.start("jwt", com.eldera.app.testutil.sampleUser())
        respond(403, """{"error":{"code":"ACCOUNT_DEACTIVATED","message":"Your account has been deactivated."}}""")
        profile.refreshProfile()
        assertNull(storage.token)
    }

    @Test fun `server down gives a friendly network error`() = runTest {
        server.shutdown()
        val r = auth.login("a@b.com", "Secret123") as ApiResult.Failure
        assertEquals(AppError.NETWORK, r.error.code)
    }

    @Test fun `restore session with a saved valid token returns the user`() = runTest {
        storage.token = "saved-jwt"
        respond(200, """{"user":$userJson}""")
        val r = auth.restoreSession() as ApiResult.Success
        assertEquals(7, r.data?.userId)
        assertEquals("Bearer saved-jwt", server.takeRequest().getHeader("Authorization"))
    }

    @Test fun `restore session with an expired token goes to login silently`() = runTest {
        storage.token = "expired"
        respond(401, """{"error":{"code":"UNAUTHORIZED","message":"Session expired, please log in again"}}""")
        val r = auth.restoreSession() as ApiResult.Success
        assertNull(r.data)
        assertNull(storage.token)
    }

    @Test fun `no saved token means no request at all`() = runTest {
        val r = auth.restoreSession() as ApiResult.Success
        assertNull(r.data)
        assertEquals(0, server.requestCount)
    }
}
