"""Preserve an obsolete Play cache after a launcher rebuild of the same game."""
from contextlib import contextmanager
import os
import re
import shutil

from . import editor_runtime_workbench as work
from . import editor_workbench_checkpoint as check
from .test_room_worker_supervision import preparation_checkpoint


def _expect_children(root, names):
    if {entry.name for entry in root.iterdir()} != set(names):
        raise ValueError("Unexpected test files. The previous test folder was kept for review.")
    for name in names:
        work.require_unaliased_output_path(root / name)


def _identity(value):
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value):
        raise ValueError("Invalid test build identity. The previous files were kept.")
    return value


def _check_archive(root, marker, state, home):
    # The current source differs, so this cache cannot pass the compiler's
    # reuse check. Verify its sealed local contents solely for moving aside.
    stale = _identity(marker.get("fingerprint"))
    if (type(marker.get("schema_version")) is not int or marker["schema_version"] != 1
            or marker.get("kind") != "editor_workbench_source_copy"
            or marker.get("status") != "COPY_READY_NOT_RUNTIME_PROVEN"
            or type(state.get("schema_version")) is not int or state["schema_version"] != 1
            or state.get("kind") != "editor_workbench_compiled_checkpoint"
            or state.get("status") != "READY_NOT_RUNTIME_PROVEN"
            or state.get("source_fingerprint") != stale or state.get("editor_home") != str(home)):
        raise ValueError("Cannot confirm ownership of the previous Play build. No files were moved.")
    _expect_children(root, {".owner.lock", ".publication.lock", work.MANIFEST_NAME,
                            check.CHECKPOINT, "scaffold", "published", "untrusted"})
    slots = {"editor-test-baseline": "baseline", "editor-test-session": "maps"}
    builds = state.get("published")
    if not isinstance(builds, dict) or builds.keys() != slots.keys():
        raise ValueError("The previous Play build is incomplete.")
    _expect_children(root / "published", slots.values())
    private = set()
    for profile, slot in slots.items():
        preparation_checkpoint()
        item = builds[profile]
        if not isinstance(item, dict):
            raise ValueError("Incomplete Play build record.")
        identity = _identity(item.get("build_id"))
        name = identity[:24]
        private.add(name)
        parent = root / "published" / slot
        _expect_children(parent, {name})
        expected = parent / name
        if item.get("root") != str(expected):
            raise ValueError("The previous test files belong to another folder.")
        for path in (expected, root / "untrusted" / name):
            work._regular_tree(path)
            if not check.BuildService._load_verified_cache(path, identity):
                raise ValueError("The previous test build has changed. Its files were kept.")
        digest = item.get("compiler_manifest_sha256")
        if (slot == "maps" or digest is not None) and digest != check._sha(expected / check.BUILD_MANIFEST):
            raise ValueError("The previous compiler record has changed.")
    _expect_children(root / "untrusted", private)
    inventory = {name: list(row) for name, row in check._snapshot(root / "scaffold").items()}
    if not inventory or state.get("inventory") != inventory:
        raise ValueError("The previous Play workspace has changed. Its files were kept.")
    return stale


def preserve_stale_build(source, home, progress, verify):
    root = source.parent / "editor-workbench"
    if source.name != "scaffold" or not (root / check.CHECKPOINT).is_file():
        return
    if not (root / work.MANIFEST_NAME).is_file():
        return
    preparation_checkpoint()
    verify()
    plan = work.plan_workbench_copy(source, root)
    root = plan.destination
    marker = check._read(root / work.MANIFEST_NAME)
    if (marker.get("fingerprint") == plan.fingerprint
            or marker.get("source_marker_sha256") != plan.source_marker_sha256):
        return
    for name in (".owner.lock", ".publication.lock"):
        path = work.require_unaliased_output_path(root / name)
        if not path.is_file() or path.stat().st_nlink != 1 or path.stat().st_size != 1:
            raise ValueError("The previous Play workspace is incomplete.")
    progress("Checking the previous test build after a launcher update…")
    with work.kernel_file_lock(root / ".owner.lock", busy_message="Test workspace is busy."), \
            work.kernel_file_lock(root / ".publication.lock", busy_message="A test build is being published."):
        state = check._read(root / check.CHECKPOINT)
        stale = _check_archive(root, marker, state, home)
        archive = work.require_unaliased_output_path(root.parent / (".previous-play-" + stale[:16]))
        if archive.exists():
            raise ValueError(f"A previous Play backup already exists at {archive}. Keep it safe and move it before retrying.")
        if shutil.disk_usage(root.parent).free < work.FREE_RESERVE_BYTES + plan.copy_bytes:
            raise ValueError("Free at least 2 GB plus space for a new test build, then try Play again.")
        work._verify_source(plan)
        if (marker != check._read(root / work.MANIFEST_NAME)
                or state != check._read(root / check.CHECKPOINT)):
            raise ValueError("The test build changed during preparation. Try Play again.")
        verify()
        preparation_checkpoint()
        progress(f"Keeping the previous build in {archive.name} and rebuilding Play…")
        # A same-volume rename keeps all files together, including on cancellation.
        # The next preparation follows the original cold-build path.
        os.rename(work.native_tree_path(root), work.native_tree_path(archive))


def require_publication_space(root, state):
    """Stop early only when a different map is the sole published build."""
    try:
        if shutil.disk_usage(root).free >= work.FREE_RESERVE_BYTES:
            return
        previous = state["published"]["editor-test-session"]["build_id"]
        maps = work.require_unaliased_output_path(root / "published" / "maps")
        if {path.name for path in maps.iterdir()} != {previous[:24]}:
            return
    except (OSError, ValueError, KeyError, TypeError):
        # The normal compiler and publication checks still own ambiguous cases.
        return
    raise ValueError("Not enough space to prepare the new test build.")


@contextmanager
def handle_launcher_rebuilds():
    from . import editor_build_worker_request as worker
    prepare = worker._prepare_isolated_editor_test_pair
    cache_miss = check.saved_package_cache_miss

    def checked_miss(workbench, state, package):
        changed = cache_miss(workbench, state, package)
        if changed:
            require_publication_space(workbench, state)
        return changed

    def prepare_locked(request, controller, snapshot, original, package, **options):
        # Called inside the editor session lock. Read-only and special validation
        # modes for enemies and scenes must never move files.
        if (snapshot.component_root and not options.get("reuse_only")
                and not options.get("_private_scene_build") and not options.get("_private_enemy_build")):
            source = work.require_unaliased_output_path(original.root).resolve()
            managed = work.require_unaliased_output_path(controller.paths["runtime_scaffold"]).resolve()
            if source == managed:
                preserve_stale_build(source, options["home"], options["progress"], request.verify)
        return prepare(request, controller, snapshot, original, package, **options)

    check.saved_package_cache_miss = checked_miss
    worker._prepare_isolated_editor_test_pair = prepare_locked
    try:
        yield
    finally:
        check.saved_package_cache_miss = cache_miss
        worker._prepare_isolated_editor_test_pair = prepare
