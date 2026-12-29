# Task 6: Zero-Downtime Container Release — Operator Guide

## Before release
- Work only on the local exercise environment until approved.
- Check `git status`, commit SHA, image tag and CI result.
- Back up the named `playlist-data` volume; verify the backup can be read.
- Run `docker compose config` and `docker compose ps`.
- Confirm both app replicas answer `/health/ready`.

## Start
```bash
docker compose build
docker compose up -d
docker compose ps
curl -fsS http://localhost:8080/health/ready
python scripts/listener_smoke.py
```

## Replace one replica at a time
Build the target image once and pin both replicas to that same tag. Update app1 first; wait until healthy, then run a write/read smoke test. Only then update app2. Never stop both replicas together. Keep the proxy route and shared persistent volume unchanged during this exercise.

## Abort and roll back
If readiness fails, listener failures increase, or responses are wrong:
1. Stop further rollout.
2. Reapply the previous immutable image tag to the replica just changed.
3. Wait for readiness and verify write/read.
4. If still unhealthy, route traffic to the known-good replica and investigate.
5. Preserve logs and database backup; do not drop compatibility columns.

## After release
Record commit SHA, image digest, start/end time, health checks, listener totals, failures and wrong responses. Keep the prior image and backup through the rollback window.

## Limits
The included Compose example demonstrates two app containers and an nginx upstream. A single-host Docker Compose setup and shared SQLite volume are for the exercise only. For production, use a database server with connection pooling, backups and tested recovery; use an orchestrator/load balancer with readiness-aware draining, and validate storage concurrency. A smoke listener cannot detect every semantic/data correctness problem.
