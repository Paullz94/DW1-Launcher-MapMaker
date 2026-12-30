"""Check the real read-only disc workflow behind the legacy vanilla-disc option."""
from hashlib import sha256
from pathlib import Path

from tools.disc.filesystem.build_filesystem_manifest import (
    FORM1_USER_DATA_SIZE, Mode2Form1Image, build_filesystem_manifest,
    parse_cue, select_supported_data_track,
)
from .base_vanilla_disc_export_proof import file_sha, require
from .vanilla_interaction_proof import run_private_map_interaction_proof
from .vanilla_script_interaction_proof import VanillaScriptInteractionProof


def verify_import(root, track, index):
    # Look up only paths found in the private import. Never open a path
    # supplied by an ISO directory entry directly.
    files = {path.relative_to(root).as_posix(): path for path in root.rglob("*")
             if path.is_file() and not path.is_symlink()}
    total = raw = 0
    with Mode2Form1Image(track, index) as image:
        for record in build_filesystem_manifest(image)["entries"]:
            if record["type"] != "file":
                continue
            name = record["path"]
            lba, size = record["extent_lba"], record["size_bytes"]
            require(not record["file_unit_size"] and not record["interleave_gap_size"],
                    "Interleaved disc extent is unsupported")
            if name in files:
                source = files.pop(name)
                digest = sha256(image.read_form1_extent(lba, size))
            else:
                source = files.pop(name + ".raw2352", None)
                require(source is not None, "A disc file is missing from the import")
                sectors = (size + FORM1_USER_DATA_SIZE - 1) // FORM1_USER_DATA_SIZE
                digest = sha256()
                for block in image.iter_raw_extent(lba, sectors):
                    digest.update(block)
                raw += 1
            require(file_sha(source) == digest.hexdigest(), "Imported file differs from its disc extent")
            total += 1
    require(total > 0 and not files, "Imported file inventory differs from the disc")
    return total, raw


class OriginalDiscProof(VanillaScriptInteractionProof):
    def __init__(self, window, fixture, loop, cue, root):
        super().__init__(window, fixture, loop, 179)
        self.scope = "private_qt_original_disc_consistency"
        self.cue = Path(cue)
        self.track, self.index = select_supported_data_track(parse_cue(self.cue))
        self.before = file_sha(self.cue), file_sha(self.track)
        self.root = Path(root)
        self.deadline.setInterval(300000)

    def check_original_and_extension(self, page):
        require(not page.disc_action.isVisible(), "Unexpected legacy disc writer in editor")
        self.checks.append("legacy_disc_writer_hidden")
        super().check_original_and_extension(page)
        self.total, self.raw = verify_import(self.root, self.track, self.index)
        self.checks.append("import_matches_all_disc_extents")
        require((file_sha(self.cue), file_sha(self.track)) == self.before,
                "Original CUE or BIN changed during the check")
        self.checks.append("original_cue_bin_hashes_unchanged")

    def finish(self, error):
        super().finish(error)
        if self.result and self.result["status"] == "passed":
            self.result.update(original_cue_bin_unchanged=True, disc_files_matched=self.total,
                               raw_files_matched=self.raw, disc_export_performed=False)


def run_disc_export_proof(report, cue, filesystem_root):
    # Keep the frozen command's entry point. The released editor supports
    # read-only originals and launcher packages.
    return run_private_map_interaction_proof(
        report, filesystem_root=filesystem_root, map_id=179,
        build_proof=lambda window, projects, loop:
            OriginalDiscProof(window, projects, loop, cue, filesystem_root))
