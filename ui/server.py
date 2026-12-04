#!/usr/bin/env python3
"""Interface web locale de l'agent d'audit.

    uv run ui/server.py                 # → http://127.0.0.1:8765
    uv run ui/server.py --port 9000

- Liste les dépôts de projets/ (commités) et de target/ (clones externes, ignorés par git).
- Affiche le dernier rapport de chacun : résumé, compteurs, findings validés par scripts/report.py.
- « Lancer l'audit » démarre `claude -p "/audit <dépôt>"` en arrière-plan et suit son déroulement en
  direct (scanners, sous-agents, validation) à partir du flux stream-json.
- « Proposer des correctifs » lance `claude -p "/fix <dépôt>"` : l'agent fixer corrige une COPIE du projet
  (.fixes/<audit>/, un commit par finding) ; l'interface affiche les commits et leurs diffs. Le code réel n'est pas modifié.
- « Critiquer l'audit » lance `claude -p "/critique <dépôt>"` : l'agent critic écrit results/<audit>/CRITIQUE.md.
- « Comparer » lance `claude -p "/compare <dépôt>"` : l'agent arbitre classe les audits et correctifs de l'historique
  (results/<audit>/COMPARAISON.md, comparison.json).
- Garde l'historique des audits dans history/<run>/ : meta.json + copie des résultats
  (le journal complet events.jsonl reste local, il est ignoré par git).

Tests sans consommer de quota : AUDIT_UI_REPLAY=<journal stream-json> (et AUDIT_UI_REPLAY_FIX pour /fix)
(AUDIT_UI_REPLAY_CRITIQUE, AUDIT_UI_REPLAY_COMPARE)
rejoue un journal au lieu de lancer claude ; AUDIT_UI_HISTORY=<dossier> isole l'historique.

Importer un journal existant dans l'historique :
    uv run ui/server.py --import <journal.jsonl> projets/audit-finale [--status interrupted]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
from collections import Counter
from datetime import datetime, timedelta, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
UI = ROOT / "ui"
RESULTS = ROOT / "results"
RAW = ROOT / "raw"
PROJECT_DIRS = {"projets": True, "target": False}  # dossier -> commité ?
HISTORY = Path(os.environ.get("AUDIT_UI_HISTORY", ROOT / "history"))
REPLAY = os.environ.get("AUDIT_UI_REPLAY")          # journal rejoué à la place de /audit
REPLAY_FIX = os.environ.get("AUDIT_UI_REPLAY_FIX")  # journal rejoué à la place de /fix
REPLAY_CRITIQUE = os.environ.get("AUDIT_UI_REPLAY_CRITIQUE")  # journal rejoué à la place de /critique
REPLAY_COMPARE = os.environ.get("AUDIT_UI_REPLAY_COMPARE")  # journal rejoué à la place de /compare
REPLAYS = {"audit": ("AUDIT_UI_REPLAY", REPLAY), "fix": ("AUDIT_UI_REPLAY_FIX", REPLAY_FIX),
           "critique": ("AUDIT_UI_REPLAY_CRITIQUE", REPLAY_CRITIQUE), "compare": ("AUDIT_UI_REPLAY_COMPARE", REPLAY_COMPARE)}
KINDS = {"audit": "/audit", "fix": "/fix", "critique": "/critique", "compare": "/compare"}
MODELS = {"sonnet": "Sonnet (rapide, économe)", "opus": "Opus (plus précis, coûteux)"}
SKIP_DIRS = {".git", "node_modules", "vendor", "dist", "build", "__pycache__", ".venv"}
SNAPSHOT_FILES = ["REPORT.md", "executive_summary.md", "security.json", "a11y.json", "green.json"]

sys.path.insert(0, str(ROOT / "scripts"))
import report as R  # noqa: E402  (même validation que le rapport : un seul contrat)
import archive as A  # noqa: E402  (infos d'une critique, date d'écriture d'un résultat commité)

CHECK_SCHEMA, _ = R.schema_errors_factory()
LOCK = threading.Lock()
CURRENT: dict = {"id": None, "proc": None, "cancelled": False}


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def audit_name(folder: str) -> str:
    """Même règle que scripts/scan.sh."""
    return re.sub(r"[^A-Za-z0-9._-]", "_", folder)


# --------------------------------------------------------------------------- projets & résultats

def repo_stats(path: Path) -> dict:
    files, size, exts = 0, 0, Counter()
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in filenames:
            files += 1
            try:
                size += (Path(dirpath) / f).stat().st_size
            except OSError:
                pass
            ext = f.rsplit(".", 1)[-1].lower() if "." in f.lstrip(".") else ""
            if ext:
                exts[ext] += 1
    return {"files": files, "size_kb": size // 1024, "top_ext": [e for e, _ in exts.most_common(5)]}


def repo_description(path: Path) -> str:
    readme = next((p for p in [path / "README.md", path / "readme.md"] if p.is_file()), None)
    if not readme:
        return ""
    title, para = "", ""
    for line in readme.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if not title and s.startswith("# "):
            title = s[2:]
        elif title and s and not s.startswith(("#", "```", "!", "|")):
            para = s
            break
    return f"{title} : {para}" if title and para else title or para


def audit_summary(audit: str, with_findings: bool = False) -> dict | None:
    meta = R.load_meta(audit)
    if not meta:
        return None
    tdir = R.target_dir(meta)
    tdir = tdir if tdir and tdir.is_dir() else None
    axes, counts = {}, {s: 0 for s in R.SEVERITIES}
    for axe in R.AXES:
        data, err = R.load_json(RESULTS / audit / f"{axe}.json")
        if err:
            axes[axe] = {"status": err, "count": 0, "rejected": 0, "notes": "", "findings": []}
            continue
        valid, rejected, _, notes = R.validate_results(axe, data, tdir, CHECK_SCHEMA)
        by_sev = Counter(f["severity"] for f in valid)
        for s in R.SEVERITIES:
            counts[s] += by_sev[s]
        axes[axe] = {"status": "ok", "count": len(valid), "rejected": len(rejected), "notes": notes,
                     "by_severity": {s: by_sev[s] for s in R.SEVERITIES},
                     "findings": sorted(valid, key=R.sort_key) if with_findings else []}
    summary = RESULTS / audit / "executive_summary.md"
    return {"audit": audit, "target": meta.get("target"), "scanned_at": meta.get("scanned_at"),
            "tools": meta.get("tools", {}), "axes": axes, "counts": counts, "total": sum(counts.values()),
            "summary_md": summary.read_text(encoding="utf-8") if summary.exists() else "",
            "has_report": (RESULTS / audit / "REPORT.md").exists()}


def load_fixes(audit: str, with_diffs: bool = False) -> dict | None:
    fixes = R.load_fixes(audit)
    if fixes and with_diffs:
        for f in fixes["fixes"]:
            d = RESULTS / audit / "fixes" / f.get("diff", "")
            f["diff_text"] = d.read_text(encoding="utf-8", errors="replace")[:200_000] if d.is_file() else ""
    return fixes


def list_projects() -> list[dict]:
    out = []
    for base, committed in PROJECT_DIRS.items():
        d = ROOT / base
        if not d.is_dir():
            continue
        for p in sorted(d.iterdir(), key=lambda x: x.name.lower()):
            if not p.is_dir() or p.name.startswith("."):
                continue
            audit = audit_name(p.name)
            out.append({"name": p.name, "path": f"{base}/{p.name}", "audit": audit, "committed": committed,
                        "description": repo_description(p), "stats": repo_stats(p),
                        "last": audit_summary(audit),
                        "fixes_count": len((load_fixes(audit) or {}).get("fixes", []))})
    return out


def project_by_path(path: str) -> dict | None:
    return next((p for p in list_projects() if p["path"] == path), None)


# --------------------------------------------------------------------------- lecture du flux stream-json

def rel(p: str) -> str:
    return str(p).replace(str(ROOT) + "/", "")


def describe(name: str, inp: dict) -> str:
    if name == "Bash":
        return "$ " + (inp.get("description") or inp.get("command", ""))[:180]
    if name == "Read":
        return "Lit " + rel(inp.get("file_path", ""))
    if name == "Grep":
        where = f" dans {rel(inp['path'])}" if inp.get("path") else ""
        return f"Cherche « {str(inp.get('pattern', ''))[:70]} »{where}"
    if name == "Glob":
        return f"Liste {inp.get('pattern', '')}" + (f" dans {rel(inp['path'])}" if inp.get("path") else "")
    if name in ("Write", "Edit"):
        return ("Écrit " if name == "Write" else "Modifie ") + rel(inp.get("file_path", ""))
    return name


PHASE_KEYS = {"audit": ("scan", "agents", "report", "summary"), "fix": ("prepare", "agents", "finalize"),
              "critique": ("agents", "critique"), "compare": ("prepare", "agents", "compare")}


def comparison(audit: str) -> dict | None:
    """Comparaison actuelle des audits et correctifs (agent arbitre) : COMPARAISON.md + comparison.json."""
    md, js = RESULTS / audit / "COMPARAISON.md", RESULTS / audit / "comparison.json"
    if not md.exists():
        return None
    data, _ = R.load_json(js)
    return {"md": md.read_text(encoding="utf-8"), "data": data if isinstance(data, dict) else None,
            "at": datetime.fromtimestamp(md.stat().st_mtime, timezone.utc).isoformat()}



def parse_run(events_path: Path, kind: str = "audit") -> dict:
    """Reconstitue le déroulement d'un run (/audit ou /fix) : étapes, sous-agents, événements, coût."""
    phases = {k: "todo" for k in ("scan", "agents", "report", "summary", "prepare", "finalize", "critique", "compare")}
    agents: dict[str, dict] = {}
    events: list[dict] = []
    watched: dict[str, str] = {}  # tool_use_id Bash/Write → étape
    commits: dict[str, str] = {}  # tool_use_id d'un « fix.sh commit » → auteur (sa sortie dit si le correctif est vérifié)
    info = {"model": None, "started_at": None, "last_at": None, "cost_usd": None, "denials": 0, "finished": False}

    def add(ts, who, kind, text):
        events.append({"ts": ts, "who": who, "kind": kind, "text": text})

    if not events_path.exists():
        return {"phases": {k: phases[k] for k in PHASE_KEYS[kind]}, "agents": [], "events": [], **info}
    for line in events_path.open(encoding="utf-8", errors="replace"):
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(e, dict):
            continue
        ts = e.get("timestamp") or e.get("written_at")
        if ts:
            info["started_at"] = info["started_at"] or ts
            info["last_at"] = ts
        typ, sub, parent = e.get("type"), e.get("subtype"), e.get("parent_tool_use_id")
        who = agents[parent]["type"] if parent in agents else "orchestrateur"

        if typ == "system" and sub == "init":
            info["model"] = info["model"] or e.get("model")
        elif typ == "assistant" and isinstance(e.get("message"), dict):
            for c in e["message"].get("content") or []:
                if not isinstance(c, dict):
                    continue
                if c.get("type") == "tool_use":
                    name, inp = c.get("name"), c.get("input") or {}
                    if name in ("Agent", "Task"):
                        agents[c["id"]] = {"type": inp.get("subagent_type", "?"), "state": "running", "calls": 0,
                                           "tokens": 0, "last": "", "summary": "", "started_at": ts, "ended_at": None,
                                           "background": bool(inp.get("run_in_background"))}
                        phases["agents"] = "running"
                        add(ts, who, "agent", f"Lance le sous-agent « {inp.get('subagent_type', '?')} »")
                        continue
                    text = describe(name, inp)
                    if parent in agents:
                        agents[parent]["calls"] += 1
                        agents[parent]["last"] = text
                    cmd = inp.get("command", "") if name == "Bash" else ""
                    if "fix.sh prepare" in cmd or ("compare.py" in cmd and "--check" not in cmd):
                        phases["prepare"] = "running"
                        watched[c["id"]] = "prepare"
                    elif "fix.sh finalize" in cmd:
                        phases["finalize"] = "running"
                        watched[c["id"]] = "finalize"
                    elif "fix.sh commit" in cmd:
                        m = re.search(r"fix\.sh commit \S+ (\S+)", cmd)
                        text = f"Commit du correctif {m.group(1) if m else ''}"
                        commits[c["id"]] = who
                    elif "scan.sh" in cmd:
                        phases["scan"] = "running"
                        watched[c["id"]] = "scan"
                    elif "report.py" in cmd and "--check" not in cmd and parent not in agents:
                        phases["report"] = "running"
                        watched[c["id"]] = "report"
                    elif name == "Write" and str(inp.get("file_path", "")).endswith("COMPARAISON.md"):
                        phases["compare"] = "running"
                        watched[c["id"]] = "compare"
                    elif name == "Write" and str(inp.get("file_path", "")).endswith("CRITIQUE.md"):
                        phases["critique"] = "running"
                        watched[c["id"]] = "critique"
                    elif name == "Write" and "executive_summary" in inp.get("file_path", ""):
                        phases["summary"] = "running"
                        watched[c["id"]] = "summary"
                    add(ts, who, "tool", text)
                elif c.get("type") == "text" and parent is None and str(c.get("text", "")).strip():
                    add(ts, who, "text", rel(c["text"].strip())[:600])
        elif typ == "user" and isinstance(e.get("message"), dict):
            for c in e["message"].get("content") or []:
                if not isinstance(c, dict) or c.get("type") != "tool_result":
                    continue
                tid = c.get("tool_use_id")
                if c.get("is_error"):
                    content = c.get("content")
                    msg = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
                    add(ts, who, "error", msg[:240])
                if tid in commits and not c.get("is_error"):
                    content = c.get("content")
                    out = content if isinstance(content, str) else " ".join(
                        x.get("text", "") for x in content or [] if isinstance(x, dict))
                    line = next((l for l in out.splitlines() if l.startswith("✓")), out.strip()[:300])
                    add(ts, commits[tid], "done", rel(line)[:300])
                if tid in watched and phases[watched[tid]] == "running":
                    # scan.sh lancé en arrière-plan : la fin arrive par task_notification
                    if not (watched[tid] == "scan" and "background" in str(c.get("content", "")).lower()):
                        phases[watched[tid]] = "failed" if c.get("is_error") else "done"
                if tid in agents and not agents[tid]["background"]:
                    agents[tid]["state"] = "failed" if c.get("is_error") else "completed"
                    agents[tid]["ended_at"] = ts
        elif typ == "system" and sub == "task_progress":
            a = agents.get(e.get("tool_use_id"))
            if a:
                a["last"] = rel(e.get("description") or "") or a["last"]
                usage = e.get("usage") or {}
                a["tokens"] = usage.get("total_tokens", a["tokens"])
                a["calls"] = max(a["calls"], usage.get("tool_uses", 0))
        elif typ == "system" and sub == "task_notification":
            tid, status = e.get("tool_use_id"), e.get("status")
            if tid in agents:
                a = agents[tid]
                summary = rel(e.get("summary") or "")
                a["state"], a["ended_at"], a["summary"] = status or "completed", ts, summary[:500]
                add(ts, a["type"], "done", f"Terminé ({status}) : {summary[:200]}")
            elif tid in watched:
                phases[watched[tid]] = "done" if status == "completed" else "failed"
        elif typ == "system" and sub == "permission_denied":
            info["denials"] += 1
            add(ts, who, "error", f"Permission refusée ({e.get('tool_name')})")
        elif typ == "result":
            info["finished"] = True
            cost = e.get("total_cost_usd")
            if isinstance(cost, (int, float)):
                info["cost_usd"] = max(info["cost_usd"] or 0, cost)

    if agents and all(a["state"] != "running" for a in agents.values()):
        phases["agents"] = "failed" if any(a["state"] == "failed" for a in agents.values()) else "done"
    return {"phases": {k: phases[k] for k in PHASE_KEYS[kind]}, "agents": list(agents.values()), "events": events[-400:], **info}


# --------------------------------------------------------------------------- historique

def run_dir(run_id: str) -> Path | None:
    d = HISTORY / run_id
    return d if re.fullmatch(r"[A-Za-z0-9._-]+", run_id) and d.is_dir() else None


def read_meta(d: Path) -> dict:
    try:
        return json.loads((d / "meta.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def write_meta(d: Path, meta: dict) -> None:
    (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def list_runs() -> list[dict]:
    if not HISTORY.is_dir():
        return []
    runs = [read_meta(d) for d in HISTORY.iterdir() if d.is_dir()]
    return sorted([r for r in runs if r], key=lambda r: r.get("started_at") or "", reverse=True)


def parse_ts(value) -> datetime | None:
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None


def covers(run: dict, ts) -> bool:
    """L'instant ts (ex. scanned_at d'un audit) tombe-t-il pendant ce run ?"""
    if run.get("origin") == "cli":
        return run.get("started_at") == ts
    t, a = parse_ts(ts), parse_ts(run.get("started_at"))
    b = parse_ts(run.get("ended_at")) or datetime.now(timezone.utc)
    return bool(t and a and a - timedelta(seconds=5) <= t <= b + timedelta(seconds=5))


def fix_counts(items: list) -> dict:
    c = {k: sum(1 for f in items if f.get("verification", {}).get("status") == k) for k in ("verified", "not_fixed", "untested")}
    c["total"] = len(items)
    return c


def project_timeline(p: dict) -> dict:
    """Audits du projet (du plus récent au plus ancien), chacun avec les runs de correctifs basés sur lui.

    Les runs lancés depuis l'interface viennent de history/. Un audit ou des correctifs présents dans results/
    sans run correspondant ont été lancés en ligne de commande : ils sont ajoutés (origin = "cli", modèle inconnu).
    """
    runs = []
    for r in list_runs():
        if r.get("project") == p["path"]:
            r = dict(r, kind=r.get("kind") or "audit",  # origin « cli » : archivé par scripts/archive.py
                     origin=r.get("origin") or ("import" if r.get("imported") else "ui"))
            runs.append(r)
    audits = [r for r in runs if r["kind"] == "audit"]
    fixes = [r for r in runs if r["kind"] == "fix"]
    crits = [r for r in runs if r["kind"] == "critique"]

    scanned = R.load_meta(p["audit"]).get("scanned_at")
    if scanned:
        cur = next((a for a in audits if covers(a, scanned)), None)
        if cur is None:
            summ = audit_summary(p["audit"]) or {}
            cur = {"id": None, "kind": "audit", "origin": "cli", "project": p["path"], "audit": p["audit"],
                   "status": "done", "started_at": scanned, "ended_at": None, "counts": summ.get("counts"),
                   "model": R.load_meta(p["audit"]).get("model")}  # AUDIT_MODEL, si défini au lancement
            audits.append(cur)
        cur.update(current=True, scanned_at=scanned)
    fx = R.load_fixes(p["audit"])
    if fx:
        created = fx.get("created_at")
        curf = next((f for f in fixes if covers(f, created)), None)
        if curf is None:
            curf = {"id": None, "kind": "fix", "origin": "cli", "project": p["path"], "audit": p["audit"],
                    "status": "done", "started_at": created, "ended_at": fx.get("finalized_at"),
                    "fixes": fix_counts(fx["fixes"]), "model": fx.get("model")}
            fixes.append(curf)
        curf["current"] = True
    crit = RESULTS / p["audit"] / "CRITIQUE.md"
    if crit.exists():  # critique actuelle
        text = crit.read_text(encoding="utf-8")
        written = datetime.fromtimestamp(crit.stat().st_mtime, timezone.utc).isoformat()
        # 1. lancée depuis l'interface : le run pendant lequel CRITIQUE.md a été écrit
        curc = next((c for c in crits if c.get("status") == "done" and c.get("origin") != "cli" and covers(c, written)), None)
        if curc is None:  # 2. déjà archivée (scripts/archive.py) : même texte
            norm = text.replace("\r\n", "\n")
            curc = next((c for c in crits if (HISTORY / c["id"] / "results" / "CRITIQUE.md").exists() and
                         (HISTORY / c["id"] / "results" / "CRITIQUE.md").read_text(encoding="utf-8").replace("\r\n", "\n") == norm), None)
        if curc is None:  # 3. lancée en ligne de commande
            info = A.critique_meta(text)
            at = A.first_written(f"results/{p['audit']}/CRITIQUE.md")
            curc = {"id": None, "kind": "critique", "origin": "cli", "project": p["path"], "audit": p["audit"],
                    "status": "done", "started_at": at, "ended_at": None,
                    "based_on_scanned_at": info["about"] or A.critique_about(at, scanned),
                    "critique_note": info["note"], "critique_fix_note": info["fix_note"]}
            crits.append(curc)
        curc["current"] = True

    epoch = datetime.min.replace(tzinfo=timezone.utc)
    when = lambda r: parse_ts(r.get("started_at")) or epoch  # noqa: E731
    audits.sort(key=when, reverse=True)
    for a in audits:
        a["fix_runs"] = []
    orphans = []
    for f in sorted(fixes + crits, key=when, reverse=True):
        base = None
        if f.get("based_on_scanned_at"):
            base = next((a for a in audits if covers(a, f["based_on_scanned_at"])), None)
        if base is None:  # un /fix part toujours du dernier audit lancé avant lui
            base = next((a for a in audits if when(a) <= when(f)), None)
        f["based_on"] = ({"id": base.get("id"), "at": base.get("scanned_at") or base.get("started_at"),
                          "model": base.get("model"), "model_id": base.get("model_id"), "origin": base["origin"]}
                         if base else None)
        (base["fix_runs"] if base else orphans).append(f)
    return {"audits": audits, "orphans": orphans}


def find_in_timeline(tl: dict, kind: str, pred) -> dict | None:
    for a in tl["audits"]:
        if kind == "audit" and pred(a):
            return a
        for f in a["fix_runs"]:  # correctifs et critiques basés sur cet audit
            if f["kind"] == kind and pred(f):
                return f
    return next((f for f in tl["orphans"] if f["kind"] == kind and pred(f)), None)


def snapshot(audit: str, d: Path) -> dict | None:
    """Copie les résultats de l'audit dans l'historique et renvoie les compteurs validés."""
    src = RESULTS / audit
    if not src.is_dir():
        return None
    (d / "results").mkdir(exist_ok=True)
    for f in SNAPSHOT_FILES:
        if (src / f).exists():
            shutil.copy2(src / f, d / "results" / f)
    if (RAW / audit / "scan_meta.json").exists():  # outils, cible, modèle : pour rétablir cet audit plus tard
        (d / "raw").mkdir(exist_ok=True)
        shutil.copy2(RAW / audit / "scan_meta.json", d / "raw" / "scan_meta.json")
    s = audit_summary(audit)
    return {"counts": s["counts"], "total": s["total"]} if s else None


def finalize(d: Path, exit_code: int | None, cancelled: bool, forced_status: str | None = None) -> dict:
    meta = read_meta(d)
    kind = meta.get("kind", "audit")
    run = parse_run(d / "events.jsonl", kind)
    if forced_status:
        status = forced_status
    elif cancelled:
        status = "cancelled"
    elif exit_code == 0 and run["finished"]:
        status = "done"
    else:
        status = "failed"
    # En rejeu, les horodatages du journal sont anciens : la fin est « maintenant ».
    ended = now_iso() if meta.get("replay") else run["last_at"] or now_iso()
    meta.update(status=status, exit_code=exit_code, ended_at=ended,
                cost_usd=run["cost_usd"], model_id=run["model"], permission_denials=run["denials"],
                agents={a["type"]: a["state"] for a in run["agents"]})
    scanned = R.load_meta(meta["audit"]).get("scanned_at")
    if kind == "audit" and scanned and covers(meta, scanned):
        meta["scanned_at"] = scanned
    if status in ("done", "interrupted") and kind == "audit":
        snap = snapshot(meta["audit"], d)
        if snap:
            meta.update(snap)
    if status in ("done", "interrupted") and kind == "fix":
        src = RESULTS / meta["audit"] / "fixes"
        if src.is_dir():
            shutil.copytree(src, d / "fixes", dirs_exist_ok=True)
            meta["fixes"] = fix_counts((R.load_fixes(meta["audit"]) or {}).get("fixes", []))
    if status in ("done", "interrupted") and kind == "critique":
        src, started = RESULTS / meta["audit"] / "CRITIQUE.md", parse_ts(meta.get("started_at"))
        if src.exists() and started and src.stat().st_mtime >= started.timestamp() - 5:  # écrite par ce run
            (d / "results").mkdir(exist_ok=True)
            shutil.copy2(src, d / "results" / "CRITIQUE.md")
            info = A.critique_meta(src.read_text(encoding="utf-8"))
            meta.update(critique_note=info["note"], critique_fix_note=info["fix_note"])
    if status in ("done", "interrupted") and kind == "compare":
        cmp, started = comparison(meta["audit"]), parse_ts(meta.get("started_at"))
        if cmp and started and parse_ts(cmp["at"]) >= started - timedelta(seconds=5):  # écrite par ce run
            (d / "results").mkdir(exist_ok=True)
            for f in ("COMPARAISON.md", "comparison.json"):
                shutil.copy2(RESULTS / meta["audit"] / f, d / "results" / f)
            meta["comparison"] = {k: (cmp["data"] or {}).get(k) for k in ("best_audit", "best_fix")}
    write_meta(d, meta)
    return meta


def start_run(project: dict, model: str, kind: str = "audit") -> dict:
    with LOCK:
        proc = CURRENT["proc"]
        if proc is not None and proc.poll() is None:
            raise RuntimeError(f"un audit est déjà en cours ({CURRENT['id']}) : un seul à la fois")
        run_id = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + project["audit"] + ("" if kind == "audit" else f"-{kind}")
        d = HISTORY / run_id
        d.mkdir(parents=True)
        replay = REPLAYS[kind][1]
        meta = {"id": run_id, "kind": kind, "project": project["path"], "audit": project["audit"], "model": model,
                "replay": bool(replay), "started_at": now_iso(), "status": "running"}
        if kind != "audit":  # correctifs et critique partent de l'audit actuel
            meta["based_on_scanned_at"] = R.load_meta(project["audit"]).get("scanned_at")
        write_meta(d, meta)
        if replay:
            cmd = [sys.executable, str(UI / "replay.py"), replay]
        elif any(r for _, r in REPLAYS.values()):
            shutil.rmtree(d)
            raise RuntimeError(f"mode rejeu : pas de journal à rejouer pour {KINDS[kind]} ({REPLAYS[kind][0]})")
        else:
            if not shutil.which("claude"):
                shutil.rmtree(d)
                raise RuntimeError("la commande claude est introuvable dans le PATH")
            cmd = ["claude", "-p", f"{KINDS[kind]} {project['path']}", "--model", model,
                   "--output-format", "stream-json", "--verbose"]
        env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
        env["AUDIT_MODEL"] = f"Claude {model.capitalize()}"  # repris par scan.sh / fix.sh (rapport, fixes.json)
        out = (d / "events.jsonl").open("w", encoding="utf-8")
        err = (d / "stderr.log").open("w", encoding="utf-8")
        proc = subprocess.Popen(cmd, cwd=ROOT, stdout=out, stderr=err, stdin=subprocess.DEVNULL,
                                env=env, start_new_session=True)
        CURRENT.update(id=run_id, proc=proc, cancelled=False)

    def watch():
        code = proc.wait()
        out.close()
        err.close()
        finalize(d, code, CURRENT["cancelled"] and CURRENT["id"] == run_id)
        with LOCK:
            if CURRENT["id"] == run_id:
                CURRENT.update(id=None, proc=None, cancelled=False)

    threading.Thread(target=watch, daemon=True).start()
    return meta


def cancel_run(run_id: str) -> bool:
    with LOCK:
        proc = CURRENT["proc"]
        if CURRENT["id"] != run_id or proc is None or proc.poll() is not None:
            return False
        CURRENT["cancelled"] = True
        try:
            os.killpg(proc.pid, signal.SIGTERM)  # claude + ses sous-agents + scanners
        except ProcessLookupError:
            pass
        return True


def import_log(log: Path, project_path: str, status: str | None) -> dict:
    project = project_by_path(project_path)
    if not project:
        raise SystemExit(f"projet inconnu : {project_path} (attendu projets/<x> ou target/<x>)")
    run = parse_run(log)
    started = (run["started_at"] or now_iso())[:19].replace("-", "").replace(":", "").replace("T", "-")
    d = HISTORY / f"{started}-{project['audit']}"
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy2(log, d / "events.jsonl")
    write_meta(d, {"id": d.name, "project": project_path, "audit": project["audit"], "model": None,
                   "imported": True, "started_at": run["started_at"], "status": "running"})
    return finalize(d, 0 if run["finished"] else None, False, status)


# --------------------------------------------------------------------------- HTTP

class Handler(BaseHTTPRequestHandler):
    server_version = "audit-ui"

    def log_message(self, fmt, *args):  # journal discret
        if "/api/runs/" not in (args[0] if args else ""):
            sys.stderr.write("[ui] " + fmt % args + "\n")

    def send(self, code: int, body, ctype: str = "application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else (
            json.dumps(body, ensure_ascii=False).encode() if not isinstance(body, str) else body.encode())
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def error(self, code: int, msg: str):
        self.send(code, {"error": msg})

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        if path in ("/", "/index.html"):
            return self.send(200, (UI / "index.html").read_bytes(), "text/html; charset=utf-8")
        if path == "/api/state":
            running = None
            if CURRENT["id"] and CURRENT["proc"] is not None and CURRENT["proc"].poll() is None:
                running = read_meta(HISTORY / CURRENT["id"])
            return self.send(200, {"projects": list_projects(), "running": running, "models": MODELS,
                                   "replay": any(r for _, r in REPLAYS.values())})
        if path == "/api/runs":
            return self.send(200, list_runs())
        m = re.fullmatch(r"/api/projects/(.+)", path)
        if m:
            p = project_by_path(m.group(1))
            if not p:
                return self.error(404, "projet inconnu")
            p["last"] = audit_summary(p["audit"], with_findings=True)
            crit = RESULTS / p["audit"] / "CRITIQUE.md"
            if p["last"] and crit.exists():
                p["last"]["critique_md"] = crit.read_text(encoding="utf-8")
            p["fixes"] = load_fixes(p["audit"], with_diffs=True)
            p["timeline"] = project_timeline(p)
            p["current_audit"] = find_in_timeline(p["timeline"], "audit", lambda r: r.get("current"))
            p["current_fix"] = find_in_timeline(p["timeline"], "fix", lambda r: r.get("current"))
            p["current_critique"] = find_in_timeline(p["timeline"], "critique", lambda r: r.get("current"))
            p["comparison"] = comparison(p["audit"])
            if p["comparison"]:  # run de l'interface pendant lequel elle a été écrite (modèle, déroulé)
                p["comparison"]["run"] = next((r for r in list_runs() if r.get("kind") == "compare" and r.get("project") == p["path"]
                                               and r.get("status") == "done" and covers(r, p["comparison"]["at"])), None)
            return self.send(200, p)
        if path == "/api/timeline":
            out = []
            for p in list_projects():
                tl = project_timeline(p)
                if tl["audits"] or tl["orphans"]:
                    out.append({"project": p["path"], "name": p["name"], **tl})
            return self.send(200, out)
        m = re.fullmatch(r"/api/runs/([^/]+)", path)
        if m:
            d = run_dir(m.group(1))
            if not d:
                return self.error(404, "audit inconnu")
            meta = read_meta(d)
            kind = meta.get("kind") or "audit"
            proj = project_by_path(meta.get("project", ""))
            if proj:  # audit de départ (correctifs), correctifs basés sur cet audit
                tl = project_timeline(proj)
                entry = find_in_timeline(tl, kind, lambda r: r.get("id") == meta.get("id"))
                if entry:
                    meta = dict(meta, based_on=entry.get("based_on"), fix_runs=entry.get("fix_runs"),
                                current=entry.get("current", False))
            return self.send(200, {"meta": meta, **parse_run(d / "events.jsonl", kind)})
        m = re.fullmatch(r"/api/runs/([^/]+)/report", path)
        if m:
            d = run_dir(m.group(1))
            f = next((x for x in (d / "results" / "REPORT.md", d / "fixes" / "FIXES.md", d / "results" / "CRITIQUE.md", d / "results" / "COMPARAISON.md") if x.exists()), None) if d else None
            if not f:
                return self.error(404, "pas de rapport pour ce run")
            return self.send(200, f.read_bytes(), "text/plain; charset=utf-8")
        m = re.fullmatch(r"/api/fixes/([A-Za-z0-9._-]+)", path)
        if m:
            f = RESULTS / m.group(1) / "fixes" / "FIXES.md"
            if not f.exists():
                return self.error(404, "pas de correctifs")
            return self.send(200, f.read_bytes(), "text/plain; charset=utf-8")
        m = re.fullmatch(r"/api/(report|critique|compare)/([A-Za-z0-9._-]+)", path)
        if m:
            f = RESULTS / m.group(2) / {"report": "REPORT.md", "critique": "CRITIQUE.md", "compare": "COMPARAISON.md"}[m.group(1)]
            if not f.exists():
                return self.error(404, f"pas de {m.group(1)}")
            return self.send(200, f.read_bytes(), "text/plain; charset=utf-8")
        self.error(404, "introuvable")

    def do_POST(self):
        path = unquote(urlparse(self.path).path)
        length = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(length) or b"{}") if length else {}
        except json.JSONDecodeError:
            return self.error(400, "JSON invalide")
        if path == "/api/runs":
            project = project_by_path(str(body.get("project", "")))
            model = body.get("model", "sonnet")
            kind = body.get("kind", "audit")
            if not project:
                return self.error(400, "projet inconnu")
            if kind not in KINDS:
                return self.error(400, f"type de run inconnu ({', '.join(KINDS)})")
            if kind != "audit" and not (project["last"] or {}).get("has_report"):
                return self.error(409, "ce projet n'a pas encore été audité : lance d'abord l'audit")
            if kind == "compare":
                tl = project_timeline(project)
                n_fix = sum(1 for a in tl["audits"] for f in a["fix_runs"] if f["kind"] == "fix")
                if len(tl["audits"]) < 2 and n_fix < 2:
                    return self.error(409, "rien à comparer : il faut au moins deux audits ou deux runs de correctifs")
            if model not in MODELS:
                return self.error(400, f"modèle inconnu (attendu : {', '.join(MODELS)})")
            try:
                return self.send(201, start_run(project, model, kind))
            except RuntimeError as e:
                return self.error(409, str(e))
        if path == "/api/restore":  # rétablir un ancien audit comme audit actuel (scripts/restore.py)
            rid = str(body.get("id", ""))
            if not re.fullmatch(r"[A-Za-z0-9._-]+", rid) or not run_dir(rid):
                return self.error(400, "audit inconnu")
            with LOCK:
                if CURRENT["proc"] is not None and CURRENT["proc"].poll() is None:
                    return self.error(409, "un run est en cours : attends sa fin")
                r = subprocess.run([sys.executable, str(ROOT / "scripts" / "restore.py"), rid], cwd=ROOT,
                                   capture_output=True, text=True, timeout=120)
            if r.returncode != 0:
                return self.error(409, (r.stderr.strip().splitlines() or ["échec"])[-1])
            return self.send(200, {"restored": rid, "log": r.stderr.strip()})
        m = re.fullmatch(r"/api/runs/([^/]+)/cancel", path)
        if m:
            return self.send(200, {"cancelled": cancel_run(m.group(1))})
        self.error(404, "introuvable")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--import", dest="import_log", nargs=2, metavar=("JOURNAL", "PROJET"),
                    help="importe un journal stream-json existant dans l'historique")
    ap.add_argument("--status", help="statut forcé pour --import (ex. interrupted)")
    args = ap.parse_args()
    if args.import_log:
        meta = import_log(Path(args.import_log[0]), args.import_log[1], args.status)
        print(json.dumps(meta, ensure_ascii=False, indent=2))
        return 0
    # Un audit « en cours » dans l'historique alors que le serveur redémarre : il est perdu.
    for r in list_runs():
        if r.get("status") == "running":
            finalize(HISTORY / r["id"], None, False, "interrupted")
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    mode = " (mode rejeu : aucun appel à claude)" if any(r for _, r in REPLAYS.values()) else ""
    print(f"Interface d'audit : http://127.0.0.1:{args.port}{mode}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
