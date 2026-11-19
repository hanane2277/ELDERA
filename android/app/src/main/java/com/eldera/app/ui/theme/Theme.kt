package com.eldera.app.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

/*
 * Warm, calm visual theme (CHANGES.md CR-21). The colours are taken from the ELDERA
 * illustration (cream walls, peach light, soft earthy tones) instead of the PSM 1
 * "blue and white" scheme, which users found cold. Every text/background pair was
 * checked against WCAG 2.1 AA (>= 4.5:1).
 */

// Status colours stay the same in every palette so their meaning never changes.
val SosRed = Color(0xFFC62828)
val SuccessGreen = Color(0xFF2E7D32)
val WarningAmber = Color(0xFF9A5B00)

/** One complete colour palette of the app. */
data class ElderaPalette(
    val name: String,
    val primary: Color,            // headers, main buttons
    val headerEnd: Color,          // second colour of the soft header gradient
    val primaryContainer: Color,   // light tinted cards / chips
    val secondary: Color,          // warm accent
    val background: Color,         // screen background (warm cream, never pure white)
    val card: Color,               // cards and dashboard tiles
    val textMain: Color,
    val textMuted: Color,
    val tileTints: List<Color>,    // each dashboard tile gets its own gentle colour
) {
    val headerBrush: Brush get() = Brush.linearGradient(listOf(primary, headerEnd))
}

private val warmTiles = listOf(
    Color(0xFFA9573A), // terracotta
    Color(0xFF4C7652), // sage
    Color(0xFF76598A), // lavender
    Color(0xFF8A5F0E), // honey
    Color(0xFF3B6F7A), // soft teal
    Color(0xFFA14A60), // rose
)

object Palettes {
    val ClayCream = ElderaPalette(
        name = "A · Clay & Cream",
        primary = Color(0xFF8C4E39), headerEnd = Color(0xFFA15D42),
        primaryContainer = Color(0xFFF5DFD3), secondary = Color(0xFFD98E6B),
        background = Color(0xFFFBF6EF), card = Color(0xFFF3E7DA),
        textMain = Color(0xFF2B2320), textMuted = Color(0xFF5E4A3F),
        tileTints = warmTiles,
    )
    val PlumPeach = ElderaPalette(
        name = "B · Plum & Peach",
        primary = Color(0xFF674A6B), headerEnd = Color(0xFF8C6A8C),
        primaryContainer = Color(0xFFEFE0EE), secondary = Color(0xFFE8A87C),
        background = Color(0xFFFFF8F2), card = Color(0xFFF6EAE2),
        textMain = Color(0xFF2B2320), textMuted = Color(0xFF5A4A5C),
        tileTints = warmTiles,
    )
    val SageHoney = ElderaPalette(
        name = "C · Sage & Honey",
        primary = Color(0xFF4A6A4D), headerEnd = Color(0xFF5D7C57),
        primaryContainer = Color(0xFFDDE8D6), secondary = Color(0xFFE3B26A),
        background = Color(0xFFFAF7EE), card = Color(0xFFEEF0E3),
        textMain = Color(0xFF262A22), textMuted = Color(0xFF4C5948),
        tileTints = warmTiles,
    )
}

/** The palette used by the app. */
val ActivePalette: ElderaPalette = Palettes.SageHoney

val LocalElderaPalette = staticCompositionLocalOf { ActivePalette }

private fun colorSchemeFor(p: ElderaPalette) = lightColorScheme(
    primary = p.primary,
    onPrimary = Color.White,
    primaryContainer = p.primaryContainer,
    onPrimaryContainer = p.primary,
    secondary = p.secondary,
    onSecondary = p.textMain,
    error = SosRed,
    onError = Color.White,
    background = p.background,
    onBackground = p.textMain,
    surface = p.background,
    onSurface = p.textMain,
    surfaceVariant = p.card,
    onSurfaceVariant = p.textMuted,
    surfaceContainerHighest = p.card,
    outline = p.textMuted.copy(alpha = 0.6f),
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
fun ElderaTheme(palette: ElderaPalette = ActivePalette, content: @Composable () -> Unit) {
    CompositionLocalProvider(LocalElderaPalette provides palette) {
        MaterialTheme(colorScheme = colorSchemeFor(palette), typography = ElderaTypography, content = content)
    }
}
