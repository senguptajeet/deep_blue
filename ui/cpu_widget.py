"""
CPU Performance card featuring the animated circular utilization gauge
and live clock frequency readout. Follows designlg.md Section 4.4.
"""

from typing import Optional
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout

from ui.circular_gauge import CircularGauge
from ui.glass_card import GlassCard
from ui.theme import DeepBluePalette as P
from utils.formatters import format_frequency_ghz


class CpuWidget(GlassCard):
    """Animated circular CPU load gauge + clock frequency card."""

    def __init__(self, parent=None):
        super().__init__(parent, padding_h=14, padding_v=11)

        title = QLabel("CPU PERFORMANCE")
        title.setObjectName("SectionTitle")
        self.card_layout.addWidget(title)

        content_row = QHBoxLayout()
        content_row.setContentsMargins(0, 2, 0, 0)
        content_row.setSpacing(14)

        self.gauge = CircularGauge(
            diameter=96,
            stroke_width=8,
            accent_start=P.EMERALD,
            accent_end=P.NEON_GREEN,
            subtitle="CPU",
        )

        details_col = QVBoxLayout()
        details_col.setSpacing(4)
        details_col.setAlignment(Qt.AlignVCenter)

        self.freq_title = QLabel("CLOCK FREQUENCY")
        self.freq_title.setObjectName("MetricMuted")

        self.freq_value = QLabel("0.00 GHz")
        self.freq_value.setStyleSheet(
            f"color: {P.ICE_WHITE}; font-size: 18px; font-weight: 700;"
        )

        self.cores_label = QLabel("2 Cores / 4 Threads")
        self.cores_label.setObjectName("MetricSecondary")

        self.model_label = QLabel("Intel Core Processor")
        self.model_label.setObjectName("MetricMuted")
        self.model_label.setWordWrap(True)

        details_col.addWidget(self.freq_title)
        details_col.addWidget(self.freq_value)
        details_col.addWidget(self.cores_label)
        details_col.addWidget(self.model_label)

        content_row.addWidget(self.gauge)
        content_row.addLayout(details_col, stretch=1)
        self.card_layout.addLayout(content_row)

    def set_static_info(self, model_name: str, physical: int, logical: int):
        short_name = model_name.replace("(R)", "").replace("(TM)", "").replace("CPU ", "").strip()
        self.model_label.setText(short_name)
        self.cores_label.setText(f"{physical} Cores / {logical} Threads")

    def update_reading(self, percent: float, freq_mhz: Optional[float]):
        self.gauge.set_value(percent)
        self.freq_value.setText(format_frequency_ghz(freq_mhz))