package com.krdrx.noteskrdrx.data.repository

import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import com.google.gson.Gson
import com.google.gson.GsonBuilder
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
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream
import java.util.UUID
import java.util.zip.ZipEntry
import java.util.zip.ZipInputStream
import java.util.zip.ZipOutputStream

data class BackupPayload(
    val version: Int = 2,
    val exportedAt: Long = System.currentTimeMillis(),
    val notes: List<NoteEntity> = emptyList()
)

class NoteRepository(
    private val context: Context,
    private val noteDao: NoteDao
) {
    private val gson: Gson = GsonBuilder().disableHtmlEscaping().create()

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

    suspend fun exportBackupToZip(destUri: Uri): Result<Pair<Int, Int>> = withContext(Dispatchers.IO) {
        try {
            val allNotes = noteDao.getAllNotesSnapshot()
            val referencedFiles = mutableMapOf<String, File>()

            val portableNotes = allNotes.map { note ->
                val updatedBlocks = parseBlocks(note.blocksJson).map { block ->
                    val att = block.attachment
                    if (att != null) {
                        val fileObj = File(att.storedPath)
                        if (fileObj.exists() && fileObj.isFile) {
                            referencedFiles[fileObj.name] = fileObj
                        }
                        block.copy(attachment = att.copy(storedPath = fileObj.name))
                    } else {
                        block
                    }
                }
                note.copy(blocksJson = serializeBlocks(updatedBlocks))
            }

            val payloadJson = gson.toJson(BackupPayload(notes = portableNotes))

            // Tulis ke file sementara terlebih dahulu agar arsip ZIP tervalidasi sebelum disalin ke SAF Uri
            val tempZip = File(context.cacheDir, "temp_backup_${System.currentTimeMillis()}.zip")
            ZipOutputStream(BufferedOutputStream(FileOutputStream(tempZip))).use { zipOut ->
                zipOut.putNextEntry(ZipEntry("notes_backup.json"))
                zipOut.write(payloadJson.toByteArray(Charsets.UTF_8))
                zipOut.closeEntry()

                referencedFiles.forEach { (entryName, file) ->
                    zipOut.putNextEntry(ZipEntry("attachments/$entryName"))
                    FileInputStream(file).use { fis ->
                        fis.copyTo(zipOut)
                    }
                    zipOut.closeEntry()
                }
                zipOut.finish()
            }

            context.contentResolver.openOutputStream(destUri, "wt")?.use { outStream ->
                FileInputStream(tempZip).use { fis ->
                    fis.copyTo(outStream)
                }
                outStream.flush()
            } ?: run {
                tempZip.delete()
                return@withContext Result.failure(Exception("Gagal membuka lokasi penyimpanan"))
            }

            tempZip.delete()
            Result.success(Pair(allNotes.size, referencedFiles.size))
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    suspend fun importBackupFromZip(sourceUri: Uri): Result<Pair<Int, Int>> = withContext(Dispatchers.IO) {
        try {
            val attachDir = File(context.filesDir, "attachments").apply { mkdirs() }
            var jsonContent: String? = null
            var restoredFilesCount = 0

            context.contentResolver.openInputStream(sourceUri)?.use { inStream ->
                ZipInputStream(BufferedInputStream(inStream)).use { zipIn ->
                    var entry: ZipEntry? = zipIn.nextEntry
                    while (entry != null) {
                        val name = entry.name
                        if (!entry.isDirectory) {
                            if (name == "notes_backup.json" || name.endsWith("/notes_backup.json")) {
                                val buffer = ByteArrayOutputStream()
                                zipIn.copyTo(buffer)
                                jsonContent = buffer.toString(Charsets.UTF_8.name())
                            } else if (name.startsWith("attachments/")) {
                                val fileName = File(name).name
                                if (fileName.isNotBlank()) {
                                    val outFile = File(attachDir, fileName)
                                    FileOutputStream(outFile).use { fos ->
                                        zipIn.copyTo(fos)
                                    }
                                    restoredFilesCount++
                                }
                            }
                        }
                        zipIn.closeEntry()
                        entry = zipIn.nextEntry
                    }
                }
            } ?: return@withContext Result.failure(Exception("Gagal membuka berkas backup"))

            val rawJson = jsonContent
                ?: return@withContext Result.failure(Exception("Format backup tidak valid: notes_backup.json tidak ditemukan"))

            val payload = gson.fromJson(rawJson, BackupPayload::class.java)
                ?: return@withContext Result.failure(Exception("Gagal membaca struktur JSON catatan"))

            val importedNotes = payload.notes ?: emptyList()
            importedNotes.forEach { importedNote ->
                val rawBlocksJson = importedNote.blocksJson ?: "[]"
                val restoredBlocks = parseBlocks(rawBlocksJson).map { block ->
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
                    NoteEntity(
                        id = 0L,
                        title = importedNote.title ?: "",
                        blocksJson = serializeBlocks(restoredBlocks),
                        colorName = importedNote.colorName ?: "DEFAULT",
                        isPinned = importedNote.isPinned,
                        isDeleted = importedNote.isDeleted,
                        deletedAt = importedNote.deletedAt,
                        updatedAt = importedNote.updatedAt
                    )
                )
            }

            Result.success(Pair(importedNotes.size, restoredFilesCount))
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
