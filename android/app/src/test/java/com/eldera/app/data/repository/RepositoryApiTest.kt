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
    private lateinit var requests: RequestRepository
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
        requests = RequestRepositoryImpl(api, session, json)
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
        assertTrue(loginRequest.body.readUtf8().contains(""""identifier":"margaret@email.com""""))
        assertNull(loginRequest.getHeader("Authorization"))

        profile.refreshProfile()
        assertEquals("Bearer jwt-abc", server.takeRequest().getHeader("Authorization"))
    }

    @Test fun `wrong credentials do not end a session and map the server message`() = runTest {
        respond(401, """{"error":{"code":"INVALID_CREDENTIALS","message":"Incorrect login details or password"}}""")
        val r = auth.login("margaret@email.com", "nope") as ApiResult.Failure
        assertEquals("INVALID_CREDENTIALS", r.error.code)
        assertEquals("Incorrect login details or password", r.error.message)
        assertEquals(401, r.error.httpStatus)
        assertNull(storage.token)
    }

    @Test fun `CR-26 forgot and reset password call the right endpoints and return the server message`() = runTest {
        respond(200, """{"message":"Code sent"}""")
        respond(200, """{"message":"Password changed"}""")
        assertEquals("Code sent", (auth.forgotPassword(" zahra ") as ApiResult.Success).data)
        val forgot = server.takeRequest()
        assertEquals("/api/auth/forgot-password", forgot.path)
        assertEquals("""{"identifier":"zahra"}""", forgot.body.readUtf8())
        val r = auth.resetPassword(com.eldera.app.data.remote.ResetPasswordRequest("zahra", "123456", "NewPass123", "NewPass123"))
        assertEquals("Password changed", (r as ApiResult.Success).data)
        assertEquals("/api/auth/reset-password", server.takeRequest().path)
        assertNull(storage.token)   // resetting does not log the user in
    }

    @Test fun `validation errors are mapped per field`() = runTest {
        respond(400, """{"error":{"code":"VALIDATION_ERROR","message":"Email address is not valid",
            "details":[{"field":"email","message":"Email address is not valid"},{"field":"password","message":"Password must be at least 8 characters"}]}}""")
        val r = auth.register(
            com.eldera.app.data.remote.RegisterRequest("M", "m", "x", "1", "1", "1", "elderly"),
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

    @Test fun `Sprint 2 create request parses the request and the Top-5`() = runTest {
        respond(201, """{"request":{"requestId":9,"requestType":"service","serviceCategory":"home_cleaning","scheduledAt":"2026-12-01T06:00:00.000Z",
            "durationMinutes":60,"address":"12 Rose Street","status":"pending","elderly":{"userId":1,"name":"Zahra"},"caregiver":null},
            "recommendations":[{"caregiverId":4,"name":"Shilan Rauf","rank":1,"score":91,"distanceKm":0.67,"ratingAvg":4.9,"ratingCount":23,
            "experienceYears":12,"specialization":"Dementia care","offerStatus":"waiting"}],"message":"Here are the best caregivers for you"}""")
        val r = requests.create(com.eldera.app.data.remote.CreateRequestBody("service", "home_cleaning", null,
            "2026-12-01T06:00:00Z", 60, "12 Rose Street", 35.56, 45.43)) as ApiResult.Success
        assertEquals(9, r.data.request.requestId)
        assertEquals("Shilan Rauf", r.data.recommendations.single().name)
        val sent = server.takeRequest()
        assertEquals("/api/requests", sent.path)
        assertTrue(sent.body.readUtf8().contains(""""serviceCategory":"home_cleaning""""))
    }

    @Test fun `Sprint 2 accept and a 409 conflict are mapped`() = runTest {
        respond(409, """{"error":{"code":"INVALID_STATE","message":"This request has changed; please refresh"}}""")
        val r = requests.accept(9) as ApiResult.Failure
        assertEquals("INVALID_STATE", r.error.code)
        assertEquals("/api/requests/9/accept", server.takeRequest().path)
    }
}
