"""
RAM Usage card featuring an Aqua/Emerald animated circular gauge
and GB breakdown. Follows designlg.md Section 4.5.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout

from ui.circular_gauge import CircularGauge
from ui.glass_card import GlassCard
from ui.theme import DeepBluePalette as P


class RamWidget(GlassCard):
    """Animated circular RAM gauge + memory allocation details."""

    def __init__(self, parent=None):
        super().__init__(parent, padding_h=14, padding_v=11)

        header_row = QHBoxLayout()
        header_row.setContentsMargins(0, 0, 0, 0)

        title = QLabel("RAM USAGE")
        title.setObjectName("SectionTitle")

        self.speed_label = QLabel("")
        self.speed_label.setObjectName("MetricMuted")

        header_row.addWidget(title)
        header_row.addStretch()
        header_row.addWidget(self.speed_label)
        self.card_layout.addLayout(header_row)

        content_row = QHBoxLayout()
        content_row.setContentsMargins(0, 2, 0, 0)
        content_row.setSpacing(14)

        self.gauge = CircularGauge(
            diameter=96,
            stroke_width=8,
            accent_start=P.AQUA,
            accent_end=P.EMERALD,
            subtitle="RAM",
        )

        details_col = QVBoxLayout()
        details_col.setSpacing(4)
        details_col.setAlignment(Qt.AlignVCenter)

        self.used_label = QLabel("0.0 / 0.0 GB")
        self.used_label.setStyleSheet(
            f"color: {P.ICE_WHITE}; font-size: 16px; font-weight: 700;"
        )

        self.avail_label = QLabel("0.0 GB Available")
        self.avail_label.setStyleSheet(
            f"color: {P.AQUA}; font-size: 11px; font-weight: 600;"
        )

        self.total_label = QLabel("Installed Memory")
        self.total_label.setObjectName("MetricMuted")

        details_col.addWidget(self.used_label)
        details_col.addWidget(self.avail_label)
        details_col.addWidget(self.total_label)

        content_row.addWidget(self.gauge)
        content_row.addLayout(details_col, stretch=1)
        self.card_layout.addLayout(content_row)

    def set_ram_speed(self, speed_text: str):
        if speed_text and speed_text != "N/A":
            self.speed_label.setText(speed_text)

    def update_reading(self, percent: float, used_gb: float, available_gb: float, total_gb: float):
        self.gauge.set_value(percent)
        self.used_label.setText(f"{used_gb:.1f} / {total_gb:.1f} GB")
        self.avail_label.setText(f"{available_gb:.1f} GB Available")
        self.total_label.setText(f"{total_gb:.2f} GB Total Physical")