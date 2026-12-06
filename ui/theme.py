"""
Centralized DEEP BLUE — Ambient Ocean Glass color palette and typography tokens.
Strictly follows designlg.md Section 2.
"""

from PySide6.QtGui import QColor


class DeepBluePalette:
    # Core Backgrounds
    DEEP_OCEAN = "#071522"
    MIDNIGHT_BLUE = "#0B1E2D"
    OCEAN_GLASS = "#102B3D"
    BLUE_MIST = "#183B4D"

    # Accents
    EMERALD = "#00DFA5"
    NEON_GREEN = "#39FF88"
    AQUA = "#45D6D9"

    # Typography
    ICE_WHITE = "#EAF7F7"
    MIST_GREY = "#9CB4C0"
    SLATE_BLUE = "#66808E"

    # Borders & States
    GLASS_BORDER = "#244354"
    AMBER = "#FFB547"
    CORAL_RED = "#FF5263"

    # Pre-configured QColors with alpha channels for QPainter
    WINDOW_BG_TOP = QColor(7, 21, 34, 240)
    WINDOW_BG_BOTTOM = QColor(11, 30, 45, 244)
    AMBIENT_GLOW = QColor(0, 223, 165, 26)
    CARD_FILL = QColor(16, 43, 61, 184)
    CARD_HOVER_FILL = QColor(24, 59, 77, 198)
    CARD_BORDER = QColor(69, 214, 217, 46)
    CARD_TOP_HIGHLIGHT = QColor(234, 247, 247, 24)
    GAUGE_TRACK = QColor(11, 30, 45, 210)


FONT_FAMILY_PRIMARY = "Segoe UI"
FONT_FAMILY_MONO = "JetBrains Mono, Consolas, Segoe UI"