# Task 6: Zero-Downtime Container Release

A local-only implementation scaffold for the Torodo Task 6 certificate revision.

## Contents
- `app/v2/app.py`: additive SQLite schema and old/new API payload compatibility, health/readiness endpoints, graceful SIGTERM drain.
- `Dockerfile`: pinned Python base, non-root user, minimal app copy, health check.
- `compose.yaml` and `proxy/nginx.conf`: two application replicas behind nginx.
- `tests/`: unit tests for migration and compatibility helpers.
- `.github/workflows/ci.yml`: tests then Docker image build on push/PR.
- `release_plan.md`, `release_guide.md`, `container_report.md`.
- `listeners_output.txt`: explicitly marks listener results as not yet measured.
- `original-kit/` is not duplicated; refer to the supplied original kit for `app/v1`, `tools/listeners.py`, `tools/make_2_1.py`, and rules.

## Run tests
```bash
python -m unittest discover -s tests -v
```
## Run locally
```bash
DB_PATH=./playlists.db python app/v2/app.py
```
In another terminal:
```bash
python tools/listeners.py http://localhost:8080 --seconds 60 --rate 20
```
## Container
```bash
docker compose up -d --build
curl -fsS http://localhost:8080/health/ready
```
Use the release guide for staged replacement. Do not point listeners at a real service.

## Evidence honesty
No Docker build, image scan, CI workflow run, listener interruption count, nginx rolling replacement, database drill, or 2.1 fault drill is claimed as completed here. Run those on your computer and commit the actual outputs before final certification submission.
