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
import java.io.BufferedInputStream
import java.io.BufferedOutputStream
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream
import java.util.UUID
import java.util.zip.ZipEntry
import java.util.zip.ZipInputStream
import java.util.zip.ZipOutputStream

data class BackupPayload(
    val version: Int = 1,
    val exportedAt: Long = System.currentTimeMillis(),
    val notes: List<NoteEntity> = emptyList()
)

class NoteRepository(
    private val context: Context,
    private val noteDao: NoteDao
) {
    private val gson = Gson()

    fun getActiveNotes(): Flow<List<NoteEntity>> = noteDao.getActiveNotes()

    fun getTrashedNotes(): Flow<List<NoteEntity>> = noteDao.getTrashedNotes()

    suspend fun getNoteById(id: Long): NoteEntity? = noteDao.getNoteById(id)

    suspend fun saveNote(note: NoteEntity): Long = noteDao.upsertNote(note)

    suspend fun moveToTrash(note: NoteEntity) {
        noteDao.upsertNote(
            note.copy(
                isDeleted = true,
                isPinned = false,
                deletedAt = System.currentTimeMillis()
            )
        )
    }

    suspend fun restoreFromTrash(note: NoteEntity) {
        noteDao.upsertNote(
            note.copy(
                isDeleted = false,
                deletedAt = null,
                updatedAt = System.currentTimeMillis()
            )
        )
    }

    suspend fun deletePermanently(note: NoteEntity) {
        val blocks = parseBlocks(note.blocksJson)
        blocks.forEach { block ->
            block.attachment?.storedPath?.let { path ->
                runCatching { File(path).delete() }
            }
        }
        noteDao.deleteNotePermanently(note)
    }

    suspend fun emptyTrash() {
        val snapshot = noteDao.getAllNotesSnapshot().filter { it.isDeleted }
        snapshot.forEach { deletePermanently(it) }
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

    suspend fun exportBackupToZip(destUri: Uri): Result<Int> = withContext(Dispatchers.IO) {
        try {
            val allNotes = noteDao.getAllNotesSnapshot()
            // Ubah path absolut lampiran menjadi nama file relatif di dalam arsip ZIP
            val portableNotes = allNotes.map { note ->
                val updatedBlocks = parseBlocks(note.blocksJson).map { block ->
                    val att = block.attachment
                    if (att != null) {
                        val fileObj = File(att.storedPath)
                        block.copy(attachment = att.copy(storedPath = fileObj.name))
                    } else {
                        block
                    }
                }
                note.copy(blocksJson = serializeBlocks(updatedBlocks))
            }

            val payloadJson = gson.toJson(BackupPayload(notes = portableNotes))

            context.contentResolver.openOutputStream(destUri)?.use { outStream ->
                ZipOutputStream(BufferedOutputStream(outStream)).use { zipOut ->
                    // 1. Tulis JSON catatan
                    zipOut.putNextEntry(ZipEntry("notes_backup.json"))
                    zipOut.write(payloadJson.toByteArray(Charsets.UTF_8))
                    zipOut.closeEntry()

                    // 2. Tulis semua file lampiran fisik yang direferensikan
                    val attachDir = File(context.filesDir, "attachments")
                    if (attachDir.exists()) {
                        attachDir.listFiles()?.forEach { file ->
                            if (file.isFile) {
                                zipOut.putNextEntry(ZipEntry("attachments/${file.name}"))
                                FileInputStream(file).use { fis ->
                                    fis.copyTo(zipOut)
                                }
                                zipOut.closeEntry()
                            }
                        }
                    }
                }
            } ?: return@withContext Result.failure(Exception("Gagal membuka file tujuan"))

            Result.success(allNotes.size)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun importBackupFromZip(sourceUri: Uri): Result<Int> = withContext(Dispatchers.IO) {
        try {
            val attachDir = File(context.filesDir, "attachments").apply { mkdirs() }
            var jsonContent: String? = null

            context.contentResolver.openInputStream(sourceUri)?.use { inStream ->
                ZipInputStream(BufferedInputStream(inStream)).use { zipIn ->
                    var entry: ZipEntry? = zipIn.nextEntry
                    while (entry != null) {
                        val name = entry.name
                        if (!entry.isDirectory) {
                            if (name == "notes_backup.json") {
                                jsonContent = zipIn.readBytes().toString(Charsets.UTF_8)
                            } else if (name.startsWith("attachments/")) {
                                val fileName = File(name).name
                                val outFile = File(attachDir, fileName)
                                FileOutputStream(outFile).use { fos ->
                                    zipIn.copyTo(fos)
                                }
                            }
                        }
                        zipIn.closeEntry()
                        entry = zipIn.nextEntry
                    }
                }
            } ?: return@withContext Result.failure(Exception("Gagal membaca berkas backup"))

            val rawJson = jsonContent ?: return@withContext Result.failure(Exception("File notes_backup.json tidak ditemukan dalam arsip"))
            val payload = gson.fromJson(rawJson, BackupPayload::class.java)

            payload.notes.forEach { importedNote ->
                val restoredBlocks = parseBlocks(importedNote.blocksJson).map { block ->
                    val att = block.attachment
                    if (att != null) {
                        val fileName = File(att.storedPath).name
                        val fullLocalPath = File(attachDir, fileName).absolutePath
                        block.copy(attachment = att.copy(storedPath = fullLocalPath))
                    } else {
                        block
                    }
                }
                noteDao.upsertNote(
                    importedNote.copy(
                        id = 0L, // Generate ID baru agar tidak menimpa catatan lokal secara tidak sengaja
                        blocksJson = serializeBlocks(restoredBlocks)
                    )
                )
            }

            Result.success(payload.notes.size)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
