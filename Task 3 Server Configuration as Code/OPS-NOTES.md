# Ops notes: changes made by hand on production servers

Kathavan Audio platform team (fictional). This is an informal log in a shared document. People are supposed to write here every time they change a server by hand. Not everyone does. Newest entries are at the bottom. Times are IST.

| Date | Who | Note |
| --- | --- | --- |
| 2026-08-19 | debasish | tx-01, tx-02, tx-04: the transcoders were swapping hard during the Independence Day batch. Set `vm.swappiness=10` on these three to try it. If it helps, I will add it to the baseline. |
| 2026-09-03 | farhan | tx-02: set `TX_WORKERS=8` to clear a backlog of about 4,000 episodes. Put it back when the backlog is gone. |
| 2026-09-05 | farhan | Transcode backlog is at zero. |
| 2026-09-15 | debasish | Baseline v3 published (`BASELINE.md`). |
| 2026-09-22 | farhan | Created the account `vendor-tmp` (sudo) on tx-01 and tx-02 for the transcoding vendor's engineer, for ffmpeg profiling. Their contract ends on 15 October. |
| 2026-10-02 | lipsa | api-03: `LOG_LEVEL=debug` to trace the slow search requests. |
| 2026-10-09 | lipsa | Slow search fixed in 2.12.1. |
| 2026-10-20 | farhan | Diwali sale preparation. api-02 only, as a test: `UPSTREAM_TIMEOUT_S=30` in app.env and `proxy_read_timeout 30s` in the nginx site. Revert after the sale. |
| 2026-10-31 | debasish | Sanjib's last working day. Removed his account from api-03, api-04, web-01 and web-02. Will do the rest tomorrow. |
| 2026-11-03 | farhan | Diwali sale ended. |
| 2026-11-06 | farhan | tx-05: `/var/lib/transcoder/tmp` filled the root disk. Pointed `TX_TMP_DIR` to `/tmp/tx` for now. |
| 2026-11-08 | debasish | tx-05 root disk resized to 200 GB. |
| 2026-11-12 | debasish | web-01: new TLS settings (TLS 1.2 and 1.3 only, server cipher preference off, HSTS header). Tested with every app version still in use. **Approved for all web servers.** |
| 2026-11-20 | lipsa | `FEATURE_NEW_PLAYER=true` on api-01, api-02 and api-03 (all api servers). The new player is now the default for everyone. |
| 2026-11-22 | farhan | api-04 added for sale traffic: 8 vCPU, 16 GB. Built from the older api image (June 2026). |
| 2026-11-25 | debasish | bastion-01: security updates pending. Will do them in the next maintenance window. |
| 2026-12-01 | farhan | tx-04 rebuilt after a disk failure. Same job as before. Did not have time to check the console tags. |
| 2026-12-09 | debasish | Ran `collect.sh` on all 14 servers this morning. The snapshots are in `snapshots/`. |
