import glob, json, os, subprocess
from flask import Flask, jsonify, request, redirect, render_template_string

app = Flask(__name__)
DATA_FILE = "/data/devices.json"
SETTINGS_FILE = "/data/settings.json"
PROFILES_DIR = "/profiles"
UPSMON_CONF = "/etc/nut/upsmon.conf"
PUBKEY_FILE = "/keys/nutshell_key.pub"

DEFAULT_SETTINGS = {
    "mode": "fsd",
    "battery_percent": 30,
    "runtime_minutes": 10,
    "nut_location": "localhost",
    "nut_host": "127.0.0.1",
    "nut_port": 3493,
    "nut_ups_name": "",
    "nut_user": "",
    "nut_pass": ""
}

HTML = """
<!doctype html>
<html>
<head>
  <title>NUTshell</title>
  <style>
    :root {
      --bg: #000000; --text: #ffffff; --muted: #aaaaaa; --panel: #111111; --input-bg: #1a1a1a;
      --border: #333333; --input-border: #444444; --btn-bg: #333333; --btn-hover: #444444;
      --link-del: #ff6b6b; --link-test: #4dabf7; --ok-bg: #0b2e13; --err-bg: #3b0d11;
    }
    body.light {
      --bg: #ffffff; --text: #000000; --muted: #555555; --panel: #f4f4f4; --input-bg: #ffffff;
      --border: #dddddd; --input-border: #cccccc; --btn-bg: #e0e0e0; --btn-hover: #d0d0d0;
      --link-del: #c92a2a; --link-test: #1864ab; --ok-bg: #d4edda; --err-bg: #f8d7da;
    }
    body { font-family: sans-serif; max-width: 750px; margin: 2rem auto; padding: 0 1rem; background-color: var(--bg); color: var(--text); }
    .header { display: flex; justify-content: space-between; align-items: center; }
    .panel { background: var(--panel); border: 1px solid var(--border); padding: 12px; border-radius: 4px; margin-bottom: 1rem; }
    .ups-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 10px; margin-bottom: 1rem; }
    .ups-card { background: var(--panel); border: 1px solid var(--border); border-radius: 4px; padding: 12px; }
    .ups-label { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); margin-bottom: 4px; }
    .ups-value { font-size: 1.2rem; font-weight: bold; }
    .state-ok { color: #40c057; }
    .state-warn { color: #fab005; }
    .state-err { color: #ff6b6b; }
    .form-row { margin: 6px 0; }
    textarea.pubkey { width: 100%; box-sizing: border-box; font-family: monospace; font-size: 0.85rem; resize: vertical; background-color: var(--input-bg); color: var(--text); border: 1px solid var(--input-border); border-radius: 3px; padding: 8px; }
    table { width: 100%; border-collapse: collapse; margin: 1rem 0; }
    th, td { border: 1px solid var(--border); padding: 8px; text-align: left; }
    th { background-color: var(--panel); }
    a { color: var(--link-del); text-decoration: none; margin-right: 10px; }
    a.test-link { color: var(--link-test); }
    a.move-link { color: var(--text); margin-right: 6px; }
    a:hover { text-decoration: underline; }
    input, select, button { padding: 6px; margin: 4px 0; background-color: var(--input-bg); color: var(--text); border: 1px solid var(--input-border); border-radius: 3px; }
    button { background-color: var(--btn-bg); cursor: pointer; }
    button:hover { background-color: var(--btn-hover); }
    .test-ok { background: var(--ok-bg); border: 1px solid #28a745; padding: 10px; border-radius: 4px; margin-bottom: 1rem; }
    .test-err { background: var(--err-bg); border: 1px solid #dc3545; padding: 10px; border-radius: 4px; margin-bottom: 1rem; }
  </style>
</head>
<body>
  <div class="header">
    <h1>NUTshell</h1>
    <button id="theme-toggle" type="button" onclick="toggleTheme()">Switch to Light Mode</button>
  </div>

  <h2>UPS Status</h2>
  <div id="ups-container">
    {% if ups.error %}
    <div class="test-err">{{ ups.error }}</div>
    {% else %}
    <div class="ups-grid">
      <div class="ups-card">
        <div class="ups-label">Power State</div>
        <div class="ups-value {{ ups.state_class }}">{{ ups.status }}</div>
      </div>
      <div class="ups-card">
        <div class="ups-label">Battery Charge</div>
        <div class="ups-value">{{ ups.charge }}</div>
      </div>
      <div class="ups-card">
        <div class="ups-label">Time Remaining</div>
        <div class="ups-value">{{ ups.runtime }}</div>
      </div>
      {% if ups.load %}
      <div class="ups-card">
        <div class="ups-label">UPS Load</div>
        <div class="ups-value">{{ ups.load }}</div>
      </div>
      {% endif %}
    </div>
    {% endif %}
  </div>

  {% if test_result %}
  <div class="{{ 'test-ok' if test_ok else 'test-err' }}">{{ test_result }}</div>
  {% endif %}

  <h2>Settings</h2>
  <div class="panel">
    <form method="POST" action="/settings">
      <h3>NUT Server</h3>
      <div class="form-row">
        <label>Server Location:
          <select id="nut-location" name="nut_location" onchange="updateNutInputs(true)">
            <option value="localhost" {{ 'selected' if settings.nut_location == 'localhost' }}>Localhost (127.0.0.1)</option>
            <option value="custom" {{ 'selected' if settings.nut_location == 'custom' }}>Custom IP</option>
            <option value="synology" {{ 'selected' if settings.nut_location == 'synology' }}>Synology DSM (Local)</option>
          </select>
        </label>
      </div>

      <div id="nut-host-field" class="form-row" style="display: none;">
        <label>NUT Server IP / Hostname:
          <input id="nut-host" name="nut_host" value="{{ settings.nut_host }}" placeholder="e.g. 192.168.1.50">
        </label>
      </div>

      <div class="form-row">
        <label>Port:
          <input id="nut-port" name="nut_port" type="number" min="1" max="65535" value="{{ settings.nut_port }}" style="width: 80px;">
        </label>
        <label style="margin-left: 12px;">UPS Name:
          <input id="nut-ups-name" name="nut_ups_name" value="{{ settings.nut_ups_name }}" placeholder="e.g. ups" style="width: 120px;" required>
        </label>
      </div>

      <div class="form-row">
        <label>Username:
          <input id="nut-user" name="nut_user" value="{{ settings.nut_user }}" placeholder="NUT user" style="width: 130px;" required>
        </label>
        <label style="margin-left: 12px;">Password:
          <input id="nut-pass" name="nut_pass" type="password" value="{{ settings.nut_pass }}" placeholder="NUT password" style="width: 130px;" required>
        </label>
      </div>

      <hr style="border: 0; border-top: 1px solid var(--border); margin: 14px 0;">

      <h3>Shutdown Trigger</h3>
      <div class="form-row">
        <label>Trigger Mode:
          <select id="trigger-mode" name="mode" onchange="updateTriggerInputs()">
            <option value="fsd" {{ 'selected' if settings.mode == 'fsd' }}>Follow NUT Server FSD</option>
            <option value="battery" {{ 'selected' if settings.mode == 'battery' }}>Battery Percentage Threshold</option>
            <option value="runtime" {{ 'selected' if settings.mode == 'runtime' }}>Remaining Runtime Threshold</option>
          </select>
        </label>
      </div>

      <div id="battery-field" class="form-row" style="display: none;">
        <label>Battery Threshold (%):
          <input name="battery_percent" type="number" min="1" max="99" value="{{ settings.battery_percent }}" style="width: 70px;">
        </label>
      </div>

      <div id="runtime-field" class="form-row" style="display: none;">
        <label>Runtime Threshold (min):
          <input name="runtime_minutes" type="number" min="1" max="240" value="{{ settings.runtime_minutes }}" style="width: 70px;">
        </label>
      </div>

      <button type="submit">Save Settings</button>
    </form>
  </div>

  <h2>SSH Public Key</h2>
  <div class="panel">
    <div style="font-size: 0.85rem; color: var(--muted); margin-bottom: 6px;">
      Copy this key to your SSH-based devices (e.g., Juniper switches or Linux servers):
    </div>
    <textarea id="ssh-pubkey" class="pubkey" rows="3" readonly>{{ pubkey }}</textarea>
    <button id="copy-key-btn" type="button" onclick="copyPubKey()">Copy Public Key</button>
  </div>

  <h2>Configured Devices (Shutdown Order)</h2>
  <table>
    <tr><th>#</th><th>Name</th><th>OS Profile</th><th>IP</th><th>Delay (min)</th><th>Actions</th></tr>
    {% for d in devices %}
    <tr>
      <td>
        {{ loop.index }}
        {% if not loop.first %}<a class="move-link" href="/move/{{ loop.index0 }}/up" title="Move Up">▲</a>{% endif %}
        {% if not loop.last %}<a class="move-link" href="/move/{{ loop.index0 }}/down" title="Move Down">▼</a>{% endif %}
      </td>
      <td>{{ d.name }}</td>
      <td>{{ profiles.get(d.type, {}).get('name', d.type) }}</td>
      <td>{{ d.ip }}</td>
      <td>{{ d.delay }}</td>
      <td>
        <a class="test-link" href="/test/{{ loop.index0 }}">Test</a>
        <a href="/delete/{{ loop.index0 }}">Remove</a>
      </td>
    </tr>
    {% endfor %}
  </table>

  <h3>Add Device</h3>
  <form method="POST" action="/add">
    <input name="name" placeholder="Device Name (e.g. Core Switch)" required><br>
    <select name="type">
      {% for pid, p in profiles.items() %}
      <option value="{{ pid }}">{{ p.name }}</option>
      {% endfor %}
    </select><br>
    <input name="ip" placeholder="IP Address" required><br>
    <input name="credential" placeholder="SSH User or API Key" required style="width: 300px;"><br>
    <input name="delay" type="number" value="0" min="0" style="width: 80px;"> Delay in minutes (if supported)<br>
    <button type="submit">Add Device</button>
  </form>

  <script>
    const btn = document.getElementById("theme-toggle");
    function applyTheme(theme) {
      if (theme === "light") {
        document.body.classList.add("light");
        btn.textContent = "Switch to Dark Mode";
      } else {
        document.body.classList.remove("light");
        btn.textContent = "Switch to Light Mode";
      }
    }
    function toggleTheme() {
      const next = document.body.classList.contains("light") ? "dark" : "light";
      localStorage.setItem("theme", next);
      applyTheme(next);
    }
    applyTheme(localStorage.getItem("theme") || "dark");

    function copyPubKey() {
      const field = document.getElementById("ssh-pubkey");
      const copyBtn = document.getElementById("copy-key-btn");
      field.select();
      navigator.clipboard.writeText(field.value).then(() => {
        copyBtn.textContent = "Copied!";
        setTimeout(() => { copyBtn.textContent = "Copy Public Key"; }, 2000);
      }).catch(() => {
        document.execCommand("copy");
        copyBtn.textContent = "Copied!";
        setTimeout(() => { copyBtn.textContent = "Copy Public Key"; }, 2000);
      });
    }

    let prevLocation = document.getElementById("nut-location").value;
    function updateNutInputs(userChanged) {
      const loc = document.getElementById("nut-location").value;
      const hostField = document.getElementById("nut-host-field");
      const hostInput = document.getElementById("nut-host");
      const portInput = document.getElementById("nut-port");
      const upsInput = document.getElementById("nut-ups-name");
      const userInput = document.getElementById("nut-user");
      const passInput = document.getElementById("nut-pass");

      hostField.style.display = (loc === "custom") ? "block" : "none";

      if (userChanged) {
        if (loc === "synology") {
          hostInput.value = "127.0.0.1";
          portInput.value = "3493";
          upsInput.value = "ups";
          userInput.value = "monuser";
          passInput.value = "secret";
        } else if (prevLocation === "synology") {
          if (loc === "custom" && hostInput.value === "127.0.0.1") hostInput.value = "";
          if (upsInput.value === "ups") upsInput.value = "";
          if (userInput.value === "monuser") userInput.value = "";
          if (passInput.value === "secret") passInput.value = "";
        }
      }
      prevLocation = loc;
    }
    updateNutInputs(false);

    function updateTriggerInputs() {
      const mode = document.getElementById("trigger-mode").value;
      document.getElementById("battery-field").style.display = (mode === "battery") ? "block" : "none";
      document.getElementById("runtime-field").style.display = (mode === "runtime") ? "block" : "none";
    }
    updateTriggerInputs();

    function escapeHtml(str) {
      return String(str).replace(/[&<>"']/g, m => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
      }[m]));
    }

    async function refreshUps() {
      try {
        const res = await fetch("/api/ups", { cache: "no-store" });
        const ups = await res.json();
        const container = document.getElementById("ups-container");

        if (ups.error) {
          container.innerHTML = `<div class="test-err">${escapeHtml(ups.error)}</div>`;
          return;
        }

        const loadCard = ups.load
          ? `<div class="ups-card"><div class="ups-label">UPS Load</div><div class="ups-value">${escapeHtml(ups.load)}</div></div>`
          : "";

        container.innerHTML = `
          <div class="ups-grid">
            <div class="ups-card">
              <div class="ups-label">Power State</div>
              <div class="ups-value ${escapeHtml(ups.state_class)}">${escapeHtml(ups.status)}</div>
            </div>
            <div class="ups-card">
              <div class="ups-label">Battery Charge</div>
              <div class="ups-value">${escapeHtml(ups.charge)}</div>
            </div>
            <div class="ups-card">
              <div class="ups-label">Time Remaining</div>
              <div class="ups-value">${escapeHtml(ups.runtime)}</div>
            </div>
            ${loadCard}
          </div>`;
      } catch (e) {}
    }

    setInterval(refreshUps, 5000);
  </script>
</body>
</html>
"""

def load_pubkey():
    if not os.path.exists(PUBKEY_FILE):
        return "Public key not found. Restart the container to generate one."
    with open(PUBKEY_FILE, "r") as f:
        return f.read().strip()

def load_profiles():
    profiles = {}
    for path in sorted(glob.glob(f"{PROFILES_DIR}/*.json")):
        with open(path, "r") as f:
            p = json.load(f)
            profiles[p["id"]] = p
    return profiles

def load_devices():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_devices(devices):
    with open(DATA_FILE, "w") as f:
        json.dump(devices, f, indent=2)

def load_settings():
    if not os.path.exists(SETTINGS_FILE):
        return DEFAULT_SETTINGS.copy()
    with open(SETTINGS_FILE, "r") as f:
        return {**DEFAULT_SETTINGS, **json.load(f)}

def get_nut_target(settings):
    if not settings.get("nut_ups_name"):
        return None
    host = "127.0.0.1" if settings["nut_location"] in ("synology", "localhost") else settings["nut_host"].strip()
    return f"{settings['nut_ups_name']}@{host}:{settings['nut_port']}"

def write_upsmon_conf(settings):
    target = get_nut_target(settings)
    if not target or not settings.get("nut_user") or not settings.get("nut_pass"):
        return
    conf = (
        f"MONITOR {target} 1 {settings['nut_user']} {settings['nut_pass']} secondary\n"
        f"MINSUPPLIES 1\n"
        f'SHUTDOWNCMD "/usr/bin/python3 /app/shutdown.py --source fsd"\n'
        f"POLLFREQ 5\n"
        f"POLLFREQALERT 5\n"
        f"HOSTSYNC 15\n"
        f"DEADTIME 15\n"
        f"POWERDOWNFLAG /etc/killpower\n"
        f"RBWARNTIME 43200\n"
        f"NOCOMMWARNTIME 300\n"
        f"FINALDELAY 0\n"
    )
    with open(UPSMON_CONF, "w") as f:
        f.write(conf)

def save_settings(settings):
    with open(SETTINGS_FILE, "w") as f:
        json.dump(settings, f, indent=2)
    write_upsmon_conf(settings)
    res = subprocess.run(["upsmon", "-c", "reload"])
    if res.returncode != 0:
        subprocess.run(["upsmon"])

def format_runtime(seconds_str):
    try:
        total = int(float(seconds_str))
        hrs, rem = divmod(total, 3600)
        mins, secs = divmod(rem, 60)
        return f"{hrs}:{mins:02d}:{secs:02d}" if hrs > 0 else f"{mins}:{secs:02d}"
    except Exception:
        return "N/A"

def get_ups_status():
    try:
        target = get_nut_target(load_settings())
        if not target:
            return {"error": "NUT server not configured yet. Enter your settings below and click Save Settings."}
        out = subprocess.check_output(["upsc", target], text=True, stderr=subprocess.STDOUT)
        data = {}
        for line in out.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                data[k.strip()] = v.strip()

        raw_status = data.get("ups.status", "").split()
        status_map = {
            "OL": "Online (AC)",
            "OB": "On Battery",
            "LB": "Low Battery",
            "CHRG": "Charging",
            "DISCHRG": "Discharging",
            "FSD": "Forced Shutdown"
        }
        readable_status = " · ".join(status_map.get(code, code) for code in raw_status) or "Unknown"

        if "LB" in raw_status or "FSD" in raw_status:
            state_class = "state-err"
        elif "OB" in raw_status:
            state_class = "state-warn"
        else:
            state_class = "state-ok"

        load_str = None
        if "ups.load" in data:
            try:
                load_pct = float(data["ups.load"])
                if "ups.realpower" in data:
                    watts = int(round(float(data["ups.realpower"])))
                    load_str = f"{data['ups.load']}% ({watts} W)"
                elif "ups.realpower.nominal" in data:
                    watts = int(round((load_pct / 100.0) * float(data["ups.realpower.nominal"])))
                    load_str = f"{data['ups.load']}% (~{watts} W)"
                else:
                    load_str = f"{data['ups.load']}%"
            except Exception:
                load_str = f"{data['ups.load']}%"

        return {
            "error": None,
            "status": readable_status,
            "state_class": state_class,
            "charge": f"{data['battery.charge']}%" if "battery.charge" in data else "N/A",
            "runtime": format_runtime(data["battery.runtime"]) if "battery.runtime" in data else "N/A",
            "load": load_str
        }
    except Exception as e:
        return {"error": f"Error reading UPS: {e}"}

@app.route("/api/ups")
def api_ups():
    return jsonify(get_ups_status())

@app.route("/")
def index():
    return render_template_string(
        HTML,
        devices=load_devices(),
        profiles=load_profiles(),
        settings=load_settings(),
        ups=get_ups_status(),
        pubkey=load_pubkey(),
        test_result=None,
        test_ok=False
    )

@app.route("/settings", methods=["POST"])
def update_settings():
    loc = request.form.get("nut_location", "localhost")
    if loc == "synology":
        host, port, ups_name, user, pw = "127.0.0.1", 3493, "ups", "monuser", "secret"
    else:
        host = "127.0.0.1" if loc == "localhost" else request.form.get("nut_host", "").strip()
        port = int(request.form.get("nut_port", 3493))
        ups_name = request.form.get("nut_ups_name", "").strip()
        user = request.form.get("nut_user", "").strip()
        pw = request.form.get("nut_pass", "")

    save_settings({
        "mode": request.form.get("mode", "fsd"),
        "battery_percent": int(request.form.get("battery_percent", 30)),
        "runtime_minutes": int(request.form.get("runtime_minutes", 10)),
        "nut_location": loc,
        "nut_host": host,
        "nut_port": port,
        "nut_ups_name": ups_name,
        "nut_user": user,
        "nut_pass": pw
    })
    return redirect("/")

@app.route("/move/<int:idx>/<direction>")
def move_device(idx, direction):
    devices = load_devices()
    if direction == "up" and 0 < idx < len(devices):
        devices[idx - 1], devices[idx] = devices[idx], devices[idx - 1]
        save_devices(devices)
    elif direction == "down" and 0 <= idx < len(devices) - 1:
        devices[idx + 1], devices[idx] = devices[idx], devices[idx + 1]
        save_devices(devices)
    return redirect("/")

@app.route("/test/<int:idx>")
def test_device(idx):
    devices = load_devices()
    profiles = load_profiles()
    test_result, test_ok = "Device not found.", False

    if 0 <= idx < len(devices):
        d = devices[idx]
        p = profiles.get(d["type"], {})
        method = p.get("method")

        if method == "http" and "test_url_template" in p:
            url = p["test_url_template"].format(**d)
            res = subprocess.run(["curl", "-s", "-k", "--max-time", "5", url], capture_output=True, text=True)
            if res.returncode == 0 and 'status="success"' in res.stdout:
                test_result, test_ok = f"{d['name']} ({d['ip']}): HTTP API connection and key verified.", True
            else:
                test_result = f"{d['name']} ({d['ip']}): HTTP test failed. {res.stderr.strip() or res.stdout[:120]}"
        elif method == "ssh" and "test_command" in p:
            res = subprocess.run(
                [
                    "ssh", "-i", "/keys/nutshell_key",
                    "-o", "StrictHostKeyChecking=no", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5",
                    f"{d['credential']}@{d['ip']}", p["test_command"]
                ],
                capture_output=True, text=True
            )
            if res.returncode != 255:
                test_result, test_ok = f"{d['name']} ({d['ip']}): SSH authentication succeeded.", True
            else:
                test_result = f"{d['name']} ({d['ip']}): SSH connection/auth failed. {res.stderr.strip()}"
        else:
            test_result = f"{d['name']}: No test command defined in profile '{d['type']}'."

    return render_template_string(
        HTML,
        devices=devices,
        profiles=profiles,
        settings=load_settings(),
        ups=get_ups_status(),
        pubkey=load_pubkey(),
        test_result=test_result,
        test_ok=test_ok
    )

@app.route("/add", methods=["POST"])
def add():
    devices = load_devices()
    devices.append({
        "name": request.form["name"],
        "type": request.form["type"],
        "ip": request.form["ip"],
        "credential": request.form["credential"],
        "delay": int(request.form.get("delay", 0))
    })
    save_devices(devices)
    return redirect("/")

@app.route("/delete/<int:idx>")
def delete(idx):
    devices = load_devices()
    if 0 <= idx < len(devices):
        devices.pop(idx)
        save_devices(devices)
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8095)
