#!/usr/bin/env bash
# collect.sh - how the platform team made the snapshots in snapshots/<host>/.
# Kathavan Audio (fictional). Kept here for reference only: you do NOT need to run it,
# and you must never run it against a real server you do not own.
#
# It was run on each server as root on 2026-12-09 and copied back with scp.
set -euo pipefail

host="$(hostname -s)"
out="/tmp/snapshot/${host}"
mkdir -p "${out}/env" "${out}/files/nginx" "${out}/files/systemd"

# facts.json: OS, CPU, memory, IP, time zone, clock offset, plus the cloud console tags
/opt/platform/bin/facts --json > "${out}/facts.json"

# installed packages we care about: "name version"
dpkg-query -W -f='${Package} ${Version}\n' | sort > "${out}/packages.txt.all"
grep -Ff /opt/platform/watched-packages.txt "${out}/packages.txt.all" > "${out}/packages.txt" || true
rm "${out}/packages.txt.all"

# services: "name running|stopped" for installed units we care about
for svc in $(cat /opt/platform/watched-services.txt); do
  if systemctl list-unit-files "${svc}.service" >/dev/null 2>&1 && systemctl cat "${svc}" >/dev/null 2>&1; then
    if systemctl is-active --quiet "${svc}"; then echo "${svc} running"; else echo "${svc} stopped"; fi
  fi
done > "${out}/services.txt"

# accounts with UID 998 and above (except nobody): name:uid:groups:shell
getent passwd | awk -F: '$3 >= 998 && $3 < 65534 {print $1}' | while read -r u; do
  printf '%s:%s:%s:%s\n' "$u" "$(id -u "$u")" "$(id -Gn "$u" | tr ' ' ',')" "$(getent passwd "$u" | cut -d: -f7)"
done > "${out}/users.txt"

# sshd configuration exactly as written on disk (comments included)
cp /etc/ssh/sshd_config "${out}/sshd_config"

# running values of the watched kernel keys
echo "# running values of the watched keys (sysctl <key>)" > "${out}/sysctl.conf"
sysctl $(cat /opt/platform/watched-sysctl.txt) >> "${out}/sysctl.conf"

# every user's crontab as "user: line"
echo "# user: crontab line (crontab -l -u <user>)" > "${out}/crontabs.txt"
for u in $(cut -d: -f1 /etc/passwd); do
  crontab -l -u "$u" 2>/dev/null | grep -v '^#' | sed "s/^/${u}: /" >> "${out}/crontabs.txt" || true
done

# app settings, with secret values replaced by <redacted>
for f in /etc/kathavan/*.env; do
  [ -e "$f" ] || continue
  sed -E 's/^((DB_PASSWORD|JWT_SECRET|STORAGE_KEY)=).*/\1<redacted>/' "$f" > "${out}/env/$(basename "$f")"
done

# managed files
cp /etc/nginx/sites-enabled/*.conf "${out}/files/nginx/" 2>/dev/null || true
cp /etc/systemd/system/kathavan-*.service /etc/systemd/system/transcoder.service \
   /etc/systemd/system/legacy-*.service "${out}/files/systemd/" 2>/dev/null || true

# listening ports (for information only)
echo "# proto local_address process (ss -ltnp)" > "${out}/ports.txt"
ss -ltnpH | awk '{print "tcp", $4, $6}' >> "${out}/ports.txt"
