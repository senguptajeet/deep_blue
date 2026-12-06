"""
Combined Network Throughput & System Uptime card.
Follows designlg.md Sections 4.7 and 4.8.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout

from ui.glass_card import GlassCard
from ui.theme import DeepBluePalette as P
from utils.formatters import format_bytes_per_sec, format_uptime


class NetworkUptimeWidget(GlassCard):
    """Displays live download/upload speed and continuous system uptime."""

    def __init__(self, parent=None):
        super().__init__(parent, padding_h=14, padding_v=10)

        # Network Section
        net_title = QLabel("NETWORK THROUGHPUT")
        net_title.setObjectName("SectionTitle")
        self.card_layout.addWidget(net_title)

        net_row = QHBoxLayout()
        net_row.setContentsMargins(0, 2, 0, 4)
        net_row.setSpacing(12)

        # Download column
        dl_col = QVBoxLayout()
        dl_col.setSpacing(1)
        dl_hdr = QLabel("↓ DOWNLOAD")
        dl_hdr.setStyleSheet(f"color: {P.AQUA}; font-size: 9px; font-weight: 700; letter-spacing: 1px;")
        self.dl_value = QLabel("0.0 KB/s")
        self.dl_value.setStyleSheet(f"color: {P.ICE_WHITE}; font-size: 14px; font-weight: 700;")
        dl_col.addWidget(dl_hdr)
        dl_col.addWidget(self.dl_value)

        # Upload column
        ul_col = QVBoxLayout()
        ul_col.setSpacing(1)
        ul_hdr = QLabel("↑ UPLOAD")
        ul_hdr.setStyleSheet(f"color: {P.EMERALD}; font-size: 9px; font-weight: 700; letter-spacing: 1px;")
        self.ul_value = QLabel("0.0 KB/s")
        self.ul_value.setStyleSheet(f"color: {P.ICE_WHITE}; font-size: 14px; font-weight: 700;")
        ul_col.addWidget(ul_hdr)
        ul_col.addWidget(self.ul_value)

        net_row.addLayout(dl_col, stretch=1)
        net_row.addLayout(ul_col, stretch=1)
        self.card_layout.addLayout(net_row)

        # Uptime & GPU footer row
        uptime_row = QHBoxLayout()
        uptime_row.setContentsMargins(0, 4, 0, 0)

        up_title = QLabel("SYSTEM UPTIME")
        up_title.setObjectName("SectionTitle")

        self.uptime_value = QLabel("00 Days 00 Hours")
        self.uptime_value.setStyleSheet(
            f"color: {P.AQUA}; font-size: 11px; font-weight: 700;"
        )

        uptime_row.addWidget(up_title)
        uptime_row.addStretch()
        uptime_row.addWidget(self.uptime_value)

        self.gpu_label = QLabel("GPU: Intel(R) HD Graphics")
        self.gpu_label.setObjectName("MetricMuted")

        self.card_layout.addLayout(uptime_row)
        self.card_layout.addWidget(self.gpu_label)

    def set_gpu_label(self, gpu_name: str):
        self.gpu_label.setText(f"GPU: {gpu_name}")

    def update_reading(self, down_bps: float, up_bps: float, uptime_seconds: float):
        self.dl_value.setText(format_bytes_per_sec(down_bps))
        self.ul_value.setText(format_bytes_per_sec(up_bps))
        self.uptime_value.setText(format_uptime(uptime_seconds))