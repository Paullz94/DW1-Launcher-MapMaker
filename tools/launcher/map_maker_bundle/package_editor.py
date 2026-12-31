"""Repackage the pinned editor with fixes and the paired release's runtime validators."""
from hashlib import sha256
import marshal
from pathlib import Path
import struct
import zlib
from PyInstaller.archive.readers import CArchiveReader
from PyInstaller.archive.writers import CArchiveWriter as Archive

HERE = Path(__file__).parent
RUNTIME_MODULES = {
    "release_identity": "379a48ddc7d5ecd4f69f4b107876f5094275f8591ab18c8563e0f5bda631fb1a",
    "runtime_source_patch_contract": "653ddad7e677de885f000669dcb1a2c6449c11093bff7c782b392eb9e3360227",
}


def rebuild(exe, *, test2=False):
    archive = CArchiveReader(str(exe))
    pyz = archive.open_embedded_archive('PYZ.pyz')
    offset, size, _, compressed, kind = archive.toc['PYZ.pyz']
    if compressed or kind != 'z' or list(archive.toc)[-1] != 'PYZ.pyz':
        raise ValueError("Unexpected Map Maker archive layout")
    original = exe.read_bytes()
    start = archive._start_offset
    data = bytearray(archive.extract('PYZ.pyz'))
    index = struct.unpack_from('!i', data, 8)[0]
    del data[index:]
    entries = dict(pyz.toc)
    if test2:
        # Test 2 froze an older SDK validator into the editor than it shipped
        # in Resources. Use the same reviewed code as the paired launcher.
        for name, digest in RUNTIME_MODULES.items():
            path = "tools/launcher/" + name + ".py"
            source = (exe.parents[1] / "Resources" / path).read_bytes()
            module = "tools.launcher." + name
            if module not in entries or sha256(source).hexdigest() != digest:
                raise ValueError(f"Unexpected Test 2 runtime module {name}")
            block = zlib.compress(marshal.dumps(compile(source, path, "exec")), 9)
            entries[module] = (0, len(data), len(block))
            data.extend(block)
        for module in ("tools.launcher.wine_paths", "tools.map_editor.workbench_recovery"):
            path = module.replace(".", "/") + ".py"
            code = compile((HERE / Path(path).name).read_bytes(), path, "exec")
            block = zlib.compress(marshal.dumps(code), 9)
            entries[module] = (0, len(data), len(block))
            data.extend(block)
    modules = ["theme", "home", "specialist_presentation", "commands"]
    if test2:
        modules.extend(("map_browser_shell", "gallery", "qt_test_room_session", "warp_inspector",
                        "vanilla_asset_comparison", "navigation_interaction_proof", "vanilla_interaction_proof",
                        "vanilla_script_interaction_proof", "vanilla_disc_export_proof", "application_interaction_proof",
                        "new_map_wizard", "project_sharing", "npc_spawn_inspector",
                        "npc_spawn_interaction_proof", "standalone_visual_proof",
                        "foreground_wizard_interaction_proof", "interaction_proof_support", "layout_persistence_proof", "editor_shell",
                        "preparation_progress", "studio_shell", "scene_asset_catalog", "vanilla_editor",
                        "visual_composer_session", "single_map_exchange", "single_map_dialog", "editor_test_content_build",
                        "item_spawn_tool", "map_autosave", "enemy_combat", "play_feedback", "npc_conversation", "community_project_package", "catalog", "native_finish_palette",
                        "native_object_scenery", "native_scenery_finishes", "winter_scenery", "asset_library_service", "map_overlay_renderer"))
    else:
        modules.append("event_field_interaction_proof")
    aliases = {"single_map_dialog": "single_map_exchange", "play_feedback": "test_start_feedback"}
    for source_name in modules:
        core = source_name in ("qt_test_room_session", "visual_composer_session", "single_map_exchange", "editor_test_content_build",
                               "community_project_package", "catalog", "native_finish_palette",
                               "native_object_scenery", "native_scenery_finishes", "winter_scenery", "asset_library_service", "map_overlay_renderer")
        prefix = "tools.map_editor." if core else "tools.map_editor.qt."
        name = aliases.get(source_name, source_name)
        module = prefix + name
        base = prefix + "base_" + name
        if test2 and name in ("theme", "home"):
            if base not in entries:
                raise ValueError(f"Missing original {name} module")
        elif name != "commands":
            entries[base] = entries[module]
        code = compile((HERE / (source_name + '.py')).read_text(encoding='utf-8'), module.replace('.', '/') + '.py', 'exec')
        block = zlib.compress(marshal.dumps(code), 9)
        entries[module] = (0, len(data), len(block))
        data.extend(block)
    struct.pack_into('!i', data, 8, len(data))
    data.extend(marshal.dumps(list(entries.items())))
    toc = [(0, 0, 0, 0, 'o', option) for option in archive.options]
    toc.extend((*values, name) for name, values in archive.toc.items() if name != 'PYZ.pyz')
    toc.append((offset, len(data), len(data), 0, kind, 'PYZ.pyz'))
    table = Archive._serialize_toc(toc)
    end = offset + len(data)
    cookie = struct.pack(Archive._COOKIE_FORMAT, Archive._COOKIE_MAGIC_PATTERN,
                         end + len(table) + Archive._COOKIE_LENGTH, end, len(table), 312, b'python312.dll')
    exe.write_bytes(original[:start + offset] + data + table + cookie)
    rebuilt = CArchiveReader(str(exe)).open_embedded_archive('PYZ.pyz')
    for module in entries:
        if entries[module][0] != 3:
            rebuilt.extract(module)
