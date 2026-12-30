"""Show actionable Play failures while retaining the original diagnostics."""
import re

from .base_test_start_feedback import *
from . import base_test_start_feedback as original

_make_box = original.test_start_error_box
_OLD_SPAWNS = "Update the spawn rules before compiling scheduled Enemy entry."
_CHANGED = "Room or Player Spawn changed during Test Room preparation. Reopen and save before retrying."
_MESSAGES = {
    "Not enough space for the fixed test workspace. No source copy was made.",
    "Not enough space to publish the prepared output.",
    "Not enough space to prepare the new test build.",
    "Free at least 2 GB plus space for a new test build, then try Play again.",
}


def test_start_error_box(parent, error):
    box = _make_box(parent, error)
    # A worker may put the primary cause on the same line or the next line.
    reason = re.sub(r"^(?:Test Room could not start \(exit -?\d+\)\.\s+)+", "", str(error))
    first = reason.splitlines()[0].strip() if reason else ""
    if box.text() not in (first, "The test game could not start."):
        return box
    if first == _CHANGED:
        box.setText("The map or Player Spawn changed while Play was preparing.")
        box.setInformativeText(
            "Play stopped to avoid using an outdated map. Reopen the map, check the "
            "latest changes and Player Spawn, then save and try Play again.")
    elif first == _OLD_SPAWNS:
        box.setText("Update the encounter’s spawn rules before playing.")
        box.setInformativeText(
            "Select the Enemy or Boss in the Scene list. Choose “Use spawn settings” "
            "or “Update spawn rules” in its properties. Save the map and try Play again.\n\n"
            "Your saved map is unchanged.")
    elif first in _MESSAGES:
        box.setText("Not enough disk space for Play.")
        box.setInformativeText(
            "Free space on the drive that holds the test files. Play needs room for "
            "the new files plus 2 GiB free. Then choose Play again.\n\n"
            "Your saved map is unchanged.")
    return box


# The dialog runner resolves the factory in its original module.
original.test_start_error_box = test_start_error_box
