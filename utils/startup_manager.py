"""
Optional Windows user-login startup registration via HKCU Run registry key.
Never modifies Windows startup settings silently.
"""

import sys
import winreg
from pathlib import Path

from config import APP_NAME
from utils.logger import setup_logger

logger = setup_logger("deep_blue.startup")

RUN_KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"


def get_startup_command() -> str:
    """Builds the exact launch command for either pythonw.exe or the frozen .exe."""
    if getattr(sys, "frozen", False):
        return f'"{Path(sys.executable).resolve()}"'

    python_exe = Path(sys.executable).resolve()
    pythonw = python_exe.with_name("pythonw.exe")
    launcher = pythonw if pythonw.exists() else python_exe
    main_script = Path(__file__).resolve().parent.parent / "main.py"
    return f'"{launcher}" "{main_script}"'


def is_startup_enabled() -> bool:
    """Checks whether DEEP BLUE is currently registered in HKCU Run."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_READ) as key:
            val, _ = winreg.QueryValueEx(key, APP_NAME)
            return bool(val)
    except FileNotFoundError:
        return False
    except Exception as exc:
        logger.warning("Could not query Windows startup key: %s", exc)
        return False


def set_startup_enabled(enabled: bool) -> bool:
    """Adds or removes DEEP BLUE from Windows user startup when requested by user."""
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE
        ) as key:
            if enabled:
                cmd = get_startup_command()
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, cmd)
                logger.info("Enabled Windows startup entry: %s", cmd)
            else:
                try:
                    winreg.DeleteValue(key, APP_NAME)
                    logger.info("Removed Windows startup entry.")
                except FileNotFoundError:
                    pass
        return True
    except Exception as exc:
        logger.error("Failed updating Windows startup registration: %s", exc)
        return False