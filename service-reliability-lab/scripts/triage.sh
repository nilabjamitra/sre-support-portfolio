#!/usr/bin/env bash
# Read-only checks against the local learning service. No sudo required.
set -u
port="${LAB_PORT:-8000}"
echo "Timestamp (UTC): $(date -u +%FT%TZ)"
echo "Process candidates:"
ps -eo pid,comm,args | awk '$2 ~ /^python([0-9.]+)?$/ && $0 ~ /service[.]py/ {print $1, $2, "(service.py)"}' || true
echo "Listening TCP sockets (when ss is installed):"
if command -v ss >/dev/null; then
  ss -ltn "sport = :$port" || true
else
  echo "ss unavailable; use curl connectivity probe below."
fi
for route in healthz readyz orders; do
  echo "$route:"
  curl -sS --max-time 3 -w ' -> HTTP %{http_code}, %{time_total}s\n' "http://127.0.0.1:$port/$route" || true
done
echo "Application counters:"
curl -fsS --max-time 3 "http://127.0.0.1:$port/metrics" | grep -E '^(lab_orders_requests_total|lab_incident_mode)' || true
if [[ -f service.log ]]; then
  echo "Last 5 local log lines:"
  tail -n 5 service.log
fi
