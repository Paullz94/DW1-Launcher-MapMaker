"""Supply the standard library omitted by Test 2 using the upstream Python distribution."""
from hashlib import sha256
from io import BytesIO
import json
from urllib.request import urlopen
from zipfile import ZipFile

SOURCE = "https://www.python.org/ftp/python/3.14.10/python-3.14.10-embed-amd64.zip"
ARCHIVE = "90905e64a840557d8c1bc4f5b74db3d7ee85e3ffb217611cac1c7813acea4159"
INVENTORY = "89f82936eb5650bcceed1bc2f72bb1fa8b219188ba0d9c6e767dea81fc679ca2"
PREFIX = "toolchain/python/Lib/"


def verify_runtime(root):
    kit = root / "RuntimeKit"
    actual = {}
    for path in kit.rglob("*"):
        if path.is_file() and path != kit / "installed-integrity.json":
            actual[path.relative_to(kit).as_posix()] = {
                "size": path.stat().st_size, "sha256": sha256(path.read_bytes()).hexdigest()}
    if sha256(json.dumps(actual, sort_keys=True).encode()).hexdigest() != INVENTORY:
        raise ValueError("RuntimeKit inventory mismatch")
    return len(actual)


def restore_runtime(root, python_zip=None):
    kit = root / "RuntimeKit"
    expected = json.loads((kit / "installed-integrity.json").read_text(encoding="utf-8"))["files"]
    if sha256(json.dumps(expected, sort_keys=True).encode()).hexdigest() != INVENTORY:
        raise ValueError("Unexpected Test 2 manifest")
    missing = [key for key in expected if not (kit / key).exists()]
    if len(missing) != 555 or not all(k.startswith(PREFIX) and k.endswith(".pyc") for k in missing):
        raise ValueError("Unexpected Test 2 file list")
    if python_zip is None:
        with urlopen(SOURCE, timeout=60) as response:
            data = response.read(16 * 1024 * 1024)
    else:
        data = python_zip.read_bytes()
    if sha256(data).hexdigest() != ARCHIVE:
        raise ValueError("Expected the official CPython 3.14.10 Windows x64 embeddable ZIP")
    with ZipFile(BytesIO(data)) as package, ZipFile(BytesIO(package.read("python314.zip"))) as lib:
        for key in missing:
            content = lib.read(key.removeprefix(PREFIX))
            if sha256(content).hexdigest() != expected[key]["sha256"]:
                raise ValueError(f"Unexpected Python module {key}")
            dest = kit / key
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as output:
                output.write(content)
    return verify_runtime(root)
