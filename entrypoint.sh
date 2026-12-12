#!/bin/sh
mkdir -p /keys
if [ ! -f /keys/nutshell_key ]; then
  ssh-keygen -t rsa -b 4096 -f /keys/nutshell_key -N "" -C "nutshell"
  chmod 600 /keys/nutshell_key
fi

python3 -c "import app; app.write_upsmon_conf(app.load_settings())"
upsmon
python3 /app/monitor.py &
exec gunicorn --bind 0.0.0.0:8095 --workers 2 app:app
