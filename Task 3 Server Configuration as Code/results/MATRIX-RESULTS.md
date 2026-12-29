# Consolidated drift matrix and host comparison outputs

## compare-tx-03-tx-04.txt

```text
packages  openssl                                      3.0.2-0ubuntu1.16              | 3.0.2-0ubuntu1.19
packages  strace                                       (missing)                      | 5.16-0ubuntu3
packages  tcpdump                                      (missing)                      | 4.99.1-3ubuntu0.2
sshd      PasswordAuthentication                       yes                            | no
sysctl    kernel.randomize_va_space                    2                              | 0
sysctl    vm.swappiness                                60                             | 10
env       transcoder.env: TX_WORKERS                   3                              | 7
files     systemd/transcoder.service                   sha256:6dd909b6e784            | sha256:85a40122ad98
          --- tx-03
          +++ tx-04
          @@ -12 +12 @@
          -MemoryMax=6G
          +MemoryMax=14G

8 differences between tx-03 and tx-04
```

## compare-web-01-web-02.txt

```text
packages  apache2                                      (missing)                      | 2.4.52-1ubuntu4.12
packages  openssl                                      3.0.2-0ubuntu1.19              | 3.0.2-0ubuntu1.16
services  apache2                                      (missing)                      | running
sshd      PasswordAuthentication                       no                             | yes
sysctl    net.ipv4.tcp_syncookies                      0                              | 1
files     nginx/kathavan-web.conf                      sha256:3a6e052b4d49            | sha256:f8d2b3fea24a
          --- web-01
          +++ web-02
          @@ -14,2 +14,2 @@
          -    ssl_protocols TLSv1.2 TLSv1.3;
          -    ssl_prefer_server_ciphers off;
          +    ssl_protocols TLSv1 TLSv1.1 TLSv1.2;
          +    ssl_prefer_server_ciphers on;
          @@ -17 +16,0 @@
          -    add_header Strict-Transport-Security "max-age=31536000" always;

6 differences between web-01 and web-02
```

## matrix-cron.txt

```text
cron  kathavan: */15 * * * * /opt/feed-sync/bin/sync --all >> /var/log/feed-sync/sync.log 2>&1   <-- differs
    present                                                       2: api-02 feed-01
    (not present)                                                12: api-01 api-03 api-04 bastion-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
cron  kathavan: 0 6 * * * /opt/legacy-api/bin/daily-report --mail ops   <-- differs
    present                                                       1: legacy-01
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
cron  kathavan: 17 3 * * * /opt/transcoder/bin/clean-tmp --older-than 6h   <-- differs
    present                                                       5: tx-01 tx-02 tx-03 tx-04 tx-05
    (not present)                                                 9: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 web-01 web-02
cron  kathavan: 30 2 * * * /opt/feed-sync/bin/prune --days 30   <-- differs
    present                                                       2: api-02 feed-01
    (not present)                                                12: api-01 api-03 api-04 bastion-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
```

## matrix-env.txt

```text
env  app.env: APP_ENV   <-- differs
    production                                                    4: api-01 api-02 api-03 api-04
    production-v1                                                 1: legacy-01
    (not present)                                                 9: bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  app.env: CACHE_URL   <-- differs
    redis://cache-01.kathavan.internal:6379/0                     4: api-01 api-02 api-03 api-04
    (not present)                                                10: bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  app.env: DB_HOST   <-- differs
    db-primary.kathavan.internal                                  4: api-01 api-02 api-03 api-04
    db-legacy.kathavan.internal                                   1: legacy-01
    (not present)                                                 9: bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  app.env: DB_PASSWORD   <-- differs
    <redacted>                                                    5: api-01 api-02 api-03 api-04 legacy-01
    (not present)                                                 9: bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  app.env: DB_POOL_SIZE   <-- differs
    8                                                             3: api-01 api-02 api-03
    16                                                            1: api-04
    (not present)                                                10: bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  app.env: FEATURE_NEW_PLAYER   <-- differs
    true                                                          3: api-01 api-02 api-03
    false                                                         1: api-04
    (not present)                                                10: bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  app.env: JWT_SECRET   <-- differs
    <redacted>                                                    4: api-01 api-02 api-03 api-04
    (not present)                                                10: bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  app.env: LOG_LEVEL   <-- differs
    info                                                          3: api-01 api-02 api-04
    debug                                                         1: api-03
    warning                                                       1: legacy-01
    (not present)                                                 9: bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  app.env: SEARCH_CACHE_TTL_S   <-- differs
    120                                                           1: api-01
    (not present)                                                13: api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  app.env: UPSTREAM_TIMEOUT_S   <-- differs
    10                                                            3: api-01 api-03 api-04
    30                                                            1: api-02
    (not present)                                                10: bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  app.env: WEB_CONCURRENCY   <-- differs
    9                                                             3: api-01 api-02 api-03
    17                                                            1: api-04
    3                                                             1: legacy-01
    (not present)                                                 9: bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  feed.env: CATALOGUE_API   <-- differs
    http://api-internal.kathavan.internal                         1: feed-01
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  feed.env: FEED_LIST   <-- differs
    /etc/kathavan/feeds.list                                      1: feed-01
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  feed.env: FEED_PARALLEL   <-- differs
    4                                                             1: feed-01
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  feed.env: LOG_LEVEL   <-- differs
    info                                                          1: feed-01
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
env  transcoder.env: FFMPEG_THREADS   <-- differs
    2                                                             5: tx-01 tx-02 tx-03 tx-04 tx-05
    (not present)                                                 9: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 web-01 web-02
env  transcoder.env: OUTPUT_BUCKET   <-- differs
    kathavan-renditions-prod                                      5: tx-01 tx-02 tx-03 tx-04 tx-05
    (not present)                                                 9: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 web-01 web-02
env  transcoder.env: QUEUE_URL   <-- differs
    redis://cache-01.kathavan.internal:6379/2                     5: tx-01 tx-02 tx-03 tx-04 tx-05
    (not present)                                                 9: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 web-01 web-02
env  transcoder.env: STORAGE_KEY   <-- differs
    <redacted>                                                    5: tx-01 tx-02 tx-03 tx-04 tx-05
    (not present)                                                 9: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 web-01 web-02
env  transcoder.env: TX_TMP_DIR   <-- differs
    /var/lib/transcoder/tmp                                       4: tx-01 tx-02 tx-03 tx-04
    /tmp/tx                                                       1: tx-05
    (not present)                                                 9: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 web-01 web-02
env  transcoder.env: TX_WORKERS   <-- differs
    3                                                             2: tx-01 tx-03
    7                                                             2: tx-04 tx-05
    8                                                             1: tx-02
    (not present)                                                 9: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 web-01 web-02
```

## matrix-facts.txt

```text
facts  clock_offset_ms   <-- differs
    1                                                             6: api-01 api-02 api-03 tx-05 web-01 web-02
    0                                                             3: legacy-01 tx-02 tx-04
    2                                                             2: api-04 bastion-01
    4200                                                          1: feed-01
    -2                                                            1: tx-01
    -1                                                            1: tx-03
facts  cloud_tags.env
    production                                                   14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
facts  cloud_tags.role   <-- differs
    api                                                           5: api-01 api-02 api-03 api-04 legacy-01
    transcoder                                                    4: tx-01 tx-02 tx-03 tx-05
    web                                                           3: tx-04 web-01 web-02
    bastion                                                       1: bastion-01
    feed                                                          1: feed-01
facts  cloud_tags.team
    platform                                                     14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
facts  collected_at   <-- differs
    2026-12-09T05:30:11Z                                          1: api-01
    2026-12-09T05:30:14Z                                          1: api-02
    2026-12-09T05:30:17Z                                          1: api-03
    2026-12-09T05:30:20Z                                          1: api-04
    2026-12-09T05:30:47Z                                          1: bastion-01
    2026-12-09T05:30:44Z                                          1: feed-01
    2026-12-09T05:30:50Z                                          1: legacy-01
    2026-12-09T05:30:23Z                                          1: tx-01
    2026-12-09T05:30:26Z                                          1: tx-02
    2026-12-09T05:30:29Z                                          1: tx-03
    2026-12-09T05:30:32Z                                          1: tx-04
    2026-12-09T05:30:35Z                                          1: tx-05
    2026-12-09T05:30:38Z                                          1: web-01
    2026-12-09T05:30:41Z                                          1: web-02
facts  cpu_count   <-- differs
    4                                                             6: api-01 api-02 api-03 tx-01 tx-02 tx-03
    2                                                             4: feed-01 legacy-01 web-01 web-02
    8                                                             3: api-04 tx-04 tx-05
    1                                                             1: bastion-01
facts  disk_root_gb   <-- differs
    80                                                            9: api-01 api-02 api-03 api-04 legacy-01 tx-01 tx-02 tx-03 tx-04
    40                                                            4: bastion-01 feed-01 web-01 web-02
    200                                                           1: tx-05
facts  hostname   <-- differs
    api-01                                                        1: api-01
    api-02                                                        1: api-02
    api-03                                                        1: api-03
    api-04                                                        1: api-04
    bastion-01                                                    1: bastion-01
    feed-01                                                       1: feed-01
    legacy-01                                                     1: legacy-01
    tx-01                                                         1: tx-01
    tx-02                                                         1: tx-02
    tx-03                                                         1: tx-03
    tx-04                                                         1: tx-04
    tx-05                                                         1: tx-05
    web-01                                                        1: web-01
    web-02                                                        1: web-02
facts  kernel   <-- differs
    5.15.0-126-generic                                           13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    5.4.0-200-generic                                             1: legacy-01
facts  memory_gb   <-- differs
    8                                                             6: api-01 api-02 api-03 tx-01 tx-02 tx-03
    4                                                             4: feed-01 legacy-01 web-01 web-02
    16                                                            3: api-04 tx-04 tx-05
    1                                                             1: bastion-01
facts  os.codename   <-- differs
    jammy                                                        13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    focal                                                         1: legacy-01
facts  os.name
    Ubuntu                                                       14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
facts  os.version   <-- differs
    22.04.5 LTS                                                  13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    20.04.6 LTS                                                   1: legacy-01
facts  private_ip   <-- differs
    10.20.1.11                                                    1: api-01
    10.20.1.12                                                    1: api-02
    10.20.1.13                                                    1: api-03
    10.20.1.14                                                    1: api-04
    10.20.0.5                                                     1: bastion-01
    10.20.4.41                                                    1: feed-01
    10.20.9.91                                                    1: legacy-01
    10.20.2.21                                                    1: tx-01
    10.20.2.22                                                    1: tx-02
    10.20.2.23                                                    1: tx-03
    10.20.2.24                                                    1: tx-04
    10.20.2.25                                                    1: tx-05
    10.20.3.31                                                    1: web-01
    10.20.3.32                                                    1: web-02
facts  timezone   <-- differs
    Etc/UTC                                                      11: api-01 api-02 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 web-01 web-02
    Asia/Kolkata                                                  3: api-03 legacy-01 tx-05
facts  uptime_days   <-- differs
    41                                                            2: api-01 api-02
    88                                                            2: tx-01 tx-02
    63                                                            1: api-03
    17                                                            1: api-04
    19                                                            1: bastion-01
    77                                                            1: feed-01
    402                                                           1: legacy-01
    120                                                           1: tx-03
    8                                                             1: tx-04
    36                                                            1: tx-05
    32                                                            1: web-01
    140                                                           1: web-02
```

## matrix-files.txt

```text
files  nginx/kathavan-web.conf   <-- differs
    sha256:3a6e052b4d49                                           1: web-01
    sha256:f8d2b3fea24a                                           1: web-02
    (not present)                                                12: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05
files  nginx/kathavan.conf   <-- differs
    sha256:3142cc64ab3b                                           3: api-01 api-03 api-04
    sha256:9c76fe06ee46                                           1: api-02
    (not present)                                                10: bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
files  nginx/legacy.conf   <-- differs
    sha256:d8e1ccbf69e9                                           1: legacy-01
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
files  systemd/kathavan-api.service   <-- differs
    sha256:1ca7e5f20cdb                                           3: api-01 api-02 api-03
    sha256:c16bed831e12                                           1: api-04
    (not present)                                                10: bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
files  systemd/legacy-api.service   <-- differs
    sha256:ecc77d78c0b5                                           1: legacy-01
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
files  systemd/transcoder.service   <-- differs
    sha256:6dd909b6e784                                           3: tx-01 tx-02 tx-03
    sha256:85a40122ad98                                           2: tx-04 tx-05
    (not present)                                                 9: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 web-01 web-02
```

## matrix-packages.txt

```text
packages  apache2   <-- differs
    2.4.52-1ubuntu4.12                                            1: web-02
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01
packages  bash   <-- differs
    5.1-6ubuntu1.1                                               13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    5.0-6ubuntu1.2                                                1: legacy-01
packages  ca-certificates   <-- differs
    20240203~22.04.1                                             13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    20240203~20.04.1                                              1: legacy-01
packages  chrony   <-- differs
    4.2-2ubuntu2                                                 13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    3.5-6ubuntu6.2                                                1: legacy-01
packages  coreutils   <-- differs
    8.32-4.1ubuntu1.2                                            13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    8.30-3ubuntu2                                                 1: legacy-01
packages  cron   <-- differs
    3.0pl1-137ubuntu3                                            13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    3.0pl1-136ubuntu1                                             1: legacy-01
packages  curl   <-- differs
    7.81.0-1ubuntu1.20                                           13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    7.68.0-1ubuntu2.24                                            1: legacy-01
packages  ffmpeg   <-- differs
    7:4.4.2-0ubuntu0.22.04.1                                      5: tx-01 tx-02 tx-03 tx-04 tx-05
    (not present)                                                 9: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 web-01 web-02
packages  git   <-- differs
    1:2.34.1-1ubuntu1.12                                         13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    1:2.25.1-1ubuntu3.13                                          1: legacy-01
packages  htop   <-- differs
    3.0.5-7build2                                                13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    2.2.0-2build1                                                 1: legacy-01
packages  iproute2   <-- differs
    5.15.0-1ubuntu2                                              13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    5.5.0-1ubuntu1                                                1: legacy-01
packages  jq   <-- differs
    1.6-2.1ubuntu3                                               13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    1.6-1ubuntu0.20.04.1                                          1: legacy-01
packages  less   <-- differs
    590-1ubuntu0.22.04.3                                         13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    551-1ubuntu0.3                                                1: legacy-01
packages  logrotate   <-- differs
    3.19.0-1ubuntu1.1                                            13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    3.14.0-4ubuntu3                                               1: legacy-01
packages  mailutils   <-- differs
    1:3.7-2.1                                                     1: legacy-01
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
packages  ncdu   <-- differs
    1.15.1-1                                                      1: feed-01
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
packages  nginx   <-- differs
    1.18.0-6ubuntu14.5                                            6: api-01 api-02 api-03 api-04 web-01 web-02
    1.18.0-0ubuntu1.6                                             1: legacy-01
    (not present)                                                 7: bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05
packages  openssh-server   <-- differs
    1:8.9p1-3ubuntu0.11                                          12: api-01 api-02 api-03 api-04 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    1:8.9p1-3ubuntu0.6                                            1: bastion-01
    1:8.2p1-4ubuntu0.11                                           1: legacy-01
packages  openssl   <-- differs
    3.0.2-0ubuntu1.19                                            10: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-04 tx-05 web-01
    3.0.2-0ubuntu1.16                                             3: tx-02 tx-03 web-02
    1.1.1f-1ubuntu2.23                                            1: legacy-01
packages  prometheus-node-exporter   <-- differs
    1.3.1-1ubuntu0.22.04.2                                       12: api-01 api-02 api-03 api-04 bastion-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    0.18.1+ds-2                                                   1: legacy-01
    (not present)                                                 1: feed-01
packages  python3.10   <-- differs
    3.10.12-1~22.04.7                                            10: api-01 api-02 api-03 api-04 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05
    (not present)                                                 4: bastion-01 legacy-01 web-01 web-02
packages  python3.8   <-- differs
    3.8.10-0ubuntu1~20.04.12                                      1: legacy-01
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
packages  rsync   <-- differs
    3.2.7-0ubuntu0.22.04.2                                       13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    3.1.3-8ubuntu0.7                                              1: legacy-01
packages  rsyslog   <-- differs
    8.2112.0-2ubuntu2.2                                          13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    8.2001.0-1ubuntu1.3                                           1: legacy-01
packages  strace   <-- differs
    5.16-0ubuntu3                                                 1: tx-04
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-05 web-01 web-02
packages  sudo   <-- differs
    1.9.9-1ubuntu2.4                                             13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    1.8.31-1ubuntu1.5                                             1: legacy-01
packages  tcpdump   <-- differs
    4.99.1-3ubuntu0.2                                             1: tx-04
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-05 web-01 web-02
packages  telnetd   <-- differs
    0.17-41.2build1                                               1: legacy-01
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
packages  tmux   <-- differs
    3.2a-4ubuntu0.2                                               1: api-03
    (not present)                                                13: api-01 api-02 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
packages  tzdata   <-- differs
    2024a-0ubuntu0.22.04.1                                       13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    2024a-0ubuntu0.20.04.1                                        1: legacy-01
packages  unattended-upgrades   <-- differs
    2.8ubuntu1                                                   12: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 web-01 web-02
    2.3ubuntu0.3                                                  1: legacy-01
    (not present)                                                 1: tx-05
packages  vim-tiny   <-- differs
    2:8.2.3995-1ubuntu2.21                                       13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    2:8.1.2269-1ubuntu5.23                                        1: legacy-01
```

## matrix-services.txt

```text
services  apache2   <-- differs
    running                                                       1: web-02
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01
services  chrony   <-- differs
    running                                                      13: api-01 api-02 api-03 api-04 bastion-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    stopped                                                       1: feed-01
services  cron
    running                                                      14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
services  kathavan-api   <-- differs
    running                                                       4: api-01 api-02 api-03 api-04
    (not present)                                                10: bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
services  legacy-api   <-- differs
    running                                                       1: legacy-01
    (not present)                                                13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
services  nginx   <-- differs
    running                                                       7: api-01 api-02 api-03 api-04 legacy-01 web-01 web-02
    (not present)                                                 7: bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05
services  prometheus-node-exporter   <-- differs
    running                                                      13: api-01 api-02 api-03 api-04 bastion-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    (not present)                                                 1: feed-01
services  rsyslog
    running                                                      14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
services  ssh
    running                                                      14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
services  transcoder   <-- differs
    running                                                       5: tx-01 tx-02 tx-03 tx-04 tx-05
    (not present)                                                 9: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 web-01 web-02
services  unattended-upgrades   <-- differs
    running                                                      13: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 web-01 web-02
    (not present)                                                 1: tx-05
```

## matrix-sshd.txt

```text
sshd  AcceptEnv
    LANG LC_*                                                    14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
sshd  AllowTcpForwarding   <-- differs
    no                                                           13: api-01 api-02 api-03 api-04 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    yes                                                           1: bastion-01
sshd  ClientAliveCountMax
    2                                                            14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
sshd  ClientAliveInterval
    300                                                          14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
sshd  KbdInteractiveAuthentication
    no                                                           14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
sshd  MaxAuthTries   <-- differs
    3                                                            13: api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    6                                                             1: api-01
sshd  PasswordAuthentication   <-- differs
    no                                                           12: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-04 tx-05 web-01
    yes                                                           2: tx-03 web-02
sshd  PermitRootLogin   <-- differs
    no                                                           13: api-01 api-02 api-03 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    yes                                                           1: legacy-01
sshd  Port
    22                                                           14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
sshd  PrintMotd
    no                                                           14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
sshd  PubkeyAuthentication
    yes                                                          14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
sshd  Subsystem
    sftp /usr/lib/openssh/sftp-server                            14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
sshd  UsePAM
    yes                                                          14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
sshd  X11Forwarding   <-- differs
    no                                                           13: api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    yes                                                           1: api-01
```

## matrix-sysctl.txt

```text
sysctl  fs.file-max
    2097152                                                      14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
sysctl  kernel.randomize_va_space   <-- differs
    2                                                            13: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-05 web-01 web-02
    0                                                             1: tx-04
sysctl  net.core.somaxconn   <-- differs
    4096                                                          8: bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05
    8192                                                          6: api-01 api-02 api-03 api-04 web-01 web-02
sysctl  net.ipv4.conf.all.accept_redirects
    0                                                            14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
sysctl  net.ipv4.ip_forward
    0                                                            14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
sysctl  net.ipv4.ip_local_port_range   <-- differs
    32768 60999                                                  10: bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
    10240 65000                                                   4: api-01 api-02 api-03 api-04
sysctl  net.ipv4.tcp_syncookies   <-- differs
    1                                                            13: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-02
    0                                                             1: web-01
sysctl  vm.swappiness   <-- differs
    60                                                           11: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-03 tx-05 web-01 web-02
    10                                                            3: tx-01 tx-02 tx-04
```

## matrix-timezone.txt

```text
timezone  timezone   <-- differs
    Etc/UTC                                                      11: api-01 api-02 api-04 bastion-01 feed-01 tx-01 tx-02 tx-03 tx-04 web-01 web-02
    Asia/Kolkata                                                  3: api-03 legacy-01 tx-05
```

## matrix-users.txt

```text
users  debasish
    uid=1101 groups=adm,sudo shell=/bin/bash                     14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
users  deploy
    uid=1001 groups=deploy shell=/bin/bash                       14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
users  farhan
    uid=1103 groups=adm,sudo shell=/bin/bash                     14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
users  kathavan   <-- differs
    uid=1100 groups=kathavan shell=/usr/sbin/nologin             10: api-01 api-02 api-03 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05
    uid=1100 groups=kathavan shell=/bin/bash                      1: api-04
    (not present)                                                 3: bastion-01 web-01 web-02
users  lipsa
    uid=1102 groups=adm shell=/bin/bash                          14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
users  nodeexp
    uid=998 groups=nodeexp shell=/usr/sbin/nologin               14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
users  sanjib   <-- differs
    uid=1104 groups=adm,sudo shell=/bin/bash                      3: api-01 api-02 bastion-01
    (not present)                                                11: api-03 api-04 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
users  ubuntu
    uid=1000 groups=adm,sudo,ubuntu shell=/bin/bash              14: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-01 tx-02 tx-03 tx-04 tx-05 web-01 web-02
users  vendor-tmp   <-- differs
    uid=1205 groups=sudo shell=/bin/bash                          2: tx-01 tx-02
    (not present)                                                12: api-01 api-02 api-03 api-04 bastion-01 feed-01 legacy-01 tx-03 tx-04 tx-05 web-01 web-02
```
