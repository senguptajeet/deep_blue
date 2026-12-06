"""
Frameless Deep Ocean Liquid Glass Settings dialog for DEEP BLUE.
Follows designlg.md Section 6.4.
"""

from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
)

from config import WINDOW_CORNER_RADIUS
from core.models import StaticHardwareInfo
from ui.glass_card import GlassCard
from ui.theme import DeepBluePalette as P
from utils.settings_manager import AppSettings


class SettingsWindow(QDialog):
    """Floating preferences dialog styled in DEEP BLUE Ocean Glass."""

    settings_applied = Signal(object)     # Emits updated AppSettings
    reset_position_requested = Signal()

    def __init__(self, current_settings: AppSettings, static_info: StaticHardwareInfo, parent=None):
        super().__init__(parent)
        self._settings = current_settings
        self._static_info = static_info
        self._drag_offset: QPoint | None = None

        self.setWindowTitle("DEEP BLUE — Settings")
        self.setFixedWidth(360)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self._apply_dialog_styles()
        self._build_ui()
        self._populate_from_settings(current_settings)

    def _apply_dialog_styles(self):
        self.setStyleSheet(
            f"""
            QDialog {{
                color: {P.ICE_WHITE};
                font-family: "Segoe UI", sans-serif;
            }}
            QLabel {{
                color: {P.ICE_WHITE};
                font-size: 11px;
            }}
            QLabel#DialogTitle {{
                color: {P.ICE_WHITE};
                font-size: 14px;
                font-weight: 700;
                letter-spacing: 2px;
            }}
            QLabel#GroupHeader {{
                color: {P.AQUA};
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 1.4px;
            }}
            QCheckBox {{
                color: {P.ICE_WHITE};
                font-size: 11px;
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 15px;
                height: 15px;
                border-radius: 4px;
                border: 1px solid {P.GLASS_BORDER};
                background-color: {P.MIDNIGHT_BLUE};
            }}
            QCheckBox::indicator:checked {{
                background-color: {P.EMERALD};
                border-color: {P.NEON_GREEN};
            }}
            QComboBox, QDoubleSpinBox {{
                background-color: {P.MIDNIGHT_BLUE};
                color: {P.ICE_WHITE};
                border: 1px solid {P.GLASS_BORDER};
                border-radius: 6px;
                padding: 4px 8px;
                font-size: 11px;
            }}
            QComboBox:hover, QDoubleSpinBox:hover {{
                border-color: {P.EMERALD};
            }}
            QComboBox QAbstractItemView {{
                background-color: {P.MIDNIGHT_BLUE};
                color: {P.ICE_WHITE};
                selection-background-color: {P.BLUE_MIST};
                selection-color: {P.EMERALD};
            }}
            QSlider::groove:horizontal {{
                height: 5px;
                background: {P.MIDNIGHT_BLUE};
                border-radius: 2px;
            }}
            QSlider::handle:horizontal {{
                background: {P.EMERALD};
                width: 14px;
                height: 14px;
                margin: -5px 0;
                border-radius: 7px;
            }}
            QPushButton#ActionBtn {{
                background-color: rgba(16, 43, 61, 210);
                color: {P.ICE_WHITE};
                border: 1px solid {P.GLASS_BORDER};
                border-radius: 8px;
                font-size: 11px;
                font-weight: 700;
                padding: 7px 14px;
            }}
            QPushButton#ActionBtn:hover {{
                border-color: {P.EMERALD};
                color: {P.NEON_GREEN};
            }}
            QPushButton#PrimaryBtn {{
                background-color: rgba(0, 223, 165, 45);
                color: {P.NEON_GREEN};
                border: 1px solid {P.EMERALD};
                border-radius: 8px;
                font-size: 11px;
                font-weight: 700;
                padding: 7px 14px;
            }}
            QPushButton#PrimaryBtn:hover {{
                background-color: rgba(0, 223, 165, 75);
            }}
            """
        )

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("DEEP BLUE SETTINGS")
        title.setObjectName("DialogTitle")

        close_btn = QPushButton("×")
        close_btn.setObjectName("ActionBtn")
        close_btn.setFixedSize(28, 28)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self.reject)

        hdr.addWidget(title)
        hdr.addStretch()
        hdr.addWidget(close_btn)
        root.addLayout(hdr)

        # Card 1: Clock & Polling
        clock_card = GlassCard(padding_h=12, padding_v=10)
        c_lbl = QLabel("CLOCK & TELEMETRY")
        c_lbl.setObjectName("GroupHeader")
        clock_card.card_layout.addWidget(c_lbl)

        self.chk_24h = QCheckBox("Use 24-Hour Clock Format")
        self.chk_seconds = QCheckBox("Display Seconds on Clock")
        self.chk_animations = QCheckBox("Enable Smooth Gauge Animations")

        form1 = QFormLayout()
        form1.setSpacing(8)
        self.combo_interval = QComboBox()
        self.combo_interval.addItem("0.5 Seconds (Fast)", 500)
        self.combo_interval.addItem("1.0 Second (Default)", 1000)
        self.combo_interval.addItem("1.5 Seconds (Balanced)", 1500)
        self.combo_interval.addItem("2.0 Seconds (Eco)", 2000)
        form1.addRow("Refresh Interval:", self.combo_interval)

        clock_card.card_layout.addWidget(self.chk_24h)
        clock_card.card_layout.addWidget(self.chk_seconds)
        clock_card.card_layout.addWidget(self.chk_animations)
        clock_card.card_layout.addLayout(form1)
        root.addWidget(clock_card)

        # Card 2: Thermal Thresholds
        therm_card = GlassCard(padding_h=12, padding_v=10)
        t_lbl = QLabel("THERMAL ALERT THRESHOLDS")
        t_lbl.setObjectName("GroupHeader")
        therm_card.card_layout.addWidget(t_lbl)

        form2 = QFormLayout()
        form2.setSpacing(8)
        self.spin_warn = QDoubleSpinBox()
        self.spin_warn.setRange(45.0, 95.0)
        self.spin_warn.setSuffix(" °C")
        self.spin_warn.setSingleStep(1.0)

        self.spin_crit = QDoubleSpinBox()
        self.spin_crit.setRange(60.0, 105.0)
        self.spin_crit.setSuffix(" °C")
        self.spin_crit.setSingleStep(1.0)

        form2.addRow("Warning (Amber):", self.spin_warn)
        form2.addRow("Critical (Coral Red):", self.spin_crit)
        therm_card.card_layout.addLayout(form2)
        root.addWidget(therm_card)

        # Card 3: Appearance & Windows Integration
        win_card = GlassCard(padding_h=12, padding_v=10)
        w_lbl = QLabel("WINDOW & WINDOWS INTEGRATION")
        w_lbl.setObjectName("GroupHeader")
        win_card.card_layout.addWidget(w_lbl)

        opacity_row = QHBoxLayout()
        opacity_lbl = QLabel("Window Opacity:")
        self.opacity_val_lbl = QLabel("96%")
        self.opacity_val_lbl.setStyleSheet(f"color: {P.EMERALD}; font-weight: 700;")
        self.slider_opacity = QSlider(Qt.Horizontal)
        self.slider_opacity.setRange(65, 100)
        self.slider_opacity.valueChanged.connect(
            lambda v: self.opacity_val_lbl.setText(f"{v}%")
        )
        opacity_row.addWidget(opacity_lbl)
        opacity_row.addWidget(self.slider_opacity, stretch=1)
        opacity_row.addWidget(self.opacity_val_lbl)
        win_card.card_layout.addLayout(opacity_row)

        self.chk_transparency = QCheckBox("Enable Liquid Glass Translucency")
        self.chk_top = QCheckBox("Always on Top")
        self.chk_taskbar = QCheckBox("Taskbar-Friendly Mode (Tray Only)")
        self.chk_startup = QCheckBox("Start DEEP BLUE with Windows")

        win_card.card_layout.addWidget(self.chk_transparency)
        win_card.card_layout.addWidget(self.chk_top)
        win_card.card_layout.addWidget(self.chk_taskbar)
        win_card.card_layout.addWidget(self.chk_startup)
        root.addWidget(win_card)

        # Card 4: Detected Hardware Summary
        hw_card = GlassCard(padding_h=12, padding_v=8)
        hw_lbl = QLabel("SYSTEM SPECIFICATION")
        hw_lbl.setObjectName("GroupHeader")
        hw_details = QLabel(
            f"CPU: {self._static_info.cpu_model}\n"
            f"RAM: {self._static_info.total_ram_gb:.2f} GB ({self._static_info.ram_speed})\n"
            f"GPU: {self._static_info.gpu_model} | {self._static_info.os_name}"
        )
        hw_details.setStyleSheet(f"color: {P.MIST_GREY}; font-size: 10px;")
        hw_details.setWordWrap(True)
        hw_card.card_layout.addWidget(hw_lbl)
        hw_card.card_layout.addWidget(hw_details)
        root.addWidget(hw_card)

        # Bottom Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        reset_pos_btn = QPushButton("Dock Right")
        reset_pos_btn.setObjectName("ActionBtn")
        reset_pos_btn.setCursor(Qt.PointingHandCursor)
        reset_pos_btn.clicked.connect(self.reset_position_requested.emit)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("ActionBtn")
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Save & Apply")
        save_btn.setObjectName("PrimaryBtn")
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self._on_save_clicked)

        btn_row.addWidget(reset_pos_btn)
        btn_row.addStretch()
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(save_btn)
        root.addLayout(btn_row)

    def _populate_from_settings(self, s: AppSettings):
        self.chk_24h.setChecked(s.use_24h_clock)
        self.chk_seconds.setChecked(s.show_seconds)
        self.chk_animations.setChecked(s.animations_enabled)

        idx = self.combo_interval.findData(s.poll_interval_ms)
        self.combo_interval.setCurrentIndex(idx if idx >= 0 else 1)

        self.spin_warn.setValue(s.temp_warning_c)
        self.spin_crit.setValue(max(s.temp_warning_c + 5.0, s.temp_critical_c))

        pct = int(round(s.widget_opacity * 100))
        self.slider_opacity.setValue(pct)
        self.opacity_val_lbl.setText(f"{pct}%")

        self.chk_transparency.setChecked(s.transparency_enabled)
        self.chk_top.setChecked(s.always_on_top)
        self.chk_taskbar.setChecked(s.taskbar_friendly)
        self.chk_startup.setChecked(s.start_with_windows)

    def _on_save_clicked(self):
        warn_val = float(self.spin_warn.value())
        crit_val = max(warn_val + 5.0, float(self.spin_crit.value()))

        updated = AppSettings(
            use_24h_clock=self.chk_24h.isChecked(),
            show_seconds=self.chk_seconds.isChecked(),
            poll_interval_ms=int(self.combo_interval.currentData()),
            widget_opacity=self.slider_opacity.value() / 100.0,
            transparency_enabled=self.chk_transparency.isChecked(),
            always_on_top=self.chk_top.isChecked(),
            taskbar_friendly=self.chk_taskbar.isChecked(),
            animations_enabled=self.chk_animations.isChecked(),
            temp_warning_c=warn_val,
            temp_critical_c=crit_val,
            start_with_windows=self.chk_startup.isChecked(),
            window_pos=self._settings.window_pos,
            window_size=self._settings.window_size,
        )
        self.settings_applied.emit(updated)
        self.accept()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._drag_offset is not None and (event.buttons() & Qt.LeftButton):
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_offset = None
        super().mouseReleaseEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect().adjusted(1, 1, -1, -1)

        grad = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        grad.setColorAt(0.0, QColor(7, 21, 34, 248))
        grad.setColorAt(1.0, QColor(11, 30, 45, 250))
        painter.setBrush(grad)
        painter.setPen(QPen(QColor(P.EMERALD), 1.2))
        painter.drawRoundedRect(rect, WINDOW_CORNER_RADIUS, WINDOW_CORNER_RADIUS)