"""
Central application configuration and path resolution for DEEP BLUE.
"""

import os
import sys
from pathlib import Path


APP_NAME = "DEEP BLUE"
APP_SUBTITLE = "AMBIENT SYSTEM MONITOR"
APP_VERSION = "1.0.0"
ORGANIZATION_NAME = "DeepBlueLabs"


def get_base_dir() -> Path:
    """
    Returns the root directory of the application.
    Works both when running from source (python main.py) and when frozen via PyInstaller.
    """
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def get_runtime_dir() -> Path:
    """
    Returns the writable directory next to main.py or the packaged .exe
    for logs and user-editable runtime files.
    """
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


BASE_DIR = get_base_dir()
RUNTIME_DIR = get_runtime_dir()

LIBS_DIR = BASE_DIR / "libs"
ASSETS_DIR = BASE_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"
FONTS_DIR = ASSETS_DIR / "fonts"
LOGS_DIR = RUNTIME_DIR / "logs"

LHM_DLL_PATH = LIBS_DIR / "LibreHardwareMonitorLib.dll"
LOG_FILE_PATH = LOGS_DIR / "deep_blue.log"

# Default window geometry (designlg.md Section 3.1)
DEFAULT_WINDOW_WIDTH = 340
DEFAULT_WINDOW_HEIGHT = 760
MIN_WINDOW_WIDTH = 300
MIN_WINDOW_HEIGHT = 620
WINDOW_CORNER_RADIUS = 24
CARD_CORNER_RADIUS = 18

# Default polling & animation timings (milliseconds)
DEFAULT_POLL_INTERVAL_MS = 1000
SENSOR_POLL_INTERVAL_MS = 1500
GAUGE_ANIMATION_DURATION_MS = 350

# Default temperature thresholds (Celsius)
DEFAULT_TEMP_WARNING_C = 75.0
DEFAULT_TEMP_CRITICAL_C = 88.0