#!/usr/bin/env python3
"""Archive l'audit actuel d'une cible dans history/, pour qu'un nouvel audit ne l'efface pas.

    uv run scripts/archive.py <audit>                  # appelé par scan.sh juste avant la remise à zéro
    uv run scripts/archive.py <audit> --rev <commit>   # récupère un audit écrasé depuis un ancien commit git

Ce qui est archivé, sauf si history/ l'a déjà (runs lancés depuis l'interface, archivage précédent) :
- l'audit : history/<date>-<audit>/ (meta.json + results/ : REPORT.md, JSON des 3 axes, résumé) ;
- les correctifs proposés : history/<date>-<audit>-fix/ (meta.json + fixes/) ;
- la critique : history/<date>-<audit>-critique/ (meta.json + results/CRITIQUE.md).

Lecture seule sur raw/ et results/ ; n'écrit que dans history/ (AUDIT_UI_HISTORY pour un autre dossier).
L'interface (ui/server.py) affiche ces entrées dans l'historique du projet, marquées « CLI ».
À commiter avec results/ pour que toute l'équipe les voie.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import report as R  # noqa: E402  (même validation que le rapport et l'interface)

ROOT = R.ROOT
HISTORY = Path(os.environ.get("AUDIT_UI_HISTORY", ROOT / "history"))
AUDIT_FILES = ["REPORT.md", "executive_summary.md", "security.json", "a11y.json", "green.json"]


def log(msg: str) -> None:
    print(f"[archive] {msg}", file=sys.stderr)


def parse_ts(value) -> datetime | None:
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None


class Source:
    """Lit les fichiers du dépôt, sur le disque ou à un commit git donné."""

    def __init__(self, rev: str | None):
        self.rev = rev

    def git(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True)

    def read(self, rel: str) -> bytes | None:
        if self.rev:
            r = self.git("show", f"{self.rev}:{rel}")
            return r.stdout if r.returncode == 0 else None
        p = ROOT / rel
        return p.read_bytes() if p.is_file() else None

    def files(self, rel: str) -> list[str]:
        if self.rev:
            r = self.git("ls-tree", "--name-only", f"{self.rev}:{rel}")
            return r.stdout.decode().split() if r.returncode == 0 else []
        p = ROOT / rel
        return sorted(x.name for x in p.iterdir() if x.is_file()) if p.is_dir() else []

    def written_at(self, rel: str) -> str | None:
        if self.rev:  # date du commit qui a écrit ce fichier
            r = self.git("log", "-1", "--format=%cI", self.rev, "--", rel)
            return r.stdout.decode().strip() or None
        p = ROOT / rel
        return datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).isoformat() if p.exists() else None


def history() -> list[tuple[Path, dict]]:
    out = []
    for d in sorted(HISTORY.iterdir()) if HISTORY.is_dir() else []:
        meta, _ = R.load_json(d / "meta.json")
        if isinstance(meta, dict):
            out.append((d, meta))
    return out


def same(a, b) -> bool:
    ta, tb = parse_ts(a), parse_ts(b)
    return bool(ta and tb and ta == tb)


def already(kind: str, audit: str, ts: str) -> Path | None:
    """Le run de ce type, pour cette cible, à l'instant ts est-il déjà dans history/ ?"""
    t = parse_ts(ts)
    for d, m in history():
        if (m.get("kind") or "audit") != kind or m.get("audit") != audit:
            continue
        if same(m.get("scanned_at"), ts) or same(m.get("started_at"), ts):
            return d
        a, b = parse_ts(m.get("started_at")), parse_ts(m.get("ended_at"))
        if m.get("origin") != "cli" and t and a and b and a - timedelta(seconds=5) <= t <= b + timedelta(seconds=5):
            return d  # run lancé depuis l'interface pendant lequel ce résultat a été produit
    return None


def new_dir(ts: str, audit: str, suffix: str = "") -> Path:
    stamp = (parse_ts(ts) or datetime.now(timezone.utc)).astimezone().strftime("%Y%m%d-%H%M%S")
    return HISTORY / f"{stamp}-{audit}{suffix}"


def write_meta(d: Path, meta: dict) -> None:
    (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def archive_audit(src: Source, audit: str, scan: dict) -> None:
    scanned = scan["scanned_at"]
    files = {f: src.read(f"results/{audit}/{f}") for f in AUDIT_FILES}
    if not any(files[f"{axe}.json"] for axe in R.AXES):
        log(f"audit du {scanned} : aucun résultat des sous-agents, rien à archiver")
        return
    if (d := already("audit", audit, scanned)):
        log(f"audit du {scanned} : déjà dans {d.name}")
        return
    d = new_dir(scanned, audit)
    (d / "results").mkdir(parents=True)
    for name, data in files.items():
        if data is not None:
            (d / "results" / name).write_bytes(data)
    tdir = R.target_dir(scan)
    tdir = tdir if tdir and tdir.is_dir() else None
    check, _ = R.schema_errors_factory()
    counts = Counter()
    for axe in R.AXES:
        data, err = R.load_json(d / "results" / f"{axe}.json")
        if not err:
            valid, *_ = R.validate_results(axe, data, tdir, check)
            counts.update(f["severity"] for f in valid)
    counts = {s: counts[s] for s in R.SEVERITIES}
    write_meta(d, {"id": d.name, "kind": "audit", "project": scan.get("target"), "audit": audit,
                   "model": scan.get("model"), "model_id": None, "origin": "cli", "imported": True, "archived": True,
                   "started_at": scanned, "ended_at": None, "scanned_at": scanned, "status": "done",
                   "counts": counts, "total": sum(counts.values())})
    log(f"audit du {scanned} ({sum(counts.values())} findings) → {d.name}")


def archive_fixes(src: Source, audit: str, scan: dict) -> None:
    raw = src.read(f"results/{audit}/fixes/fixes.json")
    fx = json.loads(raw) if raw else None
    if not isinstance(fx, dict) or not fx.get("fixes") or not fx.get("created_at"):
        return
    created = fx["created_at"]
    if (d := already("fix", audit, created)):
        log(f"correctifs du {created} : déjà dans {d.name}")
        return
    d = new_dir(created, audit, "-fix")
    (d / "fixes").mkdir(parents=True)
    for name in src.files(f"results/{audit}/fixes"):
        data = src.read(f"results/{audit}/fixes/{name}")
        if data is not None:
            (d / "fixes" / name).write_bytes(data)
    status = Counter((f.get("verification") or {}).get("status") for f in fx["fixes"])
    write_meta(d, {"id": d.name, "kind": "fix", "project": scan.get("target"), "audit": audit,
                   "model": fx.get("model"), "model_id": None, "origin": "cli", "imported": True, "archived": True,
                   "started_at": created, "ended_at": fx.get("finalized_at"), "status": "done",
                   "based_on_scanned_at": scan["scanned_at"],
                   "fixes": {"verified": status["verified"], "not_fixed": status["not_fixed"],
                             "untested": status["untested"], "total": len(fx["fixes"])}})
    log(f"correctifs du {created} ({len(fx['fixes'])}) → {d.name}")


def archive_critique(src: Source, audit: str, scan: dict) -> None:
    rel = f"results/{audit}/CRITIQUE.md"
    data = src.read(rel)
    if not data:
        return
    for d, m in history():  # même contenu déjà archivé (lancée depuis l'interface, ou archivage précédent)
        if m.get("kind") == "critique" and m.get("audit") == audit and (d / "results" / "CRITIQUE.md").exists() \
                and (d / "results" / "CRITIQUE.md").read_bytes() == data:
            log(f"critique : déjà dans {d.name}")
            return
    d = new_dir(scan["scanned_at"], audit, "-critique")  # une critique porte sur un audit : même date de dossier
    if d.exists():
        log(f"critique : {d.name} existe déjà")
        return
    (d / "results").mkdir(parents=True)
    (d / "results" / "CRITIQUE.md").write_bytes(data)
    m = re.search(r"Note de fiabilité[^:\n]*:\s*(\d+(?:[.,]\d+)?)\s*/\s*10", data.decode("utf-8", "replace"))
    write_meta(d, {"id": d.name, "kind": "critique", "project": scan.get("target"), "audit": audit,
                   "model": None, "model_id": None, "origin": "cli", "imported": True, "archived": True,
                   "started_at": src.written_at(rel) or scan["scanned_at"], "ended_at": None, "status": "done",
                   "based_on_scanned_at": scan["scanned_at"], "critique_note": m.group(1) if m else None})
    log(f"critique → {d.name}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audit", help="nom de l'audit (dossier de results/), ex. audit-finale")
    ap.add_argument("--rev", help="commit git où lire l'audit (récupère un audit écrasé)")
    args = ap.parse_args()
    src = Source(args.rev)
    raw = src.read(f"raw/{args.audit}/scan_meta.json")
    scan = json.loads(raw) if raw else None
    if not isinstance(scan, dict) or not scan.get("scanned_at"):
        log(f"{args.audit} : pas d'audit précédent, rien à archiver")
        return 0
    archive_audit(src, args.audit, scan)
    archive_fixes(src, args.audit, scan)
    archive_critique(src, args.audit, scan)
    return 0


if __name__ == "__main__":
    sys.exit(main())
