#!/usr/bin/env python3
import glob, json, os, subprocess, sys

DATA_FILE = "/data/devices.json"
SETTINGS_FILE = "/data/settings.json"
PROFILES_DIR = "/profiles"

source = "fsd"
if "--source" in sys.argv:
    idx = sys.argv.index("--source")
    if idx + 1 < len(sys.argv):
        source = sys.argv[idx + 1]

mode = "fsd"
if os.path.exists(SETTINGS_FILE):
    with open(SETTINGS_FILE, "r") as f:
        mode = json.load(f).get("mode", "fsd")

# Ignore NUT server FSD if NUTshell is set to a custom battery or runtime trigger
if source == "fsd" and mode != "fsd":
    exit(0)

if not os.path.exists(DATA_FILE):
    exit(0)

profiles = {}
for path in glob.glob(f"{PROFILES_DIR}/*.json"):
    with open(path, "r") as f:
        p = json.load(f)
        profiles[p["id"]] = p

with open(DATA_FILE, "r") as f:
    devices = json.load(f)

# Sort devices by profile priority (lowest number shuts down first)
devices.sort(key=lambda d: profiles.get(d["type"], {}).get("priority", 50))

for d in devices:
    p = profiles.get(d["type"])
    if not p:
        continue

    if p["method"] == "http":
        url = p["url_template"].format(**d)
        res = subprocess.run(["curl", "-s", "-k", "--max-time", "5", url], capture_output=True, text=True)
        print(f"[NUTshell] HTTP {d['name']} ({d['ip']}): {res.stdout.strip()} {res.stderr.strip()}", flush=True)
    elif p["method"] == "ssh":
        if d.get("delay", 0) > 0 and "command_template" in p:
            cmd = p["command_template"].format(**d)
        else:
            cmd = p.get("command_no_delay", p["command_template"]).format(**d)
        res = subprocess.run(
            [
                "ssh", "-i", "/keys/nutshell_key",
                "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=5",
                f"{d['credential']}@{d['ip']}", cmd
            ],
            input=p.get("confirm_input"),
            capture_output=True,
            text=True
        )
        print(f"[NUTshell] SSH {d['name']} ({d['ip']}): {res.stdout.strip()} {res.stderr.strip()}", flush=True)
