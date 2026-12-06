# DEEP BLUE — Ambient Ocean Glass System Monitor

A lightweight, floating vertical desktop system-monitor sidebar widget for Windows 10 and Windows 11 built with **Python 3.14** and **PySide6**, styled in the **Deep Ocean Liquid Glass** visual identity.

---

## Features

- **Digital Desk Clock:** Prominent 24-hour / 12-hour clock with emerald seconds accent, date/weekday display, and live monitoring status indicator.
- **Real-Time CPU & RAM Gauges:** Smoothly animated `QPainter` circular progress gauges (`350 ms` `OutCubic` interpolation) with clock frequency (`GHz`), core/thread count, and memory breakdown (`GB` + `MT/s`).
- **Hardware Thermal & Power Telemetry:** Reads real CPU Package Temperature (`°C`) and CPU Package Power (`W`) via `LibreHardwareMonitorLib.dll` (`pythonnet`), with dynamic Emerald / Amber / Coral Red alert states and honest `N/A` fallbacks when sensors are unavailable.
- **Live Network & Uptime:** Real-time download (`↓`) and upload (`↑`) rates in `KB/s` or `MB/s` alongside continuous system uptime.
- **Desktop Companion Integration:** Frameless translucent window (`24 px` radius), drag-and-drop positioning, always-on-top pin toggle, taskbar-friendly tray mode, persistent `QSettings`, and optional Windows login startup.

---

## Project Architecture

```text
DEEP_BLUE/
├── main.py                  # Application entry point & controller
├── config.py                # Paths, geometry defaults, and polling intervals
├── requirements.txt         # Python dependencies
├── designlg.md              # UI design specification
├── hardware_report.txt      # Hardware compatibility diagnostic report
├── libs/                    # LibreHardwareMonitorLib.dll & HidSharp.dll
├── assets/icons/            # Application & system tray icons
├── logs/                    # Rotating runtime logs (deep_blue.log)
├── core/                    # Typed data models & domain monitors
├── hardware/                # SensorManager, static detector & report exporter
├── workers/                 # QThread background polling worker
├── ui/                      # Liquid Glass cards, circular gauges, tray & settings
└── utils/                   # Logger, QSettings manager, formatters, startup helper