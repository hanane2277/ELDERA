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
    val primary: Color,            // main buttons and links
    val primaryContainer: Color,   // light tinted cards / chips
    val secondary: Color,          // warm accent
    val background: Color,         // screen background (warm cream, never pure white)
    val card: Color,               // cards
    val textMain: Color,
    val textMuted: Color,
    val headerStart: Color,        // soft pastel header gradient (CR-22: calm, low-intensity)
    val headerEnd: Color,
    val onHeader: Color,           // dark text/icons on the pastel header (contrast >= 7:1)
    val tileTints: List<Color>,    // very pale "glass" tint of each picture tile
    val field: Color = card,       // background of text fields
    val decor: Color = primaryContainer, // very faint background circles (login)
) {
    /** Header: dark at the top-left, light at the bottom-right. */
    val headerBrush: Brush get() = Brush.linearGradient(listOf(headerStart, headerEnd))
    /** Main buttons: dark green to bright green, left to right (CR-33). */
    val buttonBrush: Brush get() = Brush.horizontalGradient(listOf(headerStart, headerEnd))
}

// Very pale, low-saturation tile tints: easy on tired eyes; the 3D picture carries the meaning (CR-22).
private val glassTiles = listOf(
    Color(0xFFFBE9E1), // peach
    Color(0xFFE3F0E6), // mint
    Color(0xFFEEE8F6), // lilac
    Color(0xFFFBF1D9), // butter
    Color(0xFFE1EFF0), // aqua
    Color(0xFFF8E6EB), // rose
)

object Palettes {
    val ClayCream = ElderaPalette(
        name = "A · Clay & Cream",
        primary = Color(0xFF8C4E39), primaryContainer = Color(0xFFF5DFD3), secondary = Color(0xFFD98E6B),
        background = Color(0xFFFBF6EF), card = Color(0xFFF3E7DA),
        textMain = Color(0xFF2B2320), textMuted = Color(0xFF5E4A3F),
        headerStart = Color(0xFFF3DCCF), headerEnd = Color(0xFFF8EEE2), onHeader = Color(0xFF5C2E20),
        tileTints = glassTiles,
    )
    val PlumPeach = ElderaPalette(
        name = "B · Plum & Peach",
        primary = Color(0xFF674A6B), primaryContainer = Color(0xFFEFE0EE), secondary = Color(0xFFE8A87C),
        background = Color(0xFFFFF8F2), card = Color(0xFFF6EAE2),
        textMain = Color(0xFF2B2320), textMuted = Color(0xFF5A4A5C),
        headerStart = Color(0xFFEADCEB), headerEnd = Color(0xFFF8EDE6), onHeader = Color(0xFF45304A),
        tileTints = glassTiles,
    )
    val SageHoney = ElderaPalette(
        name = "C · Sage & Honey",
        primary = Color(0xFF4A6A4D), primaryContainer = Color(0xFFDDE8D6), secondary = Color(0xFFE3B26A),
        background = Color(0xFFFAF7EE), card = Color(0xFFEEF0E3),
        textMain = Color(0xFF262A22), textMuted = Color(0xFF4C5948),
        headerStart = Color(0xFFDCE8D5), headerEnd = Color(0xFFF1EEDC), onHeader = Color(0xFF2E4A32),
        tileTints = glassTiles,
    )
    /** CR-33 (21 Nov 2026): fresh green chosen by the student from a reference picture; deep olive to lime. */
    val FreshGreen = ElderaPalette(
        name = "D · Fresh Green",
        primary = Color(0xFF4A631F), primaryContainer = Color(0xFFE8F4DC), secondary = Color(0xFF8ABF3B),
        background = Color(0xFFFFFFFF), card = Color(0xFFF1F3EE),
        textMain = Color(0xFF1E2A12), textMuted = Color(0xFF55604A),
        headerStart = Color(0xFF304711), headerEnd = Color(0xFF8ABF3B), onHeader = Color.White,
        tileTints = glassTiles,
        field = Color(0xFFF1F3EE), decor = Color(0xFFE8F4DC),
    )
}

/** The palette used by the app. */
val ActivePalette: ElderaPalette = Palettes.FreshGreen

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
    // CR-33: no default Material purple anywhere (dialogs, menus, chips, pickers, tabs, badges).
    surfaceContainerLowest = Color.White,
    surfaceContainerLow = Color.White,
    surfaceContainer = Color.White,
    surfaceContainerHigh = Color.White,
    surfaceBright = Color.White,
    surfaceDim = p.card,
    surfaceTint = Color.Transparent,
    inverseSurface = p.textMain,
    inverseOnSurface = Color.White,
    inversePrimary = p.primaryContainer,
    secondaryContainer = p.primaryContainer,
    onSecondaryContainer = p.primary,
    tertiary = p.primary,
    onTertiary = Color.White,
    tertiaryContainer = p.primaryContainer,
    onTertiaryContainer = p.primary,
    outlineVariant = Color(0xFFDCE2D2),
    scrim = Color.Black,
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
    // CR-44: the app is in English, so it is always laid out left to right, even on a phone set to Persian or Arabic
    // (otherwise Android mirrors every screen and moves the punctuation: "?ELDERA").
    CompositionLocalProvider(
        LocalElderaPalette provides palette,
        androidx.compose.ui.platform.LocalLayoutDirection provides androidx.compose.ui.unit.LayoutDirection.Ltr,
    ) {
        MaterialTheme(colorScheme = colorSchemeFor(palette), typography = ElderaTypography, content = content)
    }
}
