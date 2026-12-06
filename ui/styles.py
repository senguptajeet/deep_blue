"""
Reusable Qt Style Sheets (QSS) for DEEP BLUE UI controls.
"""

from ui.theme import DeepBluePalette as P


MAIN_STYLESHEET = f"""
QWidget {{
    color: {P.ICE_WHITE};
    font-family: "Segoe UI", "Inter", sans-serif;
    background: transparent;
}}

QLabel#AppTitle {{
    color: {P.ICE_WHITE};
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 2.5px;
}}

QLabel#AppSubtitle {{
    color: {P.MIST_GREY};
    font-size: 9px;
    font-weight: 600;
    letter-spacing: 1.8px;
}}

QLabel#SectionTitle {{
    color: {P.MIST_GREY};
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.5px;
}}

QLabel#MetricPrimary {{
    color: {P.ICE_WHITE};
    font-size: 24px;
    font-weight: 700;
}}

QLabel#MetricSecondary {{
    color: {P.MIST_GREY};
    font-size: 11px;
    font-weight: 500;
}}

QLabel#MetricMuted {{
    color: {P.SLATE_BLUE};
    font-size: 10px;
}}

QPushButton#HeaderControlBtn {{
    background-color: rgba(16, 43, 61, 150);
    color: {P.MIST_GREY};
    border: 1px solid rgba(69, 214, 217, 40);
    border-radius: 8px;
    font-size: 12px;
    font-weight: 600;
    padding: 2px 6px;
}}

QPushButton#HeaderControlBtn:hover {{
    background-color: rgba(24, 59, 77, 210);
    color: {P.EMERALD};
    border-color: {P.EMERALD};
}}

QPushButton#HeaderCloseBtn {{
    background-color: rgba(16, 43, 61, 150);
    color: {P.MIST_GREY};
    border: 1px solid rgba(69, 214, 217, 40);
    border-radius: 8px;
    font-size: 12px;
    font-weight: 600;
    padding: 2px 6px;
}}

QPushButton#HeaderCloseBtn:hover {{
    background-color: rgba(255, 82, 99, 60);
    color: {P.CORAL_RED};
    border-color: {P.CORAL_RED};
}}

QPushButton#FooterActionBtn {{
    background-color: rgba(16, 43, 61, 180);
    color: {P.ICE_WHITE};
    border: 1px solid rgba(69, 214, 217, 45);
    border-radius: 10px;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
    padding: 7px 10px;
}}

QPushButton#FooterActionBtn:hover {{
    background-color: rgba(24, 59, 77, 220);
    border-color: {P.EMERALD};
    color: {P.NEON_GREEN};
}}

QPushButton#FooterActionBtn:checked {{
    background-color: rgba(0, 223, 165, 38);
    border-color: {P.EMERALD};
    color: {P.EMERALD};
}}

QScrollArea {{
    border: none;
    background: transparent;
}}

QScrollBar:vertical {{
    background: transparent;
    width: 4px;
    margin: 4px 0px;
}}

QScrollBar::handle:vertical {{
    background: rgba(69, 214, 217, 70);
    border-radius: 2px;
    min-height: 24px;
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
"""