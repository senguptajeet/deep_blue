"""
One-time static hardware and OS identification at application startup.
"""

import platform
import psutil
from core.models import StaticHardwareInfo
from utils.logger import setup_logger

logger = setup_logger("deep_blue.hardware_detector")


def detect_static_hardware() -> StaticHardwareInfo:
    """Collects processor model, RAM capacity/speed, GPU name, and Windows OS details."""
    cpu_model = platform.processor() or "Unknown Processor"
    physical_cores = psutil.cpu_count(logical=False) or 1
    logical_processors = psutil.cpu_count(logical=True) or 1

    max_freq_mhz = None
    freq = psutil.cpu_freq()
    if freq and freq.max:
        max_freq_mhz = float(freq.max)

    vm = psutil.virtual_memory()
    total_ram_gb = vm.total / (1024 ** 3)
    ram_speed = "N/A"
    gpu_model = "Integrated Graphics"
    os_name = f"{platform.system()} {platform.release()}"

    try:
        import wmi
        c = wmi.WMI()

        procs = c.Win32_Processor()
        if procs:
            cpu_model = procs[0].Name.strip()
            if procs[0].MaxClockSpeed:
                max_freq_mhz = float(procs[0].MaxClockSpeed)

        speeds = []
        for mem in c.Win32_PhysicalMemory():
            if getattr(mem, "ConfiguredClockSpeed", None):
                speeds.append(f"{mem.ConfiguredClockSpeed} MT/s")
            elif getattr(mem, "Speed", None):
                speeds.append(f"{mem.Speed} MHz")
        if speeds:
            ram_speed = ", ".join(sorted(set(speeds)))

        gpus = c.Win32_VideoController()
        if gpus:
            names = [g.Name.strip() for g in gpus if getattr(g, "Name", None)]
            if names:
                gpu_model = " | ".join(names)

    except Exception as exc:
        logger.warning("WMI static hardware detection partial fallback: %s", exc)

    info = StaticHardwareInfo(
        cpu_model=cpu_model,
        physical_cores=physical_cores,
        logical_processors=logical_processors,
        max_freq_mhz=max_freq_mhz,
        total_ram_gb=total_ram_gb,
        ram_speed=ram_speed,
        gpu_model=gpu_model,
        os_name=os_name,
    )
    logger.info("Detected hardware: %s | %.2f GB RAM (%s) | %s", cpu_model, total_ram_gb, ram_speed, gpu_model)
    return info