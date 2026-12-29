# Container Report

## Problems in Dockerfile.today
1. `python:latest` is mutable and not reproducible.
2. `COPY . /app` copies unnecessary files and may include local data/secrets.
3. Installs editor, curl, git and build tools in the runtime image, increasing attack surface and size.
4. `ENV ADMIN_TOKEN=change-me-please` hard-codes a credential in image metadata/layers.
5. No non-root `USER` is specified, so the process runs as root.
6. No health check or explicit exec-form command.

## Replacement
`Dockerfile` uses a fixed Python base tag, copies only the app, creates and uses an unprivileged account, has no embedded password/token, uses exec-form CMD and defines readiness health check.

## Size and scan evidence
Not measured in this environment because Docker/Trivy execution has not been performed. After installing Docker and Trivy, run:
```bash
docker build -t playlist:task6 .
docker image inspect playlist:task6 --format '{{.Size}}'
trivy image playlist:task6
```
Acceptance target: under 150 MB, no critical/high findings left unexplained, and process UID is non-zero. Do not report a pass until commands are run.
