"""
CPU utilization, per-core load, and clock frequency monitor.
"""

from typing import List, Optional
import psutil
from utils.logger import setup_logger

logger = setup_logger("deep_blue.cpu_monitor")


class CpuMonitor:
    """Collects processor utilization percentage and clock speed."""

    def __init__(self):
        # Prime psutil internal CPU counters so future calls are non-blocking
        try:
            psutil.cpu_percent(interval=None)
            psutil.cpu_percent(interval=None, percpu=True)
        except Exception as exc:
            logger.warning("Initial CPU counter prime warning: %s", exc)

    def read(self) -> tuple[float, List[float], Optional[float]]:
        """
        Returns (overall_percent, per_core_percent_list, current_freq_mhz).
        """
        overall = 0.0
        per_core: List[float] = []
        current_freq: Optional[float] = None

        try:
            overall = float(psutil.cpu_percent(interval=None))
            per_core = [float(v) for v in psutil.cpu_percent(interval=None, percpu=True)]
        except Exception as exc:
            logger.error("Failed reading CPU utilization: %s", exc)

        try:
            freq = psutil.cpu_freq()
            if freq and freq.current:
                current_freq = float(freq.current)
        except Exception as exc:
            logger.debug("CPU frequency read unavailable: %s", exc)

        return overall, per_core, current_freq