<div align="center">

# DEEP BLUE — Ambient Ocean Glass System Monitor

**A minimalist, floating Windows desktop sidebar widget for real-time hardware telemetry, styled with Deep Ocean Liquid Glass aesthetics.**

![Python](https://img.shields.io/badge/Python-3.14%2B-00DFA5?style=for-the-badge&logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/GUI-PySide6%20(Qt6)-39FF88?style=for-the-badge&logo=qt&logoColor=black)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-45D6D9?style=for-the-badge&logo=windows&logoColor=white)
![Architecture](https://img.shields.io/badge/Architecture-QThread%20%2B%20Signals-0B1E2D?style=for-the-badge)

</div>

---

## Overview

**DEEP BLUE** is a lightweight, always-available Windows desktop companion built with **Python** and **PySide6**. Instead of occupying a full screen like conventional monitoring dashboards, it docks quietly along the right edge of your monitor as a sleek Ocean Glass arrow tab (`◀`). Clicking the tab smoothly slides the translucent sidebar into view (`320 ms` `OutCubic` easing) to display live processor, thermal, power, memory, and network telemetry without interrupting your workflow.

---

## Key Features

### Visual & Desktop Experience
- **Ambient Ocean Glass UI:** Layered translucent deep-ocean gradients (`#071522` → `#0B1E2D`), specular top-edge glass cards (`rgba(16, 43, 61, 0.72)`), and Emerald (`#00DFA5`) / Neon Green (`#39FF88`) accents.
- **Right-Edge Slide Drawer:** Starts tucked cleanly against the right edge of your screen with an interactive arrow handle (`◀`). Click to slide open; click `▶` or **SLIDE HIDE** to collapse back.
- **Multi-Edge Stretchable Window:** Grab any border or corner of the frameless window to stretch width and height dynamically while preserving layout proportions.
- **Taskbar-Friendly System Tray:** Minimizes to the Windows notification area with live hover tooltips (`CPU %`, `Temp °C`, `RAM %`), quick pin toggle, and clean background shutdown.
- **Persistent Preferences (`QSettings`):** Automatically saves clock format, refresh interval, opacity, translucency mode, thermal alert thresholds, window dimensions, and optional Windows login startup across restarts.

### Hardware Telemetry Engine
- **Digital Desk Clock:** Prominent 24-hour / 12-hour local clock with emerald seconds accent, date/weekday readout, and pulsing status indicator.
- **Animated Circular Gauges:** Custom `QPainter` radial arcs (`350 ms` `QPropertyAnimation` interpolation) for real-time **CPU** and **RAM** utilization.
- **Ring-0 CPU Thermal & Power Sensors:** Integrates `LibreHardwareMonitorLib.dll` via `pythonnet` (with automatic WMI fallback) to read actual **CPU Package Temperature (`°C`)** and **CPU Package Power (`W`)**, shifting dynamically between **Optimal (Emerald)**, **Elevated (Amber)**, and **Critical (Coral Red)** states.
- **Clock Frequency & Memory Specs:** Displays live processor clock speed (`GHz`), physical/logical core counts, used/available/total RAM (`GB`), and memory bus speed (`MT/s`).
- **Live Network & System Uptime:** Real-time download (`↓`) and upload (`↑`) throughput (`KB/s`, `MB/s`, `GB/s`) paired with continuous system uptime.
- **Graceful Degradation:** Unsupported hardware sensors honestly report `N/A` without fabricating estimates or crashing the application.

---

## Project Architecture

```text
DEEP_BLUE/
├── main.py                    # Application bootstrap & DeepBlueController
├── config.py                  # PyInstaller-safe resource paths, defaults & thresholds
├── requirements.txt           # Pinned Python dependencies
├── designlg.md                # Authoritative UI/UX design specification
├── hardware_report.txt        # Hardware compatibility diagnostic report
├── installer.iss              # Inno Setup Windows installer script
│
├── libs/                      # LibreHardwareMonitorLib.dll & HidSharp.dll
├── assets/
│   └── icons/                 # Custom Deep Ocean & Emerald .ico / icon assets
├── logs/                      # Rotating runtime logs (deep_blue.log)
│
├── core/                      # Hardware-agnostic telemetry collectors & models
│   ├── models.py              # Immutable typed dataclasses (SystemSnapshot)
│   ├── system_monitor.py      # Unified telemetry facade
│   ├── cpu_monitor.py         # CPU utilization, per-core load & frequency
│   ├── memory_monitor.py      # Virtual memory allocation metrics
│   ├── temperature_monitor.py # Thermal sensor validation & range checks
│   ├── power_monitor.py       # Package wattage validation (never estimated)
│   ├── gpu_monitor.py         # NVML / LHM / integrated GPU identification
│   └── network_monitor.py     # Monotonic byte-delta throughput calculator
│
├── hardware/                  # Windows & ring-0 sensor bridges
│   ├── sensor_manager.py      # Thread-safe LibreHardwareMonitorLib.dll & WMI bridge
│   ├── hardware_detector.py   # One-time static CPU/RAM/GPU/OS identification
│   └── hardware_report.py     # Structured Markdown report exporter
│
├── workers/                   # Background Qt concurrency
│   └── monitoring_worker.py   # QObject worker running on dedicated QThread
│
├── ui/                        # PySide6 Liquid Glass presentation layer
│   ├── theme.py               # Centralized color palette & typography tokens
│   ├── styles.py              # Qt Style Sheets (QSS)
│   ├── glass_card.py          # Specular translucent card container
│   ├── circular_gauge.py      # Animated QPainter radial gauge widget
│   ├── edge_handle.py         # Floating right-edge slide-out arrow tab
│   ├── main_window.py         # Frameless stretchable sidebar & slide animator
│   ├── clock_widget.py        # Digital desk clock & status banner
│   ├── temperature_widget.py  # Thermal card with Emerald/Amber/Red states
│   ├── cpu_widget.py          # CPU gauge & frequency display
│   ├── ram_widget.py          # RAM gauge & capacity breakdown
│   ├── power_widget.py        # CPU package wattage card
│   ├── network_widget.py      # Network throughput & system uptime card
│   ├── settings_window.py     # Floating Liquid Glass preferences dialog
│   └── tray_manager.py        # Windows notification area icon & context menu
│
└── utils/                     # Shared infrastructure
    ├── logger.py              # Rotating file & console logging
    ├── settings_manager.py    # Typed QSettings persistence wrapper
    ├── startup_manager.py     # Optional HKCU Windows login startup registration
    └── formatters.py          # Human-readable unit conversions
Installation & Running from SourcePrerequisitesWindows 10 or Windows 11 (64-bit)Python 3.11+ (tested on Python 3.14)Administrator privileges (required for Windows ring-0 access to CPU temperature and package power registers via LibreHardwareMonitorLib.dll)Setup StepsClone the repository:PowerShellgit clone [https://github.com/senguptajeet/DEEP_BLUE.git](https://github.com/senguptajeet/DEEP_BLUE.git)
cd DEEP_BLUE
Create and activate a virtual environment:PowerShellpython -m venv venv
.\venv\Scripts\Activate.ps1
Install dependencies:PowerShellpip install -r requirements.txt
Unblock local DLLs (if downloaded from the internet):PowerShellGet-ChildItem -Path ".\libs" -Recurse | Unblock-File
Launch DEEP BLUE (from an Administrator PowerShell terminal):PowerShellpython main.py
Building the Windows Executable & Installer1. Build Standalone Executable (PyInstaller)PowerShellpyinstaller --noconfirm --clean --windowed --onedir `
  --name "DEEP_BLUE" `
  --icon "assets\icons\deep_blue.ico" `
  --add-data "libs;libs" `
  --add-data "assets;assets" `
  --hidden-import "clr" `
  --hidden-import "pythonnet" `
  --hidden-import "wmi" `
  --hidden-import "win32com" `
  --hidden-import "win32com.client" `
  --hidden-import "pywintypes" `
  main.py
The compiled application is output to dist\DEEP_BLUE\DEEP_BLUE.exe.2. Compile Windows Installer (Inno Setup 6)PowerShell& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" "installer.iss"
Generates installer_output\DEEP_BLUE_Windows_Setup.exe.Configuration & ControlsActionHow to TriggerSlide Open SidebarClick the ◀ Ocean Glass arrow tab on the right screen edgeSlide Collapse SidebarClick ▶ in the header or SLIDE HIDE in the footerStretch / Resize WindowDrag any outer edge or corner of the sidebarReposition SidebarLeft-click and drag the header or card backgroundPin / Unpin Always-on-TopClick PINNED in the footer or toggle in the System Tray menuConfigure PreferencesClick SETTINGS to adjust clock format, polling rate, opacity, thermal thresholds, and startup behavior
