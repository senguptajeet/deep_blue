"""
System RAM utilization and capacity monitor.
"""

import psutil
from core.models import MemoryTelemetry
from utils.logger import setup_logger

logger = setup_logger("deep_blue.memory_monitor")

BYTES_PER_GB = 1024 ** 3


class MemoryMonitor:
    """Collects live virtual memory statistics via psutil."""

    def read(self) -> MemoryTelemetry:
        try:
            vm = psutil.virtual_memory()
            return MemoryTelemetry(
                utilization_percent=float(vm.percent),
                used_gb=vm.used / BYTES_PER_GB,
                available_gb=vm.available / BYTES_PER_GB,
                total_gb=vm.total / BYTES_PER_GB,
            )
        except Exception as exc:
            logger.error("Failed reading RAM telemetry: %s", exc)
            return MemoryTelemetry()