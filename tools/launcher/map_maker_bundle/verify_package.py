"""Run the trusted paired build's Python contracts without a disc or any game data."""
import hashlib
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

from PyInstaller.archive.readers import CArchiveReader


class BundledModules:
    def __init__(self, exe):
        self.archive = CArchiveReader(str(exe)).open_embedded_archive("PYZ.pyz")
        self.base = exe.parent / "_internal"

    def find_spec(self, name, *args):
        if name.startswith("tools.") or name == "tools":
            kind = self.archive.toc[name][0]
            return importlib.util.spec_from_loader(name, self, is_package=bool(kind))

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        module.__file__ = str(self.base / (module.__name__.replace(".", "/") + ".py"))
        exec(self.archive.extract(module.__name__), module.__dict__)


class AssetIndexChecks(unittest.TestCase):
    def setUp(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from tools.map_editor import asset_library_service as service

        self.service = service
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        (self.root / "SLUS_010.32").write_bytes(b"fixture")
        (self.root / "MAP").mkdir()
        rows = []
        for i in range(35):
            stem = f"MAP/R{i:02}"
            rows.append(SimpleNamespace(record=SimpleNamespace(filename=stem),
                                        map_path=stem + ".MAP", tfs_path=stem + ".TFS"))
            (self.root / (stem + ".MAP")).write_bytes(bytes([i]))
        self.first = self.root / rows[0].map_path
        for module in (service, service._base):
            self.enterContext(patch.object(module, "parse_usa_registry", return_value=rows))
        self.enterContext(patch.object(service, "_PARALLEL_READS", True))
        self.library = object.__new__(service.LocalAssetLibrary)
        self.library.root = self.root
        self.library.project_path = None
        self.library.progress = lambda text: None

    def test_index_matches_reference_including_missing_files_and_progress(self):
        import threading
        from unittest.mock import patch

        owner = threading.get_ident()
        progress = []

        def update(text):
            self.assertEqual(threading.get_ident(), owner)
            progress.append(text)

        self.library.progress = update
        expected = self.service._base.LocalAssetLibrary._snapshot(self.library)
        messages = progress.copy()
        progress.clear()
        with patch.object(self.service, "_read_digest", wraps=self.service._read_digest) as read:
            actual = self.library._snapshot()
        self.assertEqual(list(actual.items()), list(expected.items()))
        self.assertEqual(read.call_count, 70)
        self.assertIsNone(actual["MAP/R00.TFS"])
        self.assertEqual(len(messages), 3)
        self.assertEqual(progress, messages)
        self.assertFalse(any(t.name.startswith("DW1Asset") for t in threading.enumerate()))
        factory = self.service.load_editor_asset_library
        self.assertIs(factory.__globals__["LocalAssetLibrary"], self.service.LocalAssetLibrary)

    def test_same_size_and_timestamp_replacement_blocks_publication(self):
        import os
        from unittest.mock import patch

        before = self.library._snapshot()
        stat = self.first.stat()
        self.first.write_bytes(b"X")
        os.utime(self.first, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        with patch.object(self.service._base, "_atomic") as publish:
            with self.assertRaisesRegex(ValueError, "changed while indexing"):
                self.library._verify_index_sources(before, (self.root / "marker", b"x"))
            publish.assert_not_called()
        self.first.unlink()
        self.assertIsNone(self.library._snapshot()["MAP/R00.MAP"])

    def test_read_failure_and_cancellation_propagate(self):
        from unittest.mock import patch
        with patch.object(self.service, "_read_digest", side_effect=PermissionError("blocked")):
            with self.assertRaisesRegex(PermissionError, "blocked"):
                self.library._snapshot()

        def cancel(text):
            if "32/" in text:
                raise RuntimeError("cancelled")

        self.library.progress = cancel
        with self.assertRaisesRegex(RuntimeError, "cancelled"):
            self.library._snapshot()

    def test_thread_limit_falls_back_to_full_sequential_check(self):
        from unittest.mock import patch
        expected = self.service._base.LocalAssetLibrary._snapshot(self.library)
        submit = self.service.ThreadPoolExecutor.submit
        calls = []

        def limited(pool, func, *args):
            calls.append(func)
            if len(calls) == 2:
                raise RuntimeError("can't start new thread")
            return submit(pool, func, *args)

        with patch.object(self.service.ThreadPoolExecutor, "submit", limited):
            self.assertEqual(self.library._snapshot(), expected)
        self.assertEqual(len(calls), 2)

    def test_recheck_rejects_late_source_alias(self):
        original = self.root / "before"
        self.first.rename(original)
        try:
            self.first.symlink_to(original)
        except OSError as error:
            self.skipTest(str(error))
        with self.assertRaises(ValueError):
            self.library._snapshot()
        self.first.unlink()
        original.rename(self.first)

        def swap(text):
            if "32/" in text:
                self.first.rename(original)
                self.first.symlink_to(original)

        self.library.progress = swap
        with self.assertRaises(ValueError):
            self.library._snapshot()


class ReleaseChecks(unittest.TestCase):
    def test_heater_profiles_preserve_archived_ids_and_crop_aware_footprint(self):
        from tools.map_editor import native_scenery as scenery, winter_scenery
        from tools.map_editor.native_scenery_finishes import finish_source
        from tools.map_editor.native_object_scenery import HEATER, NATIVE_OBJECT_REPLACEMENTS

        old = scenery.native_scenery_profile("slus_010_32_native_heater_v2")
        self.assertEqual(NATIVE_OBJECT_REPLACEMENTS[old.profile_id], HEATER.profile_id)
        self.assertEqual(old.source, HEATER.source)
        self.assertEqual(old.size_px, HEATER.size_px)
        self.assertNotEqual(old.png_sha256, HEATER.png_sha256)
        profiles = [HEATER]
        for treatment in ("bronze", "sooty", "rusty", "frosted"):
            prefix = f"slus_010_32_native_heater_{treatment}_finish"
            before = scenery.native_scenery_profile(prefix + "_v1")
            after = scenery.native_scenery_profile(prefix + "_v2")
            self.assertEqual(finish_source(before.profile_id), old.profile_id)
            self.assertEqual(finish_source(after.profile_id), HEATER.profile_id)
            self.assertEqual(before.display_name, after.display_name)
            self.assertNotEqual(before.rgba_sha256, after.rgba_sha256)
            profiles.append(after)
        self.assertEqual(len({p.png_sha256 for p in profiles}), 5)
        for profile in profiles:
            digest = profile.png_sha256
            self.assertEqual(scenery.scenery_depth_contact(digest), (35, 120))
            self.assertEqual(winter_scenery.winter_ground_polygons(digest, (2, 1, 105, 126)),
                             (((15, 112), (54, 111), (59, 119), (50, 124), (21, 124), (10, 119)),))
        self.assertIsNone(winter_scenery.winter_ground_polygons("unknown", (0, 0, 105, 126)))

    def test_scenery_palette_keeps_only_the_reviewed_entries(self):
        from io import BytesIO
        import numpy as np
        from PIL import Image
        from tools.map_editor import base_native_finish_palette as previous
        from tools.map_editor.native_finish_palette import encode_indexed_finish

        colours = np.arange(16 * 16 * 3, dtype=np.uint8).reshape((16, 16, 3))
        alpha = np.full((16, 16), 255, dtype=np.uint8)
        alpha[::2, ::2] = 0
        for rgb in (colours, np.zeros_like(colours)):
            before, _ = previous.encode_indexed_finish(rgb, alpha)
            image, data = encode_indexed_finish(rgb, alpha)
            self.assertEqual(image.tobytes(), before.tobytes())
            with Image.open(BytesIO(data)) as decoded:
                self.assertEqual(decoded.mode, "P")
                self.assertEqual(len(decoded.getpalette()), 56 * 3)
                self.assertEqual(decoded.info["transparency"], 55)
                self.assertEqual(decoded.convert("RGBA").tobytes(), image.tobytes())
                self.assertEqual(image.getchannel("A").tobytes(), alpha.tobytes())
        alpha[0, 0] = 127
        with self.assertRaisesRegex(ValueError, "opaque or transparent"):
            encode_indexed_finish(colours, alpha)

    def test_reference_layer_blend_table(self):
        from PIL import Image
        from tools.map_editor import map_overlay_renderer as renderer
        # Compare every source and destination byte, including rounding,
        # clipping at 0 and 255 and the quarter-intensity mode.
        ramp = bytes(range(256))
        back = Image.frombytes("L", (256, 256), b"".join(bytes([v]) * 256 for v in ramp)).convert("RGB")
        front = Image.frombytes("L", (256, 256), ramp * 256).convert("RGB")
        for mode in range(4):
            mixed = renderer._blend(back, front, mode)
            expected = bytes(renderer.original._blend_channel(b, f, mode) for b in ramp for f in ramp)
            for channel in mixed.split():
                self.assertTrue(channel.tobytes() == expected, f"Blend mode {mode} differs")

    def test_reference_layer_clipping_and_transparency(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from tools.map_editor import map_overlay_renderer as renderer

        vram = renderer.PSXVRAM()
        for row in range(256):
            vram.upload_words(384, row, tuple((i * 4621 + row * 7) & 65535 for i in range(160)))
        colors = (0, 0x8000, 0x7fff, 0xffff, 0x8001, 0x03e0, 0x001f, 0xf000)
        for row in (480, 484, 486):
            vram.upload_words(0, row, colors * 32)

        def instance(x, y, flag=0, frames=(0,)):
            return SimpleNamespace(pos_x=x, pos_y=y, flag=flag, animation_sprites=frames)

        objects = SimpleNamespace(instances=[
            instance(-3, -2), instance(0, 1), instance(4, 3), instance(14, 11),
            instance(-50, 0), instance(1, 1, 1), instance(2, 2, 128),
            instance(2, 2, frames=(-1, 0)), instance(5, 6, frames=(-1,)),
        ])
        room = SimpleNamespace(objects=objects)
        floor = renderer.RGBImage(15, 12, bytes((i * 37) % 256 for i in range(15 * 12 * 3)))
        with patch.object(renderer.original, "_load_map_texture_memory", return_value=vram):
            for clut in (-1, 0, 15, 16):
                for mode in range(5):
                    objects.objects = [SimpleNamespace(width=11, height=9, clut=clut,
                                                       uv_x=253, uv_y=251, transparency=mode)]
                    for frame in ("first_drawable", "initial"):
                        with self.subTest(clut=clut, mode=mode, frame=frame):
                            expected = renderer.original.render_static_object_layers(floor, room, None, frame_mode=frame)
                            actual = renderer.render_static_object_layers(floor, room, None, frame_mode=frame)
                            self.assertEqual(actual, expected)
            objects.instances = [instance(0, 0, frames=(1,))]
            with self.assertRaisesRegex(ValueError, "invalid object"):
                renderer.render_static_object_layers(floor, room, None)
            objects.instances = [instance(0, 0)]
            objects.objects[0].uv_x = 2048
            with self.assertRaisesRegex(IndexError, "VRAM"):
                renderer.render_static_object_layers(floor, room, None)

    def test_composer_invalid_parent_room(self):
        from tools.map_editor.visual_composer_session import VisualComposerFileSession
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            room = root / "room.json"
            target = root / "art" / "scene.json"
            target.parent.mkdir()
            for data in (b"{}", b'{"name":"unrelated document"}'):
                room.write_bytes(data)
                with self.assertRaisesRegex(ValueError, "room.json"):
                    VisualComposerFileSession.destination(target)
                self.assertEqual(room.read_bytes(), data)
                self.assertFalse(target.exists())

    def test_composer_failed_save_as_keeps_draft(self):
        from tools.map_editor.qt.visual_composer import VisualComposerController, VisualComposerFileSession
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            room = root / "room.json"
            room.write_bytes(b"{}")
            target = root / "scene.json"
            from tools.map_editor.visual_composer_session import visual_payload
            original = visual_payload(VisualComposerController().project)
            target.write_bytes(original)
            controller = VisualComposerController()
            controller.properties("test_draft", "Dirty draft", 1, 1, "preserve_exact")
            with self.assertRaisesRegex(ValueError, "room.json"):
                controller.save(VisualComposerFileSession.destination(target, replace_existing=True))
            self.assertEqual(controller.project.display_name, "Dirty draft")
            self.assertEqual(target.read_bytes(), original)
            self.assertEqual(room.read_bytes(), b"{}")

    def test_wait_for_owned_socket(self):
        from tools.map_editor.qt_test_room_session import wait_for_accept
        from unittest.mock import Mock, patch
        client, server = ("127.0.0.1", 1), ("127.0.0.1", 2)
        lookup = Mock(side_effect=[[], [12]])
        snapshot = Mock(return_value=b"later")
        with patch("time.sleep"):
            owners = wait_for_accept(lookup, snapshot, b"pending", client, server)
        self.assertEqual(owners, [12])
        lookup.assert_called_with(b"later", client, server)
        for actual in ([35], [35, 12], [0], []):
            snapshot.reset_mock()
            self.assertEqual(wait_for_accept(lambda *_: actual, snapshot, b"", client, server,
                                             timeout=0 if not actual else 1), actual)
            snapshot.assert_not_called()
        with self.assertRaises(PermissionError):
            wait_for_accept(Mock(side_effect=PermissionError), snapshot, b"", client, server)

    def test_worker_resolution(self):
        from tools.launcher.wine_paths import retry_long_path
        seen = []

        def resolve(path):
            seen.append(path)
            if path == "denied":
                raise PermissionError("denied")
            return "canonical"

        self.assertEqual(retry_long_path(resolve, "file"), "canonical")
        with self.assertRaises(PermissionError):
            retry_long_path(resolve, "denied")
        self.assertEqual(seen, ["file", "denied"])

    def test_paired_runtime(self):
        from tools.launcher.release_identity import APPROVED_COMPONENT_TREE_SHA256
        from tools.launcher.runtime_kit import inspect_runtime_kit
        from tools.launcher.runtime_source_patch_contract import validate_runtime_source_patches
        kit = inspect_runtime_kit(editor.parents[1] / "RuntimeKit")
        self.assertEqual(kit.component_sha256, APPROVED_COMPONENT_TREE_SHA256)
        with self.assertRaises(ValueError):
            validate_runtime_source_patches(kit.framework_root, {"patches": []})

    def test_launcher_guidance(self):
        import json
        from types import SimpleNamespace
        from tools.map_editor.qt import new_map_wizard as wizard
        from tools.map_editor.map_size_capabilities import reviewed_new_map_capabilities
        from tools.map_editor.new_map_wizard_plan import MapSizeChoice
        from tools.map_editor.test_room_portable_support import MANIFEST
        manifest = json.loads((editor.parent / "_internal" / MANIFEST).read_text(encoding="utf-8"))
        identity = json.dumps(manifest["compiler_identity"], sort_keys=True, separators=(",", ":"))
        digest = hashlib.sha256(identity.encode()).hexdigest()
        supported = [c for c in reviewed_new_map_capabilities() if c.implementation_sha256 == digest]
        self.assertEqual(len(supported), 1)
        cap = supported[0]
        self.assertEqual((cap.width_px, cap.height_px, cap.template_map_id), (640, 512, 51))
        choice = MapSizeChoice(cap.template_map_id, cap.width_px, cap.height_px, cap.map_sha256,
                               cap.tfs_sha256, source_executable_sha256=cap.executable_sha256)
        plan = SimpleNamespace(ground_style=wizard.DEFAULT_PLAIN_GROUND_STYLE, size=choice,
                               implementation_sha256=digest, creation_profile=cap.creation_profile,
                               background_mode="blank_generated")
        self.assertIn("return warp", wizard.launcher_hint(plan))
        plan.implementation_sha256 = "0" * 64
        self.assertIn("Editable project only", wizard.launcher_hint(plan))
        plan.implementation_sha256 = digest
        plan.ground_style = "other"
        self.assertIn("Editable project only", wizard.launcher_hint(plan))

    def test_animation_catalogue(self):
        from tools.map_editor.qt.event_field_interaction_proof import proof, compile_synthetic
        from tools.map_editor.event_logic_compiler import compile_event_logic_fragment, EventLogicCompileUnavailable
        for kind in ("player_animation", "partner_animation"):
            with self.subTest(kind=kind):
                project = proof.node_project(kind)
                with self.assertRaises(EventLogicCompileUnavailable):
                    compile_event_logic_fragment(project)
                self.assertTrue(compile_synthetic(project).data)
                project["nodes"][0]["animation_slot"] = 1
                with self.assertRaises(EventLogicCompileUnavailable):
                    compile_synthetic(project)

    def test_mod_handoff(self):
        import subprocess
        from tools.launcher.package_export import export_dw1mod
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            room = root / "room.json"
            room.write_text('{"synthetic":true}')
            member = "content/rooms/test/room.json"
            manifest = {
                "format": "dw1mod", "format_version": 1,
                "id": "test.synthetic", "name": "Synthetic", "version": "0.1.0", "author": "Test",
                "game": {"region": "USA", "serial": "SLUS_010.32"},
                "content": {"expansion_rooms": [{"id": "test", "project": member}], "script_overrides": []},
            }
            output = root / "Synthetic.dw1mod"
            package = export_dw1mod(output, manifest, {member: room})
            # Use a separate interpreter to load the actual launcher's modules.
            subprocess.run([sys.executable, "-I", "-B", "-c", """
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
from tools.launcher.mod_package import DW1ModPackage
mod = DW1ModPackage.inspect(Path(sys.argv[2]))
assert mod.package_sha256 == sys.argv[3]
assert mod.manifest.mod_id == "test.synthetic"
target = mod.install(Path(sys.argv[4]))
assert target.exists()
""", str(editor.parents[1] / "_internal"), str(output), package.package_sha256,
                            str(root / "mods")], check=True)

    def test_map_archive(self):
        from tools.map_editor import single_map_package as maps
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            digest = hashlib.sha256(b"synthetic disc identity").hexdigest()
            output = root / "Room.dw1map"
            data = b'{"name":"Room"}'
            options = dict(name="Room", map_type="exterior", map_kind="expansion",
                           source={"executable_sha256": digest, "game_files": {"SLUS_010.32": digest}},
                           links=[], pins={}, root=root, verify=lambda: None, generated={"room.json": data})
            maps.publish_single_map(output, **options)
            with self.assertRaises(FileExistsError):
                maps.publish_single_map(output, **options)
            maps.extract_single_map(maps.inspect_single_map(output), root / "unpacked")
            self.assertEqual((root / "unpacked/content/room.json").read_bytes(), data)
            damaged = root / "Changed.dw1map"
            with ZipFile(output) as original, ZipFile(damaged, "w") as changed:
                changed.writestr("manifest.json", original.read("manifest.json"))
                changed.writestr("content/room.json", b"changed")
            with self.assertRaises(maps.PackageValidationError):
                maps.inspect_single_map(damaged)


if __name__ == "__main__":
    editor = Path(sys.argv.pop(1)).resolve()
    sys.meta_path.insert(0, BundledModules(editor))
    unittest.main()
