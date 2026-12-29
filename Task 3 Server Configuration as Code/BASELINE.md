# Kathavan server baseline, version 3

Platform team, Kathavan Audio Pvt Ltd (fictional). Published 15 September 2026. Owner: Debasish (platform lead).

This is the written standard for every production server. Where a server differs from this page, the server is wrong, unless the difference is listed here as allowed, or a later approved change in `OPS-NOTES.md` says otherwise.

## 1. Every server

**Time zone:** `Etc/UTC`. Dashboards show IST; servers log in UTC.

**Packages (Ubuntu 22.04 "jammy" versions):**

| Package | Version |
| --- | --- |
| `openssh-server` | `1:8.9p1-3ubuntu0.11` |
| `openssl` | `3.0.2-0ubuntu1.19` |
| `chrony` | `4.2-2ubuntu2` |
| `unattended-upgrades` | `2.8ubuntu1` |
| `prometheus-node-exporter` | `1.3.1-1ubuntu0.22.04.2` |
| `rsyslog` | `8.2112.0-2ubuntu2.2` |
| `curl` | `7.81.0-1ubuntu1.20` |

These must **not** be installed anywhere: `telnetd`, `rsh-server`.

**Services that must be running:** `ssh`, `cron`, `rsyslog`, `chrony`, `unattended-upgrades`, `prometheus-node-exporter`.

**SSH (`/etc/ssh/sshd_config`):**

| Setting | Value |
| --- | --- |
| `PermitRootLogin` | `no` |
| `PasswordAuthentication` | `no` |
| `PubkeyAuthentication` | `yes` |
| `X11Forwarding` | `no` |
| `MaxAuthTries` | `3` |
| `AllowTcpForwarding` | `no` |
| `ClientAliveInterval` | `300` |
| `ClientAliveCountMax` | `2` |

Note: sshd uses the **first** value it reads for a setting. A second line further down the file is ignored.

**Kernel settings (sysctl):**

| Key | Value |
| --- | --- |
| `net.ipv4.tcp_syncookies` | `1` |
| `kernel.randomize_va_space` | `2` |
| `fs.file-max` | `2097152` |
| `net.ipv4.conf.all.accept_redirects` | `0` |

**Accounts (UID 998 and above):** only these, plus the role's service account (section 2). Anyone who leaves the company loses every account on the same day.

| Account | UID | Groups | Shell |
| --- | --- | --- | --- |
| `ubuntu` | 1000 | adm, sudo, ubuntu | `/bin/bash` |
| `deploy` | 1001 | deploy | `/bin/bash` |
| `nodeexp` | 998 | nodeexp | `/usr/sbin/nologin` |
| `debasish` | 1101 | adm, sudo | `/bin/bash` |
| `lipsa` | 1102 | adm | `/bin/bash` |
| `farhan` | 1103 | adm, sudo | `/bin/bash` |

The `ubuntu` account stays: the cloud provider's emergency console uses it.

## 2. Roles

### api (kathavan-api behind nginx)

- Packages: `nginx` `1.18.0-6ubuntu14.5`, `python3.10` `3.10.12-1~22.04.7`.
- Services running: `nginx`, `kathavan-api`.
- Kernel: `net.core.somaxconn = 8192`, `net.ipv4.ip_local_port_range = 10240 65000`.
- Service account: `kathavan`, UID 1100, group `kathavan`, shell `/usr/sbin/nologin` (no login shell, ever).
- No crontab entries.
- `/etc/kathavan/app.env` (secrets such as `DB_PASSWORD` and `JWT_SECRET` come from the secrets store and are **not** managed here):

| Key | Value |
| --- | --- |
| `APP_ENV` | `production` |
| `LOG_LEVEL` | `info` |
| `DB_HOST` | `db-primary.kathavan.internal` |
| `DB_POOL_SIZE` | 2 x vCPUs (8 on a 4-vCPU server) |
| `WEB_CONCURRENCY` | 2 x vCPUs + 1 (9 on a 4-vCPU server) |
| `CACHE_URL` | `redis://cache-01.kathavan.internal:6379/0` |
| `UPSTREAM_TIMEOUT_S` | `10` |
| `FEATURE_NEW_PLAYER` | `true` |

- nginx site `/etc/nginx/sites-enabled/kathavan.conf` (snapshot path `files/nginx/kathavan.conf`): exactly the text below, where `UPSTREAM_TIMEOUT` is the same number as `UPSTREAM_TIMEOUT_S` above.

```nginx
# Managed by the platform team. kathavan-api reverse proxy.
upstream kathavan_api {
    server 127.0.0.1:8000;
    keepalive 32;
}

server {
    listen 80;
    server_name api.kathavan.example;
    client_max_body_size 200m;

    location / {
        proxy_pass http://kathavan_api;
        proxy_http_version 1.1;
        proxy_set_header Connection "";
        proxy_set_header Host $host;
        proxy_set_header X-Request-Id $request_id;
        proxy_read_timeout UPSTREAM_TIMEOUTs;
    }

    location = /healthz {
        proxy_pass http://kathavan_api;
        access_log off;
    }
}
```

- systemd unit `kathavan-api.service` (snapshot path `files/systemd/kathavan-api.service`): exactly the text below.

```ini
[Unit]
Description=kathavan-api
After=network-online.target
Wants=network-online.target

[Service]
User=kathavan
Group=kathavan
EnvironmentFile=/etc/kathavan/app.env
WorkingDirectory=/opt/kathavan-api/current
ExecStart=/usr/bin/python3.10 -m kathavan_api --workers ${WEB_CONCURRENCY}
Restart=on-failure
RestartSec=5
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
```

### transcoder (audio transcoding workers)

- Packages: `ffmpeg` `7:4.4.2-0ubuntu0.22.04.1`, `python3.10` `3.10.12-1~22.04.7`.
- Services running: `transcoder`.
- Service account `kathavan` as for api.
- Crontab of `kathavan`: `17 3 * * * /opt/transcoder/bin/clean-tmp --older-than 6h` (nothing else).
- `/etc/kathavan/transcoder.env` (`STORAGE_KEY` is a secret, not managed here):

| Key | Value |
| --- | --- |
| `TX_WORKERS` | vCPUs - 1 (3 on a 4-vCPU server) |
| `TX_TMP_DIR` | `/var/lib/transcoder/tmp` |
| `FFMPEG_THREADS` | `2` |
| `QUEUE_URL` | `redis://cache-01.kathavan.internal:6379/2` |
| `OUTPUT_BUCKET` | `kathavan-renditions-prod` |

- systemd unit `transcoder.service` (snapshot path `files/systemd/transcoder.service`): as on tx-01, except `MemoryMax`, which is the server's memory minus 2 GB (`6G` on an 8 GB server).

### web (web player, static files)

- Packages: `nginx` `1.18.0-6ubuntu14.5`. No other web server.
- Services running: `nginx`.
- Kernel: `net.core.somaxconn = 8192`.
- nginx site `files/nginx/kathavan-web.conf`: see `OPS-NOTES.md` for the current approved version.

### feed (podcast feed sync)

- Packages: `python3.10` `3.10.12-1~22.04.7`.
- Service account `kathavan` as for api. No long-running app service; the work runs from cron.
- Crontab of `kathavan`, exactly these two lines and nothing else:
  - `*/15 * * * * /opt/feed-sync/bin/sync --all >> /var/log/feed-sync/sync.log 2>&1`
  - `30 2 * * * /opt/feed-sync/bin/prune --days 30`
- `/etc/kathavan/feed.env`:

| Key | Value |
| --- | --- |
| `FEED_LIST` | `/etc/kathavan/feeds.list` |
| `FEED_PARALLEL` | `4` |
| `LOG_LEVEL` | `info` |
| `CATALOGUE_API` | `http://api-internal.kathavan.internal` |

The feed jobs must run on **one** server only. Two copies would import every episode twice.

### bastion (SSH jump host)

- The only server that allows `AllowTcpForwarding yes` (engineers tunnel to the databases through it).
- No service account, no app.

## 3. Allowed differences

- Sizing values depend on the server: `DB_POOL_SIZE`, `WEB_CONCURRENCY`, `TX_WORKERS` and `MemoryMax` follow the formulas above, using `cpu_count` and `memory_gb` from the server's facts.
- bastion-01: `AllowTcpForwarding yes`.

## 4. legacy-01 (retiring 31 January 2027)

legacy-01 runs the old v1 API on Ubuntu 20.04 ("focal") for app versions older than 3.0. It will be switched off on 31 January 2027. Until then:

- Only the **security** parts of section 1 apply: SSH settings, accounts, forbidden packages, kernel hardening keys, running `unattended-upgrades`, `chrony` and `prometheus-node-exporter`.
- Package versions are the focal ones:

| Package | Version |
| --- | --- |
| `openssh-server` | `1:8.2p1-4ubuntu0.11` |
| `openssl` | `1.1.1f-1ubuntu2.23` |
| `chrony` | `3.5-6ubuntu6.2` |
| `unattended-upgrades` | `2.3ubuntu0.3` |
| `prometheus-node-exporter` | `0.18.1+ds-2` |
| `rsyslog` | `8.2001.0-1ubuntu1.3` |
| `curl` | `7.68.0-1ubuntu2.24` |

- Do **not** change its time zone (`Asia/Kolkata`): its daily report cron job is written in IST.
- Do **not** change its app settings, nginx site, unit file or crontab. Nobody on the team knows the v1 code well.
