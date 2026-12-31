package com.krdrx.noteskrdrx.data.local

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
