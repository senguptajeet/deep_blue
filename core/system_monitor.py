"""
Unified system monitoring coordinator combining CPU, RAM, Thermal, Power,
GPU, Network, and Uptime collectors into an immutable SystemSnapshot.
"""

import time
import psutil

from core.cpu_monitor import CpuMonitor
from core.gpu_monitor import GpuMonitor
from core.memory_monitor import MemoryMonitor
from core.models import CpuTelemetry, StaticHardwareInfo, SystemSnapshot
from core.network_monitor import NetworkMonitor
from core.power_monitor import PowerMonitor
from core.temperature_monitor import TemperatureMonitor
from hardware.sensor_manager import SensorManager
from utils.logger import setup_logger

logger = setup_logger("deep_blue.system_monitor")


class SystemMonitor:
    """High-level facade polled by the background worker thread."""

    def __init__(self, static_info: StaticHardwareInfo):
        self.static_info = static_info
        self.sensor_manager = SensorManager()
        self.cpu_monitor = CpuMonitor()
        self.memory_monitor = MemoryMonitor()
        self.temp_monitor = TemperatureMonitor()
        self.power_monitor = PowerMonitor()
        self.gpu_monitor = GpuMonitor(static_info.gpu_model)
        self.network_monitor = NetworkMonitor()
        self._boot_time = psutil.boot_time()

    def collect_snapshot(self) -> SystemSnapshot:
        """Polls all subsystems safely and returns a complete SystemSnapshot."""
        raw_sensors = self.sensor_manager.poll()

        cpu_pct, per_core, freq_mhz = self.cpu_monitor.read()
        temp_c, temp_name, temp_src = self.temp_monitor.extract(raw_sensors)
        power_w, power_src = self.power_monitor.extract(raw_sensors)

        cpu_telemetry = CpuTelemetry(
            utilization_percent=cpu_pct,
            per_core_percent=per_core,
            current_freq_mhz=freq_mhz,
            temp_celsius=temp_c,
            temp_sensor_name=temp_name,
            temp_source=temp_src,
            power_watts=power_w,
            power_source=power_src,
        )

        mem_telemetry = self.memory_monitor.read()
        gpu_telemetry = self.gpu_monitor.read(raw_sensors)
        net_telemetry = self.network_monitor.read()
        uptime_sec = max(0.0, time.time() - self._boot_time)

        return SystemSnapshot(
            cpu=cpu_telemetry,
            memory=mem_telemetry,
            gpu=gpu_telemetry,
            network=net_telemetry,
            uptime_seconds=uptime_sec,
            lhm_active=raw_sensors.active,
        )

    def shutdown(self):
        """Releases all hardware and driver handles cleanly."""
        self.gpu_monitor.shutdown()
        self.sensor_manager.shutdown()