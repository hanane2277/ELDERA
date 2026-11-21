package com.eldera.app.util

import android.content.Context
import android.content.Intent
import com.eldera.app.BuildConfig
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.net.HttpURLConnection
import java.net.URL
import kotlin.system.exitProcess

/**
 * CR-42: the ELDERA server address can be changed on the phone (Login screen → "Server"), so the same APK works on
 * any Wi-Fi without a cable or a new build. The built-in address is the default.
 */
object ServerConfig {
    private const val PREFS = "eldera_server"
    private const val KEY = "base_url"

    fun baseUrl(context: Context): String =
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString(KEY, null) ?: BuildConfig.API_BASE_URL

    /** "172.20.10.3", "172.20.10.3:3000" or "http://host:3000/api/" → "http://host:3000/api/"; null if not usable. */
    fun normalise(input: String): String? {
        var s = input.trim().removeSuffix("/")
        if (s.isEmpty()) return null
        if (!s.startsWith("http://") && !s.startsWith("https://")) s = "http://$s"
        if (!s.endsWith("/api")) {
            val hostPart = s.substringAfter("://")
            if (!hostPart.contains(':') && !hostPart.contains('/') && s.startsWith("http://")) s += ":3000"
            s += "/api"
        }
        return runCatching { URL(s); "$s/" }.getOrNull()
    }

    /** Shown to the user: "http://172.20.10.3:3000". */
    fun display(baseUrl: String): String = baseUrl.removeSuffix("/").removeSuffix("/api")

    /** Calls /api/health; true when the server and its database answer. */
    suspend fun test(baseUrl: String): Boolean = withContext(Dispatchers.IO) {
        runCatching {
            val c = URL(baseUrl + "health").openConnection() as HttpURLConnection
            c.connectTimeout = 5000; c.readTimeout = 5000
            val ok = c.responseCode == 200 && c.inputStream.bufferedReader().readText().contains("\"ok\"")
            c.disconnect(); ok
        }.getOrDefault(false)
    }

    /** Saves the address and restarts the app so every connection uses it. */
    fun saveAndRestart(context: Context, baseUrl: String) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putString(KEY, baseUrl).commit()
        val intent = context.packageManager.getLaunchIntentForPackage(context.packageName)!!
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK)
        context.startActivity(intent)
        exitProcess(0)
    }
}
