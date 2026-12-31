package com.krdrx.noteskrdrx.data.repository

import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import com.google.gson.Gson
import com.google.gson.reflect.TypeToken
import com.krdrx.noteskrdrx.data.local.NoteDao
import com.krdrx.noteskrdrx.data.local.NoteEntity
import com.krdrx.noteskrdrx.data.model.AttachmentItem
import com.krdrx.noteskrdrx.data.model.NoteBlock
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.withContext
import java.io.File
import java.io.FileOutputStream
import java.util.UUID

class NoteRepository(
    private val context: Context,
    private val noteDao: NoteDao
) {
    private val gson = Gson()

    fun getAllNotes(): Flow<List<NoteEntity>> = noteDao.getAllNotes()

    suspend fun getNoteById(id: Long): NoteEntity? = noteDao.getNoteById(id)

    suspend fun saveNote(note: NoteEntity): Long = noteDao.upsertNote(note)

    suspend fun deleteNote(note: NoteEntity) {
        val blocks = parseBlocks(note.blocksJson)
        blocks.forEach { block ->
            block.attachment?.storedPath?.let { path ->
                runCatching { File(path).delete() }
            }
        }
        noteDao.deleteNote(note)
    }

    fun serializeBlocks(blocks: List<NoteBlock>): String = gson.toJson(blocks)

    fun parseBlocks(json: String): List<NoteBlock> {
        return try {
            val type = object : TypeToken<List<NoteBlock>>() {}.type
            gson.fromJson<List<NoteBlock>>(json, type) ?: emptyList()
        } catch (_: Exception) {
            emptyList()
        }
    }

    suspend fun copyUriToInternalStorage(uri: Uri): AttachmentItem? = withContext(Dispatchers.IO) {
        try {
            val contentResolver = context.contentResolver
            var displayName = "lampiran_${System.currentTimeMillis()}"
            var sizeBytes = 0L

            contentResolver.query(uri, null, null, null, null)?.use { cursor ->
                val nameIdx = cursor.getColumnIndex(OpenableColumns.DISPLAY_NAME)
                val sizeIdx = cursor.getColumnIndex(OpenableColumns.SIZE)
                if (cursor.moveToFirst()) {
                    if (nameIdx >= 0) displayName = cursor.getString(nameIdx) ?: displayName
                    if (sizeIdx >= 0) sizeBytes = cursor.getLong(sizeIdx)
                }
            }

            val mimeType = contentResolver.getType(uri) ?: "*/*"
            val attachDir = File(context.filesDir, "attachments").apply { mkdirs() }
            val safeFileName = "${UUID.randomUUID().toString().take(8)}_$displayName"
            val destFile = File(attachDir, safeFileName)

            contentResolver.openInputStream(uri)?.use { input ->
                FileOutputStream(destFile).use { output ->
                    input.copyTo(output)
                }
            }

            if (sizeBytes == 0L) sizeBytes = destFile.length()

            val isAudio = mimeType.startsWith("audio/") ||
                displayName.endsWith(".m4a", true) ||
                displayName.endsWith(".mp3", true) ||
                displayName.endsWith(".wav", true) ||
                displayName.endsWith(".ogg", true)

            AttachmentItem(
                fileName = displayName,
                storedPath = destFile.absolutePath,
                mimeType = mimeType,
                sizeBytes = sizeBytes,
                isAudio = isAudio
            )
        } catch (_: Exception) {
            null
        }
    }

    fun createNewAudioFile(): File {
        val attachDir = File(context.filesDir, "attachments").apply { mkdirs() }
        return File(attachDir, "Rekaman_${System.currentTimeMillis()}.m4a")
    }
}
