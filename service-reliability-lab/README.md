# Service Reliability Lab

AI-assisted learning lab using synthetic incidents only. Full runnable source, detailed runbook, tests, Prometheus and Grafana configuration are in the [portfolio ZIP](../SRE%20Support%20Portfolio%20Labs.zip).

## Practice
- Start the Python HTTP service and compare health, readiness and orders endpoints.
- Reproduce controlled HTTP 503 and latency, inspect structured JSON logs, check the Linux process/listener, then verify recovery.
- Optional local Docker Compose starts Prometheus and Grafana. Record your own evidence before claiming hands-on use.

## Verified authoring output
Three HTTP integration tests passed; a 20-request synthetic drill returned 15 HTTP 200 and five HTTP 503. The optional Docker/monitoring stack was not run in the authoring environment. The applicant’s own walkthrough is pending; this is not production experience.
