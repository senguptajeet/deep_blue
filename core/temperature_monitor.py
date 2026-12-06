"""
CPU thermal telemetry validator.
"""

from typing import Optional
from hardware.sensor_manager import SensorReadings


class TemperatureMonitor:
    """Extracts and validates CPU package/core temperature from SensorReadings."""

    def extract(self, readings: SensorReadings) -> tuple[Optional[float], str, str]:
        """
        Returns (temp_celsius, sensor_name, source).
        Returns (None, 'Unavailable', reason) if no valid thermal sensor exists.
        """
        temp = readings.cpu_temp_c
        if temp is None or not (0.0 < temp < 125.0):
            return None, "Sensor unavailable", readings.source

        return round(temp, 1), readings.cpu_temp_name, readings.source