FROM alpine:latest
RUN apk add --no-cache nut openssh-client openssh-keygen curl python3 py3-flask py3-gunicorn
WORKDIR /app
COPY app.py shutdown.py monitor.py entrypoint.sh /app/
RUN chmod +x /app/entrypoint.sh /app/shutdown.py /app/monitor.py
CMD ["/app/entrypoint.sh"]
