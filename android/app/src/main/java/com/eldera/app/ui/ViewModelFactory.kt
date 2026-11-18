package com.eldera.app.ui

import androidx.compose.runtime.Composable
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import com.eldera.app.ElderaApplication
import com.eldera.app.di.AppContainer

/**
 * Creates a ViewModel whose dependencies come from the [AppContainer]
 * (manual dependency injection, no framework needed).
 */
@Composable
inline fun <reified VM : ViewModel> elderaViewModel(key: String? = null, crossinline create: (AppContainer) -> VM): VM {
    val app = LocalContext.current.applicationContext as ElderaApplication
    return viewModel(key = key, factory = viewModelFactory { initializer { create(app.container) } })
}

@Composable
fun appContainer(): AppContainer = (LocalContext.current.applicationContext as ElderaApplication).container
