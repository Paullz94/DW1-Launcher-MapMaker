"""Use authored loading titles for US expansions during portable Play."""
from dataclasses import replace

from .base_editor_test_content_build import *
from . import base_editor_test_content_build as original
from .editor_loading_titles import editor_title_plan

_make_plan = original._editor_content_plan


def _editor_content_plan(controller, snapshot, room_package, filesystem_root, implementation):
    plan, music = _make_plan(controller, snapshot, room_package, filesystem_root, implementation)
    if room_package.package.manifest.expansion_rooms and "editor_expansion_titles" not in plan.configuration:
        candidate = replace(plan, configuration={**plan.configuration, "editor_expansion_titles": True})
        if editor_title_plan(candidate):
            plan = candidate
    return plan, music


# Planning, cache lookup and compilation must all see the same option.
original._editor_content_plan = _editor_content_plan
_build_editor_content = original._build_editor_content
