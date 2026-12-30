"""Show the editor's actual dialogue pagination and locate unsupported glyphs."""
from functools import lru_cache
import unicodedata

from PySide6.QtGui import QTextCharFormat, QTextCursor
from PySide6.QtWidgets import QTextEdit

from .base_npc_conversation import *
from . import base_npc_conversation as original
from ..owned_dialogue_pages import native_text_fits
from ..vanilla_dialogue_text import encode_simple_inline_textbox


@lru_cache(maxsize=256)
def _supported(char):
    try:
        encode_simple_inline_textbox(char)
    except ValueError:
        return False
    return True


def _suggest(char):
    replacements = {"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-",
                    "…": "...", "\t": " ", "\u00a0": " "}
    folded = unicodedata.normalize("NFKD", char)
    replacement = replacements.get(char, "".join(c for c in folded if not unicodedata.combining(c)))
    if replacement == " ":
        return "Use a space."
    if replacement and replacement != char and all(_supported(c) for c in replacement):
        return f"Try “{replacement}”."
    return "Replace or remove it."


def _page_note(pages):
    count = len(pages)
    label = "1 dialogue page" if count == 1 else f"{count} dialogue pages"
    for i, page in enumerate(pages, 1):
        if not page.strip():
            return f"{label} · Page {i} is blank. Remove extra line breaks."
        if any(not native_text_fits(line) for line in page.splitlines()):
            return f"{label} · Page {i} may be too wide. Break the line earlier."
    return label


class NpcConversationPanel(original.NpcConversationPanel):
    def inspect(self, identity):
        super().inspect(identity)
        # The original inspector clears old errors after refreshing the fields.
        # Revalidate a restored draft so its own error remains visible.
        if self.pending and not self.applying and not self.syncing:
            self.validate_text()

    def validate_text(self):
        super().validate_text()
        self.text.setExtraSelections([])
        self.hint.setToolTip("")
        if self.original is None:
            return  # The graph editor owns advanced and combat dialogue.
        text = self.text.toPlainText()
        self.hint.setVisible(bool(self.pages))
        if self.pages:
            self.hint.setText(_page_note(self.pages))
            preview = [f"Page {i}\n{page}" for i, page in enumerate(self.pages[:3], 1)]
            if len(self.pages) > 3:
                preview.append(f"{len(self.pages) - 3} more pages")
            self.hint.setToolTip("\n\n".join(preview))
        elif not self.error.isHidden():
            self._locate_error(text)

    def _locate_error(self, text):
        if len(text) > 2000:
            return
        for index, char in enumerate(text):
            if _supported(char):
                continue
            prefix = text[:index]
            line = prefix.count("\n") + 1
            column = index - prefix.rfind("\n")
            # Qt positions count UTF-16 code units, including surrogate pairs.
            start = len(prefix.encode("utf-16-le")) // 2
            mark = QTextEdit.ExtraSelection()
            mark.cursor = self.text.textCursor()
            mark.cursor.setPosition(start)
            mark.cursor.setPosition(start + len(char.encode("utf-16-le")) // 2,
                                    QTextCursor.MoveMode.KeepAnchor)
            mark.format.setUnderlineStyle(QTextCharFormat.UnderlineStyle.WaveUnderline)
            mark.format.setUnderlineColor(self.text.palette().text().color())
            self.text.setExtraSelections([mark])
            glyph = f"“{char}”" if char.isprintable() and not char.isspace() else f"U+{ord(char):04X}"
            self.error.setText(f"The game cannot display {glyph} on line {line}, column {column}. "
                               + _suggest(char))
            return

    def _show_commit_error(self, message):
        if (message.startswith(("unsupported first-slice dialogue character", "dialogue text may not contain NUL"))
                and self.text.extraSelections() and not self.error.isHidden()):
            message = self.error.text().removesuffix(" Press Escape to undo this draft.")
            message += " Press Escape to undo this draft."
        return super()._show_commit_error(message)
