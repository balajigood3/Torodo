# Task 3: Server Configuration as Code

## Full six-step report and reproducibility guide

This compact repository keeps the original desired-state files and tools. The original per-host snapshot files are preserved byte-for-byte inside `snapshots/snapshots_bundle.tar.gz` to keep the repository under 50 files. Extract them before rerunning tools:

```bash
tar -xzf snapshots/snapshots_bundle.tar.gz
```

### Step 1 — Baseline rules
See `BASELINE.md`. The ten checks are documented in `EXPLANATION.md`.

### Step 2 — Inspect three hosts
The source snapshots for api-01, api-02 and web-01 are in the archive. The ten-check script reads packages, services, sshd_config and facts locally.

### Step 3 — Automated comparison
Run:
```bash
python scripts/check_three_servers.py
```
Expected captured output is in `results/three-server-check.txt`.

### Step 4 — Explain differences
Every tracked difference, decision, reason and evidence is in `DRIFT-REGISTER.csv`. Full fleet matrix outputs are consolidated in `results/MATRIX-RESULTS.md`.

### Step 5 — Repair examples
See `REMEDIATION-PLAN.md` for staged remediation and `EXPLANATION.md` for two example repairs. These are plans only; do not run against production.

### Step 6 — Explain risk and repeatability
See `EXPLANATION.md`.

## Full-version files
- `desired/`: inventory, group variables, host variables and four templates.
- `scripts/gen_host_vars.py`: regenerate host sizing variables.
- `tools/drift.py`: supplied drift tool.
- `plan.txt`, `plan.json`, `plan-after.txt`: captured plan evidence.
- `DRIFT-REGISTER.csv`, `REMEDIATION-PLAN.md`: decision and remediation records.
- `snapshots/snapshots_bundle.tar.gz`: all original snapshot files preserved.
- `results/`: captured outputs; matrix outputs consolidated to stay below the 50-file limit.

## Five key decisions
1. Classify hosts from installed/running evidence rather than trusting console tags.
2. Apply security and accidental-drift fixes; preserve approved exceptions.
3. Mark uncertain owner-dependent settings `ask-owner` instead of guessing.
4. Keep legacy host changes restricted to security items.
5. Validate desired state and require a zero-change post-convergence plan before deployment.


## Original report and implementation notes

# Task 3: Server Configuration as Code — explanation

The most dangerous difference is `PasswordAuthentication yes` on tx-03 and the first effective `PasswordAuthentication yes` on web-02, because password-based SSH access increases the opportunity for credential guessing and account compromise. The web-02 file contains a later `PasswordAuthentication no`, but OpenSSH uses the first value it reads, so the later line does not neutralize the earlier setting. Root SSH login enabled on legacy-01 is also a high-risk finding and is included in the security-first repair plan. A script checks the same settings on every host using the same expected values, reducing missed lines and inconsistent judgement. It also produces repeatable evidence that can be reviewed, diffed and rerun after remediation. Hand checks are slower, depend on the operator noticing the right line and are difficult to reproduce. The plan and apply commands in this kit operate only on the supplied snapshots; no real server was contacted.


## README reference

# Task 3: Server Configuration as Code

Kathavan Audio (fictional) configuration-drift submission. The project describes the intended configuration for all 14 supplied snapshots and builds a local, reproducible plan. **No real server was accessed or modified.** `tools/drift.py apply` writes only a simulated copy into the ignored `converged/` directory.

## Contents

- `snapshots/`: original 14 host snapshots from the Torodo kit.
- `tools/drift.py`: supplied standard-library drift tool.
- `desired/`: inventory, OS/role groups, host-specific generated sizing values and four templates.
- `scripts/gen_host_vars.py`: derives API and transcoder sizing from each host's `facts.json`; role detection uses installed/running evidence rather than console tags.
- `scripts/check_three_servers.py`: ten-check certificate-level comparison for api-01, api-02 and web-01.
- `results/`: all section matrices, server comparison output and three-host check result.
- `DRIFT-REGISTER.csv`: 77 tracked rows covering the plan fixes, approved/allowed differences, wrong console tags and owner questions.
- `plan.txt`, `plan.json`: complete plan against the original snapshots.
- `plan-after.txt`: plan against simulated converged snapshots.
- `REMEDIATION-PLAN.md`, `EXPLANATION.md`, `repairs/`: staged remediation, 7-sentence explanation and two example repairs. Repair examples are not executed.

## Reproduce

Run from the repository root with Python 3.9+:

```bash
python scripts/gen_host_vars.py
python tools/drift.py validate --desired desired --snapshots snapshots
python tools/drift.py matrix --snapshots snapshots --section timezone
python tools/drift.py matrix --snapshots snapshots --section packages
python tools/drift.py matrix --snapshots snapshots --section services
python tools/drift.py matrix --snapshots snapshots --section users
python tools/drift.py matrix --snapshots snapshots --section sshd
python tools/drift.py matrix --snapshots snapshots --section sysctl
python tools/drift.py matrix --snapshots snapshots --section cron
python tools/drift.py matrix --snapshots snapshots --section env
python tools/drift.py matrix --snapshots snapshots --section files
python tools/drift.py matrix --snapshots snapshots --section facts
python tools/drift.py plan --desired desired --snapshots snapshots
python tools/drift.py plan --desired desired --snapshots snapshots --format json
python tools/drift.py apply --desired desired --snapshots snapshots --out converged
python tools/drift.py plan --desired desired --snapshots converged
```

PowerShell users should redirect output with UTF-8 encoding, for example `python tools/drift.py plan --desired desired --snapshots snapshots | Out-File -Encoding utf8 plan.txt`.

## Validation summary

- `validate`: **VALID**.
- Original plan: **40 changes** across 14 hosts (4 add, 26 change, 10 remove). The plan includes only register items marked `fix`; no `keep` or `ask-owner` item is desired as a change.
- Simulated apply: completed for all 14 hosts.
- Post-apply plan: **Plan: 0 to add, 0 to change, 0 to remove**.
- Three-host, ten-check comparison: results are in `results/three-server-check.txt`.
- File changes are limited to the three hosts whose tracked files drifted: api-02, api-04 and web-02.

## Five key decisions

1. `tx-04` is a transcoder, not a web server: its running service, ffmpeg package, environment file and systemd unit outweigh the hand-entered console tag.
2. `legacy-01` is a separate focal/legacy group: only the security baseline applies, while its IST timezone, app, nginx, unit and report cron remain untouched.
3. `web-02` must use the first effective `PasswordAuthentication` value: the first `yes` is active; a later `no` does not override it.
4. Feed cron is kept only on feed-01: the duplicate pair on api-02 is removed to avoid importing every episode twice.
5. Sizing values are generated from facts and the baseline formulas; temporary swappiness, worker and temp-directory experiments are reverted, while the bastion's approved TCP forwarding remains.

## Public repository note

This directory is ready to commit to a public GitHub repository. It has not been published by this process. Create a public repository, push these files, then test its URL in an incognito browser before submitting it to Torodo.
