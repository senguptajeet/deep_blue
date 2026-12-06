"""
Thread-safe hardware sensor bridge supporting direct LibreHardwareMonitorLib.dll
via pythonnet (clr) with automatic fallback to WMI namespaces.
"""

import ctypes
import threading
from dataclasses import dataclass
from typing import Dict, List, Optional

from config import LHM_DLL_PATH
from utils.logger import setup_logger

logger = setup_logger("deep_blue.sensor_manager")


@dataclass
class SensorReadings:
    """Raw hardware sensor snapshot from LibreHardwareMonitor."""
    cpu_temp_c: Optional[float] = None
    cpu_temp_name: str = "Unavailable"
    cpu_core_temps: List[str] = None
    cpu_power_w: Optional[float] = None
    gpu_temp_c: Optional[float] = None
    gpu_power_w: Optional[float] = None
    source: str = "None"
    active: bool = False

    def __post_init__(self):
        if self.cpu_core_temps is None:
            self.cpu_core_temps = []


def is_running_as_admin() -> bool:
    """Returns True if the current Windows process has Administrator privileges."""
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


class SensorManager:
    """
    Manages lifecycle and polling of LibreHardwareMonitor sensors.
    Designed to be initialized once and polled safely from a background worker.
    """

    def __init__(self):
        self._lock = threading.Lock()
        self._computer = None
        self._hardware_type = None
        self._sensor_type = None
        self._mode = "none"  # "dll", "wmi", or "none"
        self._wmi_namespace: Optional[str] = None
        self._status_note = "Not initialized"
        self._initialize()

    @property
    def is_active(self) -> bool:
        return self._mode in ("dll", "wmi")

    @property
    def status_note(self) -> str:
        return self._status_note

    def _initialize(self):
        if self._try_init_direct_dll():
            return
        if self._try_init_wmi_fallback():
            return
        if not is_running_as_admin():
            self._status_note = "Run as Admin for thermal/power sensors"
        else:
            self._status_note = "No active ring-0 sensor interface"
        logger.warning("SensorManager running in fallback mode: %s", self._status_note)

    def _try_init_direct_dll(self) -> bool:
        if not LHM_DLL_PATH.is_file():
            logger.info("LibreHardwareMonitorLib.dll not found at %s", LHM_DLL_PATH)
            return False

        try:
            import clr
            clr.AddReference(str(LHM_DLL_PATH))
            from LibreHardwareMonitor.Hardware import Computer, HardwareType, SensorType

            computer = Computer()
            computer.IsCpuEnabled = True
            computer.IsGpuEnabled = True
            computer.IsMotherboardEnabled = False
            computer.Open()

            # Test whether at least one readable CPU sensor is exposed
            found_sensor = False
            for hw in computer.Hardware:
                hw.Update()
                if hw.HardwareType == HardwareType.Cpu:
                    for s in hw.Sensors:
                        if s.Value is not None and s.SensorType in (
                            SensorType.Temperature,
                            SensorType.Power,
                        ):
                            found_sensor = True
                            break

            if not found_sensor:
                computer.Close()
                logger.info("LHM DLL loaded, but 0 CPU sensors readable (Admin required).")
                return False

            self._computer = computer
            self._hardware_type = HardwareType
            self._sensor_type = SensorType
            self._mode = "dll"
            self._status_note = "LibreHardwareMonitorLib.dll"
            logger.info("Initialized direct LibreHardwareMonitorLib.dll bridge.")
            return True

        except Exception as exc:
            logger.warning("Direct LHM DLL initialization skipped: %s", exc)
            return False

    def _try_init_wmi_fallback(self) -> bool:
        try:
            import wmi
            for ns in ("root\\LibreHardwareMonitor", "root\\OpenHardwareMonitor"):
                try:
                    client = wmi.WMI(namespace=ns)
                    sensors = client.Sensor()
                    if sensors:
                        self._mode = "wmi"
                        self._wmi_namespace = ns
                        self._status_note = ns
                        logger.info("Connected to WMI sensor namespace: %s", ns)
                        return True
                except Exception:
                    continue
        except ImportError:
            pass
        return False

    def poll(self) -> SensorReadings:
        """Polls the active hardware interface and returns a clean SensorReadings object."""
        with self._lock:
            if self._mode == "dll":
                return self._poll_dll()
            if self._mode == "wmi":
                return self._poll_wmi()
            return SensorReadings(source=self._status_note, active=False)

    def _poll_dll(self) -> SensorReadings:
        readings = SensorReadings(source="LibreHardwareMonitor", active=True)
        core_temps: List[str] = []
        fallback_core_val: Optional[float] = None
        fallback_core_name = "CPU Core"

        try:
            for hw in self._computer.Hardware:
                hw.Update()
                for sub in hw.SubHardware:
                    sub.Update()

                for node in [hw] + list(hw.SubHardware):
                    for sensor in node.Sensors:
                        if sensor.Value is None:
                            continue
                        val = float(sensor.Value)
                        name = str(sensor.Name)
                        name_low = name.lower()

                        if node.HardwareType == self._hardware_type.Cpu:
                            if sensor.SensorType == self._sensor_type.Temperature:
                                if "package" in name_low or "tctl" in name_low or "tdie" in name_low:
                                    readings.cpu_temp_c = val
                                    readings.cpu_temp_name = name
                                elif "core #" in name_low and "distance" not in name_low:
                                    core_temps.append(f"{name}: {val:.0f}°C")
                                    if fallback_core_val is None:
                                        fallback_core_val = val
                                        fallback_core_name = name

                            elif sensor.SensorType == self._sensor_type.Power:
                                if "package" in name_low:
                                    readings.cpu_power_w = val
                                elif readings.cpu_power_w is None and "cores" in name_low:
                                    readings.cpu_power_w = val

                        elif node.HardwareType in (
                            self._hardware_type.GpuNvidia,
                            self._hardware_type.GpuAmd,
                            self._hardware_type.GpuIntel,
                        ):
                            if sensor.SensorType == self._sensor_type.Temperature and "core" in name_low:
                                readings.gpu_temp_c = val
                            elif sensor.SensorType == self._sensor_type.Power and readings.gpu_power_w is None:
                                readings.gpu_power_w = val

            readings.cpu_core_temps = core_temps
            if readings.cpu_temp_c is None and fallback_core_val is not None:
                readings.cpu_temp_c = fallback_core_val
                readings.cpu_temp_name = fallback_core_name

        except Exception as exc:
            logger.error("Error polling LHM DLL: %s", exc)
            readings.active = False
            readings.source = "Sensor read error"

        return readings

    def _poll_wmi(self) -> SensorReadings:
        readings = SensorReadings(source=self._wmi_namespace or "WMI", active=True)
        try:
            import wmi
            client = wmi.WMI(namespace=self._wmi_namespace)
            for s in client.Sensor():
                val = getattr(s, "Value", None)
                if val is None:
                    continue
                stype = getattr(s, "SensorType", "")
                name = str(getattr(s, "Name", ""))
                parent = str(getattr(s, "Parent", "")).lower()
                name_low = name.lower()

                if stype == "Temperature" and "cpu" in parent:
                    if "package" in name_low or "tctl" in name_low:
                        readings.cpu_temp_c = float(val)
                        readings.cpu_temp_name = name
                    elif "core #" in name_low and readings.cpu_temp_c is None:
                        readings.cpu_temp_c = float(val)
                        readings.cpu_temp_name = name

                elif stype == "Power" and "cpu" in parent and "package" in name_low:
                    readings.cpu_power_w = float(val)
        except Exception as exc:
            logger.error("Error polling WMI sensors: %s", exc)
            readings.active = False

        return readings

    def shutdown(self):
        """Cleanly closes the LibreHardwareMonitor handle on application exit."""
        with self._lock:
            if self._computer is not None:
                try:
                    self._computer.Close()
                    logger.info("Closed LibreHardwareMonitor handle cleanly.")
                except Exception as exc:
                    logger.warning("Error closing LHM handle: %s", exc)
                finally:
                    self._computer = None
                    self._mode = "none"