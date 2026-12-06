"""
Unified telemetry data models separating hardware acquisition from UI rendering.
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass(frozen=True)
class StaticHardwareInfo:
    """Hardware specifications detected once at application startup."""
    cpu_model: str = "Unknown Processor"
    physical_cores: int = 0
    logical_processors: int = 0
    max_freq_mhz: Optional[float] = None
    total_ram_gb: float = 0.0
    ram_speed: str = "N/A"
    gpu_model: str = "Unknown Graphics"
    os_name: str = "Windows"


@dataclass(frozen=True)
class CpuTelemetry:
    """Live processor metrics."""
    utilization_percent: float = 0.0
    per_core_percent: List[float] = field(default_factory=list)
    current_freq_mhz: Optional[float] = None
    temp_celsius: Optional[float] = None
    temp_sensor_name: str = "Unavailable"
    temp_source: str = "None"
    power_watts: Optional[float] = None
    power_source: str = "None"


@dataclass(frozen=True)
class MemoryTelemetry:
    """Live RAM utilization metrics."""
    utilization_percent: float = 0.0
    used_gb: float = 0.0
    available_gb: float = 0.0
    total_gb: float = 0.0


@dataclass(frozen=True)
class GpuTelemetry:
    """Live graphics metrics where supported by hardware."""
    model: str = "Unknown"
    utilization_percent: Optional[float] = None
    temp_celsius: Optional[float] = None
    vram_used_gb: Optional[float] = None
    vram_total_gb: Optional[float] = None
    power_watts: Optional[float] = None
    available: bool = False


@dataclass(frozen=True)
class NetworkTelemetry:
    """Live network throughput rates."""
    download_bytes_per_sec: float = 0.0
    upload_bytes_per_sec: float = 0.0


@dataclass(frozen=True)
class SystemSnapshot:
    """Complete immutable telemetry snapshot emitted by the background worker."""
    cpu: CpuTelemetry = field(default_factory=CpuTelemetry)
    memory: MemoryTelemetry = field(default_factory=MemoryTelemetry)
    gpu: GpuTelemetry = field(default_factory=GpuTelemetry)
    network: NetworkTelemetry = field(default_factory=NetworkTelemetry)
    uptime_seconds: float = 0.0
    lhm_active: bool = False