#!/usr/bin/env bash
set -Eeuo pipefail

export HOME=/var/lib/noema
: "${PORT:=10000}"
: "${NOEMA_JOBS_DB:=/var/lib/noema/noema-jobs.sqlite3}"
: "${NOEMA_INTAKE_DIR:=/var/lib/noema/intake}"
: "${NOEMA_MAX_UPLOAD_BYTES:=52428800}"

if [[ -z "${NOEMA_UPLOAD_TOKEN:-}" || ${#NOEMA_UPLOAD_TOKEN} -lt 32 ]]; then
  echo "NOEMA_UPLOAD_TOKEN must be configured with at least 32 characters." >&2
  exit 2
fi
if [[ -z "${NOEMA_CORS_ORIGINS:-}" ]]; then
  echo "NOEMA_CORS_ORIGINS must contain the exact HTTPS frontend origin." >&2
  exit 2
fi

mkdir -p "$(dirname "$NOEMA_JOBS_DB")" "$NOEMA_INTAKE_DIR" /var/lib/noema/caddy
chown noema:noema /var/lib/noema "$NOEMA_INTAKE_DIR" /var/lib/noema/caddy

gosu noema python -m noema_core.service \
  --db "$NOEMA_JOBS_DB" --intake-dir "$NOEMA_INTAKE_DIR" &
worker_pid=$!

gosu noema python -m noema_core.upload_api \
  --host 127.0.0.1 --port 8766 --db "$NOEMA_JOBS_DB" \
  --intake-dir "$NOEMA_INTAKE_DIR" --max-upload-bytes "$NOEMA_MAX_UPLOAD_BYTES" &
api_pid=$!

gosu noema caddy run --config /etc/caddy/Caddyfile --adapter caddyfile &
proxy_pid=$!

shutdown() {
  kill "$worker_pid" "$api_pid" "$proxy_pid" 2>/dev/null || true
  wait "$worker_pid" "$api_pid" "$proxy_pid" 2>/dev/null || true
}
trap shutdown TERM INT

set +e
wait -n "$worker_pid" "$api_pid" "$proxy_pid"
status=$?
set -e
echo "A NOEMA runtime process exited; stopping the combined service." >&2
shutdown
exit "$status"
