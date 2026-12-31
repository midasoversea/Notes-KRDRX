package com.krdrx.noteskrdrx.data.local

import android.content.Context
import java.security.MessageDigest

class AppLockManager(context: Context) {
    private val prefs = context.getSharedPreferences("notes_krdrx_lock", Context.MODE_PRIVATE)

    fun isLockEnabled(): Boolean = !prefs.getString("password_hash", null).isNullOrEmpty()

    fun setPassword(rawPassword: String) {
        if (rawPassword.isBlank()) {
            prefs.edit().remove("password_hash").apply()
        } else {
            prefs.edit().putString("password_hash", sha256(rawPassword)).apply()
        }
    }

    fun removePassword() {
        prefs.edit().remove("password_hash").apply()
    }

    fun verifyPassword(input: String): Boolean {
        val savedHash = prefs.getString("password_hash", null) ?: return true
        return sha256(input) == savedHash
    }

    private fun sha256(text: String): String {
        val digest = MessageDigest.getInstance("SHA-256")
        val bytes = digest.digest(text.toByteArray(Charsets.UTF_8))
        return bytes.joinToString("") { "%02x".format(it) }
    }
}
