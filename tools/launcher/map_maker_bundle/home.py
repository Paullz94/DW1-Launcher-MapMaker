"""Use the shipped home page's actions, task ownership and recent-map model."""
from .base_home import *
from . import base_home


def build_home(page, *, recent_store=None):
    L["max_content_width"] = 1080
    result = base_home.build_home(page, recent_store=recent_store)
    page.home_content.layout().setContentsMargins(26, 42, 26, 24)
    page.setStyleSheet(page.styleSheet() + """
        QFrame#home_card {background:#192530; border:1px solid #2a3845; border-radius:6px;}
        QFrame#home_card QLabel {background:transparent;}
        QLabel#home_heading {font-size:28px; font-weight:600;}
        QLabel#home_card_title {font-size:17px; font-weight:600;}
        QLabel#muted {color:#adbdcc;}
        QFrame#home_card QPushButton {background:#253643; border:1px solid #3a505e;
            color:#e4edf3; border-radius:4px; padding:6px 14px;}
        QFrame#home_card QPushButton:hover {background:#304957; border-color:#6bcab5;}
        QFrame#home_card QPushButton:disabled {background:#202d38; color:#93a6b6; border-color:#2e414e;}
    """)
    for label in page.home_content.findChildren(QLabel):
        replacement = {'Your worlds':'Map Maker', 'Vanilla Maps':'Original maps',
                       'Expansion':'Custom maps', 'Recent Maps':'Recent maps',
                       'Recently opened maps will appear here.':'No recent maps.',
                       'Open and edit original game maps.':'Browse rooms from your disc.',
                       'Create and edit custom expansion rooms.':'Create a room or continue an expansion.'}.get(label.text())
        if replacement:
            label.setText(replacement)
    for card, icon in ((page.vanilla_card, 'map'), (page.expansion_card, 'cube')):
        card.layout().setContentsMargins(22, 20, 22, 20)
        card.layout().setSpacing(12)
        card.button.setIcon(editor_icon(icon, '#76d9c1'))
        card.button.setIconSize(QSize(18, 18))
        card.button.setCursor(Qt.CursorShape.PointingHandCursor)
        card.button.setMinimumHeight(38)
        card.button.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
    page.recent_panel.setStyleSheet('QFrame#home_card {background:transparent; border:0; border-top:1px solid #31404c; border-radius:0;}')
    page.recent_panel.layout().setContentsMargins(0, 20, 0, 0)
    page.vanilla_button.setText('Browse maps')
    page.open_button.setText('Open expansions')
    page.connect_game_button.setText('Game files…')
    page.connect_game_button.show()
    return result
