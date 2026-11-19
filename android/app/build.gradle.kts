import java.util.Properties
import java.util.concurrent.TimeUnit

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.kotlin.serialization)
}

android {
    namespace = "com.eldera.app"
    compileSdk = 37

    defaultConfig {
        applicationId = "com.eldera.app"
        minSdk = 26          // Android 8.0 (PSM 1 requirement)
        targetSdk = 37
        versionCode = 1
        versionName = "0.1.0-sprint1"

        // Backend address. The device's own 127.0.0.1:3000 is tunnelled to the PC's port 3000
        // with "adb reverse" (done automatically by the adbReverse task below), which works for
        // the emulator and for a phone connected by USB. (On Android 17 apps can no longer reach
        // the emulator alias 10.0.2.2 — see CHANGES.md CR-17.)
        // To use another server, set API_BASE_URL in android/local.properties.
        val localProps = Properties().apply {
            val f = rootProject.file("local.properties")
            if (f.exists()) f.inputStream().use { load(it) }
        }
        val apiBaseUrl = localProps.getProperty("API_BASE_URL") ?: "http://127.0.0.1:3000/api/"
        buildConfigField("String", "API_BASE_URL", "\"$apiBaseUrl\"")
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    buildFeatures {
        compose = true
        buildConfig = true
    }
    testOptions {
        unitTests.isReturnDefaultValues = true
    }
}

// Development helper: forwards the connected device's port 3000 to the backend on this PC
// ("adb reverse tcp:3000 tcp:3000") before every debug build, including Android Studio's Run.
// It never blocks or fails the build: no device / several devices / an unresponsive emulator
// only print a warning, and the command is abandoned after 10 seconds.
val adbReverse = tasks.register("adbReverse") {
    val adb = androidComponents.sdkComponents.adb
    doLast {
        val process = ProcessBuilder(adb.get().asFile.absolutePath, "reverse", "tcp:3000", "tcp:3000")
            .redirectErrorStream(true)
            .start()
        val finished = process.waitFor(10, TimeUnit.SECONDS)
        if (!finished) {
            process.destroyForcibly()
            logger.warn("adbReverse: the device did not answer within 10 s. Restart the emulator, then run again.")
        } else if (process.exitValue() != 0) {
            logger.warn("adbReverse: ${process.inputStream.bufferedReader().readText().trim()}")
        } else {
            logger.lifecycle("adbReverse: device port 3000 -> PC port 3000")
        }
    }
}
tasks.matching { it.name == "preDebugBuild" }.configureEach { dependsOn(adbReverse) }

dependencies {
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.activity.compose)
    implementation(libs.androidx.lifecycle.runtime.compose)
    implementation(libs.androidx.lifecycle.viewmodel.compose)
    implementation(libs.androidx.navigation.compose)
    implementation(libs.androidx.datastore.preferences)

    implementation(platform(libs.compose.bom))
    implementation(libs.compose.ui)
    implementation(libs.compose.ui.tooling.preview)
    implementation(libs.compose.material3)
    implementation(libs.compose.material.icons.core)
    debugImplementation(libs.compose.ui.tooling)

    implementation(libs.retrofit)
    implementation(libs.retrofit.kotlinx.serialization)
    implementation(libs.okhttp.logging)
    implementation(libs.kotlinx.serialization.json)
    implementation(libs.kotlinx.coroutines.android)

    testImplementation(libs.junit)
    testImplementation(libs.kotlinx.coroutines.test)
    testImplementation(libs.okhttp.mockwebserver)
}
