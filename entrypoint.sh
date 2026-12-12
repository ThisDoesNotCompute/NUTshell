#!/bin/sh
python3 -c "import app; app.write_upsmon_conf(app.load_settings())"
upsmon
python3 /app/monitor.py &
exec gunicorn --bind 0.0.0.0:8095 --workers 2 app:app
