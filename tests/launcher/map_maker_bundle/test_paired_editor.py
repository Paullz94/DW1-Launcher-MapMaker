"""Test path and identity checks without requiring the private distribution."""
import hashlib
from pathlib import Path
import tempfile
from types import ModuleType
import unittest
from unittest.mock import patch


class PairTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="New user ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.editor = self.root / "Map Maker/DW1MapMaker.exe"
        self.editor.parent.mkdir()
        self.editor.write_bytes(b"synthetic editor")
        self.qt = self.editor.parent / "_internal/Qt6Core.dll"
        self.qt.parent.mkdir()
        self.qt.touch()
        service = ModuleType("test_pair.paired_editor")
        io = ModuleType("tools.native_file_io")
        io.require_unaliased_output_path = lambda path: path
        paths = ModuleType("test_pair.resource_layout")
        paths.packaged_host_paths = lambda: (self.root, None)
        source = Path(__file__).resolve().parents[3] / "tools/launcher/map_maker_bundle/paired_editor.py"
        with patch.dict("sys.modules", {io.__name__: io, paths.__name__: paths}):
            service.__package__ = "test_pair"
            exec(source.read_text(), service.__dict__)
        service.EDITOR_SHA256 = hashlib.sha256(self.editor.read_bytes()).hexdigest()
        self.resolve = service.editor_command

    def test_spaces_and_working_directory(self):
        self.assertEqual(self.resolve().command, (str(self.editor),))
        self.assertEqual(self.resolve().cwd, self.editor.parent)

    def test_different_binary(self):
        self.editor.write_bytes(b"other editor")
        self.assertRaises(ValueError, self.resolve)

    def test_missing_editor(self):
        self.editor.unlink()
        self.assertRaises(ValueError, self.resolve)

    def test_partial_extraction(self):
        self.qt.unlink()
        self.assertRaises(ValueError, self.resolve)
