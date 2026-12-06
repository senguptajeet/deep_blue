"""
Real-time network download/upload rate calculator.
"""

import time
import psutil
from core.models import NetworkTelemetry
from utils.logger import setup_logger

logger = setup_logger("deep_blue.network_monitor")


class NetworkMonitor:
    """Calculates live download and upload speeds in bytes per second."""

    def __init__(self):
        self._last_time = time.monotonic()
        self._last_recv = 0
        self._last_sent = 0
        try:
            counters = psutil.net_io_counters()
            if counters:
                self._last_recv = counters.bytes_recv
                self._last_sent = counters.bytes_sent
        except Exception as exc:
            logger.warning("Initial network counter read failed: %s", exc)

    def read(self) -> NetworkTelemetry:
        try:
            now = time.monotonic()
            counters = psutil.net_io_counters()
            if not counters:
                return NetworkTelemetry()

            elapsed = max(0.05, now - self._last_time)
            dl_bps = max(0.0, (counters.bytes_recv - self._last_recv) / elapsed)
            ul_bps = max(0.0, (counters.bytes_sent - self._last_sent) / elapsed)

            self._last_time = now
            self._last_recv = counters.bytes_recv
            self._last_sent = counters.bytes_sent

            return NetworkTelemetry(
                download_bytes_per_sec=dl_bps,
                upload_bytes_per_sec=ul_bps,
            )
        except Exception as exc:
            logger.error("Network throughput read error: %s", exc)
            return NetworkTelemetry()