"""
CPU Temperature card with Emerald / Amber / Coral Red thermal states
and honest N/A fallback. Follows designlg.md Section 4.3.
"""

from typing import Optional
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout

from config import DEFAULT_TEMP_CRITICAL_C, DEFAULT_TEMP_WARNING_C
from ui.glass_card import GlassCard
from ui.theme import DeepBluePalette as P
from utils.formatters import format_temperature


class TemperatureWidget(GlassCard):
    """Displays CPU package temperature and sensor source."""

    def __init__(self, parent=None):
        super().__init__(parent, padding_h=14, padding_v=11)
        self._warn_c = DEFAULT_TEMP_WARNING_C
        self._crit_c = DEFAULT_TEMP_CRITICAL_C

        header_row = QHBoxLayout()
        header_row.setContentsMargins(0, 0, 0, 0)

        title = QLabel("CPU TEMPERATURE")
        title.setObjectName("SectionTitle")

        self.state_badge = QLabel("NORMAL")
        self.state_badge.setStyleSheet(
            f"color: {P.EMERALD}; font-size: 9px; font-weight: 700; letter-spacing: 1px;"
        )

        header_row.addWidget(title)
        header_row.addStretch()
        header_row.addWidget(self.state_badge)

        body_row = QHBoxLayout()
        body_row.setContentsMargins(0, 2, 0, 0)

        self.temp_label = QLabel("N/A")
        self.temp_label.setStyleSheet(
            f"color: {P.ICE_WHITE}; font-size: 28px; font-weight: 700;"
        )

        meta_col = QVBoxLayout()
        meta_col.setSpacing(2)
        meta_col.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        self.sensor_label = QLabel("Sensor: Initializing...")
        self.sensor_label.setObjectName("MetricSecondary")
        self.sensor_label.setAlignment(Qt.AlignRight)

        self.source_label = QLabel("Source: Checking")
        self.source_label.setObjectName("MetricMuted")
        self.source_label.setAlignment(Qt.AlignRight)

        meta_col.addWidget(self.sensor_label)
        meta_col.addWidget(self.source_label)

        body_row.addWidget(self.temp_label)
        body_row.addStretch()
        body_row.addLayout(meta_col)

        self.card_layout.addLayout(header_row)
        self.card_layout.addLayout(body_row)

    def set_thresholds(self, warning_c: float, critical_c: float):
        self._warn_c = warning_c
        self._crit_c = critical_c

    def update_reading(
        self,
        temp_celsius: Optional[float],
        sensor_name: str = "Unavailable",
        source: str = "None",
    ):
        self.temp_label.setText(format_temperature(temp_celsius))
        self.sensor_label.setText(sensor_name)
        self.source_label.setText(f"Source: {source}")

        if temp_celsius is None:
            self.temp_label.setStyleSheet(
                f"color: {P.SLATE_BLUE}; font-size: 28px; font-weight: 700;"
            )
            self.state_badge.setText("UNAVAILABLE")
            self.state_badge.setStyleSheet(
                f"color: {P.SLATE_BLUE}; font-size: 9px; font-weight: 700; letter-spacing: 1px;"
            )
            return

        if temp_celsius >= self._crit_c:
            accent = P.CORAL_RED
            badge = "CRITICAL"
        elif temp_celsius >= self._warn_c:
            accent = P.AMBER
            badge = "ELEVATED"
        else:
            accent = P.EMERALD
            badge = "OPTIMAL"

        self.temp_label.setStyleSheet(
            f"color: {accent}; font-size: 28px; font-weight: 700;"
        )
        self.state_badge.setText(badge)
        self.state_badge.setStyleSheet(
            f"color: {accent}; font-size: 9px; font-weight: 700; letter-spacing: 1px;"
        )