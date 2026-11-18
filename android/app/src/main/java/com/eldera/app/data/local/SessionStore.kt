package com.eldera.app.data.local

import android.content.Context
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.first

private val Context.sessionDataStore by preferencesDataStore(name = "eldera_session")

/** Persists the JWT so the user stays logged in after closing the app (token valid 7 days). */
interface TokenStorage {
    suspend fun readToken(): String?
    suspend fun saveToken(token: String)
    suspend fun clear()
}

class DataStoreTokenStorage(private val context: Context) : TokenStorage {
    private val tokenKey = stringPreferencesKey("jwt_token")

    override suspend fun readToken(): String? = context.sessionDataStore.data.first()[tokenKey]

    override suspend fun saveToken(token: String) {
        context.sessionDataStore.edit { it[tokenKey] = token }
    }

    override suspend fun clear() {
        context.sessionDataStore.edit { it.clear() }
    }
}
