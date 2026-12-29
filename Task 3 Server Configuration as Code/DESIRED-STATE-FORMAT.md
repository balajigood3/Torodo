# Desired-state format for `tools/drift.py`

You describe how every server **should** be in a folder of JSON files, usually called `desired/`. `drift.py` compares it with the snapshots and lists the changes needed. The ideas are the same as in common configuration-management tools: an inventory of hosts and groups, variables per group and per host, templates, and a plan before any change.

## Folder layout

```
desired/
  inventory.json          which groups each host belongs to
  group_vars/<group>.json settings for every host in that group
  host_vars/<host>.json   settings for one host (optional)
  templates/<name>        file templates used by "files"
```

## inventory.json

```json
{
  "hosts": {
    "api-01": ["all", "jammy", "api"],
    "bastion-01": ["all", "jammy", "bastion"]
  }
}
```

Every snapshot host must appear, and every inventory host must have a snapshot. A host's groups are applied **in the order listed**; later groups override earlier ones. `host_vars/<host>.json` is applied last and wins over every group. Group names are up to you.

## Sections

A group or host file is a JSON object with any of these sections. Keys starting with `_` (for example `"_note"`) are comments and are ignored.

| Section | Shape | Meaning |
| --- | --- | --- |
| `timezone` | `"Etc/UTC"` | The server's time zone (compared with `timezone` in facts.json). |
| `packages` | `{"name": "version"}` | Exact version, or `"present"` (any version), or `"absent"`. |
| `services` | `{"name": "running"}` | `"running"`, `"stopped"` or `"absent"` (not installed). |
| `users` | `{"name": {"uid": 1100, "groups": ["kathavan"], "shell": "/usr/sbin/nologin"}}` | Or `"absent"` to remove the account. Group order does not matter. |
| `sshd` | `{"PasswordAuthentication": "no"}` | Keywords are case-insensitive. The snapshot value is the **first** line for that keyword, as sshd itself reads it. `"absent"` removes the keyword. |
| `sysctl` | `{"vm.swappiness": "10"}` | Spaces and tabs inside values are treated as one space. |
| `cron` | `{"kathavan": ["*/15 * * * * /opt/..."]}` | The complete list of crontab lines for that user. `[]` means "this user must have no crontab lines". A user you do not mention is left alone. |
| `env` | `{"app.env": {"LOG_LEVEL": "info"}}` | Keys of the file `env/<file>`. `"absent"` removes a key. Values may use `{{ variables }}`. Secrets (shown as `<redacted>`) are managed by the secrets store: never put them here. |
| `files` | `{"nginx/kathavan.conf": "nginx-api.conf.tmpl"}` | Path under the snapshot's `files/` folder, and the template that produces it. `"absent"` removes the file. |
| `vars` | `{"upstream_timeout_s": 10}` | Variables for templates and env values. |

### How merging works

- `packages`, `services`, `users`, `sshd`, `sysctl`, `files` and `vars` merge **key by key**: a later group or the host file can override one key and keep the rest.
- `env` merges key by key inside each file.
- `cron` replaces the whole list for a user.
- `timezone` is simply replaced.

### Templates and variables

Templates are plain text files with `{{ name }}` placeholders. A name is looked up in the merged `vars`. Facts from the host's `facts.json` are available as `{{ facts.cpu_count }}`, `{{ facts.memory_gb }}`, `{{ facts.os.codename }}` and so on. There are no expressions: `{{ facts.cpu_count * 2 }}` does not work. Compute such values into `vars` (in `host_vars`) instead. An undefined name is an error.

When comparing a rendered template with a real file, `drift.py` ignores `\r\n` versus `\n`, spaces at the end of lines and blank lines at the end of the file. Everything else must match exactly.

### Unmanaged items

Anything on a server that your desired state does not mention is **unmanaged**: `drift.py` will not change it, and only counts it. `plan --show-unmanaged` lists them. Leaving something unmanaged is a decision too, so make it on purpose.

## Commands you will use

```
python tools/drift.py matrix   --snapshots snapshots --section sshd
python tools/drift.py matrix   --snapshots snapshots --section env --key LOG_LEVEL
python tools/drift.py compare  --snapshots snapshots web-01 web-02
python tools/drift.py validate --desired desired --snapshots snapshots
python tools/drift.py show     --desired desired --snapshots snapshots --host api-04
python tools/drift.py plan     --desired desired --snapshots snapshots [--host api-02] [--diff]
python tools/drift.py plan     --desired desired --snapshots snapshots --format json > plan.json
python tools/drift.py apply    --desired desired --snapshots snapshots --out converged
python tools/drift.py plan     --desired desired --snapshots converged
```

`matrix` sections: `timezone`, `packages`, `services`, `users`, `sshd`, `sysctl`, `cron`, `env`, `files`, `facts`.

`plan` exit codes: `0` no changes, `2` changes found, `1` error. `apply` is a **simulation**: it only writes new snapshot files into `--out`. It never contacts a server.
