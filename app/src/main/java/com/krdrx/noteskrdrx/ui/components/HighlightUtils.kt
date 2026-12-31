package com.krdrx.noteskrdrx.ui.components

import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.OffsetMapping
import androidx.compose.ui.text.input.TransformedText
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.text.withStyle

val StabiloYellow = Color(0xFFFFEB3B)
val StabiloTextDark = Color(0xFF111827)

fun buildHighlightedAnnotatedString(
    text: String,
    query: String,
    highlightBg: Color = StabiloYellow,
    highlightFg: Color = StabiloTextDark
): AnnotatedString {
    val cleanQuery = query.trim()
    if (cleanQuery.isEmpty() || text.isEmpty()) {
        return AnnotatedString(text)
    }

    return buildAnnotatedString {
        var currentIndex = 0
        while (currentIndex < text.length) {
            val matchIndex = text.indexOf(cleanQuery, startIndex = currentIndex, ignoreCase = true)
            if (matchIndex == -1) {
                append(text.substring(currentIndex))
                break
            }
            if (matchIndex > currentIndex) {
                append(text.substring(currentIndex, matchIndex))
            }
            withStyle(
                SpanStyle(
                    background = highlightBg,
                    color = highlightFg,
                    fontWeight = FontWeight.Bold
                )
            ) {
                append(text.substring(matchIndex, matchIndex + cleanQuery.length))
            }
            currentIndex = matchIndex + cleanQuery.length
        }
    }
}

class SearchHighlightTransformation(
    private val query: String
) : VisualTransformation {
    override fun filter(text: AnnotatedString): TransformedText {
        val highlighted = buildHighlightedAnnotatedString(text.text, query)
        return TransformedText(highlighted, OffsetMapping.Identity)
    }
}
