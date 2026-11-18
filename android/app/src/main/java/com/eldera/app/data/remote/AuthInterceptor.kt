package com.eldera.app.data.remote

import com.eldera.app.data.local.SessionManager
import okhttp3.Interceptor
import okhttp3.Response

/** Adds "Authorization: Bearer <JWT>" to every request when the user is logged in. */
class AuthInterceptor(private val session: SessionManager) : Interceptor {
    override fun intercept(chain: Interceptor.Chain): Response {
        val token = session.token
        val request = if (token != null) {
            chain.request().newBuilder().header("Authorization", "Bearer $token").build()
        } else {
            chain.request()
        }
        return chain.proceed(request)
    }
}
