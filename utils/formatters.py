"""
Human-readable unit formatters for hardware and network telemetry.
"""

from typing import Optional


def format_bytes_per_sec(bytes_per_sec: float) -> str:
    """Formats network throughput into KB/s, MB/s, or GB/s."""
    if bytes_per_sec < 0:
        bytes_per_sec = 0.0
    kb = bytes_per_sec / 1024.0
    if kb < 1024.0:
        return f"{kb:.1f} KB/s"
    mb = kb / 1024.0
    if mb < 1024.0:
        return f"{mb:.2f} MB/s"
    gb = mb / 1024.0
    return f"{gb:.2f} GB/s"


def format_frequency_ghz(mhz: Optional[float]) -> str:
    """Converts clock frequency in MHz to a clean GHz string."""
    if mhz is None or mhz <= 0:
        return "N/A"
    return f"{mhz / 1000.0:.2f} GHz"


def format_temperature(celsius: Optional[float]) -> str:
    """Formats temperature in °C or returns 'N/A' when unavailable."""
    if celsius is None:
        return "N/A"
    return f"{celsius:.0f}°C"


def format_power_watts(watts: Optional[float]) -> str:
    """Formats power draw in Watts or returns 'N/A' when unavailable."""
    if watts is None:
        return "N/A"
    return f"{watts:.1f} W"


def format_uptime(seconds: float) -> str:
    """Formats uptime seconds into 'DD Days HH Hours' (or 'HH Hours MM Mins' under 1 day)."""
    total_seconds = max(0, int(seconds))
    days, rem = divmod(total_seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, _ = divmod(rem, 60)

    if days > 0:
        return f"{days:02d} Days {hours:02d} Hours"
    return f"{hours:02d} Hours {minutes:02d} Mins"