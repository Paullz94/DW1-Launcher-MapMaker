"""Work around Wine 10's fixed-size final path buffer for long build paths."""
import sys


def enable_wine_paths():
    if sys.platform != "win32":
        return
    import ctypes
    import ntpath
    from functools import partial
    if not hasattr(ctypes.windll.ntdll, "wine_get_version"):
        return
    resolve = getattr(ntpath, "_getfinalpathname", None)
    if resolve is not None and getattr(resolve, "func", None) is not retry_long_path:
        ntpath._getfinalpathname = partial(retry_long_path, resolve)


def retry_long_path(resolve, path):
    """Retry WinError 234 with a full Unicode buffer, retaining OS path resolution."""
    try:
        return resolve(path)
    except OSError as error:
        if getattr(error, "winerror", None) != 234 or not isinstance(path, str):
            raise
    import ctypes as ct
    from ctypes.wintypes import DWORD, HANDLE, LPCWSTR, BOOL

    kernel = ct.WinDLL("kernel32", use_last_error=True)
    open_file = kernel.CreateFileW
    open_file.argtypes = [LPCWSTR, DWORD, DWORD, ct.c_void_p, DWORD, DWORD, HANDLE]
    open_file.restype = HANDLE
    close = kernel.CloseHandle
    close.argtypes, close.restype = [HANDLE], BOOL
    # Match CPython's query-only OPEN_EXISTING and FILE_FLAG_BACKUP_SEMANTICS.
    handle = open_file(path, 0, 7, None, 3, 0x02000000, None)
    if handle in (None, HANDLE(-1).value):
        raise ct.WinError(ct.get_last_error())
    try:
        # Wine 10 uses a fixed MAX_PATH buffer inside GetFinalPathNameByHandleW.
        # Require the drive-qualified object name and volume-relative file name
        # on the resolved handle to agree. Never fall back to the input string.
        info = kernel.GetFileInformationByHandleEx
        info.argtypes, info.restype = [HANDLE, DWORD, ct.c_void_p, DWORD], BOOL
        buf = ct.create_string_buffer(65540)
        if not info(handle, 2, buf, len(buf)):  # FileNameInfo
            raise ct.WinError(ct.get_last_error())
        length = int.from_bytes(buf.raw[:4], "little")
        if not 0 < length <= len(buf) - 4:
            raise ct.WinError(234)
        relative = buf.raw[4:4 + length].decode("utf-16le")

        class UnicodeString(ct.Structure):
            _fields_ = [("length", ct.c_ushort), ("capacity", ct.c_ushort), ("data", ct.c_void_p)]

        query = ct.WinDLL("ntdll").NtQueryObject
        query.argtypes = [HANDLE, DWORD, ct.c_void_p, DWORD, ct.POINTER(DWORD)]
        query.restype = ct.c_long
        result = ct.create_string_buffer(66000)
        if query(handle, 1, result, len(result), None) != 0:  # ObjectNameInformation
            raise ct.WinError(234)
        name = UnicodeString.from_buffer(result)
        if (not name.data or name.data < ct.addressof(result)
                or name.data + name.length > ct.addressof(result) + len(result)):
            raise ct.WinError(234)
        full = ct.string_at(name.data, name.length).decode("utf-16le")
        if (not full.startswith("\\??\\") or full[5:7] != ":\\" or full[6:] != relative
                or full[4] not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"):
            raise ct.WinError(234)
        return "\\\\?\\" + full[4:]
    finally:
        close(handle)
