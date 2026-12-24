#!/usr/bin/env bash
set -euo pipefail
BASE="http://127.0.0.1:${LAB_PORT:-8000}"
mode() { curl -fsS -X POST "$BASE/lab/mode/$1" >/dev/null; }
probe() { curl -sS --max-time 3 -o /dev/null -w '%{http_code} %{time_total}s\n' "$BASE/orders"; }
trap 'mode normal || true' EXIT
curl -fsS "$BASE/healthz"; echo
echo "Normal (5 requests):"; mode normal
for i in {1..5}; do probe; done
echo "Injected slow mode (5 requests):"; mode slow
for i in {1..5}; do probe; done
echo "Injected failure (5 requests):"; mode error
for i in {1..5}; do probe; done
echo "Health vs readiness:"
curl -sS -w ' -> %{http_code}\n' "$BASE/healthz"
curl -sS -w ' -> %{http_code}\n' "$BASE/readyz"
echo "Recovery (5 requests):"; mode normal
for i in {1..5}; do probe; done
curl -fsS "$BASE/metrics" | grep -E '^(lab_orders_requests_total|lab_orders_duration_seconds_bucket|lab_incident_mode)'
