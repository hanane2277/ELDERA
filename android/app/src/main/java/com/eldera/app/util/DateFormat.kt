package com.eldera.app.util

import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.util.Locale

private val displayFormat = DateTimeFormatter.ofPattern("d MMM yyyy, h:mm a", Locale.ENGLISH)

/** The backend sends UTC ISO-8601 timestamps; show them in the phone's time zone. */
fun formatDateTime(iso: String?, zone: ZoneId = ZoneId.systemDefault()): String =
    iso?.let { runCatching { displayFormat.format(Instant.parse(it).atZone(zone)) }.getOrNull() } ?: "—"
