# PostgreSQL Incident Diagnostics Lab

A small, reproducible **AI-assisted learning lab**, using fictional commerce orders and a disposable PostgreSQL 16 database. This is not employer data, a real outage, or a claim of production database administration experience. The code provides exercises to run, inspect, explain, and extend.

## What you will investigate

| Exercise | Signal | Diagnostic |
|---|---|---|
| Slow customer-order lookup | Sequential scan or sorting | EXPLAIN ANALYZE, buffers, composite index |
| Blocked transaction | Lock timeout and waiting PID | pg_stat_activity, pg_blocking_pids |
| Data correctness | Counts and aggregate mismatch | SQL validation, status distribution, distinct keys |

The dataset consists of 60,000 deterministic synthetic orders. The index is specifically designed for the equality predicate on customer_id and the time-range / descending date lookup. The planner can choose a different plan: inspect the result rather than assuming a speedup.

## Run locally (Docker Desktop / Linux)

Prerequisites: Docker Compose v2, Python 3.10+, Bash (WSL or Git Bash on Windows). No paid account or hosted service is needed. In a terminal inside this folder:

```bash
docker compose version
python3 --version
./scripts/run.sh
```

Docker starts a private, loopback-only PostgreSQL instance, using port 55432. The first run may need internet to download the image. The script recreates only the lab's synthetic table, then records genuine query plans and runs a bounded two-session lock drill. It may take a minute on the first run.

**Do not target a work database.** The default connector uses only the Compose service. The local mode is solely for a disposable database explicitly set up with database name incident_lab, user lab, and a loopback port. Never override the lab credentials to match a live system. The included password is for the local disposable instance, not a production secret.

### Inspect the evidence

- Open `artifacts/plan_report.md`: before/after plan nodes, wall-clock execution and planning time, buffer counts, row count.
- Review `artifacts/before.json` and `artifacts/after.json`. PostgreSQL reports actual rows, loops and planner costs. Costs are not milliseconds.
- Open `artifacts/validation.txt`: the total and distinct order counts should both be 60,000, invalid amounts zero, and status totals should add up to total orders.
- Review `artifacts/blockers.txt` and `artifacts/waiter.log`: a blocked session should show a nonempty list of blocking PIDs; the waiter should fail with lock timeout. The holder rolls back without writing anything.

The report compares returned row counts but that alone does not prove exact row equivalence. To confirm results, rerun the lookup without EXPLAIN and compare order IDs before and after. Repeat both plans under comparable cache conditions before treating timing differences as meaningful.

## Manual steps for Linux troubleshooting practice

Start Compose and load the dataset (these commands are also executed by the run script).

```bash
docker compose up -d --wait
./scripts/db.sh < sql/01_seed.sql
docker compose ps
docker compose logs --tail 20 db
./scripts/db.sh -c 'SELECT current_database(), current_user, version();'
./scripts/db.sh -At < sql/02_explain.sql
./scripts/db.sh < sql/03_index.sql
./scripts/db.sh -At < sql/02_explain.sql
./scripts/db.sh < sql/04_validate.sql
./scripts/locks.sh
```

If the DB cannot be reached: verify container status, review logs for startup errors, check the service is listening on loopback with `ss -ltn` on Linux, test `docker compose exec db pg_isready -U lab -d incident_lab`, and retry after the healthcheck succeeds. If the port is taken, stop the unrelated conflicting service only if it is yours, or change the local port mapping in compose.yaml. Do not expose the lab publicly.

Clean up when finished:

```bash
docker compose down -v
```

This deletes the disposable local container and its data, not work databases.

## Incident runbook (simulated)

1. Establish symptoms and scope: customer lookup is slow; record UTC time, query and observed latency; determine whether specific queries or all traffic are affected.
2. Check database availability, process status and connection errors. Keep remediation out of scope if the impact is unknown.
3. Capture a read-only plan on synthetic data. EXPLAIN ANALYZE **executes** the query, so avoid using it blindly on expensive or write queries in production.
4. Identify full scans, high rows removed, sorts or high buffer access. Design a candidate index; consider write overhead and disk space.
5. Compare plans with repeated runs and validate row-level outputs. Avoid citing a measured speedup without your own reproducible output.
6. Inspect locks: use pg_blocking_pids to establish the chain and communicate. Do not kill database sessions without owner approval; in this lab the holder releases naturally and the waiter times out.
7. Record mitigation, validation, remaining risk, rollback, timestamps and next action. Escalate to the DB owner when investigation exceeds your access.
8. If desired, propose a longer-term alert on excessive query latency or lock wait; distinguish a proposal from deployed monitoring.

## Practice interview

- What does EXPLAIN ANALYZE reveal that EXPLAIN does not? Why must you be careful?
- Why is (customer_id, created_at DESC) a better index for this query than an index on amount?
- What is the difference between a blocked query and a deadlock? Which PID is blocking this transaction? How would you check?
- Why might the second run be faster even without an index? How would you make your comparison fair?
- What evidence proves resolution? Which validation gaps remain?
- What tradeoff does a new index impose on insert/update workloads?
- What would go into your escalation note if the database owner must intervene?

Write your own incident note from your actual run. Use the project as a portfolio example only after you have personally reproduced and understood the outputs. Be clear it's a synthetic learning environment and AI-assisted.

## Tests and CI

```bash
python3 -m unittest discover -s tests -v
bash -n scripts/*.sh
```

The parser unit tests use small invented EXPLAIN JSON fixtures; they are **not benchmark measurements**. The CI workflow is configured for a real PostgreSQL 16 service, runs the exercise and uploads diagnostic artifacts, but CI execution is not claimed until it runs on GitHub.

Verification: parser tests and Bash syntax checks passed in the authoring environment. PostgreSQL/Docker were unavailable there, so the actual database exercise and CI execution remain to be verified on the learner's computer or in GitHub Actions.
