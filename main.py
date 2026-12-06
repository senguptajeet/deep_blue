"""
DEEP BLUE — Ambient Ocean Glass System Monitor
Application entry point with right-edge slide-out drawer and stretchable sidebar.
"""

import sys
from PySide6.QtCore import QMetaObject, Qt, QThread
from PySide6.QtWidgets import QApplication

from config import APP_NAME, APP_VERSION, ORGANIZATION_NAME
from core.models import SystemSnapshot
from hardware.hardware_detector import detect_static_hardware
from ui.edge_handle import EdgeSlideHandle
from ui.main_window import MainWindow
from ui.settings_window import SettingsWindow
from ui.tray_manager import TrayManager
from utils.formatters import format_temperature
from utils.logger import setup_logger
from utils.settings_manager import AppSettings, SettingsManager
from workers.monitoring_worker import MonitoringWorker

logger = setup_logger("deep_blue.main")


class DeepBlueController:
    """Coordinates MainWindow, EdgeSlideHandle, SettingsWindow, TrayManager, and Worker."""

    def __init__(self, app: QApplication):
        self.app = app
        self._first_hide_notified = False
        self._is_shutting_down = False

        self.settings_manager = SettingsManager()
        self.settings: AppSettings = self.settings_manager.load()
        self.static_info = detect_static_hardware()

        # System Tray, Main Window & Right-Edge Arrow Handle
        self.tray = TrayManager()
        self.app.setWindowIcon(self.tray.app_icon)

        self.window = MainWindow()
        self.window.setWindowIcon(self.tray.app_icon)
        self.window.apply_static_hardware(self.static_info)

        self.edge_handle = EdgeSlideHandle()

        # Background Worker Thread
        self.worker_thread = QThread()
        self.worker = MonitoringWorker(
            self.static_info, interval_ms=self.settings.poll_interval_ms
        )
        self.worker.moveToThread(self.worker_thread)

        # Apply persisted settings to UI before showing
        self._apply_settings_to_ui(self.settings)

        # Worker -> UI Signals
        self.worker_thread.started.connect(self.worker.start_monitoring)
        self.worker.snapshot_ready.connect(self._on_snapshot_ready)
        self.worker.status_changed.connect(self.window.clock_card.set_status)
        self.worker.finished.connect(self.worker_thread.quit)

        # Window <-> Edge Handle <-> Controller Signals
        self.edge_handle.expand_requested.connect(self.slide_open_sidebar)
        self.window.slide_collapse_requested.connect(self.slide_close_sidebar)
        self.window.settings_requested.connect(self.open_settings)
        self.window.hide_to_tray_requested.connect(self.hide_to_tray)
        self.window.always_on_top_toggled.connect(self._on_quick_pin_toggled)
        self.window.refresh_requested.connect(self.worker.poll_now)
        self.window.geometry_changed.connect(self._persist_window_geometry)

        # Tray <-> Controller Signals
        self.tray.show_hide_requested.connect(self.toggle_window_visibility)
        self.tray.always_on_top_toggled.connect(self._on_quick_pin_toggled)
        self.tray.settings_requested.connect(self.open_settings)
        self.tray.refresh_requested.connect(self.worker.poll_now)
        self.tray.exit_requested.connect(self.shutdown_and_exit)

    def _apply_settings_to_ui(self, s: AppSettings):
        self.window.clock_card.set_format(s.use_24h_clock, s.show_seconds)
        self.window.temp_card.set_thresholds(s.temp_warning_c, s.temp_critical_c)
        self.window.setWindowOpacity(s.widget_opacity)
        self.window.set_transparency_enabled(s.transparency_enabled)
        self.window.set_always_on_top(s.always_on_top)
        self.window.set_taskbar_friendly(s.taskbar_friendly)
        self.window.set_animations_enabled(s.animations_enabled)
        self.tray.sync_always_on_top(s.always_on_top)

        if s.window_size is not None:
            self.window.resize(s.window_size)
        if s.window_pos is not None:
            self.window._saved_pos = s.window_pos
            self.window.move(s.window_pos)
            self.window.ensure_within_screen()
        else:
            self.window.dock_to_right_edge()

    def start(self):
        """Starts background monitoring with the sidebar tucked at the right edge."""
        logger.info("Launching %s v%s (docked hidden with right-edge arrow)", APP_NAME, APP_VERSION)
        self.tray.show()
        self.worker_thread.start()

        # Start hidden on the right edge with only the arrow tab visible
        self.window.hide()
        self.edge_handle.dock_to_right_edge()
        self.edge_handle.show()

    def slide_open_sidebar(self):
        """Hides the right-edge arrow tab and slides the sidebar into view."""
        self.edge_handle.hide()
        self.window.slide_in_from_right()

    def slide_close_sidebar(self):
        """Slides the sidebar out to the right edge and reveals the arrow tab."""
        self._persist_window_geometry()
        self.window.slide_out_to_right(on_finished_callback=self._show_edge_handle_aligned)

    def _show_edge_handle_aligned(self):
        aligned_y = self.window.y() + (self.window.height() - self.edge_handle.height()) // 2
        self.edge_handle.dock_to_right_edge(custom_y=aligned_y)
        self.edge_handle.show()

    def open_settings(self):
        self.settings.window_pos = self.window.pos()
        self.settings.window_size = self.window.size()

        dialog = SettingsWindow(self.settings, self.static_info, parent=self.window)
        dialog.settings_applied.connect(self._on_settings_saved)
        dialog.reset_position_requested.connect(self._on_reset_position)
        dialog.exec()

    def _on_settings_saved(self, updated: AppSettings):
        self.settings = updated
        self.settings_manager.save(updated)
        self._apply_settings_to_ui(updated)
        self.worker.set_interval(updated.poll_interval_ms)
        logger.info("Applied and persisted updated user settings.")

    def _on_reset_position(self):
        self.window.dock_to_right_edge()
        self._persist_window_geometry()

    def _on_quick_pin_toggled(self, enabled: bool):
        self.settings.always_on_top = enabled
        self.window.set_always_on_top(enabled)
        self.tray.sync_always_on_top(enabled)
        self.settings_manager.save(self.settings)

    def _persist_window_geometry(self):
        if self.window.isVisible() and not self.window._is_sliding_out:
            self.settings.window_pos = self.window.pos()
            self.settings.window_size = self.window.size()
            self.settings_manager.save_geometry(self.window.pos(), self.window.size())

    def _on_snapshot_ready(self, snap: SystemSnapshot):
        self.window.apply_snapshot(snap)
        temp_str = format_temperature(snap.cpu.temp_celsius)
        self.tray.update_tooltip(
            f"CPU: {snap.cpu.utilization_percent:.0f}% ({temp_str}) | RAM: {snap.memory.utilization_percent:.0f}%"
        )

    def hide_to_tray(self):
        self._persist_window_geometry()
        self.window.hide_preserving_position()
        self._show_edge_handle_aligned()
        if not self._first_hide_notified:
            self.tray.notify_minimized_to_tray()
            self._first_hide_notified = True

    def toggle_window_visibility(self):
        if self.window.isVisible():
            self.slide_close_sidebar()
        else:
            self.slide_open_sidebar()

    def shutdown_and_exit(self):
        if self._is_shutting_down:
            return
        self._is_shutting_down = True
        logger.info("Shutting down DEEP BLUE...")

        self._persist_window_geometry()
        self.edge_handle.hide()
        self.tray.hide()
        if self.worker_thread.isRunning():
            QMetaObject.invokeMethod(
                self.worker, "stop_monitoring", Qt.BlockingQueuedConnection
            )
            self.worker_thread.wait(2000)

        self.window.hide()
        self.app.quit()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(ORGANIZATION_NAME)
    app.setQuitOnLastWindowClosed(False)

    controller = DeepBlueController(app)
    app.aboutToQuit.connect(controller.shutdown_and_exit)
    controller.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()