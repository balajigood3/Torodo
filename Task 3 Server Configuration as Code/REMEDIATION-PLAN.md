# Remediation plan

All actions below are proposals for an approved maintenance window. The supplied `drift.py apply` is a local snapshot simulation only; no real server was changed.

## Wave 1 — security first

**Register IDs:** all `DR-*` rows with `class=security` and `decision=fix` in `DRIFT-REGISTER.csv`.

**Canaries by role:** `api-01` (API), `tx-03` (transcoder), `web-02` (web), `feed-01` (feed), `bastion-01` (bastion), `legacy-01` (legacy). Apply SSH hardening, account removals, forbidden-package removal, kernel hardening, and required security-service/package repairs. For bastion, preserve `AllowTcpForwarding yes`.

**Checks:** `sshd -t`; verify effective SSH settings with `sshd -T`; confirm only approved accounts remain; verify forbidden packages absent; check `sysctl` values; confirm `chrony`, `unattended-upgrades` and `prometheus-node-exporter` are running where required; verify remote access through a second session before ending the canary session.

**Undo:** retain a timestamped copy of each changed config and package inventory. If SSH validation or access checks fail, restore the previous config and reload ssh; if package/service change affects health, restore the prior package version/configuration from the approved package cache or image and roll back the canary before proceeding.

## Wave 2 — accidental role and application drift

**Register IDs:** all `DR-*` rows with `class=accidental` and `decision=fix`.

**Canaries by role:** `api-02` (API file/env and duplicate feed cron), `tx-02` (transcoder sizing/package), `web-02` (web site and Apache removal), `feed-01` (single feed scheduler). Other API/transcoder hosts follow only after canary checks pass. Restore API-02 timeout to 10 seconds and remove the duplicate feed jobs; the feed jobs remain on feed-01 only. Restore tx-05 temporary directory and UTC timezone; reset tx-02 worker count to the fact-derived value; correct API-04 service-account shell and feature flag. Correct the web-02 site to the approved web-01 TLS configuration and remove Apache.

**Checks:** compare rendered files and `nginx -t`; check `systemd-analyze verify` for unit files; verify application health endpoints, worker count and queue depth; ensure exactly one feed host has the two scheduled jobs; confirm API feature and timeout values; inspect logs after restart/reload.

**Undo:** restore the previous site/unit/env/crontab files from a secured backup; revert the package transaction or instance image; re-enable the prior service only if required to restore service and after confirming port ownership; revert the affected host_vars/group_vars commit and rerun the plan.

## Wave 3 — verification and close-out

Run `validate`, regenerate host vars, review `plan.txt` against every `fix` register row, simulate `apply` into a fresh `converged/`, and confirm `plan-after.txt` reports zero changes. Do not automate or remove any `ask-owner` item until its owner supplies a documented decision.

## Questions for the platform lead

- Should `SEARCH_CACHE_TTL_S=120` on api-01 be promoted into the baseline or removed?
- Are `tmux` on api-03, `ncdu` on feed-01, `strace` and `tcpdump` on tx-04, and `mailutils` on legacy-01 approved operational dependencies? The register marks these `ask-owner`; removing a diagnostic tool or legacy mail utility prematurely could impair incident response or v1 reporting.

## Console tags to correct

- `tx-04`: change console role tag from `web` to `transcoder`; evidence is the running `transcoder` service, `ffmpeg`, `transcoder.env` and `transcoder.service`.
- `legacy-01`: change console role tag from `api` to `legacy`; evidence is Ubuntu focal, the `legacy-api` service/unit and the retirement note in `BASELINE.md`.

`api-04` is an API host despite being newer and larger; its API service and app environment confirm the role. Do not infer roles from console tags alone.
