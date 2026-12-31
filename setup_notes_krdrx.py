from pathlib import Path

BASE_DIR = Path(".")

files = {}

# 1. GitHub Actions Workflow
files[".github/workflows/build.yml"] = """name: Build Notes-KRDRX APK

on:
  push:
    branches: [ "main" ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up JDK 17
        uses: actions/setup-java@v4
        with:
          java-version: '17'
          distribution: 'temurin'

      - name: Setup Gradle
        uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.7'

      - name: Build Debug APK
        run: gradle assembleDebug --stacktrace

      - name: Upload APK Artifact
        uses: actions/upload-artifact@v4
        with:
          name: Notes-KRDRX-debug
          path: app/build/outputs/apk/debug/app-debug.apk
"""

# 2. Gradle Root Files
files["settings.gradle.kts"] = """pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "Notes-KRDRX"
include(":app")
"""

files["build.gradle.kts"] = """plugins {
    id("com.android.application") version "8.5.2" apply false
    id("org.jetbrains.kotlin.android") version "1.9.24" apply false
    id("com.google.devtools.ksp") version "1.9.24-1.0.20" apply false
}
"""

files["gradle.properties"] = """org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
kotlin.code.style=official
android.nonTransitiveRClass=true
"""

# 3. App Gradle Configuration
files["app/build.gradle.kts"] = """plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("com.google.devtools.ksp")
}

android {
    namespace = "com.krdrx.noteskrdrx"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.krdrx.noteskrdrx"
        minSdk = 26
        targetSdk = 34
        versionCode = 1
        versionName = "1.0.0"

        vectorDrawables {
            useSupportLibrary = true
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }

    buildFeatures {
        compose = true
    }

    composeOptions {
        kotlinCompilerExtensionVersion = "1.5.14"
    }

    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1}"
        }
    }
}

dependencies {
    val composeBom = platform("androidx.compose:compose-bom:2024.06.00")
    implementation(composeBom)

    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.3")
    implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.8.3")
    implementation("androidx.activity:activity-compose:1.9.0")

    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-graphics")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.material:material-icons-extended")

    // Room Database
    val roomVersion = "2.6.1"
    implementation("androidx.room:room-runtime:$roomVersion")
    implementation("androidx.room:room-ktx:$roomVersion")
    ksp("androidx.room:room-compiler:$roomVersion")

    // Gson for JSON Block Serialization
    implementation("com.google.code.gson:gson:2.11.0")
}
"""

files["app/proguard-rules.pro"] = """-keep class com.krdrx.noteskrdrx.data.model.** { *; }
"""

# 4. AndroidManifest & Resources
files["app/src/main/AndroidManifest.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.RECORD_AUDIO" />

    <application
        android:allowBackup="true"
        android:label="Notes-KRDRX"
        android:supportsRtl="true"
        android:theme="@android:style/Theme.Material.NoActionBar">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>

        <provider
            android:name="androidx.core.content.FileProvider"
            android:authorities="${applicationId}.fileprovider"
            android:exported="false"
            android:grantUriPermissions="true">
            <meta-data
                android:name="android.support.FILE_PROVIDER_PATHS"
                android:resource="@xml/file_paths" />
        </provider>

    </application>
</manifest>
"""

files["app/src/main/res/xml/file_paths.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<paths>
    <files-path name="attachments" path="attachments/" />
</paths>
"""

# 5. Data Models (Blocks: Text, TaskList, Table, Attachment)
files["app/src/main/java/com/krdrx/noteskrdrx/data/model/NoteModels.kt"] = """package com.krdrx.noteskrdrx.data.model

import java.util.UUID

enum class BlockType {
    TEXT,
    TASK_LIST,
    TABLE,
    ATTACHMENT
}

data class TaskItem(
    val id: String = UUID.randomUUID().toString(),
    val text: String = "",
    val isChecked: Boolean = false
)

data class AttachmentItem(
    val id: String = UUID.randomUUID().toString(),
    val fileName: String = "",
    val storedPath: String = "",
    val mimeType: String = "*/*",
    val sizeBytes: Long = 0L,
    val isAudio: Boolean = false
)

data class NoteBlock(
    val id: String = UUID.randomUUID().toString(),
    val type: BlockType = BlockType.TEXT,
    // For TEXT
    val text: String = "",
    // For TASK_LIST
    val tasks: List<TaskItem> = emptyList(),
    // For TABLE
    val columnWidthsDp: List<Float> = listOf(120f, 120f, 120f),
    val rows: List<List<String>> = listOf(
        listOf("Kolom 1", "Kolom 2", "Kolom 3"),
        listOf("", "", "")
    ),
    val hasHeaderRow: Boolean = true,
    // For ATTACHMENT
    val attachment: AttachmentItem? = null
)

enum class NoteColor(val label: String, val darkHex: Long, val lightHex: Long) {
    DEFAULT("Default", 0xFF1E2426, 0xFFFFFFFF),
    TEAL("Tosca", 0xFF003B36, 0xFFD9F7F4),
    SLATE("Abu Biru", 0xFF232D3F, 0xFFE3ECFA),
    EMERALD("Zamrud", 0xFF163828, 0xFFDCFCE7),
    AMBER("Kuning", 0xFF3D3118, 0xFFFEF3C7),
    ROSE("Merah Muda", 0xFF3F1D2B, 0xFFFFE4E6)
}
"""

# 6. Room Entity, DAO, Database & Repository
files["app/src/main/java/com/krdrx/noteskrdrx/data/local/NoteEntity.kt"] = """package com.krdrx.noteskrdrx.data.local

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "notes")
data class NoteEntity(
    @PrimaryKey(autoGenerate = true)
    val id: Long = 0L,
    val title: String = "",
    val blocksJson: String = "[]",
    val colorName: String = "DEFAULT",
    val isPinned: Boolean = false,
    val updatedAt: Long = System.currentTimeMillis()
)
"""

files["app/src/main/java/com/krdrx/noteskrdrx/data/local/NoteDao.kt"] = """package com.krdrx.noteskrdrx.data.local

import androidx.room.Dao
import androidx.room.Delete
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import kotlinx.coroutines.flow.Flow

@Dao
interface NoteDao {
    @Query("SELECT * FROM notes ORDER BY isPinned DESC, updatedAt DESC")
    fun getAllNotes(): Flow<List<NoteEntity>>

    @Query("SELECT * FROM notes WHERE id = :id LIMIT 1")
    suspend fun getNoteById(id: Long): NoteEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertNote(note: NoteEntity): Long

    @Delete
    suspend fun deleteNote(note: NoteEntity)
}
"""

files["app/src/main/java/com/krdrx/noteskrdrx/data/local/AppDatabase.kt"] = """package com.krdrx.noteskrdrx.data.local

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase

@Database(entities = [NoteEntity::class], version = 1, exportSchema = false)
abstract class AppDatabase : RoomDatabase() {
    abstract fun noteDao(): NoteDao

    companion object {
        @Volatile
        private var INSTANCE: AppDatabase? = null

        fun getInstance(context: Context): AppDatabase {
            return INSTANCE ?: synchronized(this) {
                val instance = Room.databaseBuilder(
                    context.applicationContext,
                    AppDatabase::class.java,
                    "notes_krdrx_db"
                ).build()
                INSTANCE = instance
                instance
            }
        }
    }
}
"""

files["app/src/main/java/com/krdrx/noteskrdrx/data/repository/NoteRepository.kt"] = """package com.krdrx.noteskrdrx.data.repository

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
"""

# 7. ViewModel
files["app/src/main/java/com/krdrx/noteskrdrx/ui/viewmodel/NotesViewModel.kt"] = """package com.krdrx.noteskrdrx.ui.viewmodel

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
"""

# 8. Theme
files["app/src/main/java/com/krdrx/noteskrdrx/ui/theme/Theme.kt"] = """package com.krdrx.noteskrdrx.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val TealPrimaryDark = Color(0xFF2DD4BF)
private val TealOnPrimaryDark = Color(0xFF003731)
private val TealContainerDark = Color(0xFF005048)

private val TealPrimaryLight = Color(0xFF0D9488)
private val TealOnPrimaryLight = Color(0xFFFFFFFF)
private val TealContainerLight = Color(0xFFCCFBF1)

private val DarkColors = darkColorScheme(
    primary = TealPrimaryDark,
    onPrimary = TealOnPrimaryDark,
    primaryContainer = TealContainerDark,
    onPrimaryContainer = Color(0xFF99F6E4),
    secondary = Color(0xFF5EEAD4),
    background = Color(0xFF121618),
    surface = Color(0xFF1A2023),
    surfaceVariant = Color(0xFF252D31),
    onBackground = Color(0xFFE6ECEF),
    onSurface = Color(0xFFE6ECEF),
    outline = Color(0xFF47555C)
)

private val LightColors = lightColorScheme(
    primary = TealPrimaryLight,
    onPrimary = TealOnPrimaryLight,
    primaryContainer = TealContainerLight,
    onPrimaryContainer = Color(0xFF042F2E),
    secondary = Color(0xFF0F766E),
    background = Color(0xFFF4F7F8),
    surface = Color(0xFFFFFFFF),
    surfaceVariant = Color(0xFFE4ECEF),
    onBackground = Color(0xFF141C1F),
    onSurface = Color(0xFF141C1F),
    outline = Color(0xFF94A3B8)
)

@Composable
fun NotesKrdrxTheme(
    darkTheme: Boolean = true,
    content: @Composable () -> Unit
) {
    MaterialTheme(
        colorScheme = if (darkTheme) DarkColors else LightColors,
        content = content
    )
}
"""

# 9. Dynamic Resizable Table Component (Notesnook Style)
files["app/src/main/java/com/krdrx/noteskrdrx/ui/components/DynamicTableBlock.kt"] = """package com.krdrx.noteskrdrx.ui.components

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

@Composable
fun DynamicTableBlock(
    block: NoteBlock,
    onUpdateBlock: (NoteBlock) -> Unit,
    onDeleteBlock: () -> Unit
) {
    val density = LocalDensity.current
    val haptic = LocalHapticFeedback.current
    val horizontalScrollState = rememberScrollState()

    val colCount = block.columnWidthsDp.size.coerceAtLeast(1)
    val widths = remember(block.id, colCount) {
        mutableStateListOf<Float>().apply {
            addAll(block.columnWidthsDp)
        }
    }

    var activeDividerIndex by remember { mutableIntStateOf(-1) }

    Surface(
        shape = RoundedCornerShape(12.dp),
        color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.45f),
        modifier = Modifier
            .fillMaxWidth()
            .border(1.dp, MaterialTheme.colorScheme.outline.copy(alpha = 0.35f), RoundedCornerShape(12.dp))
    ) {
        Column(modifier = Modifier.padding(8.dp)) {
            // Toolbar Tabel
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

            // Tombol Tambah/Hapus Baris & Kolom
            Row(
                horizontalArrangement = Arrangement.spacedBy(6.dp),
                modifier = Modifier
                    .fillMaxWidth()
                    .horizontalScroll(rememberScrollState())
                    .padding(vertical = 4.dp)
            ) {
                AssistChip(
                    onClick = {
                        val newRow = List(colCount) { "" }
                        onUpdateBlock(block.copy(rows = block.rows + listOf(newRow)))
                    },
                    label = { Text("+ Baris", fontSize = 11.sp) },
                    leadingIcon = { Icon(Icons.Default.Add, null, Modifier.size(14.dp)) }
                )
                AssistChip(
                    onClick = {
                        if (block.rows.size > 1) {
                            onUpdateBlock(block.copy(rows = block.rows.dropLast(1)))
                        }
                    },
                    label = { Text("- Baris", fontSize = 11.sp) },
                    leadingIcon = { Icon(Icons.Default.Remove, null, Modifier.size(14.dp)) }
                )
                AssistChip(
                    onClick = {
                        val updatedWidths = widths.toList() + 110f
                        widths.add(110f)
                        val updatedRows = block.rows.mapIndexed { rIdx, r ->
                            r + if (rIdx == 0 && block.hasHeaderRow) "Kolom ${colCount + 1}" else ""
                        }
                        onUpdateBlock(block.copy(columnWidthsDp = updatedWidths, rows = updatedRows))
                    },
                    label = { Text("+ Kolom", fontSize = 11.sp) },
                    leadingIcon = { Icon(Icons.Default.Add, null, Modifier.size(14.dp)) }
                )
                AssistChip(
                    onClick = {
                        if (colCount > 1) {
                            val updatedWidths = widths.dropLast(1)
                            widths.removeAt(widths.lastIndex)
                            val updatedRows = block.rows.map { it.dropLast(1) }
                            onUpdateBlock(block.copy(columnWidthsDp = updatedWidths, rows = updatedRows))
                        }
                    },
                    label = { Text("- Kolom", fontSize = 11.sp) },
                    leadingIcon = { Icon(Icons.Default.Remove, null, Modifier.size(14.dp)) }
                )
            }

            Spacer(modifier = Modifier.height(4.dp))

            // Area Tabel dengan BoxWithConstraints untuk deteksi Fit-to-Screen vs Horizontal Scroll
            BoxWithConstraints(modifier = Modifier.fillMaxWidth()) {
                val containerMaxWidthDp = maxWidth.value
                val totalTableWidthDp = widths.sum()

                // Sesuaikan lebar awal jika baru dibuat dan kolom <= 3 agar pas layar
                val scrollModifier = if (totalTableWidthDp > containerMaxWidthDp + 2f) {
                    Modifier.horizontalScroll(horizontalScrollState)
                } else {
                    Modifier
                }

                Column(
                    modifier = scrollModifier
                        .border(1.dp, MaterialTheme.colorScheme.outline.copy(alpha = 0.6f), RoundedCornerShape(6.dp))
                ) {
                    block.rows.forEachIndexed { rowIndex, rowCells ->
                        val isHeader = rowIndex == 0 && block.hasHeaderRow
                        val rowBg = if (isHeader) {
                            MaterialTheme.colorScheme.primary.copy(alpha = 0.16f)
                        } else {
                            Color.Transparent
                        }

                        // IntrinsicSize.Min memastikan tinggi seluruh sel dalam 1 baris otomatis memanjang sama rata saat word-wrap
                        Row(
                            modifier = Modifier
                                .height(IntrinsicSize.Min)
                                .background(rowBg)
                        ) {
                            for (colIndex in 0 until colCount) {
                                val cellText = rowCells.getOrElse(colIndex) { "" }
                                val colWidthDp = widths.getOrElse(colIndex) { 110f }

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
                                            val newRows = block.rows.mapIndexed { r, row ->
                                                if (r != rowIndex) row
                                                else List(colCount) { c ->
                                                    if (c == colIndex) newText else row.getOrElse(c) { "" }
                                                }
                                            }
                                            onUpdateBlock(block.copy(rows = newRows))
                                        },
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

                                // Garis Pemisah Vertikal Interaktif (termasuk batas luar kanan kolom terakhir)
                                val isDividerActive = activeDividerIndex == colIndex
                                val isRightOuterEdge = colIndex == colCount - 1

                                Box(
                                    contentAlignment = Alignment.Center,
                                    modifier = Modifier
                                        .width(14.dp)
                                        .fillMaxHeight()
                                        .pointerInput(colIndex, colCount, containerMaxWidthDp) {
                                            detectHorizontalDragGestures(
                                                onDragStart = {
                                                    activeDividerIndex = colIndex
                                                    haptic.performHapticFeedback(HapticFeedbackType.LongPress)
                                                },
                                                onDragEnd = {
                                                    activeDividerIndex = -1
                                                    onUpdateBlock(block.copy(columnWidthsDp = widths.toList()))
                                                },
                                                onDragCancel = {
                                                    activeDividerIndex = -1
                                                },
                                                onHorizontalDrag = { change, dragAmountPx ->
                                                    change.consume()
                                                    val deltaDp = with(density) { dragAmountPx.toDp().value }
                                                    val currentSum = widths.sum()
                                                    val fitsScreen = currentSum <= containerMaxWidthDp + 4f

                                                    if (!isRightOuterEdge && fitsScreen && colCount <= 3) {
                                                        // Mode Fit-to-Screen: perlebar kolom kiri, persempit kolom kanan sebelahnya
                                                        val leftW = widths[colIndex]
                                                        val rightW = widths[colIndex + 1]
                                                        val maxDelta = rightW - MIN_COL_WIDTH_DP
                                                        val minDelta = MIN_COL_WIDTH_DP - leftW
                                                        val clampedDelta = deltaDp.coerceIn(minDelta, maxDelta)
                                                        widths[colIndex] = leftW + clampedDelta
                                                        widths[colIndex + 1] = rightW - clampedDelta
                                                    } else {
                                                        // Mode Bebas / Overflow (>3 kolom atau tarik batas luar kanan -> aktifkan horizontal scroll)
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

# 10. Task List & Attachment Components
files["app/src/main/java/com/krdrx/noteskrdrx/ui/components/TaskAndAttachmentBlocks.kt"] = """package com.krdrx.noteskrdrx.ui.components

import android.content.Intent
import android.media.MediaPlayer
import android.widget.Toast
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.AttachFile
import androidx.compose.material.icons.filled.AudioFile
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.OpenInNew
import androidx.compose.material.icons.filled.Pause
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material3.Checkbox
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.FileProvider
import com.krdrx.noteskrdrx.data.model.NoteBlock
import com.krdrx.noteskrdrx.data.model.TaskItem
import java.io.File
import java.util.Locale

@Composable
fun TaskListBlock(
    block: NoteBlock,
    onUpdateBlock: (NoteBlock) -> Unit,
    onDeleteBlock: () -> Unit
) {
    Surface(
        shape = RoundedCornerShape(12.dp),
        color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.35f),
        modifier = Modifier
            .fillMaxWidth()
            .border(1.dp, MaterialTheme.colorScheme.outline.copy(alpha = 0.25f), RoundedCornerShape(12.dp))
    ) {
        Column(modifier = Modifier.padding(8.dp)) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
                modifier = Modifier.fillMaxWidth()
            ) {
                Text(
                    text = "Task List (${block.tasks.count { it.isChecked }}/${block.tasks.size})",
                    style = MaterialTheme.typography.labelMedium,
                    color = MaterialTheme.colorScheme.primary
                )
                IconButton(onClick = onDeleteBlock, modifier = Modifier.size(28.dp)) {
                    Icon(
                        imageVector = Icons.Default.DeleteOutline,
                        contentDescription = "Hapus Daftar Tugas",
                        tint = MaterialTheme.colorScheme.error,
                        modifier = Modifier.size(18.dp)
                    )
                }
            }

            block.tasks.forEachIndexed { index, task ->
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Checkbox(
                        checked = task.isChecked,
                        onCheckedChange = { checked ->
                            val updated = block.tasks.mapIndexed { i, t ->
                                if (i == index) t.copy(isChecked = checked) else t
                            }
                            onUpdateBlock(block.copy(tasks = updated))
                        }
                    )

                    BasicTextField(
                        value = task.text,
                        onValueChange = { newText ->
                            val updated = block.tasks.mapIndexed { i, t ->
                                if (i == index) t.copy(text = newText) else t
                            }
                            onUpdateBlock(block.copy(tasks = updated))
                        },
                        textStyle = TextStyle(
                            color = if (task.isChecked) {
                                MaterialTheme.colorScheme.onSurface.copy(alpha = 0.5f)
                            } else {
                                MaterialTheme.colorScheme.onSurface
                            },
                            fontSize = 15.sp,
                            textDecoration = if (task.isChecked) TextDecoration.LineThrough else TextDecoration.None
                        ),
                        cursorBrush = SolidColor(MaterialTheme.colorScheme.primary),
                        modifier = Modifier.weight(1f),
                        decorationBox = { inner ->
                            if (task.text.isEmpty()) {
                                Text(
                                    text = "Tulis tugas...",
                                    style = TextStyle(
                                        color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.4f),
                                        fontSize = 15.sp
                                    )
                                )
                            }
                            inner()
                        }
                    )

                    if (block.tasks.size > 1) {
                        IconButton(
                            onClick = {
                                val updated = block.tasks.filterIndexed { i, _ -> i != index }
                                onUpdateBlock(block.copy(tasks = updated))
                            },
                            modifier = Modifier.size(28.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Default.Close,
                                contentDescription = "Hapus Item",
                                modifier = Modifier.size(16.dp),
                                tint = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.6f)
                            )
                        }
                    }
                }
            }

            TextButton(
                onClick = {
                    onUpdateBlock(block.copy(tasks = block.tasks + TaskItem()))
                }
            ) {
                Icon(Icons.Default.Add, contentDescription = null, modifier = Modifier.size(16.dp))
                Spacer(modifier = Modifier.width(4.dp))
                Text("Tambah Item")
            }
        }
    }
}

@Composable
fun AttachmentBlock(
    block: NoteBlock,
    onDeleteBlock: () -> Unit
) {
    val context = LocalContext.current
    val attachment = block.attachment ?: return
    var isPlaying by remember { mutableStateOf(false) }

    val mediaPlayer = remember(attachment.storedPath) {
        if (attachment.isAudio) MediaPlayer() else null
    }

    DisposableEffect(attachment.storedPath) {
        onDispose {
            runCatching {
                if (mediaPlayer?.isPlaying == true) mediaPlayer.stop()
                mediaPlayer?.release()
            }
        }
    }

    Surface(
        shape = RoundedCornerShape(12.dp),
        color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.55f),
        modifier = Modifier
            .fillMaxWidth()
            .border(1.dp, MaterialTheme.colorScheme.primary.copy(alpha = 0.4f), RoundedCornerShape(12.dp))
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(horizontal = 12.dp, vertical = 10.dp)
        ) {
            Icon(
                imageVector = if (attachment.isAudio) Icons.Default.AudioFile else Icons.Default.AttachFile,
                contentDescription = null,
                tint = MaterialTheme.colorScheme.primary,
                modifier = Modifier.size(24.dp)
            )

            Spacer(modifier = Modifier.width(10.dp))

            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = attachment.fileName,
                    style = MaterialTheme.typography.bodyMedium,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    color = MaterialTheme.colorScheme.onSurface
                )
                Text(
                    text = formatFileSize(attachment.sizeBytes),
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.65f)
                )
            }

            if (attachment.isAudio && mediaPlayer != null) {
                IconButton(
                    onClick = {
                        try {
                            if (isPlaying) {
                                mediaPlayer.pause()
                                isPlaying = false
                            } else {
                                mediaPlayer.reset()
                                mediaPlayer.setDataSource(attachment.storedPath)
                                mediaPlayer.prepare()
                                mediaPlayer.start()
                                isPlaying = true
                                mediaPlayer.setOnCompletionListener {
                                    isPlaying = false
                                }
                            }
                        } catch (e: Exception) {
                            Toast.makeText(context, "Gagal memutar audio", Toast.LENGTH_SHORT).show()
                        }
                    }
                ) {
                    Icon(
                        imageVector = if (isPlaying) Icons.Default.Pause else Icons.Default.PlayArrow,
                        contentDescription = "Putar/Jeda Audio",
                        tint = MaterialTheme.colorScheme.primary
                    )
                }
            }

            IconButton(
                onClick = {
                    try {
                        val file = File(attachment.storedPath)
                        val uri = FileProvider.getUriForFile(
                            context,
                            "${context.packageName}.fileprovider",
                            file
                        )
                        val intent = Intent(Intent.ACTION_VIEW).apply {
                            setDataAndType(uri, attachment.mimeType)
                            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                        }
                        context.startActivity(Intent.createChooser(intent, "Buka lampiran"))
                    } catch (e: Exception) {
                        Toast.makeText(context, "Tidak ada aplikasi untuk membuka berkas ini", Toast.LENGTH_SHORT).show()
                    }
                }
            ) {
                Icon(
                    imageVector = Icons.Default.OpenInNew,
                    contentDescription = "Buka Berkas",
                    tint = MaterialTheme.colorScheme.onSurface
                )
            }

            IconButton(onClick = onDeleteBlock) {
                Icon(
                    imageVector = Icons.Default.DeleteOutline,
                    contentDescription = "Hapus Lampiran",
                    tint = MaterialTheme.colorScheme.error
                )
            }
        }
    }
}

private fun formatFileSize(bytes: Long): String {
    return when {
        bytes < 1024 -> "$bytes B"
        bytes < 1024 * 1024 -> String.format(Locale.US, "%.1f KB", bytes / 1024f)
        else -> String.format(Locale.US, "%.2f MB", bytes / (1024f * 1024f))
    }
}
"""

# 11. Main Screens (Home Keep Grid & Note Editor)
files["app/src/main/java/com/krdrx/noteskrdrx/ui/screens/NotesScreens.kt"] = """package com.krdrx.noteskrdrx.ui.screens

import android.Manifest
import android.content.pm.PackageManager
import android.media.MediaRecorder
import android.os.Build
import android.widget.Toast
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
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
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.AttachFile
import androidx.compose.material.icons.filled.CheckBox
import androidx.compose.material.icons.filled.DarkMode
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.LightMode
import androidx.compose.material.icons.filled.Mic
import androidx.compose.material.icons.filled.Notes
import androidx.compose.material.icons.filled.PushPin
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Stop
import androidx.compose.material.icons.filled.TableChart
import androidx.compose.material.icons.outlined.PushPin
import androidx.compose.material3.BottomAppBar
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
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
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import com.krdrx.noteskrdrx.data.local.NoteEntity
import com.krdrx.noteskrdrx.data.model.BlockType
import com.krdrx.noteskrdrx.data.model.NoteBlock
import com.krdrx.noteskrdrx.data.model.NoteColor
import com.krdrx.noteskrdrx.ui.components.AttachmentBlock
import com.krdrx.noteskrdrx.ui.components.DynamicTableBlock
import com.krdrx.noteskrdrx.ui.components.TaskListBlock
import com.krdrx.noteskrdrx.ui.viewmodel.EditorState
import com.krdrx.noteskrdrx.ui.viewmodel.NotesViewModel
import java.io.File

@Composable
fun NotesAppRoot(viewModel: NotesViewModel) {
    val editorState by viewModel.editorState.collectAsState()

    if (editorState != null) {
        NoteEditorScreen(
            state = editorState!!,
            viewModel = viewModel
        )
    } else {
        NotesHomeScreen(viewModel = viewModel)
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun NotesHomeScreen(viewModel: NotesViewModel) {
    val notes by viewModel.notesList.collectAsState()
    val searchQuery by viewModel.searchQuery.collectAsState()
    val isDark by viewModel.isDarkTheme.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(
                            text = "Notes-KRDRX",
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.primary
                        )
                    }
                },
                actions = {
                    IconButton(onClick = { viewModel.toggleTheme() }) {
                        Icon(
                            imageVector = if (isDark) Icons.Default.LightMode else Icons.Default.DarkMode,
                            contentDescription = "Ganti Tema"
                        )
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
                placeholder = { Text("Cari catatan, tabel, atau tugas...") },
                leadingIcon = { Icon(Icons.Default.Search, contentDescription = null) },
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
                        text = "Belum ada catatan.\nKetuk + untuk membuat catatan, tabel, atau daftar tugas.",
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
                            blocks = viewModel.parseBlocks(note.blocksJson),
                            onClick = { viewModel.openExistingNote(note) },
                            onTogglePin = { viewModel.toggleNotePinDirect(note) },
                            onDelete = { viewModel.deleteNoteDirect(note) }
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
    blocks: List<NoteBlock>,
    onClick: () -> Unit,
    onTogglePin: () -> Unit,
    onDelete: () -> Unit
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
                        text = note.title,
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

            // Ringkasan isi blok
            blocks.take(3).forEach { block ->
                when (block.type) {
                    BlockType.TEXT -> {
                        if (block.text.isNotBlank()) {
                            Text(
                                text = block.text,
                                style = MaterialTheme.typography.bodySmall,
                                maxLines = 4,
                                overflow = TextOverflow.Ellipsis,
                                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.85f)
                            )
                        }
                    }
                    BlockType.TASK_LIST -> {
                        val done = block.tasks.count { it.isChecked }
                        Text(
                            text = "Checklist: $done/${block.tasks.size} selesai",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.padding(top = 4.dp)
                        )
                    }
                    BlockType.TABLE -> {
                        val r = block.rows.size
                        val c = block.columnWidthsDp.size
                        Text(
                            text = "Tabel (${r}x${c})",
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.secondary,
                            modifier = Modifier.padding(top = 4.dp)
                        )
                    }
                    BlockType.ATTACHMENT -> {
                        block.attachment?.let {
                            Text(
                                text = "Lampiran: ${it.fileName}",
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
                IconButton(onClick = onDelete, modifier = Modifier.size(22.dp)) {
                    Icon(
                        imageVector = Icons.Default.DeleteOutline,
                        contentDescription = "Hapus",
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
fun NoteEditorScreen(
    state: EditorState,
    viewModel: NotesViewModel
) {
    val context = LocalContext.current
    val isDark by viewModel.isDarkTheme.collectAsState()
    val bgColor = Color(if (isDark) state.color.darkHex else state.color.lightHex)

    var isRecording by remember { mutableStateOf(false) }
    var recorder by remember { mutableStateOf<MediaRecorder?>(null) }
    var currentAudioFile by remember { mutableStateOf<File?>(null) }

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
        } catch (e: Exception) {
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
        } catch (e: Exception) {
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
                    // Pilihan Warna Kartu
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

                    // Toolbar Sisipkan Blok (Teks, Task List, Tabel, Lampiran Berkas, Rekam Audio)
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
                            onClick = { filePickerLauncher.launch(arrayOf("*/*")) },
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
                                    if (granted) startAudioRecording()
                                    else audioPermissionLauncher.launch(Manifest.permission.RECORD_AUDIO)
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
        LazyColumn(
            verticalArrangement = Arrangement.spacedBy(12.dp),
            contentPadding = PaddingValues(16.dp),
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
        ) {
            item {
                BasicTextField(
                    value = state.title,
                    onValueChange = { viewModel.updateTitle(it) },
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
                        BasicTextField(
                            value = block.text,
                            onValueChange = { viewModel.updateBlock(block.copy(text = it)) },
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
                            onUpdateBlock = { viewModel.updateBlock(it) },
                            onDeleteBlock = { viewModel.removeBlock(block.id) }
                        )
                    }
                    BlockType.TABLE -> {
                        DynamicTableBlock(
                            block = block,
                            onUpdateBlock = { viewModel.updateBlock(it) },
                            onDeleteBlock = { viewModel.removeBlock(block.id) }
                        )
                    }
                    BlockType.ATTACHMENT -> {
                        AttachmentBlock(
                            block = block,
                            onDeleteBlock = { viewModel.removeBlock(block.id) }
                        )
                    }
                }
            }
        }
    }
}
"""

# 12. MainActivity
files["app/src/main/java/com/krdrx/noteskrdrx/MainActivity.kt"] = """package com.krdrx.noteskrdrx

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.lifecycle.viewmodel.compose.viewModel
import com.krdrx.noteskrdrx.ui.screens.NotesAppRoot
import com.krdrx.noteskrdrx.ui.theme.NotesKrdrxTheme
import com.krdrx.noteskrdrx.ui.viewmodel.NotesViewModel

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            val viewModel: NotesViewModel = viewModel()
            val isDark by viewModel.isDarkTheme.collectAsState()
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
    print(f"Generated: {rel_path}")

print("\nSelesai! Seluruh file proyek Notes-KRDRX berhasil dibuat.")
