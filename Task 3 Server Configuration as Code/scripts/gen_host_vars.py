#!/usr/bin/env python3
"""Generate sizing host vars from snapshot facts; role is inferred from evidence, not tags."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SNAP = ROOT / 'snapshots'
OUT = ROOT / 'desired' / 'host_vars'
OUT.mkdir(parents=True, exist_ok=True)
for host_dir in sorted(p for p in SNAP.iterdir() if p.is_dir() and (p/'facts.json').exists()):
    facts = json.loads((host_dir/'facts.json').read_text())
    cpu, mem = int(facts['cpu_count']), int(facts['memory_gb'])
    services = (host_dir/'services.txt').read_text()
    env_files = {p.name for p in (host_dir/'env').glob('*.env')} if (host_dir/'env').exists() else set()
    if 'transcoder running' in services:
        role = 'transcoder'
    elif 'kathavan-api running' in services:
        role = 'api'
    elif 'legacy-api running' in services:
        role = 'legacy'
    elif 'nginx running' in services and 'kathavan-web.conf' in str(list((host_dir/'files').rglob('*'))):
        role = 'web'
    elif 'feed.env' in env_files:
        role = 'feed'
    else:
        role = 'bastion'
    path = OUT / f'{host_dir.name}.json'
    existing = json.loads(path.read_text()) if path.exists() else {}
    if role == 'api':
        existing.setdefault('vars', {}).update({'DB_POOL_SIZE': 2*cpu, 'WEB_CONCURRENCY': 2*cpu+1, 'upstream_timeout_s': 10})
    elif role == 'transcoder':
        existing.setdefault('vars', {}).update({'TX_WORKERS': cpu-1, 'MEMORY_MAX': f'{mem-2}G'})
    if existing:
        path.write_text(json.dumps(existing, indent=2) + '\n')
