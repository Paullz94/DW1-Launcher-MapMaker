"""Repackage presentation modules and synthetic event test of the pinned, unsigned PyInstaller build."""
import marshal
from pathlib import Path
import struct
import zlib
from PyInstaller.archive.readers import CArchiveReader
from PyInstaller.archive.writers import CArchiveWriter as Archive

HERE = Path(__file__).parent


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
    modules = ["theme", "home", "specialist_presentation", "commands"]
    if test2:
        modules.extend(("map_browser_shell", "gallery"))
    else:
        modules.append("event_field_interaction_proof")
    for name in modules:
        module = 'tools.map_editor.qt.' + name
        base = "tools.map_editor.qt.base_" + name
        if test2 and name in ("theme", "home"):
            if base not in entries:
                raise ValueError(f"Missing original {name} module")
        elif name != "commands":
            entries[base] = entries[module]
        code = compile((HERE / (name + '.py')).read_text(encoding='utf-8'), module.replace('.', '/') + '.py', 'exec')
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
