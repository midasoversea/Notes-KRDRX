package com.krdrx.noteskrdrx.ui.components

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
    highlightQuery: String = "",
    onUpdateBlock: (NoteBlock) -> Unit,
    onDeleteBlock: () -> Unit
) {
    val highlightTransform = remember(highlightQuery) { SearchHighlightTransformation(highlightQuery) }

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
                        visualTransformation = highlightTransform,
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
    highlightQuery: String = "",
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
                    text = buildHighlightedAnnotatedString(attachment.fileName, highlightQuery),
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
                        } catch (_: Exception) {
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
                    } catch (_: Exception) {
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
