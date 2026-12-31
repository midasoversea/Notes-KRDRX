package com.krdrx.noteskrdrx.ui.viewmodel

import android.app.Application
import android.net.Uri
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.krdrx.noteskrdrx.data.local.AppDatabase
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
    val isPinned: Boolean = false
)

class NotesViewModel(application: Application) : AndroidViewModel(application) {
    private val repository: NoteRepository

    private val _searchQuery = MutableStateFlow("")
    val searchQuery: StateFlow<String> = _searchQuery.asStateFlow()

    private val _isDarkTheme = MutableStateFlow(true)
    val isDarkTheme: StateFlow<Boolean> = _isDarkTheme.asStateFlow()

    private val _editorState = MutableStateFlow<EditorState?>(null)
    val editorState: StateFlow<EditorState?> = _editorState.asStateFlow()

    val notesList: StateFlow<List<NoteEntity>>

    init {
        val dao = AppDatabase.getInstance(application).noteDao()
        repository = NoteRepository(application, dao)

        notesList = combine(repository.getAllNotes(), _searchQuery) { notes, query ->
            if (query.isBlank()) {
                notes
            } else {
                val q = query.trim().lowercase()
                notes.filter { note ->
                    note.title.lowercase().contains(q) || note.blocksJson.lowercase().contains(q)
                }
            }
        }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())
    }

    fun toggleTheme() {
        _isDarkTheme.value = !_isDarkTheme.value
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
            isPinned = note.isPinned
        )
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

    fun deleteNoteDirect(note: NoteEntity) {
        viewModelScope.launch {
            repository.deleteNote(note)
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
                    updatedAt = System.currentTimeMillis()
                )
                repository.saveNote(entity)
            } else if (current.noteId != 0L) {
                repository.getNoteById(current.noteId)?.let { repository.deleteNote(it) }
            }
            _editorState.value = null
        }
    }
}
