#!/usr/bin/env bash
# EXAMPLES ONLY. Do not execute against production hosts without approval/change control.
set -euo pipefail

# Repair 1: restore SSH password-authentication hardening on tx-03.
# Review the first effective sshd value and validate before reloading.
sudo sed -i '0,/^[#[:space:]]*PasswordAuthentication[[:space:]]\+.*/s//PasswordAuthentication no/' /etc/ssh/sshd_config
sudo sshd -t
# Reload only after syntax validation and an approved maintenance window.
sudo systemctl reload ssh

# Repair 2: remove the unintended second web server from web-02.
# Confirm nginx owns the required listener/site before disabling Apache.
sudo systemctl disable --now apache2
sudo apt-get purge -y apache2 apache2-bin apache2-data apache2-utils
sudo nginx -t
sudo systemctl reload nginx
