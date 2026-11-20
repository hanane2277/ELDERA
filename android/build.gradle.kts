// Top-level build file. AGP 9 compiles Kotlin itself (built-in Kotlin);
// declaring the Kotlin plugins here pins the Kotlin version to 2.4.0.
plugins {
    alias(libs.plugins.android.application) apply false
    alias(libs.plugins.kotlin.compose) apply false
    alias(libs.plugins.kotlin.serialization) apply false
    alias(libs.plugins.google.services) apply false
}
