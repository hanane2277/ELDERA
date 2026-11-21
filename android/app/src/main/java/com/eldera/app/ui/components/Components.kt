package com.eldera.app.ui.components

import androidx.compose.foundation.Image
import androidx.compose.ui.graphics.Brush
import androidx.compose.foundation.border
import androidx.annotation.DrawableRes
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import com.eldera.app.R
import com.eldera.app.ui.theme.LocalElderaPalette
import com.eldera.app.ui.theme.SosRed
import com.eldera.app.ui.theme.SuccessGreen
import com.eldera.app.util.LocalSpeaker

/** Large text field with its error message shown directly underneath (accessibility). */
@Composable
fun ElderaTextField(
    value: String,
    onValueChange: (String) -> Unit,
    label: String,
    modifier: Modifier = Modifier,
    error: String? = null,
    hint: String? = null,
    keyboardType: KeyboardType = KeyboardType.Text,
    imeAction: ImeAction = ImeAction.Next,
    isPassword: Boolean = false,
    singleLine: Boolean = true,
    minLines: Int = 1,
    enabled: Boolean = true,
    capitalization: KeyboardCapitalization = KeyboardCapitalization.None,
    /** CR-29: when set, a microphone button lets the user speak instead of typing. */
    onVoice: (() -> Unit)? = null,
) {
    var visible by remember { mutableStateOf(false) }
    OutlinedTextField(
        value = value,
        onValueChange = onValueChange,
        label = { Text(label) },
        modifier = modifier.fillMaxWidth(),
        isError = error != null,
        enabled = enabled,
        singleLine = singleLine,
        minLines = minLines,
        textStyle = MaterialTheme.typography.bodyLarge,
        supportingText = when {
            error != null -> { { Text(error, color = MaterialTheme.colorScheme.error) } }
            hint != null -> { { Text(hint) } }
            else -> null
        },
        visualTransformation = if (isPassword && !visible) PasswordVisualTransformation() else VisualTransformation.None,
        trailingIcon = when {
            isPassword -> { { TextButton(onClick = { visible = !visible }) { Text(if (visible) "Hide" else "Show") } } }
            onVoice != null -> { {
                IconButton(onClick = onVoice, modifier = Modifier.size(56.dp)) {
                    Image(painterResource(R.drawable.pic_microphone), contentDescription = "Speak instead of typing", modifier = Modifier.size(36.dp))
                }
            } }
            else -> null
        },
        keyboardOptions = KeyboardOptions(
            keyboardType = if (isPassword) KeyboardType.Password else keyboardType,
            imeAction = imeAction,
            capitalization = capitalization,
        ),
        shape = RoundedCornerShape(18.dp),
        // Soft filled fields (CR-33); the border stays visible so the field is easy to find.
        colors = OutlinedTextFieldDefaults.colors(
            unfocusedContainerColor = LocalElderaPalette.current.field,
            focusedContainerColor = LocalElderaPalette.current.field,
            unfocusedBorderColor = Color(0xFFDCE2D2),
            focusedBorderColor = MaterialTheme.colorScheme.primary,
        ),
    )
}

@Composable
fun PrimaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    loading: Boolean = false,
    enabled: Boolean = true,
    containerColor: Color = MaterialTheme.colorScheme.primary,
    icon: ImageVector? = null,
) {
    // The usual (primary) button gets the green gradient of the theme; coloured ones (SOS red, success green) stay solid.
    val gradient = containerColor == MaterialTheme.colorScheme.primary && enabled
    val shape = RoundedCornerShape(30.dp)
    Button(
        onClick = onClick,
        enabled = enabled && !loading,
        modifier = modifier.fillMaxWidth().heightIn(min = 58.dp)
            .then(if (gradient) Modifier.background(LocalElderaPalette.current.buttonBrush, shape) else Modifier),
        shape = shape,
        colors = if (gradient) ButtonDefaults.buttonColors(containerColor = Color.Transparent, disabledContainerColor = Color.Transparent)
            else ButtonDefaults.buttonColors(containerColor = containerColor),
    ) {
        if (loading) {
            CircularProgressIndicator(Modifier.size(26.dp), color = Color.White, strokeWidth = 3.dp)
        } else {
            if (icon != null) {
                Icon(icon, contentDescription = null)
                Spacer(Modifier.width(8.dp))
            }
            Text(text, style = MaterialTheme.typography.labelLarge)
        }
    }
}

@Composable
fun SecondaryButton(text: String, onClick: () -> Unit, modifier: Modifier = Modifier, color: Color = MaterialTheme.colorScheme.primary) {
    OutlinedButton(
        onClick = onClick,
        modifier = modifier.fillMaxWidth().heightIn(min = 56.dp),
        shape = RoundedCornerShape(16.dp),
        colors = ButtonDefaults.outlinedButtonColors(contentColor = color),
    ) { Text(text, style = MaterialTheme.typography.labelLarge) }
}

@Composable
fun MessageBanner(message: String, isError: Boolean, modifier: Modifier = Modifier) {
    val color = if (isError) SosRed else SuccessGreen
    Row(
        modifier = modifier
            .fillMaxWidth()
            .background(color.copy(alpha = 0.10f), RoundedCornerShape(12.dp))
            .padding(14.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(if (isError) Icons.Filled.Warning else Icons.Filled.CheckCircle, contentDescription = null, tint = color)
        Spacer(Modifier.width(10.dp))
        Text(message, color = color, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.Medium)
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ElderaTopBar(
    title: String,
    onBack: (() -> Unit)? = null,
    actions: @Composable () -> Unit = {},
) {
    TopAppBar(
        // Same dark-to-bright green as the dashboard header (CR-33).
        modifier = Modifier.background(LocalElderaPalette.current.headerBrush),
        title = { Text(title, style = MaterialTheme.typography.titleLarge) },
        navigationIcon = {
            if (onBack != null) {
                IconButton(onClick = onBack) { Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Back") }
            }
        },
        actions = { actions() },
        colors = TopAppBarDefaults.topAppBarColors(
            containerColor = Color.Transparent,
            titleContentColor = LocalElderaPalette.current.onHeader,
            navigationIconContentColor = LocalElderaPalette.current.onHeader,
            actionIconContentColor = LocalElderaPalette.current.onHeader,
        ),
    )
}

@Composable
fun LoadingBox(modifier: Modifier = Modifier) {
    Box(modifier.fillMaxSize(), contentAlignment = Alignment.Center) { CircularProgressIndicator() }
}

@Composable
fun ErrorWithRetry(message: String, onRetry: () -> Unit, modifier: Modifier = Modifier) {
    Column(
        modifier.fillMaxSize().padding(24.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        MessageBanner(message, isError = true)
        Spacer(Modifier.size(16.dp))
        PrimaryButton("Try again", onRetry)
    }
}

@Composable
fun ConfirmDialog(
    title: String,
    text: String,
    confirmText: String,
    onConfirm: () -> Unit,
    onDismiss: () -> Unit,
    destructive: Boolean = false,
) {
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(title, style = MaterialTheme.typography.titleLarge) },
        text = { Text(text, style = MaterialTheme.typography.bodyLarge) },
        confirmButton = {
            Button(
                onClick = onConfirm,
                colors = ButtonDefaults.buttonColors(containerColor = if (destructive) SosRed else MaterialTheme.colorScheme.primary),
            ) { Text(confirmText) }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Cancel") } },
    )
}

@Composable
fun InfoDialog(title: String, text: String, onDismiss: () -> Unit) {
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(title, style = MaterialTheme.typography.titleLarge) },
        text = { Text(text, style = MaterialTheme.typography.bodyLarge) },
        confirmButton = { Button(onClick = onDismiss) { Text("OK") } },
    )
}

@Composable
fun StatusChip(text: String, color: Color, modifier: Modifier = Modifier) {
    Text(
        text = text,
        color = color,
        style = MaterialTheme.typography.labelMedium,
        modifier = modifier
            .background(color.copy(alpha = 0.12f), RoundedCornerShape(50))
            .padding(horizontal = 12.dp, vertical = 4.dp),
    )
}

@Composable
fun InfoRow(label: String, value: String?) {
    Column(Modifier.fillMaxWidth().padding(vertical = 6.dp)) {
        Text(label, style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Text(if (value.isNullOrBlank()) "—" else value, style = MaterialTheme.typography.bodyLarge)
    }
}

/**
 * The ELDERA picture (the student's grandmother, who inspired the app) in a white circle.
 * Used on the Splash and Login screens; the same artwork is the launcher icon (CHANGES.md CR-20).
 */
@Composable
fun ElderaPortrait(size: Dp, modifier: Modifier = Modifier) {
    Box(
        modifier = modifier
            .size(size)
            .shadow(8.dp, CircleShape)
            .background(Color.White, CircleShape)
            .padding(size * 0.035f),
        contentAlignment = Alignment.Center,
    ) {
        Image(
            painter = painterResource(R.drawable.eldera_art),
            contentDescription = "ELDERA",
            contentScale = ContentScale.Fit,
            modifier = Modifier.fillMaxSize().clip(CircleShape),
        )
    }
}

/**
 * Large picture tile (CR-22). Designed for users who cannot read: a big, familiar 3D picture shows
 * what the action does (e.g. pill + alarm clock = medication reminders), on a very pale "glass" card
 * that is easy on tired eyes. [pictures] holds one picture, or two shown side by side (e.g. two faces
 * = companionship); [badge] is an optional small picture in the corner.
 */
@Composable
fun PictureTile(
    title: String,
    @DrawableRes pictures: List<Int>,
    @DrawableRes badge: Int?,
    tint: Color,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    spokenText: String = title,
    /** Used when tiles are choices (e.g. type of service): a thick green rim and a tick show the choice. */
    selected: Boolean = false,
    /** Read-aloud button and long press (CR-23); off for caregivers, who do not need it. */
    readAloud: Boolean = true,
) {
    val shape = RoundedCornerShape(30.dp)
    val speaker = LocalSpeaker.current
    val haptics = LocalHapticFeedback.current
    // CR-23: press and hold anywhere on the tile (or tap the speaker) to hear what it does.
    val speak = {
        haptics.performHapticFeedback(HapticFeedbackType.LongPress)
        speaker?.speak(spokenText)
    }
    Column(
        modifier = modifier
            .clip(shape)
            .combinedClickable(
                onClickLabel = title,
                onClick = onClick,
                onLongClickLabel = if (readAloud) "Read aloud" else null,
                onLongClick = if (readAloud) ({ speak() }) else null,
            )
            .padding(bottom = 6.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Box(
            Modifier
                .fillMaxWidth()
                .aspectRatio(1f)
                .shadow(elevation = 3.dp, shape = shape, ambientColor = tint, spotColor = tint)
                // "glass": a soft white sheen on top fading into the pale tint, with a bright white rim
                .background(Brush.verticalGradient(listOf(Color.White.copy(alpha = 0.92f), tint)), shape)
                .border(
                    if (selected) 4.dp else 1.5.dp,
                    if (selected) MaterialTheme.colorScheme.primary else Color.White.copy(alpha = 0.9f),
                    shape,
                ),
            contentAlignment = Alignment.Center,
        ) {
            if (pictures.size == 1) {
                Image(painterResource(pictures[0]), contentDescription = null, modifier = Modifier.fillMaxSize(0.54f).offset(x = 6.dp, y = 6.dp))
            } else {
                Row(horizontalArrangement = Arrangement.spacedBy((-14).dp), verticalAlignment = Alignment.CenterVertically) {
                    pictures.forEach { Image(painterResource(it), contentDescription = null, modifier = Modifier.size(64.dp).offset(y = 6.dp)) }
                }
            }
            // Speaker button: a universally understood picture for "listen".
            if (readAloud) Box(
                Modifier
                    .align(Alignment.TopStart)
                    .padding(8.dp)
                    .size(48.dp)
                    .clip(CircleShape)
                    .background(Color.White.copy(alpha = 0.85f), CircleShape)
                    .clickable(onClickLabel = "Read aloud: $title") { speak() },
                contentAlignment = Alignment.Center,
            ) { Image(painterResource(R.drawable.pic_speaker), contentDescription = "Read aloud", modifier = Modifier.size(30.dp)) }
            if (selected) {
                Box(
                    Modifier.align(Alignment.TopEnd).padding(10.dp).size(40.dp)
                        .background(MaterialTheme.colorScheme.primary, CircleShape),
                    contentAlignment = Alignment.Center,
                ) { Image(painterResource(R.drawable.pic_check), contentDescription = "Selected", modifier = Modifier.size(26.dp)) }
            }
            if (badge != null) {
                Box(
                    Modifier
                        .align(Alignment.BottomEnd)
                        .padding(10.dp)
                        .size(50.dp)
                        .shadow(2.dp, CircleShape)
                        .background(Color.White.copy(alpha = 0.95f), CircleShape),
                    contentAlignment = Alignment.Center,
                ) { Image(painterResource(badge), contentDescription = null, modifier = Modifier.size(36.dp)) }
            }
        }
        Spacer(Modifier.size(10.dp))
        Text(
            title,
            style = MaterialTheme.typography.titleSmall,
            textAlign = TextAlign.Center,
            color = if (selected) MaterialTheme.colorScheme.primary else Color.Unspecified,
        )
    }
}

/**
 * Friendly "please wait" state (CR-22): a large picture and a reassuring sentence instead of a bare
 * spinner, e.g. while the app is searching for caregivers.
 */
@Composable
fun IllustratedLoading(message: String, modifier: Modifier = Modifier, picture: Int = R.drawable.eldera_art) {
    Column(
        modifier.fillMaxSize().padding(32.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Image(
            painter = painterResource(picture),
            contentDescription = null,
            modifier = Modifier.size(220.dp).clip(CircleShape),
        )
        Spacer(Modifier.size(24.dp))
        Text(message, style = MaterialTheme.typography.titleMedium, textAlign = TextAlign.Center)
        Spacer(Modifier.size(20.dp))
        androidx.compose.material3.LinearProgressIndicator(
            modifier = Modifier.fillMaxWidth(0.6f).height(8.dp).clip(RoundedCornerShape(50)),
        )
    }
}

/** Big square-ish tile used on the dashboards (large touch target). */
@Composable
fun DashboardTile(
    title: String,
    subtitle: String,
    icon: ImageVector,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    tint: Color = MaterialTheme.colorScheme.primary,
) {
    Card(
        modifier = modifier.heightIn(min = 140.dp).clickable(onClick = onClick),
        shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
    ) {
        Column(Modifier.padding(16.dp)) {
            Box(
                Modifier.size(52.dp).background(tint.copy(alpha = 0.14f), RoundedCornerShape(14.dp)),
                contentAlignment = Alignment.Center,
            ) { Icon(icon, contentDescription = null, tint = tint, modifier = Modifier.size(30.dp)) }
            Spacer(Modifier.size(12.dp))
            Text(title, style = MaterialTheme.typography.titleSmall)
            Text(subtitle, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}
