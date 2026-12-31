package com.krdrx.noteskrdrx.data.local

import android.content.Context
import android.os.SystemClock
import java.security.MessageDigest

class AppLockManager(context: Context) {
    private val prefs = context.getSharedPreferences("notes_krdrx_lock", Context.MODE_PRIVATE)
    private var lastBackgroundElapsedMs: Long = 0L
    private var suppressNextLock: Boolean = false

    fun isLockEnabled(): Boolean = !prefs.getString("password_hash", null).isNullOrEmpty()

    fun setPassword(rawPassword: String) {
        if (rawPassword.isBlank()) {
            prefs.edit().remove("password_hash").apply()
        } else {
            prefs.edit().putString("password_hash", sha256(rawPassword)).apply()
        }
    }

    fun verifyPassword(input: String): Boolean {
        val savedHash = prefs.getString("password_hash", null) ?: return true
        return sha256(input) == savedHash
    }

    // Pengaturan Jeda Kunci Otomatis (default 60 detik = 60_000 ms)
    fun getLockGracePeriodMs(): Long = prefs.getLong("lock_grace_ms", 60_000L)

    fun setLockGracePeriodMs(ms: Long) {
        prefs.edit().putLong("lock_grace_ms", ms).apply()
    }

    // Simpan preferensi tema secara permanen
    fun isDarkTheme(): Boolean = prefs.getBoolean("is_dark_theme", true)

    fun setDarkTheme(isDark: Boolean) {
        prefs.edit().putBoolean("is_dark_theme", isDark).apply()
    }

    fun suppressNextBackgroundLock() {
        suppressNextLock = true
    }

    fun onAppBackgrounded() {
        lastBackgroundElapsedMs = SystemClock.elapsedRealtime()
    }

    fun shouldLockOnForeground(): Boolean {
        if (!isLockEnabled()) return false
        if (suppressNextLock) {
            suppressNextLock = false
            lastBackgroundElapsedMs = 0L
            return false
        }
        if (lastBackgroundElapsedMs == 0L) return false
        val elapsed = SystemClock.elapsedRealtime() - lastBackgroundElapsedMs
        return elapsed >= getLockGracePeriodMs()
    }

    private fun sha256(text: String): String {
        val digest = MessageDigest.getInstance("SHA-256")
        val bytes = digest.digest(text.toByteArray(Charsets.UTF_8))
        return bytes.joinToString("") { "%02x".format(it) }
    }
}
