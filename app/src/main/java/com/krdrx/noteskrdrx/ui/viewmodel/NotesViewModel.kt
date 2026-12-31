package com.krdrx.noteskrdrx.ui.viewmodel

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
