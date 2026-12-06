"""
Persistent application preferences backed by PySide6 QSettings.
Follows designlg.md Section 6.4.
"""

from dataclasses import dataclass
from PySide6.QtCore import QPoint, QSettings, QSize

from config import (
    APP_NAME,
    DEFAULT_POLL_INTERVAL_MS,
    DEFAULT_TEMP_CRITICAL_C,
    DEFAULT_TEMP_WARNING_C,
    DEFAULT_WINDOW_HEIGHT,
    DEFAULT_WINDOW_WIDTH,
    ORGANIZATION_NAME,
)
from utils.startup_manager import is_startup_enabled, set_startup_enabled


@dataclass
class AppSettings:
    """Typed configuration state for DEEP BLUE."""
    use_24h_clock: bool = True
    show_seconds: bool = True
    poll_interval_ms: int = DEFAULT_POLL_INTERVAL_MS
    widget_opacity: float = 0.96
    transparency_enabled: bool = True
    always_on_top: bool = True
    taskbar_friendly: bool = True
    animations_enabled: bool = True
    temp_warning_c: float = DEFAULT_TEMP_WARNING_C
    temp_critical_c: float = DEFAULT_TEMP_CRITICAL_C
    start_with_windows: bool = False
    window_pos: QPoint | None = None
    window_size: QSize = QSize(DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT)


class SettingsManager:
    """Loads and persists AppSettings cleanly via QSettings."""

    def __init__(self):
        self._store = QSettings(ORGANIZATION_NAME, APP_NAME)

    def load(self) -> AppSettings:
        """Reads saved preferences from QSettings with safe typed defaults."""
        pos_val = self._store.value("window/pos", None)
        saved_pos = pos_val if isinstance(pos_val, QPoint) else None

        size_val = self._store.value("window/size", None)
        saved_size = (
            size_val
            if isinstance(size_val, QSize)
            else QSize(DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT)
        )

        return AppSettings(
            use_24h_clock=self._to_bool(self._store.value("clock/use_24h", True), True),
            show_seconds=self._to_bool(self._store.value("clock/show_seconds", True), True),
            poll_interval_ms=int(self._store.value("monitor/interval_ms", DEFAULT_POLL_INTERVAL_MS)),
            widget_opacity=float(self._store.value("ui/opacity", 0.96)),
            transparency_enabled=self._to_bool(self._store.value("ui/transparency", True), True),
            always_on_top=self._to_bool(self._store.value("window/always_on_top", True), True),
            taskbar_friendly=self._to_bool(self._store.value("window/taskbar_friendly", True), True),
            animations_enabled=self._to_bool(self._store.value("ui/animations", True), True),
            temp_warning_c=float(self._store.value("thermal/warning_c", DEFAULT_TEMP_WARNING_C)),
            temp_critical_c=float(self._store.value("thermal/critical_c", DEFAULT_TEMP_CRITICAL_C)),
            start_with_windows=is_startup_enabled(),
            window_pos=saved_pos,
            window_size=saved_size,
        )

    def save(self, settings: AppSettings):
        """Persists all preferences to QSettings and updates Windows startup if changed."""
        self._store.setValue("clock/use_24h", settings.use_24h_clock)
        self._store.setValue("clock/show_seconds", settings.show_seconds)
        self._store.setValue("monitor/interval_ms", int(settings.poll_interval_ms))
        self._store.setValue("ui/opacity", float(settings.widget_opacity))
        self._store.setValue("ui/transparency", settings.transparency_enabled)
        self._store.setValue("window/always_on_top", settings.always_on_top)
        self._store.setValue("window/taskbar_friendly", settings.taskbar_friendly)
        self._store.setValue("ui/animations", settings.animations_enabled)
        self._store.setValue("thermal/warning_c", float(settings.temp_warning_c))
        self._store.setValue("thermal/critical_c", float(settings.temp_critical_c))

        if settings.window_pos is not None:
            self._store.setValue("window/pos", settings.window_pos)
        if settings.window_size is not None:
            self._store.setValue("window/size", settings.window_size)

        self._store.sync()
        set_startup_enabled(settings.start_with_windows)

    def save_geometry(self, pos: QPoint, size: QSize):
        """Lightweight geometry-only persistence on drag or resize."""
        self._store.setValue("window/pos", pos)
        self._store.setValue("window/size", size)
        self._store.sync()

    @staticmethod
    def _to_bool(val, default: bool) -> bool:
        if isinstance(val, bool):
            return val
        if isinstance(val, str):
            return val.strip().lower() in ("true", "1", "yes")
        if isinstance(val, int):
            return val != 0
        return default