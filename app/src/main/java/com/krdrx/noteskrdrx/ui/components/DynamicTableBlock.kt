package com.krdrx.noteskrdrx.ui.components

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
