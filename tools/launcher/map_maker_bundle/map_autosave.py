"""Defer automatic saves during popup interaction and allow guarded preference repair."""
import hashlib
import stat

from PySide6.QtWidgets import QApplication, QMessageBox

from .base_map_autosave import MapAutosave as BaseAutosave, native_file_path, require_unaliased_output_path


class MapAutosave(BaseAutosave):
    def _tick(self):
        if (self.enabled and not self.window.closing
                and QApplication.activePopupWidget() is not None):
            self._schedule(retry=True)
            return
        super()._tick()

    def _load_settings(self):
        # The base loader rejects >4 KiB before computing the expected digest.
        # Without it, Save treats that existing file as a concurrent creation.
        # Bound repair separately from parsing. Never parse oversized settings.
        try:
            self.path = require_unaliased_output_path(self.path)
            path = native_file_path(self.path)
            if path.exists():
                info = path.stat()
                if not stat.S_ISREG(info.st_mode):
                    raise ValueError("Expected a regular settings file.")
                if info.st_size > 4096:
                    with path.open("rb") as stream:
                        data = stream.read(1024 * 1024 + 1)
                    if len(data) > 1024 * 1024:
                        raise ValueError("Settings exceed the 1 MiB repair limit.")
                    if len(data) > 4096:
                        self.enabled, self.minutes, self.load_error = False, 5, True
                        self.digest = hashlib.sha256(data).hexdigest()
                        return
            super()._load_settings()
        except (OSError, ValueError, RecursionError):
            self.enabled, self.minutes, self.load_error, self.digest = False, 5, True, None
        if self.load_error and self.digest is None and getattr(self, "_configuring", False):
            self._schedule()
            raise _UnreadableSettings

    def configure(self):
        self._configuring = True
        try:
            super().configure()
        except _UnreadableSettings:
            QMessageBox.warning(
                self.window, "Autosave",
                "Autosave is off. The settings file is inaccessible, linked or too large to repair. "
                "Check its permissions or move it aside, then reopen Autosave.\n\n"
                + str(self.path))
        finally:
            self._configuring = False


class _UnreadableSettings(Exception):
    pass
