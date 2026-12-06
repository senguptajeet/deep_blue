"""
Background Qt worker that polls SystemMonitor on a dedicated QThread
and emits immutable SystemSnapshot objects via Qt Signals.
"""

from PySide6.QtCore import QObject, QThread, QTimer, Signal, Slot

from config import DEFAULT_POLL_INTERVAL_MS
from core.models import StaticHardwareInfo, SystemSnapshot
from core.system_monitor import SystemMonitor
from utils.logger import setup_logger

logger = setup_logger("deep_blue.worker")


class MonitoringWorker(QObject):
    """
    Runs inside a dedicated QThread so hardware polling never blocks
    GUI rendering or gauge animations.
    """

    snapshot_ready = Signal(object)       # Emits SystemSnapshot
    status_changed = Signal(str, bool)    # Emits (status_text, is_healthy)
    finished = Signal()

    def __init__(self, static_info: StaticHardwareInfo, interval_ms: int = DEFAULT_POLL_INTERVAL_MS):
        super().__init__()
        self._static_info = static_info
        self._interval_ms = max(250, int(interval_ms))
        self._monitor: SystemMonitor | None = None
        self._timer: QTimer | None = None
        self._running = False

    @Slot()
    def start_monitoring(self):
        """Initializes SystemMonitor and QTimer inside the worker thread."""
        if self._running:
            return

        logger.info("Starting background monitoring worker (interval=%d ms)...", self._interval_ms)
        self._monitor = SystemMonitor(self._static_info)
        self._running = True

        if self._monitor.sensor_manager.is_active:
            self.status_changed.emit("MONITORING", True)
        else:
            self.status_changed.emit("MONITORING (LIMITED)", False)

        self._timer = QTimer(self)
        self._timer.setInterval(self._interval_ms)
        self._timer.timeout.connect(self.poll_now)
        self._timer.start()

        # Perform an immediate initial poll so UI populates without waiting 1s
        self.poll_now()

    @Slot()
    def poll_now(self):
        """Collects a single telemetry snapshot and emits it to the UI."""
        if not self._running or self._monitor is None:
            return
        try:
            snapshot: SystemSnapshot = self._monitor.collect_snapshot()
            self.snapshot_ready.emit(snapshot)
        except Exception as exc:
            logger.error("Background poll cycle error: %s", exc)
            self.status_changed.emit("SENSOR ERROR", False)

    @Slot(int)
    def set_interval(self, interval_ms: int):
        """Updates the polling frequency safely at runtime."""
        self._interval_ms = max(250, int(interval_ms))
        if self._timer is not None:
            self._timer.setInterval(self._interval_ms)
            logger.info("Updated worker polling interval to %d ms", self._interval_ms)

    @Slot()
    def stop_monitoring(self):
        """Stops the timer, closes hardware handles, and exits the worker QThread loop."""
        if not self._running:
            self.finished.emit()
            QThread.currentThread().quit()
            return

        logger.info("Stopping background monitoring worker...")
        self._running = False

        if self._timer is not None:
            self._timer.stop()
            self._timer.deleteLater()
            self._timer = None

        if self._monitor is not None:
            self._monitor.shutdown()
            self._monitor = None

        self.finished.emit()
        QThread.currentThread().quit()