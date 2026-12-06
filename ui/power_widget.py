"""
CPU Power consumption card with honest telemetry fallback.
Follows designlg.md Section 4.6.
"""

from typing import Optional
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel

from ui.glass_card import GlassCard
from ui.theme import DeepBluePalette as P
from utils.formatters import format_power_watts


class PowerWidget(GlassCard):
    """Displays CPU package power in Watts."""

    def __init__(self, parent=None):
        super().__init__(parent, padding_h=14, padding_v=10)

        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)

        title = QLabel("CPU POWER")
        title.setObjectName("SectionTitle")

        self.power_label = QLabel("N/A")
        self.power_label.setStyleSheet(
            f"color: {P.NEON_GREEN}; font-size: 18px; font-weight: 700;"
        )

        row.addWidget(title)
        row.addStretch()
        row.addWidget(self.power_label)

        self.source_label = QLabel("Source: Checking sensor...")
        self.source_label.setObjectName("MetricMuted")

        self.card_layout.addLayout(row)
        self.card_layout.addWidget(self.source_label)

    def update_reading(self, watts: Optional[float], source: str = "None"):
        if watts is None:
            self.power_label.setText("N/A")
            self.power_label.setStyleSheet(
                f"color: {P.SLATE_BLUE}; font-size: 16px; font-weight: 700;"
            )
            self.source_label.setText("Power telemetry unavailable")
            return

        self.power_label.setText(format_power_watts(watts))
        self.power_label.setStyleSheet(
            f"color: {P.NEON_GREEN}; font-size: 18px; font-weight: 700;"
        )
        self.source_label.setText(f"Source: {source}")