# Application Support & SRE Portfolio Labs

Two hands-on practice projects for junior application production support and site reliability engineering. All incidents and datasets are simulated. These labs were prepared and tested with AI assistance; the applicant's own walkthrough and incident notes are pending. They do not represent production work, independent experience, or any employer's systems.

## Start here

| Lab | Tools | What to practice |
|---|---|---|
| [Service Reliability Lab](service-reliability-lab/) | Python, Bash, Linux, Prometheus, Grafana | HTTP health/readiness, structured logs, latency, synthetic 503s, process/socket inspection, recovery |
| [PostgreSQL Incident Diagnostics Lab](postgres-incident-lab/) | PostgreSQL, SQL, Python, Bash, Docker | Query plans, composite indexes, locking, validation, escalation |

1. Start with the service lab's basic Python-only walkthrough; no Docker required.
2. Record your own evidence for a synthetic 503 and its recovery.
3. Run the database lab with Docker and capture both query plans and the lock drill.
4. Only claim hands-on monitoring after running the optional dashboard stack; never imply these were real incidents.
5. In your own incident notes, describe what you observed, how you narrowed the issue down, what you changed, how you verified recovery, and what you would escalate in a real system.

## Verification

The service lab's three integration tests and CLI incident drill ran successfully in the authoring environment. The database lab's two parser tests and Bash syntax checks passed. Docker and PostgreSQL were unavailable in the authoring environment, so the optional monitoring stack and actual database exercises remain to be verified. The GitHub Actions configuration is provided but has not run on GitHub. See each lab's README for details.

Each directory can also stand alone as a separate repository. Root CI is configured to run both projects.
