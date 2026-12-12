#!/usr/bin/env python3
import json, os, subprocess, time

SETTINGS_FILE = "/data/settings.json"
DEFAULT_SETTINGS = {
    "mode": "fsd",
    "battery_percent": 30,
    "runtime_minutes": 10,
    "nut_location": "localhost",
    "nut_host": "127.0.0.1",
    "nut_port": 3493,
    "nut_ups_name": ""
}

def load_settings():
    if not os.path.exists(SETTINGS_FILE):
        return DEFAULT_SETTINGS.copy()
    with open(SETTINGS_FILE, "r") as f:
        return {**DEFAULT_SETTINGS, **json.load(f)}

def get_ups_vars(settings):
    if not settings.get("nut_ups_name"):
        return {}
    host = "127.0.0.1" if settings["nut_location"] in ("synology", "localhost") else settings["nut_host"].strip()
    target = f"{settings['nut_ups_name']}@{host}:{settings['nut_port']}"
    out = subprocess.check_output(["upsc", target], text=True, stderr=subprocess.STDOUT)
    data = {}
    for line in out.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip()
    return data

triggered = False

while True:
    try:
        settings = load_settings()
        if settings["mode"] != "fsd":
            ups = get_ups_vars(settings)
            status = ups.get("ups.status", "")

            if "OL" in status:
                triggered = False
            elif "OB" in status and not triggered:
                if settings["mode"] == "battery" and "battery.charge" in ups:
                    if float(ups["battery.charge"]) <= float(settings["battery_percent"]):
                        subprocess.run(["/usr/bin/python3", "/app/shutdown.py", "--source", "monitor"])
                        triggered = True
                elif settings["mode"] == "runtime" and "battery.runtime" in ups:
                    if float(ups["battery.runtime"]) <= float(settings["runtime_minutes"]) * 60:
                        subprocess.run(["/usr/bin/python3", "/app/shutdown.py", "--source", "monitor"])
                        triggered = True
    except Exception:
        pass
    time.sleep(5)
