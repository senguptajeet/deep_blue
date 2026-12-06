"""
Main frameless translucent sidebar window for DEEP BLUE — Ambient Ocean Glass.
Supports right-edge slide-in/out drawer animation and multi-edge stretching.
"""

from PySide6.QtCore import QEasingCurve, QPoint, QPropertyAnimation, QRect, Qt, Signal
from PySide6.QtGui import QColor, QGuiApplication, QLinearGradient, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizeGrip,
    QVBoxLayout,
    QWidget,
)

from config import (
    APP_NAME,
    APP_SUBTITLE,
    DEFAULT_WINDOW_HEIGHT,
    DEFAULT_WINDOW_WIDTH,
    MIN_WINDOW_HEIGHT,
    MIN_WINDOW_WIDTH,
    WINDOW_CORNER_RADIUS,
)
from core.models import StaticHardwareInfo, SystemSnapshot
from ui.clock_widget import ClockWidget
from ui.cpu_widget import CpuWidget
from ui.network_widget import NetworkUptimeWidget
from ui.power_widget import PowerWidget
from ui.ram_widget import RamWidget
from ui.styles import MAIN_STYLESHEET
from ui.temperature_widget import TemperatureWidget
from ui.theme import DeepBluePalette as P

RESIZE_MARGIN = 8


class MainWindow(QWidget):
    """Frameless vertical desktop sidebar widget with slide drawer & edge stretching."""

    settings_requested = Signal()
    refresh_requested = Signal()
    hide_to_tray_requested = Signal()
    slide_collapse_requested = Signal()
    always_on_top_toggled = Signal(bool)
    geometry_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._drag_offset: QPoint | None = None
        self._resize_edges: str = ""
        self._resize_start_pos: QPoint | None = None
        self._resize_start_geom: QRect | None = None

        self._saved_pos: QPoint | None = None
        self._always_on_top = True
        self._taskbar_friendly = True
        self._transparency_enabled = True
        self._is_sliding_out = False

        self.setWindowTitle(f"{APP_NAME} — {APP_SUBTITLE}")
        self.resize(DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT)
        self.setMinimumSize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)
        self.setMouseTracking(True)

        self._apply_window_flags()
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setStyleSheet(MAIN_STYLESHEET)

        # Slide animation controller
        self._slide_anim = QPropertyAnimation(self, b"pos", self)
        self._slide_anim.setDuration(320)
        self._slide_anim.setEasingCurve(QEasingCurve.OutCubic)
        self._slide_anim.finished.connect(self._on_slide_finished)

        self._build_ui()
        self.dock_to_right_edge()

    def _apply_window_flags(self):
        was_visible = self.isVisible()
        current_pos = self.pos() if was_visible else self._saved_pos

        flags = Qt.FramelessWindowHint
        if self._always_on_top:
            flags |= Qt.WindowStaysOnTopHint
        if self._taskbar_friendly:
            flags |= Qt.Tool

        self.setWindowFlags(flags)
        if was_visible:
            self.show()
            if current_pos is not None:
                self.move(current_pos)

    def _build_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(14, 14, 14, 10)
        root_layout.setSpacing(10)

        # --- 1. HEADER SECTION ---
        header_row = QHBoxLayout()
        header_row.setContentsMargins(4, 2, 4, 2)
        header_row.setSpacing(6)

        title_col = QVBoxLayout()
        title_col.setSpacing(1)

        title_lbl = QLabel(APP_NAME)
        title_lbl.setObjectName("AppTitle")

        sub_lbl = QLabel(APP_SUBTITLE)
        sub_lbl.setObjectName("AppSubtitle")

        title_col.addWidget(title_lbl)
        title_col.addWidget(sub_lbl)

        self.slide_btn = QPushButton("▶")
        self.slide_btn.setObjectName("HeaderControlBtn")
        self.slide_btn.setFixedSize(26, 26)
        self.slide_btn.setCursor(Qt.PointingHandCursor)
        self.slide_btn.setToolTip("Slide back to right edge")
        self.slide_btn.clicked.connect(self.slide_collapse_requested.emit)

        self.close_btn = QPushButton("×")
        self.close_btn.setObjectName("HeaderCloseBtn")
        self.close_btn.setFixedSize(26, 26)
        self.close_btn.setCursor(Qt.PointingHandCursor)
        self.close_btn.setToolTip("Hide to System Tray")
        self.close_btn.clicked.connect(self.hide_to_tray_requested.emit)

        header_row.addLayout(title_col)
        header_row.addStretch()
        header_row.addWidget(self.slide_btn)
        header_row.addWidget(self.close_btn)
        root_layout.addLayout(header_row)

        # --- 2. SCROLLABLE MONITORING CARDS ---
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setMouseTracking(True)

        cards_container = QWidget()
        cards_container.setMouseTracking(True)
        cards_layout = QVBoxLayout(cards_container)
        cards_layout.setContentsMargins(0, 0, 2, 0)
        cards_layout.setSpacing(9)

        self.clock_card = ClockWidget()
        self.temp_card = TemperatureWidget()
        self.cpu_card = CpuWidget()
        self.ram_card = RamWidget()
        self.power_card = PowerWidget()
        self.network_card = NetworkUptimeWidget()

        cards_layout.addWidget(self.clock_card)
        cards_layout.addWidget(self.temp_card)
        cards_layout.addWidget(self.cpu_card)
        cards_layout.addWidget(self.ram_card)
        cards_layout.addWidget(self.power_card)
        cards_layout.addWidget(self.network_card)
        cards_layout.addStretch()

        scroll.setWidget(cards_container)
        root_layout.addWidget(scroll, stretch=1)

        # --- 3. FOOTER ACTION CONTROLS & RESIZE GRIP ---
        footer_row = QHBoxLayout()
        footer_row.setContentsMargins(2, 2, 0, 0)
        footer_row.setSpacing(8)

        self.settings_btn = QPushButton("SETTINGS")
        self.settings_btn.setObjectName("FooterActionBtn")
        self.settings_btn.setCursor(Qt.PointingHandCursor)
        self.settings_btn.clicked.connect(self.settings_requested.emit)

        self.pin_btn = QPushButton("PINNED")
        self.pin_btn.setObjectName("FooterActionBtn")
        self.pin_btn.setCheckable(True)
        self.pin_btn.setChecked(True)
        self.pin_btn.setCursor(Qt.PointingHandCursor)
        self.pin_btn.clicked.connect(self._on_pin_clicked)

        self.hide_btn = QPushButton("SLIDE HIDE")
        self.hide_btn.setObjectName("FooterActionBtn")
        self.hide_btn.setCursor(Qt.PointingHandCursor)
        self.hide_btn.clicked.connect(self.slide_collapse_requested.emit)

        size_grip = QSizeGrip(self)
        size_grip.setFixedSize(12, 12)
        size_grip.setToolTip("Drag any border or corner to stretch")

        footer_row.addWidget(self.settings_btn, stretch=1)
        footer_row.addWidget(self.pin_btn, stretch=1)
        footer_row.addWidget(self.hide_btn, stretch=1)
        footer_row.addWidget(size_grip, alignment=Qt.AlignBottom | Qt.AlignRight)
        root_layout.addLayout(footer_row)

    def get_right_dock_point(self) -> QPoint:
        """Computes the target docked coordinates flush near the right edge."""
        screen = QGuiApplication.primaryScreen()
        if not screen:
            return QPoint(100, 100)
        avail = screen.availableGeometry()
        x = avail.right() - self.width() - 10
        if self._saved_pos is not None:
            y = max(avail.top() + 8, min(self._saved_pos.y(), avail.bottom() - self.height() - 8))
        else:
            y = avail.top() + max(16, (avail.height() - self.height()) // 2)
        return QPoint(x, y)

    def dock_to_right_edge(self):
        """Positions the widget cleanly on the right side of the primary work area."""
        screen = QGuiApplication.primaryScreen()
        if not screen:
            return
        avail = screen.availableGeometry()
        target_height = min(DEFAULT_WINDOW_HEIGHT, avail.height() - 32)
        self.resize(DEFAULT_WINDOW_WIDTH, target_height)
        target = self.get_right_dock_point()
        self.move(target)
        self._saved_pos = target

    def slide_in_from_right(self):
        """Smoothly slides the sidebar in from the right edge of the screen."""
        screen = QGuiApplication.primaryScreen()
        if not screen:
            self.show()
            return
        avail = screen.availableGeometry()
        target_pos = self.get_right_dock_point()
        start_pos = QPoint(avail.right() + 12, target_pos.y())

        self._slide_anim.stop()
        self._is_sliding_out = False
        self.move(start_pos)
        self.show()
        self.raise_()
        self.activateWindow()

        self._slide_anim.setStartValue(start_pos)
        self._slide_anim.setEndValue(target_pos)
        self._slide_anim.start()

    def slide_out_to_right(self, on_finished_callback=None):
        """Smoothly slides the sidebar off-screen to the right and hides it."""
        screen = QGuiApplication.primaryScreen()
        if not screen or not self.isVisible():
            self.hide()
            if on_finished_callback:
                on_finished_callback()
            return

        self._saved_pos = self.pos()
        avail = screen.availableGeometry()
        end_pos = QPoint(avail.right() + 16, self.y())

        self._slide_anim.stop()
        self._is_sliding_out = True
        self._slide_out_callback = on_finished_callback
        self._slide_anim.setStartValue(self.pos())
        self._slide_anim.setEndValue(end_pos)
        self._slide_anim.start()

    def _on_slide_finished(self):
        if self._is_sliding_out:
            self._is_sliding_out = False
            self.hide()
            cb = getattr(self, "_slide_out_callback", None)
            self._slide_out_callback = None
            if cb:
                cb()
        else:
            self._saved_pos = self.pos()
            self.geometry_changed.emit()

    def ensure_within_screen(self):
        """Prevents the window from restoring off-screen after monitor changes."""
        screen = QGuiApplication.screenAt(self.frameGeometry().center()) or QGuiApplication.primaryScreen()
        if not screen:
            return
        avail = screen.availableGeometry()
        x = max(avail.left(), min(self.x(), avail.right() - self.width()))
        y = max(avail.top(), min(self.y(), avail.bottom() - self.height()))
        self.move(x, y)

    def hide_preserving_position(self):
        """Hides the sidebar while preserving its screen coordinates."""
        self._saved_pos = self.pos()
        self.hide()

    def restore_from_tray(self):
        """Restores the sidebar with a smooth slide-in from the right edge."""
        self.slide_in_from_right()

    def _on_pin_clicked(self, checked: bool):
        self.set_always_on_top(checked)
        self.always_on_top_toggled.emit(checked)

    def set_always_on_top(self, enabled: bool):
        self._always_on_top = enabled
        self.pin_btn.setChecked(enabled)
        self.pin_btn.setText("PINNED" if enabled else "PIN")
        self._apply_window_flags()

    def set_taskbar_friendly(self, enabled: bool):
        self._taskbar_friendly = enabled
        self._apply_window_flags()

    def set_transparency_enabled(self, enabled: bool):
        self._transparency_enabled = enabled
        self.update()

    def set_animations_enabled(self, enabled: bool):
        self.cpu_card.gauge.set_animations_enabled(enabled)
        self.ram_card.gauge.set_animations_enabled(enabled)

    def apply_static_hardware(self, info: StaticHardwareInfo):
        self.cpu_card.set_static_info(
            info.cpu_model, info.physical_cores, info.logical_processors
        )
        self.ram_card.set_ram_speed(info.ram_speed)
        self.network_card.set_gpu_label(info.gpu_model)

    def apply_snapshot(self, snap: SystemSnapshot):
        """Updates all cards cleanly from an immutable SystemSnapshot."""
        self.temp_card.update_reading(
            snap.cpu.temp_celsius,
            snap.cpu.temp_sensor_name,
            snap.cpu.temp_source,
        )
        self.cpu_card.update_reading(
            snap.cpu.utilization_percent,
            snap.cpu.current_freq_mhz,
        )
        self.ram_card.update_reading(
            snap.memory.utilization_percent,
            snap.memory.used_gb,
            snap.memory.available_gb,
            snap.memory.total_gb,
        )
        self.power_card.update_reading(
            snap.cpu.power_watts,
            snap.cpu.power_source,
        )
        self.network_card.update_reading(
            snap.network.download_bytes_per_sec,
            snap.network.upload_bytes_per_sec,
            snap.uptime_seconds,
        )

    def closeEvent(self, event):
        event.ignore()
        self.slide_collapse_requested.emit()

    # --- Multi-Edge Stretching & Frameless Dragging ---
    def _detect_resize_edges(self, local_pos: QPoint) -> str:
        edges = ""
        if local_pos.x() <= RESIZE_MARGIN:
            edges += "L"
        elif local_pos.x() >= self.width() - RESIZE_MARGIN:
            edges += "R"

        if local_pos.y() <= RESIZE_MARGIN:
            edges += "T"
        elif local_pos.y() >= self.height() - RESIZE_MARGIN:
            edges += "B"
        return edges

    def _update_cursor_for_edges(self, edges: str):
        if edges in ("LT", "RB"):
            self.setCursor(Qt.SizeFDiagCursor)
        elif edges in ("RT", "LB"):
            self.setCursor(Qt.SizeBDiagCursor)
        elif edges in ("L", "R"):
            self.setCursor(Qt.SizeHorCursor)
        elif edges in ("T", "B"):
            self.setCursor(Qt.SizeVerCursor)
        else:
            self.unsetCursor()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            local_pos = event.position().toPoint()
            edges = self._detect_resize_edges(local_pos)
            if edges:
                self._resize_edges = edges
                self._resize_start_pos = event.globalPosition().toPoint()
                self._resize_start_geom = self.geometry()
            else:
                self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        global_pt = event.globalPosition().toPoint()

        if self._resize_edges and self._resize_start_pos and self._resize_start_geom:
            delta = global_pt - self._resize_start_pos
            geom = QRect(self._resize_start_geom)

            if "L" in self._resize_edges:
                new_left = min(geom.right() - MIN_WINDOW_WIDTH, geom.left() + delta.x())
                geom.setLeft(new_left)
            if "R" in self._resize_edges:
                new_right = max(geom.left() + MIN_WINDOW_WIDTH, geom.right() + delta.x())
                geom.setRight(new_right)
            if "T" in self._resize_edges:
                new_top = min(geom.bottom() - MIN_WINDOW_HEIGHT, geom.top() + delta.y())
                geom.setTop(new_top)
            if "B" in self._resize_edges:
                new_bottom = max(geom.top() + MIN_WINDOW_HEIGHT, geom.bottom() + delta.y())
                geom.setBottom(new_bottom)

            self.setGeometry(geom)
            self._saved_pos = self.pos()
            event.accept()
            return

        if self._drag_offset is not None and (event.buttons() & Qt.LeftButton):
            self.move(global_pt - self._drag_offset)
            self._saved_pos = self.pos()
            event.accept()
            return

        # Update hover cursor near borders
        edges = self._detect_resize_edges(event.position().toPoint())
        self._update_cursor_for_edges(edges)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._resize_edges or self._drag_offset is not None:
            self._resize_edges = ""
            self._resize_start_pos = None
            self._resize_start_geom = None
            self._drag_offset = None
            self.unsetCursor()
            self.geometry_changed.emit()
        super().mouseReleaseEvent(event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.geometry_changed.emit()

    # --- Deep Ocean Liquid Glass Canvas Painting ---
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = self.rect().adjusted(1, 1, -1, -1)

        if self._transparency_enabled:
            top_color = P.WINDOW_BG_TOP
            bottom_color = P.WINDOW_BG_BOTTOM
        else:
            top_color = QColor(7, 21, 34, 255)
            bottom_color = QColor(11, 30, 45, 255)

        bg_grad = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        bg_grad.setColorAt(0.0, top_color)
        bg_grad.setColorAt(1.0, bottom_color)
        painter.setBrush(bg_grad)
        painter.setPen(QPen(QColor(P.GLASS_BORDER), 1.5))
        painter.drawRoundedRect(rect, WINDOW_CORNER_RADIUS, WINDOW_CORNER_RADIUS)

        glow = QRadialGradient(rect.center().x(), rect.top() + 90, rect.width() * 0.75)
        glow.setColorAt(0.0, P.AMBIENT_GLOW)
        glow.setColorAt(1.0, QColor(0, 223, 165, 0))
        painter.setBrush(glow)
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(rect, WINDOW_CORNER_RADIUS, WINDOW_CORNER_RADIUS)