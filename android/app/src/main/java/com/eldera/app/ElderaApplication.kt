package com.eldera.app

import android.app.Application
import com.eldera.app.di.AppContainer

class ElderaApplication : Application() {
    lateinit var container: AppContainer
        private set

    override fun onCreate() {
        super.onCreate()
        container = AppContainer(this, com.eldera.app.util.ServerConfig.baseUrl(this)) // CR-42
        container.start()
    }
}
