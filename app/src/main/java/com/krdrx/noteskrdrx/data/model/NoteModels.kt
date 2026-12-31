package com.krdrx.noteskrdrx.data.model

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
