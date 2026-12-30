"""Keep the last confirmed file count when a build reports diagnostics."""
import re
from PySide6.QtCore import Qt

from .base_preparation_progress import *
from . import base_preparation_progress as original
from ..preparation_status import BUILD_PHASES, preparation_phase


# Stage messages are also used as keys by the original progress handler.
# Keep the raw worker text intact for both that handler and the Details log.
_STAGES = {
    "Checking your game for the separate build…": (
        "Checking game files", "Verifying the game and test workspace…",
        "This check can take a few minutes. Your original files stay unchanged."),
    "Reading your saved maps…": (
        "Checking your maps", "Reading the saved maps in this project…",
        "Play uses a separate copy of the saved project."),
    "Preparing your saved maps for testing…": (
        "Preparing your maps", "Preparing the saved maps for Play…",
        "A new combination of characters or scripts can take several minutes."),
    "Checking quick-start files…": (
        "Checking the test save", "Checking the saved starting point…",
        "Play checks whether it can reuse the previous setup."),
    "Starting your test…": (
        "Starting your test", "Opening the test game…",
        "The game window will appear when the test is ready."),
}
_ANIMATIONS = re.compile(r"((?:Enemy and NPC a|A)nimations checked — \d+ Digimon, 1) models\.")


def _build_key(message):
    parts = message.split(" · ", 2)
    nested = len(parts) > 1 and parts[0].strip() == "Preparing game support"
    phase = parts[int(nested)].strip().lower()
    return (nested, phase) if phase in BUILD_PHASES else None


class PreparationProgress(original.PreparationProgress):
    _restore_play = False

    def begin(self, *, prepare_only=False):
        self._counter = None
        self._notice = None
        self._phase_key = None
        self._changed = self.clock()
        for label in (self.phase, self.title, self.hint, self.activity_label):
            label.setTextFormat(Qt.TextFormat.PlainText)
        super().begin(prepare_only=prepare_only)
        # The map splitter is locked as a unit. Its Play button would say
        # "Cancel" but cannot receive a click. Keep one usable action outside it.
        page = self.parentWidget()
        play = getattr(page, "test_button", None)
        cancel = getattr(page, "test_cancel_button", None)
        if play is not None and cancel is not None and not cancel.isHidden():
            cancel.setText("Cancel test (Alt+C)")
            cancel.setShortcut("Alt+C")
            if not play.isHidden() and not play.isEnabled():
                self._restore_play = True
                play.hide()

    def finish(self, text, *, failed=False):
        super().finish(text, failed=failed)
        if self._restore_play:
            self._restore_play = False
            self.parentWidget().test_button.show()

    def update_status(self, message):
        if not self.running or self.cancelled:
            return super().update_status(message)
        text = str(message)
        super().update_status(text)
        self._notice = self.clock()
        first = text.split(" · ", 1)[0].strip()
        stage = _build_key(text)
        if stage:
            _, counts, _ = preparation_phase(text)
            if counts:
                self._counter = stage, counts
            elif "Waiting for build output" in text:
                self._counter = None
            elif self._counter and self._counter[0] == stage:
                done, total = self._counter[1]
                self.bar.setRange(0, total)
                self.bar.setValue(done)
                self.phase.setText(f"Building files · last reported {done} of {total}")
            else:
                self._counter = None
        else:
            self._counter = None
            if first in _STAGES and not (self.prepare_only and first == "Starting your test…"):
                title, phase, hint = _STAGES[first]
                self.title.setText(title)
                self.phase.setText(phase)
                self.hint.setText(hint)
            elif match := _ANIMATIONS.fullmatch(first):
                self.phase.setText(match[1] + " model.")
        key = (stage or first, self.bar.value(), self.bar.maximum())
        if key != self._phase_key:
            self._phase_key = key
            self._changed = self._notice
        self.tick()

    def tick(self):
        super().tick()
        if not self.running:
            return
        if self.cancelled:
            self.activity_label.setText("Waiting for the current step to stop…")
            return
        now = self.clock()
        seconds = max(0, int(now - self._changed))
        if seconds < 10:
            return
        label = f"Current step {seconds // 60}:{seconds % 60:02d}"
        if self._notice is not None:
            age = max(0, int(now - self._notice))
            label += " · Last message just now" if age < 2 else f" · Last message {age}s ago"
        self.activity_label.setText(label)


def __getattr__(name):
    return getattr(original, name)
