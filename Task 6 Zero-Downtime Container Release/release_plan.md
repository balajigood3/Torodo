# Task 6: Zero-Downtime Container Release — Release Plan

## Compatibility strategy
Version 2.0 uses an additive schema: retain `dur` for old clients while adding `duration_s` and `language`. Both old `{title,dur}` and new `{title,duration_s,language}` requests are accepted. Do not drop `dur` during this release.

## Sequence
1. Back up the SQLite volume and record the image commit SHA. Abort if backup integrity check fails.
2. Build one immutable image tagged with the Git commit; run unit tests and image scan.
3. Start app1/app2 against the same persistent volume. Wait for `/health/ready` on both.
4. Start proxy and listeners. Confirm both upstreams are healthy.
5. Replace app1 only; wait for readiness and verify `/health/ready`, POST and GET.
6. Replace app2 only; repeat checks.
7. Observe error and wrong-response counters for at least the agreed soak window. Promote only if both remain zero.
8. Keep the previous image tag and database backup until the rollback window expires.

## Rollback
If readiness fails or listener errors/wrong responses rise: stop promotion, restore the previous image on the affected replica, wait for readiness, then restore the previous replica if needed. Keep the additive schema; do not reverse or drop columns during application rollback. Restore the database backup only for proven data corruption, after stopping writes and obtaining owner approval.

## Irreversible step
Dropping `dur` is not part of this release. It is safe only after telemetry proves no old clients use it for the agreed deprecation period, a verified backup exists, and a separate approved migration is scheduled.

## Failure halfway / operator leaves
The proxy continues routing to the healthy replica. On restart, Compose restarts containers; operator must inspect health and image tags before continuing. Do not automatically promote an unverified image.
