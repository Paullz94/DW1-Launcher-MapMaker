"""Address form rows by their outer widgets, including grouped inspector actions."""
from .base_vanilla_asset_comparison import *
from . import base_vanilla_asset_comparison as original


class _PropertyRows:
    def __init__(self, form):
        self.form = form

    def setRowVisible(self, widget, visible):
        container = self.form.parentWidget()
        while widget.parentWidget() is not None and widget.parentWidget() is not container:
            widget = widget.parentWidget()
        self.form.setRowVisible(widget, visible)

    def __getattr__(self, name):
        return getattr(self.form, name)


class VanillaAssetComparison(original.VanillaAssetComparison):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.properties_form = _PropertyRows(self.properties_form)
