"""Use the documented process snapshot API for CPython's parent query under Wine."""
import os
import sys
from .base_qt_test_room_session import *
from . import base_qt_test_room_session as session


def wine_parent_pid():
    # Wine 10 exports PssCaptureSnapshot as an aborting stub. CPython 3.12
    # calls it in os.getppid(). Read our own parent from the OS instead.
    import ctypes as ct
    from ctypes.wintypes import DWORD, LONG, HANDLE, BOOL

    class Entry(ct.Structure):
        _fields_ = [
            ("size", DWORD), ("usage", DWORD), ("pid", DWORD), ("heap", ct.c_size_t),
            ("module", DWORD), ("threads", DWORD), ("parent", DWORD),
            ("priority", LONG), ("flags", DWORD), ("exe", ct.c_wchar * 260),
        ]

    kernel = ct.WinDLL("kernel32", use_last_error=True)
    snapshot = kernel.CreateToolhelp32Snapshot
    snapshot.argtypes, snapshot.restype = [DWORD, DWORD], HANDLE
    first, following = kernel.Process32FirstW, kernel.Process32NextW
    for read in (first, following):
        read.argtypes, read.restype = [HANDLE, ct.POINTER(Entry)], BOOL
    close = kernel.CloseHandle
    close.argtypes, close.restype = [HANDLE], BOOL
    handle = snapshot(2, 0)  # TH32CS_SNAPPROCESS
    if handle in (None, HANDLE(-1).value):
        raise ct.WinError(ct.get_last_error())
    try:
        row = Entry(size=ct.sizeof(Entry))
        current = os.getpid()
        valid = first(handle, ct.byref(row))
        while valid:
            if row.pid == current:
                if not row.parent or row.parent == current:
                    break
                return row.parent
            valid = following(handle, ct.byref(row))
        raise ProcessLookupError("Could not verify the test worker's parent process.")
    finally:
        close(handle)


def wait_for_accept(read_owners, snapshot, raw, local_endpoint, peer_endpoint, *, timeout=3.0):
    """Wine lists an established server socket only after the server accepts it."""
    import time
    deadline = time.monotonic() + timeout
    owners = read_owners(raw, local_endpoint, peer_endpoint)
    while not owners and time.monotonic() < deadline:
        time.sleep(0.04)
        owners = read_owners(snapshot(), local_endpoint, peer_endpoint)
    # A missing, different or ambiguous owner still fails the original PID check.
    return owners


def main(argv=None):
    from .workbench_recovery import handle_launcher_rebuilds
    with handle_launcher_rebuilds():
        return _run_session(argv)


def _run_session(argv):
    if sys.platform == "win32":
        import ctypes
        if hasattr(ctypes.windll.ntdll, "wine_get_version"):
            from tools.launcher.wine_paths import enable_wine_paths
            enable_wine_paths()
            from functools import partial
            from . import editor_owned_debug_transport as transport
            read_owners = transport.connection_owners
            original = os.getppid
            try:
                transport.connection_owners = partial(wait_for_accept, read_owners, transport._tcp_owner_table)
                os.getppid = wine_parent_pid
                return session.main(argv)
            finally:
                transport.connection_owners = read_owners
                os.getppid = original
    return session.main(argv)
