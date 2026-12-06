"""
Prominent digital desk clock card with live local time, date, and status indicator.
Follows designlg.md Section 4.2.
"""

from datetime import datetime
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout

from ui.glass_card import GlassCard
from ui.theme import DeepBluePalette as P


class ClockWidget(GlassCard):
    """Digital desk clock and system monitoring status banner."""

    def __init__(self, parent=None):
        super().__init__(parent, padding_h=14, padding_v=14)
        self._use_24h = True
        self._show_seconds = True
        self._pulse_high = True

        # Row 1: Main Time Display (HH:MM + Emerald :SS)
        time_row = QHBoxLayout()
        time_row.setContentsMargins(0, 0, 0, 0)
        time_row.setSpacing(2)
        time_row.addStretch()

        self.hm_label = QLabel("00:00")
        self.hm_label.setStyleSheet(
            f"color: {P.ICE_WHITE}; font-size: 36px; font-weight: 700; letter-spacing: 1.5px;"
        )

        self.sec_label = QLabel(":00")
        self.sec_label.setStyleSheet(
            f"color: {P.EMERALD}; font-size: 22px; font-weight: 600; padding-top: 8px;"
        )

        self.ampm_label = QLabel("")
        self.ampm_label.setStyleSheet(
            f"color: {P.AQUA}; font-size: 11px; font-weight: 700; padding-left: 4px; padding-top: 12px;"
        )
        self.ampm_label.hide()

        time_row.addWidget(self.hm_label)
        time_row.addWidget(self.sec_label)
        time_row.addWidget(self.ampm_label)
        time_row.addStretch()

        # Row 2: Weekday & Date
        self.date_label = QLabel("SUNDAY, 06 DEC 2026")
        self.date_label.setAlignment(Qt.AlignCenter)
        self.date_label.setStyleSheet(
            f"color: {P.AQUA}; font-size: 10px; font-weight: 700; letter-spacing: 1.8px;"
        )

        # Row 3: Live Monitoring Status Pill
        status_row = QHBoxLayout()
        status_row.setContentsMargins(0, 4, 0, 0)
        status_row.setSpacing(6)
        status_row.addStretch()

        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet(f"color: {P.EMERALD}; font-size: 9px;")

        self.status_text = QLabel("SYSTEM STATUS: MONITORING")
        self.status_text.setStyleSheet(
            f"color: {P.MIST_GREY}; font-size: 9px; font-weight: 700; letter-spacing: 1.3px;"
        )

        status_row.addWidget(self.status_dot)
        status_row.addWidget(self.status_text)
        status_row.addStretch()

        self.card_layout.addLayout(time_row)
        self.card_layout.addWidget(self.date_label)
        self.card_layout.addLayout(status_row)

        # Independent 1-second local clock timer
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.refresh_clock)
        self._timer.start(1000)
        self.refresh_clock()

    def set_format(self, use_24h: bool, show_seconds: bool):
        self._use_24h = use_24h
        self._show_seconds = show_seconds
        self.sec_label.setVisible(show_seconds)
        self.ampm_label.setVisible(not use_24h)
        self.refresh_clock()

    def set_status(self, text: str, active: bool = True):
        self.status_text.setText(f"SYSTEM STATUS: {text.upper()}")
        color = P.EMERALD if active else P.AMBER
        self.status_dot.setStyleSheet(f"color: {color}; font-size: 9px;")

    def refresh_clock(self):
        now = datetime.now()
        if self._use_24h:
            self.hm_label.setText(now.strftime("%H:%M"))
            self.ampm_label.hide()
        else:
            self.hm_label.setText(now.strftime("%I:%M"))
            self.ampm_label.setText(now.strftime("%p"))
            self.ampm_label.show()

        if self._show_seconds:
            self.sec_label.setText(now.strftime(":%S"))

        self.date_label.setText(now.strftime("%A, %d %b %Y").upper())

        # Gentle breathing pulse on the emerald status dot
        self._pulse_high = not self._pulse_high
        dot_color = P.NEON_GREEN if self._pulse_high else P.EMERALD
        self.status_dot.setStyleSheet(f"color: {dot_color}; font-size: 9px;")