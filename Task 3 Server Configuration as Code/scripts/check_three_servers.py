#!/usr/bin/env python3
"""Certificate-level 10-check baseline comparison for api-01, api-02 and web-01."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    'packages': {
        'openssh-server': '1:8.9p1-3ubuntu0.11',
        'openssl': '3.0.2-0ubuntu1.19',
        'chrony': '4.2-2ubuntu2',
        'unattended-upgrades': '2.8ubuntu1',
        'prometheus-node-exporter': '1.3.1-1ubuntu0.22.04.2',
        'rsyslog': '8.2112.0-2ubuntu2.2',
        'curl': '7.81.0-1ubuntu1.20',
    },
}
HOSTS = ('api-01', 'api-02', 'web-01')
def read_map(path):
    out = {}
    for line in path.read_text().splitlines():
        bits = line.split(None, 1)
        if len(bits) == 2: out[bits[0]] = bits[1].strip()
    return out
for host in HOSTS:
    folder = ROOT/'snapshots'/host
    facts = __import__('json').loads((folder/'facts.json').read_text())
    packages = read_map(folder/'packages.txt')
    services = read_map(folder/'services.txt')
    ssh = {}
    for line in (folder/'sshd_config').read_text().splitlines():
        line=line.strip()
        if line and not line.startswith('#'):
            k,*v=line.split(None,1); ssh.setdefault(k.lower(),v[0] if v else '')
    checks = [
        ('timezone', facts.get('timezone'), 'Etc/UTC'),
        ('package openssh-server', packages.get('openssh-server'), EXPECTED['packages']['openssh-server']),
        ('package openssl', packages.get('openssl'), EXPECTED['packages']['openssl']),
        ('package chrony', packages.get('chrony'), EXPECTED['packages']['chrony']),
        ('package unattended-upgrades', packages.get('unattended-upgrades'), EXPECTED['packages']['unattended-upgrades']),
        ('package prometheus-node-exporter', packages.get('prometheus-node-exporter'), EXPECTED['packages']['prometheus-node-exporter']),
        ('package rsyslog', packages.get('rsyslog'), EXPECTED['packages']['rsyslog']),
        ('package curl', packages.get('curl'), EXPECTED['packages']['curl']),
        ('service ssh', services.get('ssh'), 'running'),
        ('sshd PasswordAuthentication (first value)', ssh.get('passwordauthentication'), 'no'),
    ]
    for label, actual, expected in checks:
        print(f'{host:7} | {label:48} | {"OK" if actual == expected else "DIFFERENT"} | actual={actual!r} expected={expected!r}')
