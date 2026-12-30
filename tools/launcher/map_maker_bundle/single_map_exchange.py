"""Use the final folder name for a new project made by a single-map import."""
from types import FunctionType

from .base_single_map_exchange import *
from . import base_single_map_exchange as original
from .map_project_storage import update_project


def import_single_map(source, library, filesystem_root, *, name=None, project=None,
                      legacy_root=None, expected_package_sha256=None):
    importer = original.import_single_map
    options = dict(name=name, project=project, legacy_root=legacy_root,
                   expected_package_sha256=expected_package_sha256)
    if project is not None:
        return importer(source, library, filesystem_root, **options)

    # The pinned importer creates a provisional "Imported" project, assigns
    # identities and chooses a free folder only under the publication lock.
    # Update the staged metadata at that point, before the atomic rename.
    staged = None

    def stage(directory, placeholder):
        nonlocal staged
        staged = original.create_project(directory, placeholder)
        return staged

    def choose_folder(destination, requested):
        chosen = original.find_project_directory(destination, requested)
        if staged is None:
            raise ValueError("The new project was not prepared. Import the map again.")
        update_project(staged, name=chosen)
        return chosen

    # Bind the two staging hooks to this call only. Other imports keep their
    # own project identities and the stock validation and allocation sequence.
    scope = dict(importer.__globals__, create_project=stage, find_project_directory=choose_folder)
    run = FunctionType(importer.__code__, scope, importer.__name__, importer.__defaults__, importer.__closure__)
    run.__kwdefaults__ = importer.__kwdefaults__
    return run(source, library, filesystem_root, **options)
