#!/usr/bin/env python3
"""Rétablit un ancien audit de history/ comme audit actuel de son projet.

    uv run scripts/restore.py <id>      # ex. uv run scripts/restore.py 20261204-103256-audit-01-vitrine

1. Archive l'audit actuel, ses correctifs et sa critique dans history/ (scripts/archive.py) : rien n'est perdu.
2. Remplace dans results/<audit>/ le rapport, les JSON des 3 axes et le résumé par ceux de l'audit choisi,
   puis rétablit ses derniers correctifs (fixes/) et sa dernière critique (CRITIQUE.md), s'il en a.
3. Met à jour raw/<audit>/scan_meta.json (date et modèle de l'audit rétabli) et régénère REPORT.md.
« Proposer des correctifs » et « Critiquer l'audit » partent ensuite de cet audit. La comparaison (/compare) est
conservée. Le code du projet n'est pas touché. Pour revenir en arrière : rétablir l'autre audit.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive as A  # noqa: E402
import report as R  # noqa: E402

ROOT = R.ROOT


def log(msg: str) -> None:
    print(f"[restore] {msg}", file=sys.stderr)


def audit_at(m: dict) -> str | None:
    return m.get("scanned_at") or m.get("started_at")


def audit_covers(m: dict, ts) -> bool:
    """L'instant ts (scanned_at) désigne-t-il cet audit de l'historique ? (même règle que l'interface)"""
    if A.same(m.get("scanned_at"), ts) or A.same(m.get("started_at"), ts):
        return True
    a, b, t = A.parse_ts(m.get("started_at")), A.parse_ts(m.get("ended_at")), A.parse_ts(ts)
    return bool(m.get("origin") != "cli" and a and b and t and a - timedelta(seconds=5) <= t <= b + timedelta(seconds=5))


def model_label(m: dict) -> str | None:
    """Libellé du modèle pour scan_meta.json (affiché dans REPORT.md) : « Claude Sonnet 5.5 », « Antigravity (…) »…"""
    mid = re.match(r"^claude-([a-z]+)-(\d+)-(\d+)", m.get("model_id") or "")
    if mid:
        return f"Claude {mid.group(1).capitalize()} {mid.group(2)}.{mid.group(3)}"
    model = m.get("model")
    return f"Claude {model.capitalize()}" if model in ("sonnet", "opus", "haiku") else model


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id", help="identifiant de l'audit dans history/ (nom du dossier)")
    args = ap.parse_args()

    src_dir = A.HISTORY / args.id
    meta, err = R.load_json(src_dir / "meta.json")
    if err or not isinstance(meta, dict) or (meta.get("kind") or "audit") != "audit" or not (src_dir / "results").is_dir():
        log(f"{args.id} : pas un audit de history/ avec ses résultats")
        return 2
    audit, project = meta["audit"], meta["project"]
    res, raw = ROOT / "results" / audit, ROOT / "raw" / audit
    scan, _ = R.load_json(raw / "scan_meta.json")
    scan = scan if isinstance(scan, dict) else {}
    if scan.get("scanned_at") and audit_covers(meta, scan["scanned_at"]):
        log(f"{args.id} est déjà l'audit actuel de {project}")
        return 0

    # 1. l'audit actuel part dans history/ ; on ne remplace rien s'il n'y est pas
    if scan.get("scanned_at"):
        src = A.Source(None)
        A.archive_audit(src, audit, scan)
        A.archive_fixes(src, audit, scan)
        A.archive_critique(src, audit, scan)
        if any((res / f"{axe}.json").exists() for axe in R.AXES) and not A.already("audit", audit, scan["scanned_at"]):
            log("l'audit actuel n'a pas pu être archivé : rien n'est modifié")
            return 1

    # 2. résultats de l'audit choisi, puis ses derniers correctifs et sa dernière critique
    res.mkdir(parents=True, exist_ok=True)
    for name in A.AUDIT_FILES + ["CRITIQUE.md"]:
        (res / name).unlink(missing_ok=True)
    if (res / "fixes").is_dir():
        shutil.rmtree(res / "fixes")
    for name in A.AUDIT_FILES:
        if (src_dir / "results" / name).exists():
            shutil.copy2(src_dir / "results" / name, res / name)

    runs = [(d, m) for d, m in A.history() if m.get("project") == project and m.get("status", "done") == "done"]
    audits = [(d, m) for d, m in runs if (m.get("kind") or "audit") == "audit"]

    def base_of(m: dict) -> Path | None:
        if m.get("based_on_scanned_at"):
            return next((d for d, am in audits if audit_covers(am, m["based_on_scanned_at"])), None)
        t = A.parse_ts(m.get("started_at"))  # sans audit de départ connu : le dernier audit lancé avant
        before = [(A.parse_ts(audit_at(am)), d) for d, am in audits if t and A.parse_ts(audit_at(am)) and A.parse_ts(audit_at(am)) <= t]
        return max(before)[1] if before else None

    def latest(kind: str, needed: str) -> Path | None:
        cands = [(A.parse_ts(m.get("started_at")), d) for d, m in runs
                 if m.get("kind") == kind and (d / needed).exists() and base_of(m) == src_dir]
        return max(cands, key=lambda c: c[0] or A.parse_ts("1970-01-01T00:00:00Z"))[1] if cands else None

    fix = latest("fix", "fixes/fixes.json")
    if fix:
        shutil.copytree(fix / "fixes", res / "fixes")
    crit = latest("critique", "results/CRITIQUE.md")
    if crit:
        shutil.copy2(crit / "results" / "CRITIQUE.md", res / "CRITIQUE.md")

    # 3. scan_meta.json de l'audit rétabli (sauvegardé par archive.py), sinon l'actuel avec la date et le modèle corrigés
    old, _ = R.load_json(src_dir / "raw" / "scan_meta.json")
    new = dict(old if isinstance(old, dict) else scan, target=project)
    new.update(scanned_at=audit_at(meta), model=model_label(meta) or new.get("model"), restored_from=args.id)
    raw.mkdir(parents=True, exist_ok=True)
    (raw / "scan_meta.json").write_text(json.dumps(new, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "report.py"), audit], cwd=ROOT, stdout=subprocess.DEVNULL)

    log(f"audit actuel de {project} : {args.id} ({audit_at(meta)})"
        f"{f', correctifs {fix.name}' if fix else ''}{f', critique {crit.name}' if crit else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
