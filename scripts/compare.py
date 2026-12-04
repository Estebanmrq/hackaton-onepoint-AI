#!/usr/bin/env python3
"""Prépare la comparaison des audits et des correctifs d'une cible (/compare), puis valide son résultat.

    uv run scripts/compare.py <chemin_du_projet>     # → raw/<audit>/compare_input.json (lu par l'agent arbitre)
    uv run scripts/compare.py --check <audit>        # valide results/<audit>/comparison.json

1. Archive l'audit actuel dans history/ (scripts/archive.py) : chaque candidat a un identifiant stable.
2. Liste les candidats du projet dans history/ : audits et runs de correctifs.
3. Calcule pour chacun des métriques déterministes : findings validés ou rejetés par report.py, gravités,
   sources (outil ou llm), confiance, findings partagés avec les autres audits ou uniques (même axe, même
   fichier, lignes à ±5), findings graves trouvés par les autres et manqués, note de la critique s'il y en a une.
Code de sortie 3 s'il n'y a rien à comparer (moins de deux audits et moins de deux runs de correctifs).
Lecture seule sur le projet ; écrit history/ (archivage) et raw/<audit>/compare_input.json.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive as A  # noqa: E402
import report as R  # noqa: E402

ROOT = R.ROOT
LINE_TOLERANCE = 5
MAX_LISTED = 15
GRAVE = ("critical", "high")


def log(msg: str) -> None:
    print(f"[compare] {msg}", file=sys.stderr)


def at(m: dict) -> str | None:
    return m.get("scanned_at") or m.get("started_at")


def same_time(a, b, seconds: int = 5) -> bool:
    ta, tb = A.parse_ts(a), A.parse_ts(b)
    return bool(ta and tb and abs((ta - tb).total_seconds()) <= seconds)


def norm(path) -> str:
    return str(path or "").replace("\\", "/").lstrip("./")


def match(f: dict, g: dict) -> bool:
    """Même problème signalé par deux audits : même axe, même fichier, lignes proches (ou sans ligne)."""
    if f.get("axe") != g.get("axe") or norm(f.get("file")) != norm(g.get("file")):
        return False
    lf, lg = f.get("line"), g.get("line")
    return lf is None or lg is None or abs(int(lf) - int(lg)) <= LINE_TOLERANCE


def brief(f: dict) -> dict:
    return {k: f.get(k) for k in ("id", "axe", "severity", "title", "file", "line", "source", "confidence")}


def critique_base(m: dict, audits: list[dict]) -> dict | None:
    """Audit d'une critique sans en-tête : le dernier audit lancé avant elle."""
    t = A.parse_ts(m.get("started_at"))
    before = [a for a in audits if t and A.parse_ts(a["date"]) and A.parse_ts(a["date"]) <= t]
    return max(before, key=lambda a: A.parse_ts(a["date"]), default=None)


def load_audit(d: Path, meta: dict, tdir: Path | None, check) -> dict:
    valid, rejected = [], 0
    for axe in R.AXES:
        data, err = R.load_json(d / "results" / f"{axe}.json")
        if err:
            continue
        v, rej, _, _ = R.validate_results(axe, data, tdir, check)
        for f in v:
            f.setdefault("axe", axe)
        valid += v
        rejected += len(rej)
    return {"id": d.name, "date": at(meta), "model": meta.get("model_id") or meta.get("model"),
            "origin": meta.get("origin") or ("import" if meta.get("imported") else "ui"),
            "results_dir": str(d.relative_to(ROOT) / "results") if d.is_relative_to(ROOT) else str(d / "results"),
            "findings": valid, "rejected": rejected}


def prepare(project: str) -> int:
    path = Path(project.rstrip("/"))
    audit = path.name
    if not (ROOT / path).is_dir():
        log(f"{project} n'est pas un dossier")
        return 2
    project = str(path)
    # 1. l'audit actuel (et ses correctifs, sa critique) reçoit une entrée stable dans history/
    src = A.Source(None)
    raw = src.read(f"raw/{audit}/scan_meta.json")
    scan = json.loads(raw) if raw else None
    if isinstance(scan, dict) and scan.get("scanned_at"):
        A.archive_audit(src, audit, scan)
        A.archive_fixes(src, audit, scan)
        A.archive_critique(src, audit, scan)
    current_scan = (scan or {}).get("scanned_at")
    cur_fx, _ = R.load_json(ROOT / "results" / audit / "fixes" / "fixes.json")
    current_fix = (cur_fx or {}).get("created_at") if isinstance(cur_fx, dict) else None

    # 2. candidats
    runs = [(d, m) for d, m in A.history() if m.get("project") == project and m.get("status", "done") in ("done", "interrupted")]
    tdir = ROOT / path
    check, _ = R.schema_errors_factory()
    audits = [load_audit(d, m, tdir, check) for d, m in runs if (m.get("kind") or "audit") == "audit" and (d / "results").is_dir()]
    crits = [(d, m) for d, m in runs if m.get("kind") == "critique"]
    fixes_raw = [(d, m) for d, m in runs if m.get("kind") == "fix" and (d / "fixes" / "fixes.json").exists()]
    audits.sort(key=lambda a: a["date"] or "", reverse=True)

    # 3. métriques des audits
    found = {a["id"]: a.pop("findings") for a in audits}
    for a in audits:
        mine = found[a["id"]]
        others = [g for b in audits if b is not a for g in found[b["id"]]]
        shared = [f for f in mine if any(match(f, g) for g in others)]
        unique = [f for f in mine if f not in shared]
        missed: list[dict] = []
        for g in others:
            if g["severity"] in GRAVE and not any(match(g, f) for f in mine) and not any(match(g, m) for m in missed):
                missed.append(g)
        crit = next((m for d, m in crits if same_time(m.get("based_on_scanned_at"), a["date"])), None) or next(
            (m for d, m in crits if not m.get("based_on_scanned_at") and critique_base(m, audits) is a), None)
        a.update(
            current=same_time(a["date"], current_scan),
            total=len(mine),
            by_severity=dict(Counter(f["severity"] for f in mine)),
            by_axe=dict(Counter(f["axe"] for f in mine)),
            by_source={"outil": sum(f.get("source") != "llm" for f in mine), "llm": sum(f.get("source") == "llm" for f in mine)},
            by_confidence=dict(Counter(f.get("confidence") for f in mine)),
            shared=len(shared), unique=len(unique),
            unique_findings=[brief(f) for f in sorted(unique, key=R.sort_key)[:MAX_LISTED]],
            missed_grave=len(missed),
            missed_grave_findings=[brief(f) for f in sorted(missed, key=R.sort_key)[:MAX_LISTED]],
            critique=({"id": crit.get("id"), "note": crit.get("critique_note"),
                       "file": f"history/{crit.get('id')}/results/CRITIQUE.md"} if crit else None),
        )

    # 4. runs de correctifs
    fixes = []
    for d, m in fixes_raw:
        fx, _ = R.load_json(d / "fixes" / "fixes.json")
        items = (fx or {}).get("fixes") or []
        base = next((a for a in audits if same_time(a["date"], m.get("based_on_scanned_at"))), None)
        fixes.append({
            "id": d.name, "date": m.get("started_at"), "model": m.get("model_id") or m.get("model"),
            "origin": m.get("origin") or ("import" if m.get("imported") else "ui"),
            "based_on_audit": base["id"] if base else None,
            "current": same_time((fx or {}).get("created_at"), current_fix, 60) and bool(base and base["current"]),
            "fixes_dir": f"history/{d.name}/fixes", "total": len(items),
            "verification": dict(Counter((f.get("verification") or {}).get("status", "untested") for f in items)),
            "fixes": [{"finding_id": f.get("finding_id"), "severity": f.get("severity"), "axe": f.get("axe"),
                       "message": f.get("message"), "verification": (f.get("verification") or {}).get("status"),
                       "diff": f"history/{d.name}/fixes/{f.get('finding_id')}.diff"} for f in items],
        })
    fixes.sort(key=lambda f: f["date"] or "", reverse=True)

    out = {"project": project, "audit": audit, "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "line_tolerance": LINE_TOLERANCE, "audits": audits, "fix_runs": fixes}
    dest = ROOT / "raw" / audit / "compare_input.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for a in audits:
        log(f"audit {a['id']} ({a['model'] or 'modèle inconnu'}) : {a['total']} findings, {a['unique']} uniques, "
            f"{a['missed_grave']} graves manqués, {a['rejected']} rejetés{' · actuel' if a['current'] else ''}")
    for f in fixes:
        log(f"correctifs {f['id']} ({f['model'] or 'modèle inconnu'}) : {f['total']}, {f['verification']}")
    if len(audits) < 2 and len(fixes) < 2:
        log("rien à comparer : il faut au moins deux audits ou deux runs de correctifs dans l'historique")
        print(f"AUDIT_NAME={audit}")
        return 3
    log(f"→ {dest.relative_to(ROOT)}")
    print(f"AUDIT_NAME={audit}")
    return 0


def check(audit: str) -> int:
    inp, err = R.load_json(ROOT / "raw" / audit / "compare_input.json")
    if err:
        print(f"raw/{audit}/compare_input.json : {err} (lance d'abord scripts/compare.py <projet>)")
        return 1
    out, err = R.load_json(ROOT / "results" / audit / "comparison.json")
    if err:
        print(f"results/{audit}/comparison.json : {err}")
        return 1
    errors = []
    ids = {"audits": {a["id"] for a in inp["audits"]}, "fixes": {f["id"] for f in inp["fix_runs"]}}
    if not isinstance(out, dict):
        errors.append("le fichier doit contenir un objet")
        out = {}
    for key, kind in (("best_audit", "audits"), ("best_fix", "fixes")):
        v = out.get(key)
        if v is None:
            if len(ids[kind]) >= 1 and key == "best_audit":
                errors.append(f"{key} : manquant")
        elif v not in ids[kind]:
            errors.append(f"{key} : {v!r} n'est pas un candidat ({', '.join(sorted(ids[kind])) or 'aucun'})")
        if v is not None and not str(out.get(f"{key}_reason") or "").strip():
            errors.append(f"{key}_reason : manquant")
    for kind in ("audits", "fixes"):
        ranking = out.get(kind)
        if not isinstance(ranking, list):
            errors.append(f"{kind} : doit être une liste")
            continue
        seen = set()
        for i, r in enumerate(ranking):
            if not isinstance(r, dict) or r.get("id") not in ids[kind]:
                errors.append(f"{kind}[{i}] : id inconnu {r.get('id') if isinstance(r, dict) else r!r}")
                continue
            seen.add(r["id"])
            s = r.get("score")
            if not isinstance(s, (int, float)) or not 0 <= s <= 10:
                errors.append(f"{kind}[{i}] ({r['id']}) : score entre 0 et 10 attendu")
            if not str(r.get("verdict") or "").strip():
                errors.append(f"{kind}[{i}] ({r['id']}) : verdict manquant")
        if seen != ids[kind]:
            errors.append(f"{kind} : candidats non classés {sorted(ids[kind] - seen)}")
    if not (ROOT / "results" / audit / "COMPARAISON.md").exists():
        errors.append(f"results/{audit}/COMPARAISON.md : absent")
    for e in errors:
        print(f"✕ {e}")
    print(f"{len(errors)} erreur{'s' if len(errors) > 1 else ''}")
    return 1 if errors else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="chemin du projet (ex. projets/audit-finale), ou nom de l'audit avec --check")
    ap.add_argument("--check", action="store_true", help="valide results/<audit>/comparison.json")
    args = ap.parse_args()
    return check(Path(args.target.rstrip("/")).name) if args.check else prepare(args.target)


if __name__ == "__main__":
    sys.exit(main())
