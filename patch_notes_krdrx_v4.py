from pathlib import Path

BASE_DIR = Path(".")
files = {}

# 1. DynamicTableBlock.kt (Hilangkan celah kosong 7dp di sisi kanan kolom terakhir)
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
private const val INNER_DIVIDER_TOUCH_DP = 14f
private const val OUTER_EDGE_TOUCH_DP = 8f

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
                // Pembatas dalam ada (colCount - 1), sedangkan tepi kanan tidak menambah spacer kosong di dalam bingkai
                val innerDividersTotalDp = (colCount - 1).coerceAtLeast(0) * INNER_DIVIDER_TOUCH_DP
                val exactTableWidthDp = widths.sum() + innerDividersTotalDp

                val scrollModifier = if (exactTableWidthDp + OUTER_EDGE_TOUCH_DP > containerMaxWidthDp) {
                    Modifier.horizontalScroll(horizontalScrollState)
                } else {
                    Modifier
                }

                // Row luar menampung kotak tabel (exactTableWidthDp) dan handle drag tepi kanan di luar bingkai
                Row(
                    modifier = scrollModifier.height(IntrinsicSize.Min)
                ) {
                    Column(
                        modifier = Modifier
                            .width(exactTableWidthDp.dp)
                            .border(
                                width = if (activeDividerIndex == colCount - 1) 2.dp else 1.dp,
                                color = if (activeDividerIndex == colCount - 1) ActiveGreenIndicator
                                else MaterialTheme.colorScheme.outline.copy(alpha = 0.6f),
                                shape = RoundedCornerShape(6.dp)
                            )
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
                                    val isLastCol = colIndex == colCount - 1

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

                                    // Garis pembatas vertikal hanya dirender DI ANTARA kolom (bukan setelah kolom terakhir)
                                    if (!isLastCol) {
                                        val isDividerActive = activeDividerIndex == colIndex
                                        Box(
                                            contentAlignment = Alignment.Center,
                                            modifier = Modifier
                                                .width(INNER_DIVIDER_TOUCH_DP.dp)
                                                .fillMaxHeight()
                                                .pointerInput(colIndex, colCount, containerMaxWidthDp) {
                                                    detectHorizontalDragGestures(
                                                        onDragStart = {
                                                            activeDividerIndex = colIndex
                                                            haptic.performHapticFeedback(HapticFeedbackType.LongPress)
                                                        },
                                                        onDragEnd = {
                                                            activeDividerIndex = -1
                                                            latestOnUpdateBlock(latestBlock.copy(columnWidthsDp = widths.toList()))
                                                        },
                                                        onDragCancel = {
                                                            activeDividerIndex = -1
                                                        },
                                                        onHorizontalDrag = { change, dragAmountPx ->
                                                            change.consume()
                                                            val deltaDp = with(density) { dragAmountPx.toDp().value }
                                                            val currentSum = widths.sum() + innerDividersTotalDp
                                                            val fitsScreen = currentSum <= containerMaxWidthDp + 4f

                                                            if (fitsScreen && colCount in 2..3) {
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

                    // Handle tarik batas luar kanan kolom terakhir (tanpa ruang kosong di dalam bingkai tabel)
                    val lastColIdx = colCount - 1
                    Box(
                        contentAlignment = Alignment.CenterStart,
                        modifier = Modifier
                            .width(OUTER_EDGE_TOUCH_DP.dp)
                            .fillMaxHeight()
                            .pointerInput(lastColIdx, colCount) {
                                detectHorizontalDragGestures(
                                    onDragStart = {
                                        activeDividerIndex = lastColIdx
                                        haptic.performHapticFeedback(HapticFeedbackType.LongPress)
                                    },
                                    onDragEnd = {
                                        activeDividerIndex = -1
                                        latestOnUpdateBlock(latestBlock.copy(columnWidthsDp = widths.toList()))
                                    },
                                    onDragCancel = {
                                        activeDividerIndex = -1
                                    },
                                    onHorizontalDrag = { change, dragAmountPx ->
                                        change.consume()
                                        val deltaDp = with(density) { dragAmountPx.toDp().value }
                                        val newW = (widths[lastColIdx] + deltaDp).coerceAtLeast(MIN_COL_WIDTH_DP)
                                        widths[lastColIdx] = newW
                                    }
                                )
                            }
                    ) {
                        if (activeDividerIndex == lastColIdx) {
                            Box(
                                modifier = Modifier
                                    .width(3.dp)
                                    .fillMaxHeight()
                                    .background(ActiveGreenIndicator)
                            )
                        }
                    }
                }
            }

            Text(
                text = "Tips: Sentuh & geser garis vertikal antar-kolom atau tepi kanan tabel (menyala hijau) untuk mengubah lebar.",
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.6f),
                modifier = Modifier.padding(top = 6.dp)
            )
        }
    }
}
"""

# 2. NotesViewModel.kt (Tambahkan updatedAt ke EditorState)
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
    val updatedAt: Long = System.currentTimeMillis(),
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
        _editorState.value = EditorState(
            blocks = initialBlocks,
            updatedAt = System.currentTimeMillis()
        )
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
            updatedAt = note.updatedAt,
            highlightQuery = _searchQuery.value.trim()
        )
    }

    fun updateEditorHighlightQuery(q: String) {
        _editorState.value = _editorState.value?.copy(highlightQuery = q)
    }

    fun updateTitle(newTitle: String) {
        _editorState.value = _editorState.value?.copy(
            title = newTitle,
            updatedAt = System.currentTimeMillis()
        )
    }

    fun updateColor(newColor: NoteColor) {
        _editorState.value = _editorState.value?.copy(
            color = newColor,
            updatedAt = System.currentTimeMillis()
        )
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
        _editorState.value = current.copy(
            blocks = current.blocks + newBlock,
            updatedAt = System.currentTimeMillis()
        )
    }

    fun updateBlock(updatedBlock: NoteBlock) {
        val current = _editorState.value ?: return
        val updatedList = current.blocks.map { if (it.id == updatedBlock.id) updatedBlock else it }
        _editorState.value = current.copy(
            blocks = updatedList,
            updatedAt = System.currentTimeMillis()
        )
    }

    fun removeBlock(blockId: String) {
        val current = _editorState.value ?: return
        val target = current.blocks.find { it.id == blockId }
        target?.attachment?.storedPath?.let { path ->
            runCatching { File(path).delete() }
        }
        val remaining = current.blocks.filterNot { it.id == blockId }
        _editorState.value = current.copy(
            blocks = if (remaining.isEmpty()) listOf(NoteBlock(type = BlockType.TEXT)) else remaining,
            updatedAt = System.currentTimeMillis()
        )
    }

    fun attachFileFromUri(uri: Uri) {
        viewModelScope.launch {
            val item = repository.copyUriToInternalStorage(uri) ?: return@launch
            val current = _editorState.value ?: return@launch
            val attachBlock = NoteBlock(type = BlockType.ATTACHMENT, attachment = item)
            _editorState.value = current.copy(
                blocks = current.blocks + attachBlock,
                updatedAt = System.currentTimeMillis()
            )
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
        _editorState.value = current.copy(
            blocks = current.blocks + attachBlock,
            updatedAt = System.currentTimeMillis()
        )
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
                    updatedAt = current.updatedAt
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

# 3. NotesScreens.kt (Tambahkan Timestamp di Kartu Catatan DD/MM/YYYY & di Editor DD/MM/YYYY - HH:mm:ss)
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

private fun formatCardDate(timestampMs: Long): String {
    val sdf = SimpleDateFormat("dd/MM/yyyy", Locale.getDefault())
    return sdf.format(Date(timestampMs))
}

private fun formatEditorDateTime(timestampMs: Long): String {
    val sdf = SimpleDateFormat("dd/MM/yyyy - HH:mm:ss", Locale.getDefault())
    return sdf.format(Date(timestampMs))
}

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

            // Posisi paling bawah kartu catatan: Timestamp (DD/MM/YYYY) di kiri & ikon hapus di kanan
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(top = 10.dp)
            ) {
                Text(
                    text = formatCardDate(note.updatedAt),
                    style = MaterialTheme.typography.labelSmall,
                    fontSize = 11.sp,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.5f)
                )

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
                                    text = "${blocks.size} blok konten • ${formatCardDate(note.updatedAt)}",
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
                    Column(modifier = Modifier.fillMaxWidth()) {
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

                        Spacer(modifier = Modifier.height(6.dp))

                        // Timestamp di bawah judul dan di atas isi catatan (format DD/MM/YYYY - Jam:menit:detik)
                        Text(
                            text = formatEditorDateTime(state.updatedAt),
                            style = MaterialTheme.typography.labelSmall,
                            fontSize = 12.sp,
                            color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.52f)
                        )
                    }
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

for rel_path, content in files.items():
    path = BASE_DIR / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.lstrip("\n"), encoding="utf-8")
    print(f"Patched: {rel_path}")

print("\nSelesai! Celah tepi tabel sudah dirapatkan dan timestamp berhasil ditambahkan.")
