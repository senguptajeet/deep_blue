"""
Utility to export a live hardware compatibility snapshot to hardware_report.txt.
"""

from datetime import datetime
from pathlib import Path
from config import RUNTIME_DIR
from core.models import StaticHardwareInfo, SystemSnapshot
from utils.formatters import format_frequency_ghz, format_power_watts, format_temperature


def export_hardware_report(
    static_info: StaticHardwareInfo,
    snapshot: SystemSnapshot,
    output_path: Path | None = None,
) -> Path:
    """Writes a structured Markdown-compatible hardware report to disk."""
    target = output_path or (RUNTIME_DIR / "hardware_report.txt")

    temp_str = format_temperature(snapshot.cpu.temp_celsius)
    temp_avail = "Available" if snapshot.cpu.temp_celsius is not None else "Unavailable"

    pwr_str = format_power_watts(snapshot.cpu.power_watts)
    pwr_avail = "Available" if snapshot.cpu.power_watts is not None else "Unavailable"

    freq_str = format_frequency_ghz(snapshot.cpu.current_freq_mhz)
    gpu_temp_str = format_temperature(snapshot.gpu.temp_celsius)
    gpu_avail = "Available" if snapshot.gpu.temp_celsius is not None else "Unavailable"

    lines = [
        "======================================================================",
        "DEEP BLUE — HARDWARE COMPATIBILITY REPORT",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "======================================================================",
        "",
        "| Metric | Detected Value | Availability | Source |",
        "|---|---|---|---|",
        f"| CPU Model | {static_info.cpu_model} | Available | WMI + psutil |",
        f"| CPU Temperature | {temp_str} ({snapshot.cpu.temp_sensor_name}) | {temp_avail} | {snapshot.cpu.temp_source} |",
        f"| CPU Frequency | {freq_str} | {'Available' if freq_str != 'N/A' else 'Unavailable'} | psutil |",
        f"| CPU Power | {pwr_str} | {pwr_avail} | {snapshot.cpu.power_source} |",
        f"| RAM Usage | {snapshot.memory.used_gb:.2f} / {snapshot.memory.total_gb:.2f} GB ({snapshot.memory.utilization_percent:.1f}%) | Available | psutil |",
        f"| RAM Speed | {static_info.ram_speed} | {'Available' if static_info.ram_speed != 'N/A' else 'Unavailable'} | WMI |",
        f"| GPU Temperature | {gpu_temp_str} | {gpu_avail} | {static_info.gpu_model} |",
        "======================================================================",
    ]

    target.write_text("\n".join(lines), encoding="utf-8")
    return target