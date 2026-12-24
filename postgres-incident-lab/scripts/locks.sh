#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p artifacts
./scripts/db.sh < sql/05_lock_holder.sql > artifacts/holder.log 2>&1 &
holder=$!
trap 'kill "$holder" 2>/dev/null || true; wait "$holder" 2>/dev/null || true' EXIT
# Check that lock acquisition finished before launching the waiter.
# pg_sleep means holder already locked the row.
for i in {1..30}; do
  sleeping=$(./scripts/db.sh -Atc "SELECT count(*) FROM pg_stat_activity WHERE datname = current_database() AND wait_event = 'PgSleep' AND query LIKE 'SELECT pg_sleep(6)%'")
  [[ "$sleeping" -gt 0 ]] && break
  sleep 0.1
done
if [[ "${sleeping:-0}" -eq 0 ]]; then echo "Lock holder not ready" >&2; exit 1; fi
./scripts/db.sh < sql/06_lock_waiter.sql > artifacts/waiter.log 2>&1 &
waiter=$!
# Poll for actual blockers, within the 3-second lock timeout.
observed=0
for i in {1..10}; do
  ./scripts/db.sh < sql/07_blockers.sql > artifacts/blockers.txt
  if grep -Eq '\(1 row\)|\([2-9][0-9]* rows\)' artifacts/blockers.txt; then observed=1; break; fi
  sleep 0.1
done
if wait "$waiter"; then echo "Unexpected successful waiter; repeat demo" >&2; exit 1; fi
grep -q 'lock timeout' artifacts/waiter.log || { cat artifacts/waiter.log >&2; exit 1; }
wait "$holder"
[[ "$observed" -eq 1 ]] || { echo "Blocked session did not appear in observation" >&2; exit 1; }
echo "Confirmed blocked session and expected lock timeout; holder rolled back."
