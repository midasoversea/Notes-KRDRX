package com.krdrx.noteskrdrx.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val TealPrimaryDark = Color(0xFF2DD4BF)
private val TealOnPrimaryDark = Color(0xFF003731)
private val TealContainerDark = Color(0xFF005048)

private val TealPrimaryLight = Color(0xFF0D9488)
private val TealOnPrimaryLight = Color(0xFFFFFFFF)
private val TealContainerLight = Color(0xFFCCFBF1)

private val DarkColors = darkColorScheme(
    primary = TealPrimaryDark,
    onPrimary = TealOnPrimaryDark,
    primaryContainer = TealContainerDark,
    onPrimaryContainer = Color(0xFF99F6E4),
    secondary = Color(0xFF5EEAD4),
    background = Color(0xFF121618),
    surface = Color(0xFF1A2023),
    surfaceVariant = Color(0xFF252D31),
    onBackground = Color(0xFFE6ECEF),
    onSurface = Color(0xFFE6ECEF),
    outline = Color(0xFF47555C)
)

private val LightColors = lightColorScheme(
    primary = TealPrimaryLight,
    onPrimary = TealOnPrimaryLight,
    primaryContainer = TealContainerLight,
    onPrimaryContainer = Color(0xFF042F2E),
    secondary = Color(0xFF0F766E),
    background = Color(0xFFF4F7F8),
    surface = Color(0xFFFFFFFF),
    surfaceVariant = Color(0xFFE4ECEF),
    onBackground = Color(0xFF141C1F),
    onSurface = Color(0xFF141C1F),
    outline = Color(0xFF94A3B8)
)

@Composable
fun NotesKrdrxTheme(
    darkTheme: Boolean = true,
    content: @Composable () -> Unit
) {
    MaterialTheme(
        colorScheme = if (darkTheme) DarkColors else LightColors,
        content = content
    )
}
