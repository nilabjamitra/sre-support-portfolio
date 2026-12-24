#!/usr/bin/env bash
# Scoped to a dedicated, disposable lab DB. No arbitrary database URL.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "${LAB_DB_MODE:-compose}" == "local" ]]; then
  # For CI / locally created disposable database ONLY.
  export PGPASSWORD="${LAB_DB_PASSWORD:-local-lab-only}"
  exec psql -X -h 127.0.0.1 -p "${LAB_DB_PORT:-55432}" -U lab -d incident_lab -v ON_ERROR_STOP=1 "$@"
fi
exec docker compose exec -T db psql -X -U lab -d incident_lab -v ON_ERROR_STOP=1 "$@"
