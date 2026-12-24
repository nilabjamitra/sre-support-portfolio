# Service Reliability Lab

A reproducible, **AI-assisted learning lab** for junior production support and site reliability engineering. It uses synthetic orders, not real customer, employer or production data. The implementation and recorded evidence were generated and tested with AI assistance; they are not evidence of independently performed work or experience with production Grafana, Prometheus or Linux administration.

## What is included

- A dependency-free Python HTTP service with liveness, readiness and a synthetic orders endpoint.
- Structured JSON event logs, HTTP status counters, latency histogram and incident-mode gauges.
- Reproducible local failure and latency simulation, recovery, and a read-only Linux triage script.
- Optional Docker Compose with Prometheus and a provisioned Grafana dashboard, including request rate, error ratio and estimated p95 latency.
- Three integration tests and a GitHub Actions workflow configuration.

```text
curl / scripts --> Python service --> JSON log file
                       |
                     /metrics
                       |
                   Prometheus --> Grafana
```

## Run the basic lab (no Docker required)

Requirements: Python 3.10+, Bash and curl. Linux, macOS or Windows with WSL are suitable. On Linux, `ps` and `ss` provide process/socket information; installation of other tools is not required. Choose another unused local port if 8000 is occupied.

Terminal 1 (from repo root):

```bash
python3 service.py > service.log 2>&1
```

Terminal 2:

```bash
curl -i http://127.0.0.1:8000/healthz
curl -i http://127.0.0.1:8000/readyz
curl -i http://127.0.0.1:8000/orders
bash scripts/triage.sh
bash scripts/drill.sh
python3 -m unittest discover -s tests -v
```

Stop the service with Ctrl+C in terminal 1. To use another port, start `python3 service.py --port 8001 > service.log 2>&1`, then prefix scripts with `LAB_PORT=8001`.

## Incident drill

1. Request five synthetic orders while the service is normal. Expect HTTP 200.
2. Enable slow mode (`curl -X POST http://127.0.0.1:8000/lab/mode/slow`). Expect HTTP 200 with ~0.35s additional server delay.
3. Enable error mode (`curl -X POST http://127.0.0.1:8000/lab/mode/error`). Order requests and readiness now return 503; liveness still succeeds. The process is alive but the service is not ready.
4. Run `bash scripts/triage.sh`, inspect `tail -n 10 service.log` and look for the synthetic mode and request IDs.
5. Recover (`curl -X POST http://127.0.0.1:8000/lab/mode/normal`), verify HTTP 200 readiness and send another five orders. `drill.sh` does this sequence automatically, including returning to normal when the script exits.
6. Record your own timings and observations in a local incident note rather than presenting the provided test output as your own.

## Optional monitoring stack

Requires Docker Engine or Docker Desktop with Compose v2. **Do not deploy publicly.** The lab control endpoints have no authentication; host ports are bound to 127.0.0.1. Anonymous Grafana viewer access is intended only for this disposable local stack. Services within the Compose network can talk directly to one another.

```bash
docker compose up -d
docker compose ps
bash scripts/drill.sh
docker compose logs service
```

- Prometheus: http://127.0.0.1:9090 — query `up{job="synthetic-orders"}`
- Grafana: http://127.0.0.1:3000 — open **Learning lab → Synthetic orders – reliability drill**.
- For a visible time series (not just a short spike), run a 60-request stream in a separate terminal while switching modes in another:

```bash
for i in {1..60}; do curl -sS -o /dev/null -w '%{http_code} %{time_total}s\n' http://127.0.0.1:8000/orders; sleep 1; done
```

Wait at least 30 seconds for rate windows to warm up. Example queries:

- Orders per second: `sum(rate(lab_orders_requests_total[30s]))`
- Failure ratio: `100 * sum(rate(lab_orders_requests_total{status="503"}[30s])) / (sum(rate(lab_orders_requests_total[30s])) > 0)` (no traffic gives no data, not misleading 0%).
- Approximate p95: `histogram_quantile(0.95, sum by (le) (rate(lab_orders_duration_seconds_bucket[30s])))` (bucket approximation, not exact request latency).
- The scrape target's own availability (`up`) is separate from the orders endpoint's errors.

Restore normal mode and stop the demonstration using `docker compose down`. Docker and Grafana/Prometheus UI were not available in the original test environment, so the included stack configuration should be verified locally before claiming hands-on use.

## Runbook: investigate an unavailable service

| Check | Decision point |
| --- | --- |
| Record UTC time, expected/observed behavior and user impact | A single request is not enough to infer broad impact. |
| `ps -ef`, `ss -ltn`, `curl` | No process/listener means investigate startup; a listening process with 503 means investigate readiness/application health. |
| Compare health, readiness and orders HTTP codes | Liveness alone is not service availability. |
| Review structured logs and request IDs | In this controlled exercise mode-change event explains the synthetic failures. In a real incident validate root cause. |
| Inspect request error ratio and latency | Independent signals; counters are cumulative and a rate window is time-bound. |
| Recover only the known synthetic mode | Verify readiness and several successful requests; record evidence and escalate if real cause is outside your authority. |

Never use the synthetic mutation endpoint on another system. Never collect secrets, internal hostnames or customer data for a public portfolio.

## Verified evidence

The `evidence/` folder contains actual output from running the three integration tests, the CLI drill and a short sample of synthetic service logs in the development environment. On a fresh process the drill makes 20 orders: 15 return 200, five return 503. Timings vary by machine. These are synthetic observations, not production availability, SLA, MTTR or impact. No test execution by the applicant is implied.

## Interview practice (do this personally before résumé submission)

- Explain why `/healthz` stays at HTTP 200 when `/readyz` is 503.
- Reproduce the drill and identify a specific failed request in the structured logs. What confirms mode change, and what does not?
- Show the Linux command used to see the listener and the distinction between a process and a listening socket.
- Explain why cumulative counters require a rate window and how histogram-based p95 is estimated.
- Change one test yourself, rerun it and explain the result.
- If Docker is available, complete the optional dashboard walkthrough, and record your own chart or query evidence.

Honest résumé wording after personal reproduction: "AI-assisted service reliability learning lab — reproduced synthetic HTTP 503/latency incidents, investigated local process/HTTP/log evidence, and verified recovery with integration tests." Only add Prometheus/Grafana hands-on wording after completing the optional stack exercise. Until then, label it a provided learning lab rather than completed personal work.
