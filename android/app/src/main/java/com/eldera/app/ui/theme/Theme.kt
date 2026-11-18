package com.eldera.app.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

// Blue & white, high-contrast palette (PSM 1 UI design: "blue and white colour scheme").
val Navy = Color(0xFF0D3B66)
val Blue = Color(0xFF1565C0)
val LightBlue = Color(0xFFE3F0FB)
val SosRed = Color(0xFFD62828)
val SuccessGreen = Color(0xFF2E7D32)
val WarningAmber = Color(0xFFB26A00)
val TextDark = Color(0xFF1B1F24)
val TextMuted = Color(0xFF4A5560)
val Surface = Color(0xFFF5F8FC)

private val ElderaColors = lightColorScheme(
    primary = Navy,
    onPrimary = Color.White,
    primaryContainer = LightBlue,
    onPrimaryContainer = Navy,
    secondary = Blue,
    onSecondary = Color.White,
    error = SosRed,
    onError = Color.White,
    background = Color.White,
    onBackground = TextDark,
    surface = Color.White,
    onSurface = TextDark,
    surfaceVariant = Surface,
    onSurfaceVariant = TextMuted,
)

// Senior-friendly type scale: nothing below 16sp (PSM 1 SDD interface rule).
private val ElderaTypography = Typography(
    headlineLarge = TextStyle(fontSize = 34.sp, fontWeight = FontWeight.Bold, lineHeight = 40.sp),
    headlineMedium = TextStyle(fontSize = 28.sp, fontWeight = FontWeight.Bold, lineHeight = 34.sp),
    headlineSmall = TextStyle(fontSize = 24.sp, fontWeight = FontWeight.SemiBold, lineHeight = 30.sp),
    titleLarge = TextStyle(fontSize = 22.sp, fontWeight = FontWeight.SemiBold, lineHeight = 28.sp),
    titleMedium = TextStyle(fontSize = 20.sp, fontWeight = FontWeight.SemiBold, lineHeight = 26.sp),
    titleSmall = TextStyle(fontSize = 18.sp, fontWeight = FontWeight.SemiBold, lineHeight = 24.sp),
    bodyLarge = TextStyle(fontSize = 19.sp, lineHeight = 26.sp),
    bodyMedium = TextStyle(fontSize = 17.sp, lineHeight = 24.sp),
    bodySmall = TextStyle(fontSize = 16.sp, lineHeight = 22.sp),
    labelLarge = TextStyle(fontSize = 18.sp, fontWeight = FontWeight.SemiBold, lineHeight = 24.sp),
    labelMedium = TextStyle(fontSize = 16.sp, fontWeight = FontWeight.Medium, lineHeight = 22.sp),
    labelSmall = TextStyle(fontSize = 16.sp, fontWeight = FontWeight.Medium, lineHeight = 20.sp),
)

@Composable
fun ElderaTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = ElderaColors, typography = ElderaTypography, content = content)
}
