"""
Windows System Tray icon and context menu manager for DEEP BLUE.
Follows designlg.md Section 6.2.
"""

from PySide6.QtCore import QObject, QRectF, Qt, Signal
from PySide6.QtGui import QAction, QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from config import APP_NAME, ICONS_DIR
from ui.theme import DeepBluePalette as P
from utils.logger import setup_logger

logger = setup_logger("deep_blue.tray")


def generate_app_icon() -> QIcon:
    """
    Renders a high-DPI Deep Ocean & Emerald circular icon in memory
    and saves a reusable .ico file under assets/icons/.
    """
    size = 64
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    # Outer Deep Ocean badge
    painter.setBrush(QColor(P.DEEP_OCEAN))
    painter.setPen(QPen(QColor(P.AQUA), 3.0))
    painter.drawEllipse(QRectF(4, 4, size - 8, size - 8))

    # Inner Emerald progress arc
    arc_pen = QPen(QColor(P.EMERALD), 5.5)
    arc_pen.setCapStyle(Qt.RoundCap)
    painter.setPen(arc_pen)
    painter.drawArc(QRectF(13, 13, size - 26, size - 26), 90 * 16, -255 * 16)

    # Center Neon Green core dot
    painter.setBrush(QColor(P.NEON_GREEN))
    painter.setPen(Qt.NoPen)
    painter.drawEllipse(QRectF(26, 26, 12, 12))
    painter.end()

    try:
        ICONS_DIR.mkdir(parents=True, exist_ok=True)
        ico_path = ICONS_DIR / "deep_blue.ico"
        if not ico_path.exists():
            pixmap.save(str(ico_path), "ICO")
    except Exception as exc:
        logger.debug("Could not cache .ico file: %s", exc)

    return QIcon(pixmap)


class TrayManager(QObject):
    """Manages the Windows notification area icon and menu."""

    show_hide_requested = Signal()
    always_on_top_toggled = Signal(bool)
    settings_requested = Signal()
    refresh_requested = Signal()
    exit_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.app_icon = generate_app_icon()
        self.tray_icon = QSystemTrayIcon(self.app_icon, parent)
        self.tray_icon.setToolTip(f"{APP_NAME} — Ambient System Monitor")

        self._build_menu()
        self.tray_icon.activated.connect(self._on_tray_activated)

    def _build_menu(self):
        menu = QMenu()
        menu.setStyleSheet(
            f"""
            QMenu {{
                background-color: {P.MIDNIGHT_BLUE};
                color: {P.ICE_WHITE};
                border: 1px solid {P.GLASS_BORDER};
                border-radius: 8px;
                padding: 6px;
            }}
            QMenu::item {{
                padding: 6px 18px;
                border-radius: 5px;
            }}
            QMenu::item:selected {{
                background-color: {P.BLUE_MIST};
                color: {P.EMERALD};
            }}
            QMenu::separator {{
                height: 1px;
                background: {P.GLASS_BORDER};
                margin: 4px 8px;
            }}
            """
        )

        self.toggle_action = QAction("Show / Hide Widget", menu)
        self.toggle_action.triggered.connect(self.show_hide_requested.emit)

        self.top_action = QAction("Always on Top", menu)
        self.top_action.setCheckable(True)
        self.top_action.setChecked(True)
        self.top_action.triggered.connect(self.always_on_top_toggled.emit)

        self.settings_action = QAction("Settings...", menu)
        self.settings_action.triggered.connect(self.settings_requested.emit)

        self.refresh_action = QAction("Refresh Now", menu)
        self.refresh_action.triggered.connect(self.refresh_requested.emit)

        self.exit_action = QAction("Exit DEEP BLUE", menu)
        self.exit_action.triggered.connect(self.exit_requested.emit)

        menu.addAction(self.toggle_action)
        menu.addAction(self.top_action)
        menu.addSeparator()
        menu.addAction(self.settings_action)
        menu.addAction(self.refresh_action)
        menu.addSeparator()
        menu.addAction(self.exit_action)

        self.tray_icon.setContextMenu(menu)

    def show(self):
        self.tray_icon.show()

    def hide(self):
        self.tray_icon.hide()

    def sync_always_on_top(self, enabled: bool):
        self.top_action.setChecked(enabled)

    def update_tooltip(self, summary: str):
        self.tray_icon.setToolTip(f"{APP_NAME}\n{summary}")

    def notify_minimized_to_tray(self):
        self.tray_icon.showMessage(
            APP_NAME,
            "Monitoring continues in the background. Click the tray icon to restore.",
            QSystemTrayIcon.Information,
            2200,
        )

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason):
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self.show_hide_requested.emit()