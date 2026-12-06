import ctypes
import os
import platform
import sys
from datetime import datetime


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def try_import(module_name):
    try:
        return __import__(module_name)
    except ImportError:
        return None


psutil = try_import("psutil")
wmi = try_import("wmi")
pynvml = try_import("pynvml")
clr = try_import("clr")


def get_cpu_info():
    info = {
        "manufacturer": platform.processor() or "Unknown",
        "model": platform.processor() or "Unknown",
        "physical_cores": psutil.cpu_count(logical=False) if psutil else "N/A",
        "logical_processors": psutil.cpu_count(logical=True) if psutil else "N/A",
        "current_freq": "N/A",
        "max_freq": "N/A",
        "source": "platform / psutil",
    }
    if psutil and psutil.cpu_freq():
        freq = psutil.cpu_freq()
        info["current_freq"] = f"{freq.current:.0f} MHz ({freq.current / 1000:.2f} GHz)"
        if freq.max:
            info["max_freq"] = f"{freq.max:.0f} MHz ({freq.max / 1000:.2f} GHz)"

    if wmi:
        try:
            c = wmi.WMI()
            for proc in c.Win32_Processor():
                info["model"] = proc.Name.strip()
                info["manufacturer"] = proc.Manufacturer.strip()
                if proc.MaxClockSpeed:
                    info["max_freq"] = f"{proc.MaxClockSpeed} MHz ({proc.MaxClockSpeed / 1000:.2f} GHz)"
                info["source"] = "WMI (Win32_Processor) + psutil"
                break
        except Exception:
            pass
    return info


def get_memory_info():
    info = {
        "total": "N/A",
        "available": "N/A",
        "used": "N/A",
        "percent": "N/A",
        "speed": "N/A",
        "source": "psutil",
    }
    if psutil:
        vm = psutil.virtual_memory()
        gb = 1024 ** 3
        info["total"] = f"{vm.total / gb:.2f} GB"
        info["available"] = f"{vm.available / gb:.2f} GB"
        info["used"] = f"{vm.used / gb:.2f} GB"
        info["percent"] = f"{vm.percent}%"

    if wmi:
        try:
            c = wmi.WMI()
            speeds = []
            for mem in c.Win32_PhysicalMemory():
                if mem.ConfiguredClockSpeed:
                    speeds.append(f"{mem.ConfiguredClockSpeed} MT/s")
                elif mem.Speed:
                    speeds.append(f"{mem.Speed} MHz")
            if speeds:
                info["speed"] = ", ".join(sorted(set(speeds)))
                info["source"] = "psutil + WMI (Win32_PhysicalMemory)"
        except Exception:
            pass
    return info


def scan_direct_lhm_dll(sensors):
    """Loads LibreHardwareMonitorLib.dll directly via pythonnet (clr)."""
    dll_candidates = [
        os.path.join(os.getcwd(), "libs", "LibreHardwareMonitorLib.dll"),
        os.path.join(os.getcwd(), "LibreHardwareMonitorLib.dll"),
    ]
    dll_path = next((p for p in dll_candidates if os.path.isfile(p)), None)

    if not clr:
        sensors["dll_note"] = "pythonnet (clr) not installed"
        return False
    if not dll_path:
        sensors["dll_note"] = "LibreHardwareMonitorLib.dll not found in C:\\DEEP_BLUE\\libs\\"
        return False

    try:
        clr.AddReference(dll_path)
        from LibreHardwareMonitor.Hardware import Computer, HardwareType, SensorType

        computer = Computer()
        computer.IsCpuEnabled = True
        computer.IsGpuEnabled = True
        computer.IsMotherboardEnabled = True
        computer.Open()

        core_list = []
        source_label = "LibreHardwareMonitorLib.dll (Direct)"
        found_any = False

        for hardware in computer.Hardware:
            hardware.Update()
            for sub in hardware.SubHardware:
                sub.Update()

            all_hw = [hardware] + list(hardware.SubHardware)
            for hw in all_hw:
                for sensor in hw.Sensors:
                    if sensor.Value is None:
                        continue
                    val = float(sensor.Value)
                    name = str(sensor.Name)

                    if hw.HardwareType == HardwareType.Cpu:
                        if sensor.SensorType == SensorType.Temperature:
                            found_any = True
                            if "package" in name.lower() or "tctl" in name.lower():
                                sensors["cpu_temp"] = (f"{val:.1f} °C ({name})", "Available", source_label)
                            else:
                                core_list.append(f"{name}: {val:.1f} °C")
                        elif sensor.SensorType == SensorType.Power:
                            found_any = True
                            if "package" in name.lower():
                                sensors["cpu_power"] = (f"{val:.1f} W ({name})", "Available", source_label)
                            elif sensors["cpu_power"][1] == "Unavailable":
                                sensors["cpu_power"] = (f"{val:.1f} W ({name})", "Available", source_label)

                    elif hw.HardwareType in (HardwareType.GpuNvidia, HardwareType.GpuAmd, HardwareType.GpuIntel):
                        if sensor.SensorType == SensorType.Temperature:
                            sensors["lhm_gpu_temp"] = (f"{val:.1f} °C ({name})", "Available", source_label)
                        elif sensor.SensorType == SensorType.Power:
                            sensors["lhm_gpu_power"] = (f"{val:.1f} W ({name})", "Available", source_label)

                    elif hw.HardwareType == HardwareType.Motherboard:
                        if sensor.SensorType == SensorType.Temperature and sensors["mobo_temp"][1] == "Unavailable":
                            sensors["mobo_temp"] = (f"{val:.1f} °C ({name})", "Available", source_label)

        computer.Close()

        if core_list:
            sensors["core_temps"] = (", ".join(core_list[:6]), "Available", source_label)
            if sensors["cpu_temp"][1] == "Unavailable":
                sensors["cpu_temp"] = (core_list[0], "Available (Core Fallback)", source_label)

        if found_any:
            sensors["interfaces"].append(source_label)
        else:
            sensors["dll_note"] = (
                "DLL loaded, but 0 CPU sensors returned (run PowerShell as Administrator)"
                if not is_admin()
                else "DLL loaded as Admin, but hardware exposed 0 thermal/power registers"
            )
        return found_any

    except Exception as exc:
        sensors["dll_note"] = f"DLL load error: {exc}"
        return False


def scan_hardware_sensors():
    admin_hint = "Run as Admin with LibreHardwareMonitorLib.dll" if not is_admin() else "No active thermal provider detected"
    sensors = {
        "cpu_temp": ("N/A", "Unavailable", admin_hint),
        "core_temps": ("N/A", "Unavailable", "None"),
        "cpu_power": ("N/A", "Unavailable", admin_hint),
        "mobo_temp": ("N/A", "Unavailable", "None"),
        "lhm_gpu_temp": ("N/A", "Unavailable", "None"),
        "lhm_gpu_power": ("N/A", "Unavailable", "None"),
        "interfaces": [],
        "dll_note": "OK",
    }

    # 1. Try direct LibreHardwareMonitorLib.dll via pythonnet first
    if scan_direct_lhm_dll(sensors):
        return sensors

    if not wmi:
        return sensors

    # 2. Fallback: Check running LibreHardwareMonitor / OpenHardwareMonitor WMI service
    for ns in ("root\\LibreHardwareMonitor", "root\\OpenHardwareMonitor"):
        try:
            c = wmi.WMI(namespace=ns)
            all_sensors = c.Sensor()
            if all_sensors:
                sensors["interfaces"].append(ns)
                core_list = []
                for s in all_sensors:
                    stype = getattr(s, "SensorType", "")
                    name = getattr(s, "Name", "")
                    val = getattr(s, "Value", None)
                    parent = getattr(s, "Parent", "").lower()
                    if val is None:
                        continue

                    if stype == "Temperature":
                        if "cpu" in parent and ("package" in name.lower() or "tctl" in name.lower() or "tdie" in name.lower()):
                            sensors["cpu_temp"] = (f"{val:.1f} °C ({name})", "Available", ns)
                        elif "cpu" in parent and "core" in name.lower():
                            core_list.append(f"{name}: {val:.1f} °C")
                        elif "gpu" in parent and "core" in name.lower():
                            sensors["lhm_gpu_temp"] = (f"{val:.1f} °C ({name})", "Available", ns)
                        elif "motherboard" in parent or "lpc" in parent:
                            sensors["mobo_temp"] = (f"{val:.1f} °C ({name})", "Available", ns)

                    elif stype == "Power":
                        if "cpu" in parent and "package" in name.lower():
                            sensors["cpu_power"] = (f"{val:.1f} W ({name})", "Available", ns)
                        elif "gpu" in parent and ("package" in name.lower() or "total" in name.lower() or "core" in name.lower()):
                            sensors["lhm_gpu_power"] = (f"{val:.1f} W ({name})", "Available", ns)

                if core_list:
                    sensors["core_temps"] = (", ".join(core_list[:6]), "Available", ns)
                    if sensors["cpu_temp"][1] == "Unavailable":
                        sensors["cpu_temp"] = (core_list[0], "Available (Core Fallback)", ns)
                break
        except Exception:
            pass

    return sensors


def get_gpu_info(lhm_sensors):
    gpu = {
        "manufacturer": "Unknown",
        "model": "Unknown",
        "utilization": "N/A",
        "temperature": lhm_sensors["lhm_gpu_temp"][0],
        "temp_status": lhm_sensors["lhm_gpu_temp"][1],
        "temp_source": lhm_sensors["lhm_gpu_temp"][2],
        "vram": "N/A",
        "power": lhm_sensors["lhm_gpu_power"][0],
        "source": "WMI (Win32_VideoController)",
    }

    if wmi:
        try:
            c = wmi.WMI()
            controllers = c.Win32_VideoController()
            if controllers:
                names = [g.Name.strip() for g in controllers if g.Name]
                gpu["model"] = " | ".join(names)
                gpu["manufacturer"] = controllers[0].AdapterCompatibility or "Unknown"
        except Exception:
            pass

    if pynvml:
        try:
            pynvml.nvmlInit()
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            name = pynvml.nvmlDeviceGetName(handle)
            if isinstance(name, bytes):
                name = name.decode("utf-8")
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            gpu["model"] = name
            gpu["manufacturer"] = "NVIDIA"
            gpu["utilization"] = f"{util.gpu}%"
            gpu["temperature"] = f"{temp} °C"
            gpu["temp_status"] = "Available"
            gpu["temp_source"] = "NVML (nvidia-ml-py)"
            gpu["vram"] = f"{mem.used / (1024**3):.2f} / {mem.total / (1024**3):.2f} GB"
            try:
                pwr_mw = pynvml.nvmlDeviceGetPowerUsage(handle)
                gpu["power"] = f"{pwr_mw / 1000.0:.1f} W"
            except Exception:
                pass
            gpu["source"] = "NVML (nvidia-ml-py)"
            pynvml.nvmlShutdown()
        except Exception:
            pass

    return gpu


def main():
    print("Running DEEP BLUE Hardware Compatibility Diagnostic...")
    cpu = get_cpu_info()
    mem = get_memory_info()
    sensors = scan_hardware_sensors()
    gpu = get_gpu_info(sensors)

    interfaces = ["psutil" if psutil else "psutil (MISSING)"]
    if wmi:
        interfaces.append("WMI")
    if pynvml:
        interfaces.append("NVML")
    if clr:
        interfaces.append("pythonnet")
    interfaces.extend(sensors["interfaces"])

    report_lines = [
        "======================================================================",
        "DEEP BLUE — HARDWARE COMPATIBILITY DIAGNOSTIC REPORT",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "======================================================================",
        "",
        "1. OPERATING SYSTEM & ENVIRONMENT",
        f"   Windows Version    : {platform.system()} {platform.release()} (Build {platform.version()})",
        f"   Architecture       : {platform.machine()}",
        f"   Python Version     : {sys.version.split()[0]}",
        f"   Admin Privileges   : {'Yes' if is_admin() else 'No (Required for direct ring-0 DLL sensors)'}",
        f"   Detected Interfaces: {', '.join(interfaces)}",
        f"   Direct DLL Status  : {sensors['dll_note']}",
        "",
        "2. PROCESSOR DETAILS",
        f"   Manufacturer       : {cpu['manufacturer']}",
        f"   Model              : {cpu['model']}",
        f"   Physical Cores     : {cpu['physical_cores']}",
        f"   Logical Processors : {cpu['logical_processors']}",
        f"   Current Frequency  : {cpu['current_freq']}",
        f"   Max Frequency      : {cpu['max_freq']}",
        "",
        "3. TEMPERATURE & POWER SENSORS",
        f"   CPU Package Temp   : {sensors['cpu_temp'][0]} [{sensors['cpu_temp'][1]}]",
        f"   CPU Core Temps     : {sensors['core_temps'][0]} [{sensors['core_temps'][1]}]",
        f"   Motherboard/ACPI   : {sensors['mobo_temp'][0]} [{sensors['mobo_temp'][1]}]",
        f"   CPU Package Power  : {sensors['cpu_power'][0]} [{sensors['cpu_power'][1]}]",
        f"   GPU Power          : {gpu['power']}",
        "",
        "4. MEMORY DETAILS",
        f"   Total RAM          : {mem['total']}",
        f"   Used RAM           : {mem['used']} ({mem['percent']})",
        f"   Available RAM      : {mem['available']}",
        f"   RAM Speed          : {mem['speed']}",
        "",
        "5. GRAPHICS DETAILS",
        f"   GPU Manufacturer   : {gpu['manufacturer']}",
        f"   GPU Model          : {gpu['model']}",
        f"   GPU Utilization    : {gpu['utilization']}",
        f"   GPU Temperature    : {gpu['temperature']} [{gpu['temp_status']}]",
        f"   VRAM Usage         : {gpu['vram']}",
        "",
        "6. SUMMARY COMPATIBILITY TABLE",
        "| Metric | Detected Value | Availability | Source |",
        "|---|---|---|---|",
        f"| CPU Model | {cpu['model']} | Available | {cpu['source']} |",
        f"| CPU Temperature | {sensors['cpu_temp'][0]} | {sensors['cpu_temp'][1]} | {sensors['cpu_temp'][2]} |",
        f"| CPU Frequency | {cpu['current_freq']} | {'Available' if cpu['current_freq'] != 'N/A' else 'Unavailable'} | {cpu['source']} |",
        f"| CPU Power | {sensors['cpu_power'][0]} | {sensors['cpu_power'][1]} | {sensors['cpu_power'][2]} |",
        f"| RAM Usage | {mem['used']} / {mem['total']} ({mem['percent']}) | Available | psutil |",
        f"| RAM Speed | {mem['speed']} | {'Available' if mem['speed'] != 'N/A' else 'Unavailable'} | {mem['source']} |",
        f"| GPU Temperature | {gpu['temperature']} | {gpu['temp_status']} | {gpu['temp_source']} |",
        "======================================================================",
    ]

    report_text = "\n".join(report_lines)
    output_path = os.path.join(os.getcwd(), "hardware_report.txt")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report_text)

    print("\n" + report_text)
    print(f"\n[SUCCESS] Report saved to: {output_path}")


if __name__ == "__main__":
    main()