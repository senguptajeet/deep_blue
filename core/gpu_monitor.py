"""
Graphics telemetry collector with graceful fallback for integrated GPUs.
"""

from typing import Optional
from core.models import GpuTelemetry
from hardware.sensor_manager import SensorReadings


class GpuMonitor:
    """Collects GPU utilization, temperature, and VRAM where supported."""

    def __init__(self, gpu_model: str = "Integrated Graphics"):
        self._gpu_model = gpu_model
        self._nvml_handle = None
        self._pynvml = None
        self._init_nvml()

    def _init_nvml(self):
        try:
            import pynvml
            pynvml.nvmlInit()
            self._nvml_handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            self._pynvml = pynvml
        except Exception:
            self._nvml_handle = None
            self._pynvml = None

    def read(self, readings: SensorReadings) -> GpuTelemetry:
        if self._nvml_handle and self._pynvml:
            try:
                util = self._pynvml.nvmlDeviceGetUtilizationRates(self._nvml_handle)
                temp = self._pynvml.nvmlDeviceGetTemperature(
                    self._nvml_handle, self._pynvml.NVML_TEMPERATURE_GPU
                )
                mem = self._pynvml.nvmlDeviceGetMemoryInfo(self._nvml_handle)
                pwr: Optional[float] = None
                try:
                    pwr = self._pynvml.nvmlDeviceGetPowerUsage(self._nvml_handle) / 1000.0
                except Exception:
                    pass

                return GpuTelemetry(
                    model=self._gpu_model,
                    utilization_percent=float(util.gpu),
                    temp_celsius=float(temp),
                    vram_used_gb=mem.used / (1024 ** 3),
                    vram_total_gb=mem.total / (1024 ** 3),
                    power_watts=pwr,
                    available=True,
                )
            except Exception:
                pass

        has_lhm_gpu = readings.gpu_temp_c is not None or readings.gpu_power_w is not None
        return GpuTelemetry(
            model=self._gpu_model,
            temp_celsius=readings.gpu_temp_c,
            power_watts=readings.gpu_power_w,
            available=has_lhm_gpu,
        )

    def shutdown(self):
        if self._pynvml:
            try:
                self._pynvml.nvmlShutdown()
            except Exception:
                pass
            self._pynvml = None
            self._nvml_handle = None