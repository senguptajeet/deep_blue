"""
CPU package power telemetry validator.
Never estimates wattage from CPU utilization.
"""

from typing import Optional
from hardware.sensor_manager import SensorReadings


class PowerMonitor:
    """Extracts and validates CPU package wattage from SensorReadings."""

    def extract(self, readings: SensorReadings) -> tuple[Optional[float], str]:
        """
        Returns (power_watts, source).
        Returns (None, 'None') when hardware power telemetry is unavailable.
        """
        watts = readings.cpu_power_w
        if watts is None or not (0.0 <= watts < 500.0):
            return None, "None"

        return round(watts, 1), readings.source