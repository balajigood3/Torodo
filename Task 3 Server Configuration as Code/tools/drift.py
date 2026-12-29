#!/usr/bin/env python3
"""drift.py - a small configuration-drift tool for Kathavan Audio's servers (fictional).

It compares a DESIRED state (JSON files you write, in a folder such as desired/)
with SNAPSHOTS of what is really on each server (snapshots/<host>/...).

Commands
  validate  --desired D --snapshots S          check your desired-state folder for mistakes
  show      --desired D --snapshots S --host H print the merged desired state for one host
  plan      --desired D --snapshots S [--host H] [--format text|json] [--diff] [--show-unmanaged]
                                               list every change needed to reach the desired state
  apply     --desired D --snapshots S --out O  write converged snapshots to O (a simulation:
                                               no server is touched)
  matrix    --snapshots S --section SECTION [--key K]
                                               show each value and which hosts have it
  compare   --snapshots S HOST_A HOST_B        list every difference between two hosts

Exit codes: plan -> 0 no changes, 2 changes found, 1 error. Others -> 0 ok, 1 error.
Standard library only. Python 3.9+.
"""
import argparse
import copy
import difflib
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

SECTIONS = ("timezone", "packages", "services", "users", "sshd", "sysctl", "cron", "env", "files", "vars")
SERVICE_STATES = ("running", "stopped", "absent")
REDACTED = "<redacted>"
VAR_RE = re.compile(r"{{\s*([A-Za-z_][A-Za-z0-9_.]*)\s*}}")


class DriftError(Exception):
    pass


# ----------------------------------------------------------------------------- snapshots

def _lines(path):
    if not path.is_file():
        return []
    return path.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")


def norm_ws(value):
    return " ".join(str(value).split())


def norm_text(text):
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines) + "\n"


def load_snapshot(host_dir):
    host_dir = Path(host_dir)
    facts = json.loads((host_dir / "facts.json").read_text(encoding="utf-8"))
    snap = {"facts": facts, "timezone": facts.get("timezone"), "packages": {}, "services": {},
            "users": {}, "sshd": {}, "sshd_names": {}, "sysctl": {}, "cron": {}, "env": {}, "files": {}}
    for line in _lines(host_dir / "packages.txt"):
        if line.strip() and not line.startswith("#"):
            name, version = line.split(None, 1)
            snap["packages"][name] = version.strip()
    for line in _lines(host_dir / "services.txt"):
        if line.strip() and not line.startswith("#"):
            name, state = line.split(None, 1)
            snap["services"][name] = state.strip()
    for line in _lines(host_dir / "users.txt"):
        if line.strip() and not line.startswith("#"):
            name, uid, groups, shell = line.split(":")
            snap["users"][name] = {"uid": int(uid), "groups": sorted(g for g in groups.split(",") if g),
                                   "shell": shell.strip()}
    for line in _lines(host_dir / "sshd_config"):
        text = line.strip()
        if not text or text.startswith("#"):
            continue
        parts = text.split(None, 1)
        key = parts[0].lower()
        if key not in snap["sshd"]:  # sshd uses the FIRST value it reads for a keyword
            snap["sshd"][key] = parts[1].strip() if len(parts) > 1 else ""
            snap["sshd_names"][key] = parts[0]
    for line in _lines(host_dir / "sysctl.conf"):
        text = line.strip()
        if text and not text.startswith("#") and "=" in text:
            key, value = text.split("=", 1)
            snap["sysctl"][key.strip()] = norm_ws(value)
    for line in _lines(host_dir / "crontabs.txt"):
        text = line.strip()
        if text and not text.startswith("#") and ":" in text:
            user, entry = text.split(":", 1)
            snap["cron"].setdefault(user.strip(), []).append(norm_ws(entry))
    env_dir = host_dir / "env"
    if env_dir.is_dir():
        for path in sorted(env_dir.iterdir()):
            values = {}
            for line in _lines(path):
                text = line.strip()
                if text and not text.startswith("#") and "=" in text:
                    k, v = text.split("=", 1)
                    values[k.strip()] = v.strip()
            snap["env"][path.name] = values
    files_dir = host_dir / "files"
    if files_dir.is_dir():
        for path in sorted(p for p in files_dir.rglob("*") if p.is_file()):
            snap["files"][path.relative_to(files_dir).as_posix()] = path.read_text(encoding="utf-8")
    return snap


def load_snapshots(snap_root):
    snap_root = Path(snap_root)
    if not snap_root.is_dir():
        raise DriftError(f"snapshots folder not found: {snap_root}")
    hosts = {}
    for d in sorted(p for p in snap_root.iterdir() if p.is_dir() and (p / "facts.json").is_file()):
        hosts[d.name] = load_snapshot(d)
    if not hosts:
        raise DriftError(f"no host snapshots (folders with facts.json) in {snap_root}")
    return hosts


# ----------------------------------------------------------------------------- desired state

def _read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise DriftError(f"{path}: invalid JSON ({exc.msg} at line {exc.lineno})") from None


def merge(base, extra, where):
    out = copy.deepcopy(base)
    for section, value in extra.items():
        if section.startswith("_"):
            continue  # comment keys such as "_note" are allowed
        if section not in SECTIONS:
            raise DriftError(f"{where}: unknown section '{section}' (allowed: {', '.join(SECTIONS)})")
        if section == "timezone":
            out[section] = value
        elif section == "env":
            env = out.setdefault("env", {})
            for fname, keys in value.items():
                env.setdefault(fname, {}).update(keys)
        elif section == "cron":
            out.setdefault("cron", {}).update(value)  # a user's list replaces the earlier list
        else:
            if not isinstance(value, dict):
                raise DriftError(f"{where}: section '{section}' must be an object")
            out.setdefault(section, {}).update(value)
    return out


def load_desired(desired_root, hostnames):
    root = Path(desired_root)
    inv_path = root / "inventory.json"
    if not inv_path.is_file():
        raise DriftError(f"{inv_path} not found")
    inventory = _read_json(inv_path)
    hosts = inventory.get("hosts")
    if not isinstance(hosts, dict) or not hosts:
        raise DriftError("inventory.json must have a non-empty 'hosts' object: {\"host\": [\"group\", ...]}")
    problems, warnings = [], []
    for h in hosts:
        if h not in hostnames:
            problems.append(f"inventory host '{h}' has no snapshot folder")
    for h in hostnames:
        if h not in hosts:
            problems.append(f"snapshot host '{h}' is missing from inventory.json")
    group_cache, result = {}, {}
    for host, groups in hosts.items():
        if not isinstance(groups, list):
            problems.append(f"inventory: groups of '{host}' must be a list")
            continue
        state = {}
        for g in groups:
            gpath = root / "group_vars" / f"{g}.json"
            if g not in group_cache:
                if gpath.is_file():
                    group_cache[g] = _read_json(gpath)
                else:
                    group_cache[g] = {}
                    warnings.append(f"group '{g}' has no file group_vars/{g}.json")
            state = merge(state, group_cache[g], f"group_vars/{g}.json")
        hpath = root / "host_vars" / f"{host}.json"
        if hpath.is_file():
            state = merge(state, _read_json(hpath), f"host_vars/{host}.json")
        state["_groups"] = list(groups)
        result[host] = state
    unused = sorted(p.stem for p in (root / "host_vars").glob("*.json") if p.stem not in hosts) \
        if (root / "host_vars").is_dir() else []
    for h in unused:
        warnings.append(f"host_vars/{h}.json belongs to no inventory host")
    return result, problems, sorted(set(warnings))


def lookup(name, variables, facts):
    if name.startswith("facts."):
        node = facts
        for part in name.split(".")[1:]:
            if not isinstance(node, dict) or part not in node:
                raise KeyError(name)
            node = node[part]
        return node
    if name not in variables:
        raise KeyError(name)
    return variables[name]


def render_string(text, variables, facts, where):
    def sub(m):
        try:
            return str(lookup(m.group(1), variables, facts))
        except KeyError:
            raise DriftError(f"{where}: undefined variable '{m.group(1)}'") from None
    return VAR_RE.sub(sub, text)


def check_types(host, state, desired_root, facts):
    """Return a list of problems in one host's merged desired state."""
    p = []
    variables = state.get("vars", {})
    tz = state.get("timezone")
    if tz is not None and not isinstance(tz, str):
        p.append(f"{host}: timezone must be a string")
    for name, v in state.get("packages", {}).items():
        if not isinstance(v, str):
            p.append(f"{host}: packages.{name} must be a version string, 'present' or 'absent'")
    for name, v in state.get("services", {}).items():
        if v not in SERVICE_STATES:
            p.append(f"{host}: services.{name} must be one of {SERVICE_STATES}")
    for name, v in state.get("users", {}).items():
        if v == "absent":
            continue
        if not (isinstance(v, dict) and isinstance(v.get("uid"), int) and isinstance(v.get("groups"), list)
                and isinstance(v.get("shell"), str)):
            p.append(f"{host}: users.{name} must be \"absent\" or {{\"uid\": int, \"groups\": [...], \"shell\": str}}")
    for section in ("sshd", "sysctl"):
        for k, v in state.get(section, {}).items():
            if not isinstance(v, (str, int)):
                p.append(f"{host}: {section}.{k} must be a string or number")
    for user, entries in state.get("cron", {}).items():
        if not isinstance(entries, list) or not all(isinstance(e, str) for e in entries):
            p.append(f"{host}: cron.{user} must be a list of crontab lines")
    for fname, keys in state.get("env", {}).items():
        for k, v in keys.items():
            if not isinstance(v, (str, int)):
                p.append(f"{host}: env.{fname}.{k} must be a string")
            elif v == REDACTED:
                p.append(f"{host}: env.{fname}.{k}: secrets are managed by the secrets store, not here")
            else:
                try:
                    render_string(str(v), variables, facts, f"{host}: env.{fname}.{k}")
                except DriftError as exc:
                    p.append(str(exc))
    for path, tmpl in state.get("files", {}).items():
        if tmpl == "absent":
            continue
        tpath = Path(desired_root) / "templates" / tmpl
        if not tpath.is_file():
            p.append(f"{host}: files.{path}: template templates/{tmpl} not found")
            continue
        try:
            render_string(tpath.read_text(encoding="utf-8"), variables, facts, f"{host}: templates/{tmpl}")
        except DriftError as exc:
            p.append(str(exc))
    return p


# ----------------------------------------------------------------------------- planning

def short(value, width=46):
    text = json.dumps(value) if not isinstance(value, str) else value
    text = text.replace("\n", " ")
    return text if len(text) <= width else text[:width - 3] + "..."


def plan_host(host, desired, snap, desired_root, with_diff=False):
    items, unmanaged = [], []
    facts = snap["facts"]
    variables = desired.get("vars", {})

    def add(section, key, action, current, want, diff=None):
        item = {"host": host, "section": section, "key": key, "action": action,
                "current": current, "desired": want}
        if diff:
            item["diff"] = diff
        items.append(item)

    if "timezone" in desired and desired["timezone"] != snap["timezone"]:
        add("timezone", "timezone", "change", snap["timezone"], desired["timezone"])

    for name, want in sorted(desired.get("packages", {}).items()):
        have = snap["packages"].get(name)
        if want == "absent":
            if have is not None:
                add("packages", name, "remove", have, "absent")
        elif have is None:
            add("packages", name, "add", None, want)
        elif want != "present" and have != want:
            add("packages", name, "change", have, want)
    unmanaged += [("packages", n) for n in snap["packages"] if n not in desired.get("packages", {})]

    for name, want in sorted(desired.get("services", {}).items()):
        have = snap["services"].get(name)
        if want == "absent":
            if have is not None:
                add("services", name, "remove", have, "absent")
        elif have is None:
            add("services", name, "add", None, want)
        elif have != want:
            add("services", name, "change", have, want)
    unmanaged += [("services", n) for n in snap["services"] if n not in desired.get("services", {})]

    for name, want in sorted(desired.get("users", {}).items()):
        have = snap["users"].get(name)
        if want == "absent":
            if have is not None:
                add("users", name, "remove", have, "absent")
            continue
        want_n = {"uid": want["uid"], "groups": sorted(want["groups"]), "shell": want["shell"]}
        if have is None:
            add("users", name, "add", None, want_n)
        elif have != want_n:
            changed = {k: want_n[k] for k in want_n if have.get(k) != want_n[k]}
            add("users", name, "change", {k: have.get(k) for k in changed}, changed)
    unmanaged += [("users", n) for n in snap["users"] if n not in desired.get("users", {})]

    wanted_sshd = {k.lower(): (k, str(v)) for k, v in desired.get("sshd", {}).items()}
    for key, (orig, want) in sorted(wanted_sshd.items()):
        have = snap["sshd"].get(key)
        label = snap["sshd_names"].get(key, orig)
        if want == "absent":
            if have is not None:
                add("sshd", label, "remove", have, "absent")
        elif have is None:
            add("sshd", orig, "add", None, want)
        elif have.lower() != want.lower():
            add("sshd", label, "change", have, want)
    unmanaged += [("sshd", snap["sshd_names"][k]) for k in snap["sshd"] if k not in wanted_sshd]

    for key, want in sorted(desired.get("sysctl", {}).items()):
        want = norm_ws(want)
        have = snap["sysctl"].get(key)
        if want == "absent":
            if have is not None:
                add("sysctl", key, "remove", have, "absent")
        elif have is None:
            add("sysctl", key, "add", None, want)
        elif have != want:
            add("sysctl", key, "change", have, want)
    unmanaged += [("sysctl", k) for k in snap["sysctl"] if k not in desired.get("sysctl", {})]

    for user, entries in sorted(desired.get("cron", {}).items()):
        want = [norm_ws(e) for e in entries]
        have = snap["cron"].get(user, [])
        for e in want:
            if e not in have:
                add("cron", f"{user}: {e}", "add", None, e)
        for e in have:
            if e not in want:
                add("cron", f"{user}: {e}", "remove", e, "absent")
    unmanaged += [("cron", u) for u in snap["cron"] if u not in desired.get("cron", {})]

    for fname, keys in sorted(desired.get("env", {}).items()):
        have_file = snap["env"].get(fname, {})
        for k, v in sorted(keys.items()):
            want = render_string(str(v), variables, facts, f"{host}: env.{fname}.{k}")
            have = have_file.get(k)
            label = f"{fname}: {k}"
            if want == "absent":
                if have is not None:
                    add("env", label, "remove", have, "absent")
            elif have == REDACTED:
                continue
            elif have is None:
                add("env", label, "add", None, want)
            elif have != want:
                add("env", label, "change", have, want)
        unmanaged += [("env", f"{fname}: {k}") for k, v in have_file.items()
                      if k not in keys and v != REDACTED]
    unmanaged += [("env", f) for f in snap["env"] if f not in desired.get("env", {})]

    for path, tmpl in sorted(desired.get("files", {}).items()):
        have = snap["files"].get(path)
        if tmpl == "absent":
            if have is not None:
                add("files", path, "remove", sha_short(have), "absent")
            continue
        text = (Path(desired_root) / "templates" / tmpl).read_text(encoding="utf-8")
        want = norm_text(render_string(text, variables, facts, f"{host}: templates/{tmpl}"))
        if have is None:
            add("files", path, "add", None, f"from templates/{tmpl}")
        elif norm_text(have) != want:
            diff = None
            if with_diff:
                diff = "".join(difflib.unified_diff(
                    norm_text(have).splitlines(True), want.splitlines(True),
                    fromfile=f"{host}:{path} (now)", tofile=f"{host}:{path} (desired)", n=1))
            add("files", path, "change", sha_short(have), f"from templates/{tmpl}", diff)
    unmanaged += [("files", f) for f in snap["files"] if f not in desired.get("files", {})]
    return items, [{"host": host, "section": s, "key": k} for s, k in unmanaged]


def sha_short(text):
    return "sha256:" + hashlib.sha256(norm_text(text).encode("utf-8")).hexdigest()[:12]


def build_plan(desired_root, snap_root, only_host=None, with_diff=False):
    snaps = load_snapshots(snap_root)
    desired, problems, warnings = load_desired(desired_root, set(snaps))
    for host, state in desired.items():
        if host in snaps:
            problems += check_types(host, state, desired_root, snaps[host]["facts"])
    if problems:
        raise DriftError("desired state has problems:\n  - " + "\n  - ".join(problems))
    hosts = [h for h in snaps if only_host in (None, h)]
    if only_host and only_host not in snaps:
        raise DriftError(f"unknown host '{only_host}'")
    items, unmanaged = [], []
    for h in hosts:
        i, u = plan_host(h, desired[h], snaps[h], desired_root, with_diff)
        items += i
        unmanaged += u
    counts = {a: sum(1 for i in items if i["action"] == a) for a in ("add", "change", "remove")}
    summary = {
        "hosts": len(hosts),
        "hosts_with_changes": len({i["host"] for i in items}),
        "add": counts["add"], "change": counts["change"], "remove": counts["remove"],
        "total_changes": len(items),
        "unmanaged": len(unmanaged),
    }
    groups = {h: desired[h]["_groups"] for h in hosts}
    return {"summary": summary, "groups": groups, "items": items, "unmanaged": unmanaged}, warnings


SYMBOL = {"add": "+", "change": "~", "remove": "-"}


def print_plan(plan, warnings, show_unmanaged=False, show_diff=False):
    for w in warnings:
        print(f"warning: {w}")
    by_host = {}
    for item in plan["items"]:
        by_host.setdefault(item["host"], []).append(item)
    un_by_host = {}
    for u in plan["unmanaged"]:
        un_by_host.setdefault(u["host"], []).append(u)
    for host, groups in plan["groups"].items():
        print(f"\n{host}  (groups: {', '.join(groups)})")
        rows = by_host.get(host, [])
        if not rows:
            print("    no changes")
        for i in rows:
            cur = "(missing)" if i["current"] is None else short(i["current"])
            print(f"  {SYMBOL[i['action']]} {i['section']:<9} {short(i['key'], 40):<40} {cur} -> {short(i['desired'])}")
            if show_diff and i.get("diff"):
                for line in i["diff"].splitlines():
                    print(f"        {line}")
        if show_unmanaged and un_by_host.get(host):
            print("    unmanaged: " + ", ".join(f"{u['section']}:{u['key']}" for u in un_by_host[host]))
    s = plan["summary"]
    print(f"\nPlan: {s['add']} to add, {s['change']} to change, {s['remove']} to remove "
          f"on {s['hosts_with_changes']} of {s['hosts']} hosts. "
          f"{s['unmanaged']} unmanaged items" + ("." if show_unmanaged else " (use --show-unmanaged to list them)."))


# ----------------------------------------------------------------------------- apply (simulation)

def write_snapshot(host_dir, snap):
    host_dir = Path(host_dir)
    facts = dict(snap["facts"])
    facts["timezone"] = snap["timezone"]
    (host_dir / "facts.json").write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8")
    (host_dir / "packages.txt").write_text(
        "".join(f"{n} {v}\n" for n, v in sorted(snap["packages"].items())), encoding="utf-8")
    (host_dir / "services.txt").write_text(
        "".join(f"{n} {v}\n" for n, v in sorted(snap["services"].items())), encoding="utf-8")
    (host_dir / "users.txt").write_text(
        "".join(f"{n}:{u['uid']}:{','.join(u['groups'])}:{u['shell']}\n" for n, u in sorted(snap["users"].items())),
        encoding="utf-8")
    (host_dir / "sshd_config").write_text(
        "".join(f"{snap['sshd_names'].get(k, k)} {v}\n" for k, v in snap["sshd"].items()), encoding="utf-8")
    (host_dir / "sysctl.conf").write_text(
        "".join(f"{k} = {v}\n" for k, v in sorted(snap["sysctl"].items())), encoding="utf-8")
    (host_dir / "crontabs.txt").write_text(
        "".join(f"{u}: {e}\n" for u, entries in sorted(snap["cron"].items()) for e in entries), encoding="utf-8")
    env_dir = host_dir / "env"
    if env_dir.exists():
        shutil.rmtree(env_dir)
    if snap["env"]:
        env_dir.mkdir()
        for fname, values in snap["env"].items():
            (env_dir / fname).write_text("".join(f"{k}={v}\n" for k, v in values.items()), encoding="utf-8")
    files_dir = host_dir / "files"
    if files_dir.exists():
        shutil.rmtree(files_dir)
    for rel, text in snap["files"].items():
        target = files_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")


def converge(desired, snap, desired_root):
    s = copy.deepcopy(snap)
    facts, variables = s["facts"], desired.get("vars", {})
    if "timezone" in desired:
        s["timezone"] = desired["timezone"]
    for section in ("packages", "services"):
        for name, want in desired.get(section, {}).items():
            if want == "absent":
                s[section].pop(name, None)
            elif not (want == "present" and name in s[section]):
                s[section][name] = want
    for name, want in desired.get("users", {}).items():
        if want == "absent":
            s["users"].pop(name, None)
        else:
            s["users"][name] = {"uid": want["uid"], "groups": sorted(want["groups"]), "shell": want["shell"]}
    for k, v in desired.get("sshd", {}).items():
        key = k.lower()
        if v == "absent":
            s["sshd"].pop(key, None)
        else:
            s["sshd"][key] = str(v)
            s["sshd_names"].setdefault(key, k)
    for k, v in desired.get("sysctl", {}).items():
        if norm_ws(v) == "absent":
            s["sysctl"].pop(k, None)
        else:
            s["sysctl"][k] = norm_ws(v)
    for user, entries in desired.get("cron", {}).items():
        if entries:
            s["cron"][user] = [norm_ws(e) for e in entries]
        else:
            s["cron"].pop(user, None)
    for fname, keys in desired.get("env", {}).items():
        target = s["env"].setdefault(fname, {})
        for k, v in keys.items():
            want = render_string(str(v), variables, facts, fname)
            if want == "absent":
                target.pop(k, None)
            elif target.get(k) != REDACTED:
                target[k] = want
    for path, tmpl in desired.get("files", {}).items():
        if tmpl == "absent":
            s["files"].pop(path, None)
        else:
            text = (Path(desired_root) / "templates" / tmpl).read_text(encoding="utf-8")
            s["files"][path] = norm_text(render_string(text, variables, facts, tmpl))
    return s


def cmd_apply(args):
    snaps = load_snapshots(args.snapshots)
    desired, problems, warnings = load_desired(args.desired, set(snaps))
    for host, state in desired.items():
        if host in snaps:
            problems += check_types(host, state, args.desired, snaps[host]["facts"])
    if problems:
        raise DriftError("desired state has problems:\n  - " + "\n  - ".join(problems))
    out = Path(args.out)
    if out.resolve() == Path(args.snapshots).resolve():
        raise DriftError("--out must be a different folder from --snapshots")
    if out.exists():
        shutil.rmtree(out)
    for host, snap in snaps.items():
        shutil.copytree(Path(args.snapshots) / host, out / host)
        write_snapshot(out / host, converge(desired[host], snap, args.desired))
    print(f"Simulated apply: wrote converged snapshots for {len(snaps)} hosts to {out}")
    print(f"Check idempotency with: python tools/drift.py plan --desired {args.desired} --snapshots {out}")
    return 0


# ----------------------------------------------------------------------------- matrix / compare

def flat_values(snap, section):
    if section == "timezone":
        return {"timezone": snap["timezone"]}
    if section == "sshd":
        return {snap["sshd_names"][k]: v for k, v in snap["sshd"].items()}
    if section == "users":
        return {n: f"uid={u['uid']} groups={','.join(u['groups'])} shell={u['shell']}" for n, u in snap["users"].items()}
    if section == "cron":
        return {f"{u}: {e}": "present" for u, entries in snap["cron"].items() for e in entries}
    if section == "env":
        return {f"{f}: {k}": v for f, vals in snap["env"].items() for k, v in vals.items()}
    if section == "files":
        return {p: sha_short(t) for p, t in snap["files"].items()}
    if section == "facts":
        out = {}
        for k, v in snap["facts"].items():
            if isinstance(v, dict):
                out.update({f"{k}.{kk}": vv for kk, vv in v.items()})
            else:
                out[k] = v
        return out
    return dict(snap[section])


def cmd_matrix(args):
    snaps = load_snapshots(args.snapshots)
    sections = ("timezone", "packages", "services", "users", "sshd", "sysctl", "cron", "env", "files", "facts")
    if args.section not in sections:
        raise DriftError(f"--section must be one of: {', '.join(sections)}")
    table = {}
    for host, snap in snaps.items():
        for key, value in flat_values(snap, args.section).items():
            table.setdefault(key, {}).setdefault(str(value), []).append(host)
    keys = sorted(table, key=str.lower)
    if args.key:
        keys = [k for k in keys if args.key.lower() in k.lower()]
        if not keys:
            raise DriftError(f"no key containing '{args.key}' in section {args.section}")
    total = len(snaps)
    for key in keys:
        variants = table[key]
        present = sum(len(h) for h in variants.values())
        flag = "" if len(variants) == 1 and present == total else "   <-- differs"
        print(f"{args.section}  {key}{flag}")
        for value, hosts in sorted(variants.items(), key=lambda kv: -len(kv[1])):
            print(f"    {short(value, 60):<60} {len(hosts):>2}: {' '.join(hosts)}")
        missing = [h for h in snaps if not any(h in hs for hs in variants.values())]
        if missing:
            print(f"    {'(not present)':<60} {len(missing):>2}: {' '.join(missing)}")
    return 0


def cmd_compare(args):
    snaps = load_snapshots(args.snapshots)
    for h in (args.host_a, args.host_b):
        if h not in snaps:
            raise DriftError(f"unknown host '{h}'")
    a, b = snaps[args.host_a], snaps[args.host_b]
    count = 0
    for section in ("timezone", "packages", "services", "users", "sshd", "sysctl", "cron", "env", "files"):
        va, vb = flat_values(a, section), flat_values(b, section)
        for key in sorted(set(va) | set(vb), key=str.lower):
            if va.get(key) != vb.get(key):
                count += 1
                print(f"{section:<9} {short(key, 44):<44} {short(va.get(key, '(missing)'), 30):<30} | "
                      f"{short(vb.get(key, '(missing)'), 30)}")
                if section == "files" and key in a["files"] and key in b["files"]:
                    for line in difflib.unified_diff(norm_text(a["files"][key]).splitlines(),
                                                     norm_text(b["files"][key]).splitlines(),
                                                     args.host_a, args.host_b, n=0, lineterm=""):
                        print(f"          {line}")
    print(f"\n{count} differences between {args.host_a} and {args.host_b}")
    return 0


# ----------------------------------------------------------------------------- CLI

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("validate", "show", "plan", "apply"):
        sp = sub.add_parser(name)
        sp.add_argument("--desired", required=True)
        sp.add_argument("--snapshots", required=True)
        if name == "show":
            sp.add_argument("--host", required=True)
        if name == "plan":
            sp.add_argument("--host")
            sp.add_argument("--format", choices=("text", "json"), default="text")
            sp.add_argument("--diff", action="store_true", help="show file differences")
            sp.add_argument("--show-unmanaged", action="store_true")
        if name == "apply":
            sp.add_argument("--out", required=True)
    sp = sub.add_parser("matrix")
    sp.add_argument("--snapshots", required=True)
    sp.add_argument("--section", required=True)
    sp.add_argument("--key")
    sp = sub.add_parser("compare")
    sp.add_argument("--snapshots", required=True)
    sp.add_argument("host_a")
    sp.add_argument("host_b")
    args = p.parse_args(argv)

    try:
        if args.cmd == "validate":
            snaps = load_snapshots(args.snapshots)
            desired, problems, warnings = load_desired(args.desired, set(snaps))
            for host, state in desired.items():
                if host in snaps:
                    problems += check_types(host, state, args.desired, snaps[host]["facts"])
            for w in warnings:
                print(f"warning: {w}")
            for prob in problems:
                print(f"error: {prob}")
            print("VALID" if not problems else f"INVALID ({len(problems)} problems)")
            return 0 if not problems else 1
        if args.cmd == "show":
            snaps = load_snapshots(args.snapshots)
            desired, problems, _ = load_desired(args.desired, set(snaps))
            if args.host not in desired:
                raise DriftError(f"host '{args.host}' is not in inventory.json")
            print(json.dumps(desired[args.host], indent=2, sort_keys=True))
            return 0
        if args.cmd == "plan":
            plan, warnings = build_plan(args.desired, args.snapshots, args.host, args.diff)
            if args.format == "json":
                plan["warnings"] = warnings
                print(json.dumps(plan, indent=2))
            else:
                print_plan(plan, warnings, args.show_unmanaged, args.diff)
            return 2 if plan["items"] else 0
        if args.cmd == "apply":
            return cmd_apply(args)
        if args.cmd == "matrix":
            return cmd_matrix(args)
        if args.cmd == "compare":
            return cmd_compare(args)
    except DriftError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
