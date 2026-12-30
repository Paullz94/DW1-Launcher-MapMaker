"""Measure repeated workspace changes in a trusted, unpacked Map Maker build."""
import argparse
import gc
import json
import os
from pathlib import Path
import statistics
import sys
import time
import traceback

from verify_package import BundledModules

TOOLS = (
    "Map connections", "Characters and events", "Map behaviour and audio", "Camera and light",
    "Map data", "Object details", "Check a map", "Items", "Character projects",
    "World projects", "Map pictures", "Textures", "Game scripts", "Compare map pictures",
)


def rss_kib():
    if sys.platform == "linux":
        for line in Path("/proc/self/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1])
    return None


def measure(cycles):
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QLabel
    from tools.map_editor.qt import application, theme
    from tools.map_editor.qt.commands import CommandSearch, available

    app = QApplication([])
    theme.apply_theme(app)
    window = application.MapMakerWindow(None, noninteractive=True)
    window.resize(880, 675)
    window.show()
    QTest.qWait(150)
    observations = []
    timings = {name: [] for name in TOOLS}
    try:
        for index in range(cycles):
            for name in TOOLS:
                command = next(a for title, _, a in available(window) if title == name)
                previous = window.stack.currentWidget()
                start = time.perf_counter()
                command.trigger()
                while window.stack.currentWidget() is previous:
                    if time.perf_counter() - start > 5:
                        raise TimeoutError(name)
                    QTest.qWait(16)
                page = window.stack.currentWidget()
                heading = page.island_heading.findChild(QLabel, "pageTitle")
                if not heading.isVisible() or heading.text() != ("Custom items" if name == "Items" else name):
                    raise AssertionError(f"Incorrect heading after opening {name}")
                timings[name].append((time.perf_counter() - start) * 1000)
                dialog = CommandSearch(window)
                dialog.show()
                dialog.query.setText("warps")
                if dialog.results.currentItem().text(0) != "Map connections":
                    raise AssertionError(f"Incorrect command match in {name}")
                dialog.reject()
                dialog.deleteLater()
                QTest.qWait(15)
            gc.collect()
            QTest.qWait(60)
            observations.append(dict(cycle=index + 1, widgets=len(app.allWidgets()),
                                     pages=window.stack.count(), rss_kib=rss_kib()))
            print(observations[-1], flush=True)
    finally:
        window.close()
        app.processEvents()
    if any((row["widgets"], row["pages"]) != (observations[0]["widgets"], observations[0]["pages"])
           for row in observations):
        raise AssertionError("Widget or page count changed between cycles")
    return dict(scope="Repeated navigation without game files, 880 × 675 logical pixels",
                switches=cycles * len(TOOLS), command_searches=cycles * len(TOOLS),
                samples_ms="Time until workspace changed, sampled every 16 ms. Excludes later background work.",
                median_ms={k: round(statistics.median(v), 1) for k, v in timings.items()},
                measurements=observations)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("editor", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("--cycles", type=int, default=20)
    options = parser.parse_args()
    if options.cycles < 2 or options.report.exists():
        parser.error("Choose at least two cycles and a new report path.")
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    sys.meta_path.insert(0, BundledModules(options.editor.resolve()))
    callback_errors = []
    sys.excepthook = lambda *args: callback_errors.append("".join(traceback.format_exception(*args)))
    try:
        report = measure(options.cycles)
    finally:
        sys.excepthook = sys.__excepthook__
    if callback_errors:
        raise RuntimeError("\n".join(callback_errors))
    with options.report.open("x", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)
        file.write("\n")
