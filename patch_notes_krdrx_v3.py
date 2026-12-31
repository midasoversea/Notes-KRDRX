from pathlib import Path

BASE_DIR = Path(".")
files = {}

# 1. AppLockManager (Tambah penyimpanan tema & pengaturan jeda auto-lock)
files["app/src/main/java/com/krdrx/noteskrdrx/data/local/AppLockManager.kt"] = r"""package com.krdrx.noteskrdrx.data.local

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
"""

# 2. DynamicTableBlock (Perbaikan teks hilang saat geser garis kolom dengan rememberUpdatedState)
files["app/src/main/java/com/krdrx/noteskrdrx/ui/components/DynamicTableBlock.kt"] = r"""package com.krdrx.noteskrdrx.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.Remove
import androidx.compose.material.icons.filled.TableChart
import androidx.compose.material3.AssistChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.krdrx.noteskrdrx.data.model.NoteBlock

private val ActiveGreenIndicator = Color(0xFF00E676)
private const val MIN_COL_WIDTH_DP = 68f
private const val DIVIDER_TOUCH_WIDTH_DP = 14f

@Composable
fun DynamicTableBlock(
    block: NoteBlock,
    highlightQuery: String = "",
    onUpdateBlock: (NoteBlock) -> Unit,
    onDeleteBlock: () -> Unit
) {
    val density = LocalDensity.current
    val haptic = LocalHapticFeedback.current
    val horizontalScrollState = rememberScrollState()

    // Selalu pegang referensi block & callback terbaru agar teks sel yang baru diketik tidak tertimpa saat drag selesai
    val latestBlock by rememberUpdatedState(block)
    val latestOnUpdateBlock by rememberUpdatedState(onUpdateBlock)

    val colCount = block.columnWidthsDp.size.coerceAtLeast(1)
    val widths = remember(block.id, colCount) {
        mutableStateListOf<Float>().apply {
            addAll(block.columnWidthsDp)
        }
    }

    var activeDividerIndex by remember { mutableIntStateOf(-1) }
    val highlightTransform = remember(highlightQuery) { SearchHighlightTransformation(highlightQuery) }

    Surface(
        shape = RoundedCornerShape(12.dp),
        color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.45f),
        modifier = Modifier
            .fillMaxWidth()
            .border(1.dp, MaterialTheme.colorScheme.outline.copy(alpha = 0.35f), RoundedCornerShape(12.dp))
    ) {
        Column(modifier = Modifier.padding(8.dp)) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
                modifier = Modifier.fillMaxWidth()
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = Icons.Default.TableChart,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.primary,
                        modifier = Modifier.size(16.dp)
                    )
                    Spacer(modifier = Modifier.width(6.dp))
                    Text(
                        text = "Tabel (${block.rows.size}x$colCount)",
                        style = MaterialTheme.typography.labelMedium,
                        color = MaterialTheme.colorScheme.onSurface
                    )
                }

                IconButton(onClick = onDeleteBlock, modifier = Modifier.size(28.dp)) {
                    Icon(
                        imageVector = Icons.Default.DeleteOutline,
                        contentDescription = "Hapus Tabel",
                        tint = MaterialTheme.colorScheme.error,
                        modifier = Modifier.size(18.dp)
                    )
                }
            }

            Row(
                horizontalArrangement = Arrangement.spacedBy(6.dp),
                modifier = Modifier
                    .fillMaxWidth()
                    .horizontalScroll(rememberScrollState())
                    .padding(vertical = 4.dp)
            ) {
                AssistChip(
                    onClick = {
                        val current = latestBlock
                        val newRow = List(colCount) { "" }
                        latestOnUpdateBlock(current.copy(rows = current.rows + listOf(newRow)))
                    },
                    label = { Text("Baris", fontSize = 11.sp, maxLines = 1) },
                    leadingIcon = { Icon(Icons.Default.Add, null, Modifier.size(14.dp)) }
                )
                AssistChip(
                    onClick = {
                        val current = latestBlock
                        if (current.rows.size > 1) {
                            latestOnUpdateBlock(current.copy(rows = current.rows.dropLast(1)))
                        }
                    },
                    label = { Text("Baris", fontSize = 11.sp, maxLines = 1) },
                    leadingIcon = { Icon(Icons.Default.Remove, null, Modifier.size(14.dp)) }
                )
                AssistChip(
                    onClick = {
                        val current = latestBlock
                        val updatedWidths = widths.toList() + 115f
                        widths.add(115f)
                        val updatedRows = current.rows.mapIndexed { rIdx, r ->
                            r + if (rIdx == 0 && current.hasHeaderRow) "Kolom ${colCount + 1}" else ""
                        }
                        latestOnUpdateBlock(current.copy(columnWidthsDp = updatedWidths, rows = updatedRows))
                    },
                    label = { Text("Kolom", fontSize = 11.sp, maxLines = 1) },
                    leadingIcon = { Icon(Icons.Default.Add, null, Modifier.size(14.dp)) }
                )
                AssistChip(
                    onClick = {
                        val current = latestBlock
                        if (colCount > 1) {
                            val updatedWidths = widths.dropLast(1)
                            widths.removeAt(widths.lastIndex)
                            val updatedRows = current.rows.map { it.dropLast(1) }
                            latestOnUpdateBlock(current.copy(columnWidthsDp = updatedWidths, rows = updatedRows))
                        }
                    },
                    label = { Text("Kolom", fontSize = 11.sp, maxLines = 1) },
                    leadingIcon = { Icon(Icons.Default.Remove, null, Modifier.size(14.dp)) }
                )
            }

            Spacer(modifier = Modifier.height(4.dp))

            BoxWithConstraints(modifier = Modifier.fillMaxWidth()) {
                val containerMaxWidthDp = maxWidth.value
                val exactTableWidthDp = widths.sum() + (colCount * DIVIDER_TOUCH_WIDTH_DP)

                val scrollModifier = if (exactTableWidthDp > containerMaxWidthDp) {
                    Modifier.horizontalScroll(horizontalScrollState)
                } else {
                    Modifier
                }

                Column(
                    modifier = scrollModifier
                        .width(exactTableWidthDp.dp)
                        .border(1.dp, MaterialTheme.colorScheme.outline.copy(alpha = 0.6f), RoundedCornerShape(6.dp))
                ) {
                    block.rows.forEachIndexed { rowIndex, rowCells ->
                        val isHeader = rowIndex == 0 && block.hasHeaderRow
                        val rowBg = if (isHeader) {
                            MaterialTheme.colorScheme.primary.copy(alpha = 0.16f)
                        } else {
                            Color.Transparent
                        }

                        Row(
                            modifier = Modifier
                                .height(IntrinsicSize.Min)
                                .background(rowBg)
                        ) {
                            for (colIndex in 0 until colCount) {
                                val cellText = rowCells.getOrElse(colIndex) { "" }
                                val colWidthDp = widths.getOrElse(colIndex) { 115f }

                                Box(
                                    modifier = Modifier
                                        .width(colWidthDp.dp)
                                        .fillMaxHeight()
                                        .padding(horizontal = 8.dp, vertical = 8.dp),
                                    contentAlignment = Alignment.CenterStart
                                ) {
                                    BasicTextField(
                                        value = cellText,
                                        onValueChange = { newText ->
                                            val current = latestBlock
                                            val newRows = current.rows.mapIndexed { r, row ->
                                                if (r != rowIndex) row
                                                else List(colCount) { c ->
                                                    if (c == colIndex) newText else row.getOrElse(c) { "" }
                                                }
                                            }
                                            latestOnUpdateBlock(current.copy(rows = newRows))
                                        },
                                        visualTransformation = highlightTransform,
                                        textStyle = TextStyle(
                                            color = MaterialTheme.colorScheme.onSurface,
                                            fontSize = 13.sp,
                                            fontWeight = if (isHeader) FontWeight.Bold else FontWeight.Normal,
                                            lineHeight = 18.sp
                                        ),
                                        cursorBrush = SolidColor(MaterialTheme.colorScheme.primary),
                                        singleLine = false,
                                        modifier = Modifier.fillMaxWidth(),
                                        decorationBox = { innerTextField ->
                                            if (cellText.isEmpty()) {
                                                Text(
                                                    text = if (isHeader) "Judul" else "...",
                                                    style = TextStyle(
                                                        color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.35f),
                                                        fontSize = 13.sp
                                                    )
                                                )
                                            }
                                            innerTextField()
                                        }
                                    )
                                }

                                val isDividerActive = activeDividerIndex == colIndex
                                val isRightOuterEdge = colIndex == colCount - 1

                                Box(
                                    contentAlignment = Alignment.Center,
                                    modifier = Modifier
                                        .width(DIVIDER_TOUCH_WIDTH_DP.dp)
                                        .fillMaxHeight()
                                        .pointerInput(colIndex, colCount, containerMaxWidthDp) {
                                            detectHorizontalDragGestures(
                                                onDragStart = {
                                                    activeDividerIndex = colIndex
                                                    haptic.performHapticFeedback(HapticFeedbackType.LongPress)
                                                },
                                                onDragEnd = {
                                                    activeDividerIndex = -1
                                                    // Gunakan latestBlock agar teks terbaru di semua sel tetap utuh!
                                                    latestOnUpdateBlock(latestBlock.copy(columnWidthsDp = widths.toList()))
                                                },
                                                onDragCancel = {
                                                    activeDividerIndex = -1
                                                },
                                                onHorizontalDrag = { change, dragAmountPx ->
                                                    change.consume()
                                                    val deltaDp = with(density) { dragAmountPx.toDp().value }
                                                    val currentSum = widths.sum() + (colCount * DIVIDER_TOUCH_WIDTH_DP)
                                                    val fitsScreen = currentSum <= containerMaxWidthDp + 4f

                                                    if (!isRightOuterEdge && fitsScreen && colCount in 2..3) {
                                                        val leftW = widths[colIndex]
                                                        val rightW = widths[colIndex + 1]
                                                        val maxDelta = rightW - MIN_COL_WIDTH_DP
                                                        val minDelta = MIN_COL_WIDTH_DP - leftW
                                                        val clampedDelta = deltaDp.coerceIn(minDelta, maxDelta)
                                                        widths[colIndex] = leftW + clampedDelta
                                                        widths[colIndex + 1] = rightW - clampedDelta
                                                    } else {
                                                        val newW = (widths[colIndex] + deltaDp).coerceAtLeast(MIN_COL_WIDTH_DP)
                                                        widths[colIndex] = newW
                                                    }
                                                }
                                            )
                                        }
                                ) {
                                    Box(
                                        modifier = Modifier
                                            .width(if (isDividerActive) 3.dp else 1.dp)
                                            .fillMaxHeight()
                                            .background(
                                                if (isDividerActive) ActiveGreenIndicator
                                                else MaterialTheme.colorScheme.outline.copy(alpha = 0.55f)
                                            )
                                    )
                                }
                            }
                        }

                        if (rowIndex < block.rows.lastIndex) {
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .height(1.dp)
                                    .background(MaterialTheme.colorScheme.outline.copy(alpha = 0.45f))
                            )
                        }
                    }
                }
            }

            Text(
                text = "Tips: Sentuh & geser garis vertikal antar-kolom (menyala hijau) untuk mengubah lebar.",
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.6f),
                modifier = Modifier.padding(top = 6.dp)
            )
        }
    }
}
"""

# 3. NoteRepository (Perbaikan Ekspor & Impor ZIP yang lebih tangguh & verifikasi penuh)
files["app/src/main/java/com/krdrx/noteskrdrx/data/repository/NoteRepository.kt"] = r"""package com.krdrx.noteskrdrx.data.repository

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
"""

# 4. NotesViewModel (Tema persisten, jeda lock, suppress lock saat picker/izin)
files["app/src/main/java/com/krdrx/noteskrdrx/ui/viewmodel/NotesViewModel.kt"] = r"""package com.krdrx.noteskrdrx.ui.viewmodel

import android.app.Application
import android.net.Uri
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.krdrx.noteskrdrx.data.local.AppDatabase
import com.krdrx.noteskrdrx.data.local.AppLockManager
import com.krdrx.noteskrdrx.data.local.NoteEntity
import com.krdrx.noteskrdrx.data.model.AttachmentItem
import com.krdrx.noteskrdrx.data.model.BlockType
import com.krdrx.noteskrdrx.data.model.NoteBlock
import com.krdrx.noteskrdrx.data.model.NoteColor
import com.krdrx.noteskrdrx.data.model.TaskItem
import com.krdrx.noteskrdrx.data.repository.NoteRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import java.io.File

data class EditorState(
    val noteId: Long = 0L,
    val title: String = "",
    val blocks: List<NoteBlock> = listOf(NoteBlock(type = BlockType.TEXT, text = "")),
    val color: NoteColor = NoteColor.DEFAULT,
    val isPinned: Boolean = false,
    val highlightQuery: String = ""
)

class NotesViewModel(application: Application) : AndroidViewModel(application) {
    private val repository: NoteRepository
    val lockManager = AppLockManager(application)

    private val _isLocked = MutableStateFlow(lockManager.isLockEnabled())
    val isLocked: StateFlow<Boolean> = _isLocked.asStateFlow()

    private val _hasPassword = MutableStateFlow(lockManager.isLockEnabled())
    val hasPassword: StateFlow<Boolean> = _hasPassword.asStateFlow()

    private val _lockGracePeriodMs = MutableStateFlow(lockManager.getLockGracePeriodMs())
    val lockGracePeriodMs: StateFlow<Long> = _lockGracePeriodMs.asStateFlow()

    private val _searchQuery = MutableStateFlow("")
    val searchQuery: StateFlow<String> = _searchQuery.asStateFlow()

    // Baca tema tersimpan dari SharedPreferences agar konsisten saat ditutup dari Recent Apps
    private val _isDarkTheme = MutableStateFlow(lockManager.isDarkTheme())
    val isDarkTheme: StateFlow<Boolean> = _isDarkTheme.asStateFlow()

    private val _isTrashScreenOpen = MutableStateFlow(false)
    val isTrashScreenOpen: StateFlow<Boolean> = _isTrashScreenOpen.asStateFlow()

    private val _editorState = MutableStateFlow<EditorState?>(null)
    val editorState: StateFlow<EditorState?> = _editorState.asStateFlow()

    val notesList: StateFlow<List<NoteEntity>>
    val trashedNotesList: StateFlow<List<NoteEntity>>

    init {
        val dao = AppDatabase.getInstance(application).noteDao()
        repository = NoteRepository(application, dao)

        notesList = combine(repository.getActiveNotes(), _searchQuery) { notes, query ->
            if (query.isBlank()) {
                notes
            } else {
                val q = query.trim().lowercase()
                notes.filter { note ->
                    if (note.title.lowercase().contains(q)) return@filter true
                    val blocks = repository.parseBlocks(note.blocksJson)
                    blocks.any { block ->
                        when (block.type) {
                            BlockType.TEXT -> block.text.lowercase().contains(q)
                            BlockType.TASK_LIST -> block.tasks.any { it.text.lowercase().contains(q) }
                            BlockType.TABLE -> block.rows.flatten().any { it.lowercase().contains(q) }
                            BlockType.ATTACHMENT -> block.attachment?.fileName?.lowercase()?.contains(q) == true
                        }
                    }
                }
            }
        }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

        trashedNotesList = repository.getTrashedNotes()
            .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())
    }

    fun suppressNextAutoLock() {
        lockManager.suppressNextBackgroundLock()
    }

    fun onAppBackgrounded() {
        lockManager.onAppBackgrounded()
    }

    fun onAppForegrounded() {
        if (lockManager.shouldLockOnForeground()) {
            _isLocked.value = true
        }
    }

    fun unlockWithPassword(input: String): Boolean {
        return if (lockManager.verifyPassword(input)) {
            _isLocked.value = false
            true
        } else {
            false
        }
    }

    fun unlockViaBiometric() {
        _isLocked.value = false
    }

    fun saveAppPassword(newPassword: String, gracePeriodMs: Long) {
        lockManager.setPassword(newPassword)
        lockManager.setLockGracePeriodMs(gracePeriodMs)
        _lockGracePeriodMs.value = gracePeriodMs
        val enabled = lockManager.isLockEnabled()
        _hasPassword.value = enabled
        if (!enabled) _isLocked.value = false
    }

    fun toggleTheme() {
        val next = !_isDarkTheme.value
        _isDarkTheme.value = next
        lockManager.setDarkTheme(next)
    }

    fun setTrashScreenOpen(open: Boolean) {
        _isTrashScreenOpen.value = open
    }

    fun updateSearchQuery(query: String) {
        _searchQuery.value = query
    }

    fun parseBlocks(json: String): List<NoteBlock> = repository.parseBlocks(json)

    fun openNewNote(initialBlockType: BlockType = BlockType.TEXT) {
        val initialBlocks = when (initialBlockType) {
            BlockType.TEXT -> listOf(NoteBlock(type = BlockType.TEXT, text = ""))
            BlockType.TASK_LIST -> listOf(
                NoteBlock(type = BlockType.TASK_LIST, tasks = listOf(TaskItem()))
            )
            BlockType.TABLE -> listOf(
                NoteBlock(
                    type = BlockType.TABLE,
                    columnWidthsDp = listOf(115f, 115f, 115f),
                    rows = listOf(
                        listOf("Judul 1", "Judul 2", "Judul 3"),
                        listOf("", "", "")
                    )
                )
            )
            BlockType.ATTACHMENT -> listOf(NoteBlock(type = BlockType.TEXT, text = ""))
        }
        _editorState.value = EditorState(blocks = initialBlocks)
    }

    fun openExistingNote(note: NoteEntity) {
        val parsed = repository.parseBlocks(note.blocksJson)
        val color = runCatching { NoteColor.valueOf(note.colorName) }.getOrDefault(NoteColor.DEFAULT)
        _editorState.value = EditorState(
            noteId = note.id,
            title = note.title,
            blocks = if (parsed.isEmpty()) listOf(NoteBlock(type = BlockType.TEXT)) else parsed,
            color = color,
            isPinned = note.isPinned,
            highlightQuery = _searchQuery.value.trim()
        )
    }

    fun updateEditorHighlightQuery(q: String) {
        _editorState.value = _editorState.value?.copy(highlightQuery = q)
    }

    fun updateTitle(newTitle: String) {
        _editorState.value = _editorState.value?.copy(title = newTitle)
    }

    fun updateColor(newColor: NoteColor) {
        _editorState.value = _editorState.value?.copy(color = newColor)
    }

    fun toggleEditorPin() {
        val current = _editorState.value ?: return
        _editorState.value = current.copy(isPinned = !current.isPinned)
    }

    fun toggleNotePinDirect(note: NoteEntity) {
        viewModelScope.launch {
            repository.saveNote(note.copy(isPinned = !note.isPinned))
        }
    }

    fun moveNoteToTrash(note: NoteEntity) {
        viewModelScope.launch {
            repository.moveToTrash(note)
        }
    }

    fun restoreNoteFromTrash(note: NoteEntity) {
        viewModelScope.launch {
            repository.restoreFromTrash(note)
        }
    }

    fun deleteNoteForever(note: NoteEntity) {
        viewModelScope.launch {
            repository.deletePermanently(note)
        }
    }

    fun emptyTrashNow() {
        viewModelScope.launch {
            repository.emptyTrash()
        }
    }

    fun exportBackup(uri: Uri, onComplete: (Result<Pair<Int, Int>>) -> Unit) {
        viewModelScope.launch {
            val result = repository.exportBackupToZip(uri)
            onComplete(result)
        }
    }

    fun importBackup(uri: Uri, onComplete: (Result<Pair<Int, Int>>) -> Unit) {
        viewModelScope.launch {
            val result = repository.importBackupFromZip(uri)
            onComplete(result)
        }
    }

    fun addBlock(type: BlockType) {
        val current = _editorState.value ?: return
        val newBlock = when (type) {
            BlockType.TEXT -> NoteBlock(type = BlockType.TEXT, text = "")
            BlockType.TASK_LIST -> NoteBlock(type = BlockType.TASK_LIST, tasks = listOf(TaskItem()))
            BlockType.TABLE -> NoteBlock(
                type = BlockType.TABLE,
                columnWidthsDp = listOf(115f, 115f, 115f),
                rows = listOf(
                    listOf("Kolom 1", "Kolom 2", "Kolom 3"),
                    listOf("", "", "")
                )
            )
            BlockType.ATTACHMENT -> return
        }
        _editorState.value = current.copy(blocks = current.blocks + newBlock)
    }

    fun updateBlock(updatedBlock: NoteBlock) {
        val current = _editorState.value ?: return
        val updatedList = current.blocks.map { if (it.id == updatedBlock.id) updatedBlock else it }
        _editorState.value = current.copy(blocks = updatedList)
    }

    fun removeBlock(blockId: String) {
        val current = _editorState.value ?: return
        val target = current.blocks.find { it.id == blockId }
        target?.attachment?.storedPath?.let { path ->
            runCatching { File(path).delete() }
        }
        val remaining = current.blocks.filterNot { it.id == blockId }
        _editorState.value = current.copy(
            blocks = if (remaining.isEmpty()) listOf(NoteBlock(type = BlockType.TEXT)) else remaining
        )
    }

    fun attachFileFromUri(uri: Uri) {
        viewModelScope.launch {
            val item = repository.copyUriToInternalStorage(uri) ?: return@launch
            val current = _editorState.value ?: return@launch
            val attachBlock = NoteBlock(type = BlockType.ATTACHMENT, attachment = item)
            _editorState.value = current.copy(blocks = current.blocks + attachBlock)
        }
    }

    fun prepareAudioFile(): File = repository.createNewAudioFile()

    fun attachRecordedAudio(file: File) {
        if (!file.exists() || file.length() == 0L) return
        val current = _editorState.value ?: return
        val item = AttachmentItem(
            fileName = file.name,
            storedPath = file.absolutePath,
            mimeType = "audio/mp4",
            sizeBytes = file.length(),
            isAudio = true
        )
        val attachBlock = NoteBlock(type = BlockType.ATTACHMENT, attachment = item)
        _editorState.value = current.copy(blocks = current.blocks + attachBlock)
    }

    fun saveAndCloseEditor() {
        val current = _editorState.value ?: return
        val hasMeaningfulContent = current.title.isNotBlank() || current.blocks.any { block ->
            when (block.type) {
                BlockType.TEXT -> block.text.isNotBlank()
                BlockType.TASK_LIST -> block.tasks.any { it.text.isNotBlank() }
                BlockType.TABLE -> block.rows.flatten().any { it.isNotBlank() }
                BlockType.ATTACHMENT -> block.attachment != null
            }
        }

        viewModelScope.launch {
            if (hasMeaningfulContent) {
                val entity = NoteEntity(
                    id = current.noteId,
                    title = current.title.trim(),
                    blocksJson = repository.serializeBlocks(current.blocks),
                    colorName = current.color.name,
                    isPinned = current.isPinned,
                    isDeleted = false,
                    updatedAt = System.currentTimeMillis()
                )
                repository.saveNote(entity)
            } else if (current.noteId != 0L) {
                repository.getNoteById(current.noteId)?.let { repository.moveToTrash(it) }
            }
            _editorState.value = null
        }
    }
}
"""

# 5. NotesScreens.kt (Suppress lock saat FilePicker/Backup/Mic + Pilihan Jeda Lock + Info Jumlah File Backup)
files["app/src/main/java/com/krdrx/noteskrdrx/ui/screens/NotesScreens.kt"] = r"""package com.krdrx.noteskrdrx.ui.screens

import android.Manifest
import android.content.pm.PackageManager
import android.media.MediaRecorder
import android.os.Build
import android.widget.Toast
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.biometric.BiometricManager
import androidx.biometric.BiometricPrompt
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.staggeredgrid.LazyVerticalStaggeredGrid
import androidx.compose.foundation.lazy.staggeredgrid.StaggeredGridCells
import androidx.compose.foundation.lazy.staggeredgrid.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.AttachFile
import androidx.compose.material.icons.filled.CheckBox
import androidx.compose.material.icons.filled.Clear
import androidx.compose.material.icons.filled.DarkMode
import androidx.compose.material.icons.filled.DeleteForever
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.FileDownload
import androidx.compose.material.icons.filled.FileUpload
import androidx.compose.material.icons.filled.Fingerprint
import androidx.compose.material.icons.filled.LightMode
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.LockOpen
import androidx.compose.material.icons.filled.Mic
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.Notes
import androidx.compose.material.icons.filled.PushPin
import androidx.compose.material.icons.filled.RestoreFromTrash
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Stop
import androidx.compose.material.icons.filled.TableChart
import androidx.compose.material.icons.outlined.PushPin
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.BottomAppBar
import androidx.compose.material3.Button
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import androidx.fragment.app.FragmentActivity
import com.krdrx.noteskrdrx.data.local.NoteEntity
import com.krdrx.noteskrdrx.data.model.BlockType
import com.krdrx.noteskrdrx.data.model.NoteBlock
import com.krdrx.noteskrdrx.data.model.NoteColor
import com.krdrx.noteskrdrx.ui.components.AttachmentBlock
import com.krdrx.noteskrdrx.ui.components.DynamicTableBlock
import com.krdrx.noteskrdrx.ui.components.SearchHighlightTransformation
import com.krdrx.noteskrdrx.ui.components.TaskListBlock
import com.krdrx.noteskrdrx.ui.components.buildHighlightedAnnotatedString
import com.krdrx.noteskrdrx.ui.viewmodel.EditorState
import com.krdrx.noteskrdrx.ui.viewmodel.NotesViewModel
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

@Composable
fun NotesAppRoot(viewModel: NotesViewModel) {
    val isLocked by viewModel.isLocked.collectAsState()
    val editorState by viewModel.editorState.collectAsState()
    val isTrashOpen by viewModel.isTrashScreenOpen.collectAsState()

    when {
        isLocked -> AppLockScreen(viewModel = viewModel)
        editorState != null -> NoteEditorScreen(state = editorState!!, viewModel = viewModel)
        isTrashOpen -> TrashScreen(viewModel = viewModel)
        else -> NotesHomeScreen(viewModel = viewModel)
    }
}

@Composable
fun AppLockScreen(viewModel: NotesViewModel) {
    val context = LocalContext.current
    var passwordInput by remember { mutableStateOf("") }
    var errorMessage by remember { mutableStateOf<String?>(null) }

    fun triggerBiometric() {
        val activity = context as? FragmentActivity ?: return
        val bm = BiometricManager.from(context)
        if (bm.canAuthenticate(BiometricManager.Authenticators.BIOMETRIC_WEAK) != BiometricManager.BIOMETRIC_SUCCESS) {
            return
        }
        val executor = ContextCompat.getMainExecutor(context)
        val prompt = BiometricPrompt(
            activity,
            executor,
            object : BiometricPrompt.AuthenticationCallback() {
                override fun onAuthenticationSucceeded(result: BiometricPrompt.AuthenticationResult) {
                    viewModel.unlockViaBiometric()
                }
            }
        )
        val promptInfo = BiometricPrompt.PromptInfo.Builder()
            .setTitle("Buka Kunci Notes-KRDRX")
            .setSubtitle("Gunakan sidik jari atau masukkan kata sandi")
            .setNegativeButtonText("Gunakan Kata Sandi")
            .build()
        prompt.authenticate(promptInfo)
    }

    LaunchedEffect(Unit) {
        triggerBiometric()
    }

    Surface(
        color = MaterialTheme.colorScheme.background,
        modifier = Modifier.fillMaxSize()
    ) {
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center,
            modifier = Modifier
                .fillMaxSize()
                .padding(24.dp)
        ) {
            Icon(
                imageVector = Icons.Default.Lock,
                contentDescription = null,
                tint = MaterialTheme.colorScheme.primary,
                modifier = Modifier.size(56.dp)
            )
            Spacer(modifier = Modifier.height(16.dp))
            Text(
                text = "Notes-KRDRX Terkunci",
                style = MaterialTheme.typography.headlineSmall,
                fontWeight = FontWeight.Bold
            )
            Spacer(modifier = Modifier.height(8.dp))
            Text(
                text = "Masukkan kata sandi untuk mengakses catatan Anda",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onBackground.copy(alpha = 0.7f)
            )
            Spacer(modifier = Modifier.height(20.dp))

            OutlinedTextField(
                value = passwordInput,
                onValueChange = {
                    passwordInput = it
                    errorMessage = null
                },
                label = { Text("Kata Sandi") },
                singleLine = true,
                visualTransformation = PasswordVisualTransformation(),
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                isError = errorMessage != null,
                modifier = Modifier.fillMaxWidth()
            )

            if (errorMessage != null) {
                Text(
                    text = errorMessage!!,
                    color = MaterialTheme.colorScheme.error,
                    style = MaterialTheme.typography.labelMedium,
                    modifier = Modifier.padding(top = 6.dp)
                )
            }

            Spacer(modifier = Modifier.height(16.dp))

            Button(
                onClick = {
                    if (!viewModel.unlockWithPassword(passwordInput)) {
                        errorMessage = "Kata sandi salah"
                    }
                },
                modifier = Modifier.fillMaxWidth()
            ) {
                Text("Buka Aplikasi")
            }

            Spacer(modifier = Modifier.height(8.dp))

            OutlinedButton(
                onClick = { triggerBiometric() },
                modifier = Modifier.fillMaxWidth()
            ) {
                Icon(Icons.Default.Fingerprint, contentDescription = null)
                Spacer(modifier = Modifier.width(8.dp))
                Text("Gunakan Sidik Jari")
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun NotesHomeScreen(viewModel: NotesViewModel) {
    val context = LocalContext.current
    val notes by viewModel.notesList.collectAsState()
    val trashedNotes by viewModel.trashedNotesList.collectAsState()
    val searchQuery by viewModel.searchQuery.collectAsState()
    val isDark by viewModel.isDarkTheme.collectAsState()
    val hasPassword by viewModel.hasPassword.collectAsState()
    val currentGraceMs by viewModel.lockGracePeriodMs.collectAsState()

    var showMenu by remember { mutableStateOf(false) }
    var showPasswordDialog by remember { mutableStateOf(false) }

    val exportBackupLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.CreateDocument("application/zip")
    ) { uri ->
        uri?.let {
            viewModel.exportBackup(it) { res ->
                res.onSuccess { (noteCount, fileCount) ->
                    Toast.makeText(
                        context,
                        "Backup selesai: $noteCount catatan & $fileCount lampiran",
                        Toast.LENGTH_LONG
                    ).show()
                }.onFailure { err ->
                    Toast.makeText(context, "Gagal ekspor: ${err.message}", Toast.LENGTH_LONG).show()
                }
            }
        }
    }

    val importBackupLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.OpenDocument()
    ) { uri ->
        uri?.let {
            viewModel.importBackup(it) { res ->
                res.onSuccess { (noteCount, fileCount) ->
                    Toast.makeText(
                        context,
                        "Impor berhasil: $noteCount catatan & $fileCount lampiran",
                        Toast.LENGTH_LONG
                    ).show()
                }.onFailure { err ->
                    Toast.makeText(context, "Gagal impor: ${err.message}", Toast.LENGTH_LONG).show()
                }
            }
        }
    }

    if (showPasswordDialog) {
        PasswordSetupDialog(
            hasExistingPassword = hasPassword,
            currentGracePeriodMs = currentGraceMs,
            onDismiss = { showPasswordDialog = false },
            onSavePassword = { newPass, graceMs ->
                viewModel.saveAppPassword(newPass, graceMs)
                showPasswordDialog = false
                Toast.makeText(
                    context,
                    if (newPass.isBlank()) "Kunci kata sandi dinonaktifkan" else "Pengaturan kunci aplikasi disimpan",
                    Toast.LENGTH_SHORT
                ).show()
            }
        )
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Text(
                        text = "Notes-KRDRX",
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.primary
                    )
                },
                actions = {
                    IconButton(onClick = { viewModel.toggleTheme() }) {
                        Icon(
                            imageVector = if (isDark) Icons.Default.LightMode else Icons.Default.DarkMode,
                            contentDescription = "Ganti Tema"
                        )
                    }
                    Box {
                        IconButton(onClick = { showMenu = true }) {
                            Icon(Icons.Default.MoreVert, contentDescription = "Menu Lainnya")
                        }
                        DropdownMenu(
                            expanded = showMenu,
                            onDismissRequest = { showMenu = false }
                        ) {
                            DropdownMenuItem(
                                text = { Text("Tempat Sampah (${trashedNotes.size})") },
                                leadingIcon = { Icon(Icons.Default.DeleteOutline, null) },
                                onClick = {
                                    showMenu = false
                                    viewModel.setTrashScreenOpen(true)
                                }
                            )
                            DropdownMenuItem(
                                text = { Text("Ekspor Backup (.zip)") },
                                leadingIcon = { Icon(Icons.Default.FileUpload, null) },
                                onClick = {
                                    showMenu = false
                                    viewModel.suppressNextAutoLock()
                                    val stamp = SimpleDateFormat("yyyyMMdd_HHmm", Locale.US).format(Date())
                                    exportBackupLauncher.launch("Notes-KRDRX_Backup_$stamp.zip")
                                }
                            )
                            DropdownMenuItem(
                                text = { Text("Impor Backup (.zip)") },
                                leadingIcon = { Icon(Icons.Default.FileDownload, null) },
                                onClick = {
                                    showMenu = false
                                    viewModel.suppressNextAutoLock()
                                    importBackupLauncher.launch(arrayOf("application/zip", "application/octet-stream", "*/*"))
                                }
                            )
                            DropdownMenuItem(
                                text = { Text(if (hasPassword) "Ubah Kata Sandi & Jeda Kunci" else "Atur Kata Sandi Masuk") },
                                leadingIcon = { Icon(if (hasPassword) Icons.Default.Lock else Icons.Default.LockOpen, null) },
                                onClick = {
                                    showMenu = false
                                    showPasswordDialog = true
                                }
                            )
                        }
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.background
                )
            )
        },
        bottomBar = {
            BottomAppBar(
                containerColor = MaterialTheme.colorScheme.surface,
                actions = {
                    IconButton(onClick = { viewModel.openNewNote(BlockType.TASK_LIST) }) {
                        Icon(Icons.Default.CheckBox, contentDescription = "Checklist Baru")
                    }
                    IconButton(onClick = { viewModel.openNewNote(BlockType.TABLE) }) {
                        Icon(Icons.Default.TableChart, contentDescription = "Tabel Baru")
                    }
                },
                floatingActionButton = {
                    FloatingActionButton(
                        onClick = { viewModel.openNewNote(BlockType.TEXT) },
                        containerColor = MaterialTheme.colorScheme.primary,
                        contentColor = MaterialTheme.colorScheme.onPrimary
                    ) {
                        Icon(Icons.Default.Add, contentDescription = "Catatan Baru")
                    }
                }
            )
        }
    ) { innerPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
                .padding(horizontal = 12.dp)
        ) {
            OutlinedTextField(
                value = searchQuery,
                onValueChange = { viewModel.updateSearchQuery(it) },
                placeholder = { Text("Cari kata di catatan, tabel, atau tugas...") },
                leadingIcon = { Icon(Icons.Default.Search, contentDescription = null) },
                trailingIcon = {
                    if (searchQuery.isNotEmpty()) {
                        IconButton(onClick = { viewModel.updateSearchQuery("") }) {
                            Icon(Icons.Default.Clear, contentDescription = "Hapus Pencarian")
                        }
                    }
                },
                singleLine = true,
                shape = RoundedCornerShape(24.dp),
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(bottom = 12.dp)
            )

            if (notes.isEmpty()) {
                Box(
                    contentAlignment = Alignment.Center,
                    modifier = Modifier.fillMaxSize()
                ) {
                    Text(
                        text = if (searchQuery.isBlank()) {
                            "Belum ada catatan. Ketuk + untuk membuat catatan, tabel, atau daftar tugas."
                        } else {
                            "Tidak ditemukan catatan yang cocok dengan '$searchQuery'."
                        },
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onBackground.copy(alpha = 0.6f)
                    )
                }
            } else {
                LazyVerticalStaggeredGrid(
                    columns = StaggeredGridCells.Fixed(2),
                    verticalItemSpacing = 10.dp,
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                    contentPadding = PaddingValues(bottom = 24.dp),
                    modifier = Modifier.fillMaxSize()
                ) {
                    items(notes, key = { it.id }) { note ->
                        NoteCardItem(
                            note = note,
                            isDark = isDark,
                            searchQuery = searchQuery,
                            blocks = viewModel.parseBlocks(note.blocksJson),
                            onClick = { viewModel.openExistingNote(note) },
                            onTogglePin = { viewModel.toggleNotePinDirect(note) },
                            onMoveToTrash = {
                                viewModel.moveNoteToTrash(note)
                                Toast.makeText(context, "Dipindahkan ke Tempat Sampah", Toast.LENGTH_SHORT).show()
                            }
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun NoteCardItem(
    note: NoteEntity,
    isDark: Boolean,
    searchQuery: String,
    blocks: List<NoteBlock>,
    onClick: () -> Unit,
    onTogglePin: () -> Unit,
    onMoveToTrash: () -> Unit
) {
    val noteColor = runCatching { NoteColor.valueOf(note.colorName) }.getOrDefault(NoteColor.DEFAULT)
    val cardBg = Color(if (isDark) noteColor.darkHex else noteColor.lightHex)

    Surface(
        shape = RoundedCornerShape(14.dp),
        color = cardBg,
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline.copy(alpha = 0.35f)),
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onClick() }
    ) {
        Column(modifier = Modifier.padding(12.dp)) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
                modifier = Modifier.fillMaxWidth()
            ) {
                if (note.title.isNotBlank()) {
                    Text(
                        text = buildHighlightedAnnotatedString(note.title, searchQuery),
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.Bold,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.weight(1f)
                    )
                } else {
                    Spacer(modifier = Modifier.weight(1f))
                }

                IconButton(onClick = onTogglePin, modifier = Modifier.size(24.dp)) {
                    Icon(
                        imageVector = if (note.isPinned) Icons.Filled.PushPin else Icons.Outlined.PushPin,
                        contentDescription = "Pin",
                        tint = if (note.isPinned) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface.copy(alpha = 0.5f),
                        modifier = Modifier.size(16.dp)
                    )
                }
            }

            Spacer(modifier = Modifier.height(6.dp))

            blocks.take(3).forEach { block ->
                when (block.type) {
                    BlockType.TEXT -> {
                        if (block.text.isNotBlank()) {
                            Text(
                                text = buildHighlightedAnnotatedString(block.text, searchQuery),
                                style = MaterialTheme.typography.bodySmall,
                                maxLines = 4,
                                overflow = TextOverflow.Ellipsis,
                                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.85f)
                            )
                        }
                    }
                    BlockType.TASK_LIST -> {
                        val done = block.tasks.count { it.isChecked }
                        val matchedTask = if (searchQuery.isNotBlank()) {
                            block.tasks.firstOrNull { it.text.contains(searchQuery, ignoreCase = true) }
                        } else null

                        Text(
                            text = "Checklist: $done/${block.tasks.size} selesai",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.padding(top = 4.dp)
                        )
                        if (matchedTask != null) {
                            Text(
                                text = buildHighlightedAnnotatedString("• ${matchedTask.text}", searchQuery),
                                style = MaterialTheme.typography.bodySmall,
                                maxLines = 2,
                                overflow = TextOverflow.Ellipsis
                            )
                        }
                    }
                    BlockType.TABLE -> {
                        val r = block.rows.size
                        val c = block.columnWidthsDp.size
                        val matchedCell = if (searchQuery.isNotBlank()) {
                            block.rows.flatten().firstOrNull { it.contains(searchQuery, ignoreCase = true) }
                        } else null

                        Text(
                            text = "Tabel (${r}x${c})",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.secondary,
                            modifier = Modifier.padding(top = 4.dp)
                        )
                        if (matchedCell != null) {
                            Text(
                                text = buildHighlightedAnnotatedString(matchedCell, searchQuery),
                                style = MaterialTheme.typography.bodySmall,
                                maxLines = 2,
                                overflow = TextOverflow.Ellipsis
                            )
                        }
                    }
                    BlockType.ATTACHMENT -> {
                        block.attachment?.let {
                            Text(
                                text = buildHighlightedAnnotatedString("Lampiran: ${it.fileName}", searchQuery),
                                style = MaterialTheme.typography.labelSmall,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.75f),
                                modifier = Modifier.padding(top = 4.dp)
                            )
                        }
                    }
                }
            }

            Row(
                horizontalArrangement = Arrangement.End,
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(top = 8.dp)
            ) {
                IconButton(onClick = onMoveToTrash, modifier = Modifier.size(22.dp)) {
                    Icon(
                        imageVector = Icons.Default.DeleteOutline,
                        contentDescription = "Pindah ke Sampah",
                        tint = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.5f),
                        modifier = Modifier.size(16.dp)
                    )
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun TrashScreen(viewModel: NotesViewModel) {
    val context = LocalContext.current
    val trashedNotes by viewModel.trashedNotesList.collectAsState()

    BackHandler {
        viewModel.setTrashScreenOpen(false)
    }

    Scaffold(
        topBar = {
            TopAppBar(
                navigationIcon = {
                    IconButton(onClick = { viewModel.setTrashScreenOpen(false) }) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Kembali")
                    }
                },
                title = { Text("Tempat Sampah (${trashedNotes.size})") },
                actions = {
                    if (trashedNotes.isNotEmpty()) {
                        TextButton(onClick = {
                            viewModel.emptyTrashNow()
                            Toast.makeText(context, "Tempat sampah dikosongkan", Toast.LENGTH_SHORT).show()
                        }) {
                            Text("Kosongkan", color = MaterialTheme.colorScheme.error)
                        }
                    }
                }
            )
        }
    ) { innerPadding ->
        if (trashedNotes.isEmpty()) {
            Box(
                contentAlignment = Alignment.Center,
                modifier = Modifier
                    .fillMaxSize()
                    .padding(innerPadding)
            ) {
                Text(
                    text = "Tempat sampah kosong.",
                    color = MaterialTheme.colorScheme.onBackground.copy(alpha = 0.6f)
                )
            }
        } else {
            LazyColumn(
                contentPadding = PaddingValues(12.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
                modifier = Modifier
                    .fillMaxSize()
                    .padding(innerPadding)
            ) {
                items(trashedNotes, key = { it.id }) { note ->
                    Surface(
                        shape = RoundedCornerShape(12.dp),
                        color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.5f),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            modifier = Modifier.padding(12.dp)
                        ) {
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = note.title.ifBlank { "(Tanpa Judul)" },
                                    style = MaterialTheme.typography.titleMedium,
                                    fontWeight = FontWeight.Bold,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis
                                )
                                val blocks = viewModel.parseBlocks(note.blocksJson)
                                Text(
                                    text = "${blocks.size} blok konten",
                                    style = MaterialTheme.typography.labelSmall,
                                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.65f)
                                )
                            }

                            IconButton(onClick = {
                                viewModel.restoreNoteFromTrash(note)
                                Toast.makeText(context, "Catatan dipulihkan", Toast.LENGTH_SHORT).show()
                            }) {
                                Icon(
                                    imageVector = Icons.Default.RestoreFromTrash,
                                    contentDescription = "Pulihkan",
                                    tint = MaterialTheme.colorScheme.primary
                                )
                            }

                            IconButton(onClick = {
                                viewModel.deleteNoteForever(note)
                                Toast.makeText(context, "Dihapus permanen", Toast.LENGTH_SHORT).show()
                            }) {
                                Icon(
                                    imageVector = Icons.Default.DeleteForever,
                                    contentDescription = "Hapus Permanen",
                                    tint = MaterialTheme.colorScheme.error
                                )
                            }
                        }
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun NoteEditorScreen(
    state: EditorState,
    viewModel: NotesViewModel
) {
    val context = LocalContext.current
    val isDark by viewModel.isDarkTheme.collectAsState()
    val bgColor = Color(if (isDark) state.color.darkHex else state.color.lightHex)
    val titleHighlightTransform = remember(state.highlightQuery) {
        SearchHighlightTransformation(state.highlightQuery)
    }

    var isRecording by remember { mutableStateOf(false) }
    var recorder by remember { mutableStateOf<MediaRecorder?>(null) }
    var currentAudioFile by remember { mutableStateOf<File?>(null) }
    var showInNoteSearch by remember { mutableStateOf(state.highlightQuery.isNotEmpty()) }

    val filePickerLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.OpenDocument()
    ) { uri ->
        uri?.let { viewModel.attachFileFromUri(it) }
    }

    fun startAudioRecording() {
        try {
            val outFile = viewModel.prepareAudioFile()
            val mr = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                MediaRecorder(context)
            } else {
                @Suppress("DEPRECATION")
                MediaRecorder()
            }
            mr.setAudioSource(MediaRecorder.AudioSource.MIC)
            mr.setOutputFormat(MediaRecorder.OutputFormat.MPEG_4)
            mr.setAudioEncoder(MediaRecorder.AudioEncoder.AAC)
            mr.setOutputFile(outFile.absolutePath)
            mr.prepare()
            mr.start()

            recorder = mr
            currentAudioFile = outFile
            isRecording = true
        } catch (_: Exception) {
            Toast.makeText(context, "Gagal memulai rekaman audio", Toast.LENGTH_SHORT).show()
        }
    }

    fun stopAudioRecording() {
        try {
            recorder?.stop()
            recorder?.release()
            recorder = null
            isRecording = false
            currentAudioFile?.let { viewModel.attachRecordedAudio(it) }
            currentAudioFile = null
        } catch (_: Exception) {
            isRecording = false
        }
    }

    val audioPermissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (granted) {
            startAudioRecording()
        } else {
            Toast.makeText(context, "Izin mikrofon ditolak", Toast.LENGTH_SHORT).show()
        }
    }

    DisposableEffect(Unit) {
        onDispose {
            if (isRecording) {
                runCatching {
                    recorder?.stop()
                    recorder?.release()
                }
            }
        }
    }

    BackHandler {
        if (isRecording) stopAudioRecording()
        viewModel.saveAndCloseEditor()
    }

    Scaffold(
        containerColor = bgColor,
        topBar = {
            TopAppBar(
                navigationIcon = {
                    IconButton(onClick = {
                        if (isRecording) stopAudioRecording()
                        viewModel.saveAndCloseEditor()
                    }) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Simpan & Kembali")
                    }
                },
                title = { Text("Editor Catatan", style = MaterialTheme.typography.titleMedium) },
                actions = {
                    IconButton(onClick = {
                        showInNoteSearch = !showInNoteSearch
                        if (!showInNoteSearch) viewModel.updateEditorHighlightQuery("")
                    }) {
                        Icon(
                            imageVector = Icons.Default.Search,
                            contentDescription = "Stabilo / Cari di Dalam Catatan",
                            tint = if (state.highlightQuery.isNotEmpty()) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface
                        )
                    }
                    IconButton(onClick = { viewModel.toggleEditorPin() }) {
                        Icon(
                            imageVector = if (state.isPinned) Icons.Filled.PushPin else Icons.Outlined.PushPin,
                            contentDescription = "Pin Catatan",
                            tint = if (state.isPinned) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = bgColor)
            )
        },
        bottomBar = {
            Surface(
                color = MaterialTheme.colorScheme.surface,
                tonalElevation = 3.dp,
                modifier = Modifier.imePadding()
            ) {
                Column(modifier = Modifier.padding(horizontal = 8.dp, vertical = 6.dp)) {
                    Row(
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        modifier = Modifier
                            .fillMaxWidth()
                            .horizontalScroll(rememberScrollState())
                            .padding(bottom = 6.dp)
                    ) {
                        NoteColor.entries.forEach { noteColor ->
                            val swatchColor = Color(if (isDark) noteColor.darkHex else noteColor.lightHex)
                            val selected = state.color == noteColor
                            Box(
                                modifier = Modifier
                                    .size(26.dp)
                                    .clip(CircleShape)
                                    .background(swatchColor)
                                    .clickable { viewModel.updateColor(noteColor) }
                                    .padding(2.dp)
                            ) {
                                if (selected) {
                                    Box(
                                        modifier = Modifier
                                            .fillMaxSize()
                                            .clip(CircleShape)
                                            .background(MaterialTheme.colorScheme.primary.copy(alpha = 0.45f))
                                    )
                                }
                            }
                        }
                    }

                    Row(
                        horizontalArrangement = Arrangement.spacedBy(6.dp),
                        modifier = Modifier
                            .fillMaxWidth()
                            .horizontalScroll(rememberScrollState())
                    ) {
                        FilterChip(
                            selected = false,
                            onClick = { viewModel.addBlock(BlockType.TEXT) },
                            label = { Text("Teks", fontSize = 12.sp) },
                            leadingIcon = { Icon(Icons.Default.Notes, null, Modifier.size(16.dp)) }
                        )
                        FilterChip(
                            selected = false,
                            onClick = { viewModel.addBlock(BlockType.TASK_LIST) },
                            label = { Text("Task List", fontSize = 12.sp) },
                            leadingIcon = { Icon(Icons.Default.CheckBox, null, Modifier.size(16.dp)) }
                        )
                        FilterChip(
                            selected = false,
                            onClick = { viewModel.addBlock(BlockType.TABLE) },
                            label = { Text("Tabel", fontSize = 12.sp) },
                            leadingIcon = { Icon(Icons.Default.TableChart, null, Modifier.size(16.dp)) }
                        )
                        FilterChip(
                            selected = false,
                            onClick = {
                                // Cegah kunci otomatis saat pemilih file Android terbuka
                                viewModel.suppressNextAutoLock()
                                filePickerLauncher.launch(arrayOf("*/*"))
                            },
                            label = { Text("File/PDF/ZIP", fontSize = 12.sp) },
                            leadingIcon = { Icon(Icons.Default.AttachFile, null, Modifier.size(16.dp)) }
                        )
                        FilterChip(
                            selected = isRecording,
                            onClick = {
                                if (isRecording) {
                                    stopAudioRecording()
                                } else {
                                    val granted = ContextCompat.checkSelfPermission(
                                        context,
                                        Manifest.permission.RECORD_AUDIO
                                    ) == PackageManager.PERMISSION_GRANTED
                                    if (granted) {
                                        startAudioRecording()
                                    } else {
                                        viewModel.suppressNextAutoLock()
                                        audioPermissionLauncher.launch(Manifest.permission.RECORD_AUDIO)
                                    }
                                }
                            },
                            label = { Text(if (isRecording) "Stop Rekam" else "Rekam Audio", fontSize = 12.sp) },
                            leadingIcon = {
                                Icon(
                                    imageVector = if (isRecording) Icons.Default.Stop else Icons.Default.Mic,
                                    contentDescription = null,
                                    tint = if (isRecording) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.primary,
                                    modifier = Modifier.size(16.dp)
                                )
                            }
                        )
                    }
                }
            }
        }
    ) { innerPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
        ) {
            if (showInNoteSearch) {
                OutlinedTextField(
                    value = state.highlightQuery,
                    onValueChange = { viewModel.updateEditorHighlightQuery(it) },
                    placeholder = { Text("Stabilo kata di catatan & tabel ini...") },
                    singleLine = true,
                    leadingIcon = { Icon(Icons.Default.Search, contentDescription = null) },
                    trailingIcon = {
                        IconButton(onClick = {
                            viewModel.updateEditorHighlightQuery("")
                            showInNoteSearch = false
                        }) {
                            Icon(Icons.Default.Clear, contentDescription = "Tutup Stabilo")
                        }
                    },
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 4.dp)
                )
            }

            LazyColumn(
                verticalArrangement = Arrangement.spacedBy(12.dp),
                contentPadding = PaddingValues(16.dp),
                modifier = Modifier.fillMaxSize()
            ) {
                item {
                    BasicTextField(
                        value = state.title,
                        onValueChange = { viewModel.updateTitle(it) },
                        visualTransformation = titleHighlightTransform,
                        textStyle = TextStyle(
                            color = MaterialTheme.colorScheme.onSurface,
                            fontSize = 22.sp,
                            fontWeight = FontWeight.Bold
                        ),
                        cursorBrush = SolidColor(MaterialTheme.colorScheme.primary),
                        modifier = Modifier.fillMaxWidth(),
                        decorationBox = { inner ->
                            if (state.title.isEmpty()) {
                                Text(
                                    text = "Judul catatan",
                                    style = TextStyle(
                                        color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.45f),
                                        fontSize = 22.sp,
                                        fontWeight = FontWeight.Bold
                                    )
                                )
                            }
                            inner()
                        }
                    )
                }

                items(state.blocks, key = { it.id }) { block ->
                    when (block.type) {
                        BlockType.TEXT -> {
                            val textHighlight = remember(state.highlightQuery) {
                                SearchHighlightTransformation(state.highlightQuery)
                            }
                            BasicTextField(
                                value = block.text,
                                onValueChange = { viewModel.updateBlock(block.copy(text = it)) },
                                visualTransformation = textHighlight,
                                textStyle = TextStyle(
                                    color = MaterialTheme.colorScheme.onSurface,
                                    fontSize = 16.sp,
                                    lineHeight = 23.sp
                                ),
                                cursorBrush = SolidColor(MaterialTheme.colorScheme.primary),
                                modifier = Modifier.fillMaxWidth(),
                                decorationBox = { inner ->
                                    if (block.text.isEmpty()) {
                                        Text(
                                            text = "Mulai menulis catatan...",
                                            style = TextStyle(
                                                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.45f),
                                                fontSize = 16.sp
                                            )
                                        )
                                    }
                                    inner()
                                }
                            )
                        }
                        BlockType.TASK_LIST -> {
                            TaskListBlock(
                                block = block,
                                highlightQuery = state.highlightQuery,
                                onUpdateBlock = { viewModel.updateBlock(it) },
                                onDeleteBlock = { viewModel.removeBlock(block.id) }
                            )
                        }
                        BlockType.TABLE -> {
                            DynamicTableBlock(
                                block = block,
                                highlightQuery = state.highlightQuery,
                                onUpdateBlock = { viewModel.updateBlock(it) },
                                onDeleteBlock = { viewModel.removeBlock(block.id) }
                            )
                        }
                        BlockType.ATTACHMENT -> {
                            AttachmentBlock(
                                block = block,
                                highlightQuery = state.highlightQuery,
                                onDeleteBlock = { viewModel.removeBlock(block.id) }
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun PasswordSetupDialog(
    hasExistingPassword: Boolean,
    currentGracePeriodMs: Long,
    onDismiss: () -> Unit,
    onSavePassword: (String, Long) -> Unit
) {
    var pass by remember { mutableStateOf("") }
    var selectedGraceMs by remember { mutableLongStateOf(currentGracePeriodMs) }

    val graceOptions = listOf(
        0L to "Segera",
        30_000L to "30 Detik",
        60_000L to "1 Menit",
        300_000L to "5 Menit"
    )

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(if (hasExistingPassword) "Kata Sandi & Jeda Kunci" else "Buat Kata Sandi Masuk") },
        text = {
            Column {
                Text(
                    text = if (hasExistingPassword) {
                        "Isi kata sandi baru (atau kosongkan untuk menonaktifkan kunci):"
                    } else {
                        "Kata sandi diminta saat aplikasi dibuka atau setelah jeda di latar belakang:"
                    },
                    style = MaterialTheme.typography.bodySmall
                )
                Spacer(modifier = Modifier.height(10.dp))
                OutlinedTextField(
                    value = pass,
                    onValueChange = { pass = it },
                    label = { Text("Kata Sandi") },
                    singleLine = true,
                    visualTransformation = PasswordVisualTransformation(),
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                    modifier = Modifier.fillMaxWidth()
                )
                Spacer(modifier = Modifier.height(12.dp))
                Text(
                    text = "Jeda Kunci Otomatis saat Pindah Aplikasi:",
                    style = MaterialTheme.typography.labelMedium
                )
                Row(
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                    modifier = Modifier
                        .fillMaxWidth()
                        .horizontalScroll(rememberScrollState())
                        .padding(top = 6.dp)
                ) {
                    graceOptions.forEach { (ms, label) ->
                        FilterChip(
                            selected = selectedGraceMs == ms,
                            onClick = { selectedGraceMs = ms },
                            label = { Text(label, fontSize = 11.sp) }
                        )
                    }
                }
            }
        },
        confirmButton = {
            Button(onClick = { onSavePassword(pass.trim(), selectedGraceMs) }) {
                Text("Simpan")
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) {
                Text("Batal")
            }
        }
    )
}
"""

# 6. MainActivity (Lifecycle ON_STOP catat waktu + ON_START cek jeda grace period)
files["app/src/main/java/com/krdrx/noteskrdrx/MainActivity.kt"] = r"""package com.krdrx.noteskrdrx

import android.os.Bundle
import androidx.activity.compose.setContent
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.fragment.app.FragmentActivity
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.ProcessLifecycleOwner
import androidx.lifecycle.viewmodel.compose.viewModel
import com.krdrx.noteskrdrx.ui.screens.NotesAppRoot
import com.krdrx.noteskrdrx.ui.theme.NotesKrdrxTheme
import com.krdrx.noteskrdrx.ui.viewmodel.NotesViewModel

class MainActivity : FragmentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            val viewModel: NotesViewModel = viewModel()
            val isDark by viewModel.isDarkTheme.collectAsState()

            DisposableEffect(Unit) {
                val observer = LifecycleEventObserver { _, event ->
                    when (event) {
                        Lifecycle.Event.ON_STOP -> viewModel.onAppBackgrounded()
                        Lifecycle.Event.ON_START -> viewModel.onAppForegrounded()
                        else -> Unit
                    }
                }
                ProcessLifecycleOwner.get().lifecycle.addObserver(observer)
                onDispose {
                    ProcessLifecycleOwner.get().lifecycle.removeObserver(observer)
                }
            }

            NotesKrdrxTheme(darkTheme = isDark) {
                NotesAppRoot(viewModel = viewModel)
            }
        }
    }
}
"""

for rel_path, content in files.items():
    path = BASE_DIR / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.lstrip("\n"), encoding="utf-8")
    print(f"Patched: {rel_path}")

print("\nSelesai! Seluruh 5 perbaikan berhasil diterapkan.")
