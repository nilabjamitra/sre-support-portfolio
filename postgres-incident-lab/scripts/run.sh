#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p artifacts
if [[ "${LAB_DB_MODE:-compose}" != "local" ]]; then
  docker compose up -d --wait
fi
./scripts/db.sh < sql/01_seed.sql
./scripts/db.sh -At < sql/02_explain.sql > artifacts/before.json
./scripts/db.sh < sql/03_index.sql
./scripts/db.sh -At < sql/02_explain.sql > artifacts/after.json
./scripts/db.sh < sql/04_validate.sql | tee artifacts/validation.txt
python3 scripts/report.py artifacts/before.json artifacts/after.json --output artifacts/plan_report.md
./scripts/locks.sh
echo "Inspect artifacts/plan_report.md, validation.txt, blockers.txt, waiter.log."
