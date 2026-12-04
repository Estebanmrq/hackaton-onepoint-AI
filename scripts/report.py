#!/usr/bin/env python3
"""Valide les résultats des sous-agents et fusionne results/<audit>/*.json en results/<audit>/REPORT.md.

    uv run scripts/report.py <audit>                                 # fusion → results/<audit>/REPORT.md
    uv run scripts/report.py --check results/<audit>/security.json   # validation d'un fichier (sous-agents)

<audit> est le nom du dossier cible (ex. audit-finale), écrit par scan.sh dans raw/<audit>/scan_meta.json.
Après chaque fusion, results/README.md (index de tous les audits) est régénéré.

Validation de chaque finding :
  1. schema/finding.json (jsonschema si disponible, sinon contrôle minimal équivalent) ;
  2. anti-hallucination : le fichier cité existe dans la cible, la ligne citée existe ;
  3. IDs uniques.
Un finding invalide est exclu du rapport et listé en annexe : le rapport ne contient que des findings vérifiés.

Le résumé exécutif est rédigé par l'orchestrateur dans results/<audit>/executive_summary.md (inclus s'il existe).
Les compteurs, le top 10 et le détail sont calculés ici, de façon déterministe.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW, RESULTS, SCHEMA = ROOT / "raw", ROOT / "results", ROOT / "schema"

AXES = {"security": ("Sécurité", "SEC"), "a11y": ("Accessibilité", "A11Y"), "green": ("Green IT", "GREEN")}
SEVERITIES = ["critical", "high", "medium", "low", "info"]
SEV_ICON = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🔵", "info": "⚪"}
CONFIDENCES = ["confirmed", "likely", "possible"]
REQUIRED = ["id", "axe", "severity", "title", "file", "evidence", "source", "confidence", "remediation", "references"]
SOFT_MAX_FINDINGS = 15
# Échelle du sujet du hackathon : critique / majeure / mineure
SUBJECT_SCALE = {"critical": "critique", "high": "majeure", "medium": "majeure", "low": "mineure", "info": "mineure"}


# --------------------------------------------------------------------------- chargement

def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except FileNotFoundError:
        return None, "absent"
    except json.JSONDecodeError as e:
        return None, f"JSON invalide : {e}"


def load_meta(audit: str) -> dict:
    meta, _ = load_json(RAW / audit / "scan_meta.json")
    return meta or {}


def target_dir(meta: dict, override: str | None = None) -> Path | None:
    t = override or meta.get("target")
    if not t:
        return None
    p = Path(t)
    return p if p.is_absolute() else ROOT / p


# --------------------------------------------------------------------------- validation

def schema_errors_factory():
    """Retourne une fonction finding -> [erreurs] basée sur schema/finding.json."""
    schema = json.loads((SCHEMA / "finding.json").read_text(encoding="utf-8"))
    try:
        from jsonschema import Draft202012Validator
        validator = Draft202012Validator(schema)

        def check(f):
            return [f"{'/'.join(map(str, e.absolute_path)) or '(finding)'} : {e.message}"
                    for e in sorted(validator.iter_errors(f), key=lambda e: list(map(str, e.absolute_path)))]
        return check, "jsonschema"
    except ImportError:
        pass

    allowed = set(schema["properties"])

    def check_minimal(f):  # même contrat, sans dépendance
        if not isinstance(f, dict):
            return ["(finding) : doit être un objet"]
        errs = [f"(finding) : champ obligatoire manquant '{k}'" for k in REQUIRED if k not in f]
        errs += [f"(finding) : champ non prévu par le schéma '{k}'" for k in f if k not in allowed]
        enums = {"axe": list(AXES), "severity": SEVERITIES, "confidence": CONFIDENCES}
        errs += [f"{k} : {f[k]!r} n'est pas dans {v}" for k, v in enums.items() if k in f and f[k] not in v]
        for k in ["id", "title", "file", "evidence", "source", "remediation"]:
            if k in f and (not isinstance(f[k], str) or not f[k].strip()):
                errs.append(f"{k} : doit être une chaîne non vide")
        if "line" in f and (not isinstance(f["line"], int) or isinstance(f["line"], bool) or f["line"] < 1):
            errs.append("line : doit être un entier >= 1")
        if "references" in f and not (isinstance(f["references"], list) and all(isinstance(r, str) for r in f["references"])):
            errs.append("references : doit être une liste de chaînes")
        if f.get("source") == "llm" and f.get("confidence") == "confirmed":
            errs.append("confidence : un finding de source 'llm' ne dépasse jamais 'likely'")
        if f.get("axe") in AXES and isinstance(f.get("id"), str):
            prefix = AXES[f["axe"]][1]
            if not (f["id"].startswith(prefix + "-") and f["id"][len(prefix) + 1:].isdigit() and len(f["id"]) == len(prefix) + 4):
                errs.append(f"id : {f['id']!r} doit être de la forme {prefix}-001")
        return errs
    return check_minimal, "contrôle minimal (jsonschema absent)"


def count_lines(path: Path) -> int:
    data = path.read_bytes()
    return data.count(b"\n") + (0 if data.endswith(b"\n") or not data else 1)


def grounding_errors(f: dict, tdir: Path | None) -> list[str]:
    """Le fichier cité existe-t-il vraiment dans la cible, et la ligne aussi ?"""
    if tdir is None or not isinstance(f.get("file"), str):
        return []
    rel = f["file"].strip()
    rel = rel[2:] if rel.startswith("./") else rel
    if Path(rel).is_absolute():
        return [f"file : chemin absolu interdit ({rel}), attendu relatif à la cible"]
    path = (tdir / rel).resolve()
    if not path.is_relative_to(tdir.resolve()):
        return [f"file : {rel} sort du dépôt cible"]
    if not path.is_file():
        return [f"file : {rel} n'existe pas dans la cible (finding non vérifiable)"]
    line = f.get("line")
    if isinstance(line, int) and not isinstance(line, bool) and line >= 1:
        n = count_lines(path)
        if line > n:
            return [f"line : {line} > nombre de lignes de {rel} ({n})"]
    return []


def validate_results(axe: str, data, tdir: Path | None, check_schema) -> tuple[list[dict], list[tuple[dict, list[str]]], list[str], str]:
    """-> (findings valides, [(finding rejeté, erreurs)], erreurs de structure, notes)"""
    if isinstance(data, list):  # tolérance : tableau nu de findings
        data = {"axe": axe, "findings": data, "notes": ""}
    if not isinstance(data, dict):
        return [], [], ["le fichier doit contenir un objet {axe, target, notes, findings}"], ""
    struct = [f"champ manquant '{k}' (cf. schema/results.json)" for k in ("axe", "target", "notes", "findings") if k not in data]
    if data.get("axe", axe) != axe:
        struct.append(f"axe : {data.get('axe')!r} au lieu de {axe!r}")
    findings = data.get("findings", [])
    if not isinstance(findings, list):
        return [], [], struct + ["findings : doit être une liste"], ""
    valid, rejected, seen = [], [], set()
    for f in findings:
        errs = check_schema(f)
        if isinstance(f, dict):
            if f.get("axe") not in (None, axe):
                errs.append(f"axe : {f.get('axe')!r} dans results/{axe}.json")
            if f.get("id") in seen:
                errs.append(f"id : {f.get('id')} en double")
            seen.add(f.get("id"))
            errs += grounding_errors(f, tdir)
        (rejected.append((f, errs)) if errs else valid.append(f))
    notes = data.get("notes", "") if isinstance(data.get("notes"), str) else ""
    return valid, rejected, struct, notes


# --------------------------------------------------------------------------- correctifs proposés (scripts/fix.sh)

VERIF = {"verified": "✅ vérifié", "not_fixed": "❌ toujours signalé", "untested": "⚪ non vérifié (à relire)"}


def load_fixes(audit: str) -> dict | None:
    data, err = load_json(RESULTS / audit / "fixes" / "fixes.json")
    return data if not err and isinstance(data, dict) and data.get("fixes") else None


def render_fixes_table(fixes: dict, link_prefix: str) -> list[str]:
    fx = fixes["fixes"]
    count = {k: sum(1 for f in fx if f.get("verification", {}).get("status") == k) for k in VERIF}
    out = [f"**{len(fx)} correctifs proposés** : {count['verified']} vérifiés par un outil, {count['not_fixed']} toujours signalés, "
           f"{count['untested']} non vérifiés automatiquement.",
           f"Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`{fixes.get('workdir')}`, branche `{fixes.get('branch')}`, "
           f"un commit par finding). **Le code de `{fixes.get('project')}` n'est pas modifié.**",
           f"Pour appliquer un correctif : `git apply --directory={fixes.get('project')} results/{fixes.get('audit')}/fixes/<ID>.diff` "
           f"(ou `all.patch` pour tous).", "",
           "| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |", "|---|---|---|---|---|---|"]
    for f in fx:
        v = f.get("verification", {})
        files = ", ".join(f"`{x['file']}` (+{x['added']}/−{x['removed']})" for x in f.get("files", []))
        out.append(f"| {f['finding_id']} | {f.get('severity', '')} | {cell(f.get('message', ''))} (`{f.get('commit', '')}`) "
                   f"| {VERIF.get(v.get('status'), v.get('status'))} : {cell(v.get('detail', ''))} | {files} | [{f['diff']}]({link_prefix}{f['diff']}) |")
    return out


def write_fixes_md(audit: str, fixes: dict) -> None:
    out = [f"# Correctifs proposés : `{fixes.get('project')}`", "",
           f"Générés à partir de l'audit [`REPORT.md`](../REPORT.md) par `/fix` (agent `fixer`) le {fixes.get('finalized_at') or fixes.get('created_at')}.", ""]
    out += render_fixes_table(fixes, "")
    for f in fixes["fixes"]:
        diff_path = RESULTS / audit / "fixes" / f["diff"]
        diff = diff_path.read_text(encoding="utf-8", errors="replace") if diff_path.exists() else ""
        fence = "```"
        while fence in diff:
            fence += "`"
        out += ["", f"## {f['finding_id']} : {cell(f.get('title', ''))}", "",
                f"**Correctif** : {f.get('message', '')} · commit `{f.get('commit', '')}` · "
                f"{VERIF.get(f.get('verification', {}).get('status'), '')} : {f.get('verification', {}).get('detail', '')}", "",
                f"{fence}diff", diff.rstrip("\n"), fence]
    (RESULTS / audit / "fixes" / "FIXES.md").write_text("\n".join(out) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- rendu markdown

def sort_key(f: dict):
    return (SEVERITIES.index(f["severity"]), CONFIDENCES.index(f["confidence"]), list(AXES).index(f["axe"]), f["id"])


def cell(s) -> str:
    # « <html> » brut serait pris pour une balise (et supprimé) par GitHub
    return re.sub(r"<(?=[A-Za-z/!])", "&lt;", str(s)).replace("|", "\\|").replace("\n", " ").strip()


def location(f: dict) -> str:
    return f"`{f['file']}:{f['line']}`" if f.get("line") else f"`{f['file']}`"


def fenced(text: str, max_lines: int = 40) -> str:
    lines = text.rstrip("\n").split("\n")
    if len(lines) > max_lines:
        lines = lines[:max_lines] + [f"… ({len(lines) - max_lines} lignes tronquées)"]
    body = "\n".join(lines)
    fence = "```"
    while fence in body:
        fence += "`"
    return f"{fence}text\n{body}\n{fence}"


def fallback_summary(per_axe: dict, total: int) -> str:
    counts = {s: sum(1 for a in per_axe.values() for f in a["valid"] if f["severity"] == s) for s in SEVERITIES}
    lines = [f"_Résumé généré automatiquement : l'orchestrateur n'a pas fourni `executive_summary.md`._", "",
             f"{total} findings retenus : " + ", ".join(f"{counts[s]} {s}" for s in SEVERITIES if counts[s]) + "." if total
             else "Aucun finding retenu sur les trois axes."]
    for axe, (label, _) in AXES.items():
        a = per_axe[axe]
        if a["status"] != "ok":
            lines.append(f"- **{label}** : axe non couvert ({a['status']}).")
        elif not a["valid"]:
            lines.append(f"- **{label}** : aucun finding retenu.")
        else:
            top = sorted(a["valid"], key=sort_key)[0]
            lines.append(f"- **{label}** : {len(a['valid'])} findings, le plus grave : {top['id']} ({top['severity']}) : {top['title']}.")
    return "\n".join(lines)


def render(audit: str, meta: dict, per_axe: dict, validator_name: str) -> str:
    all_valid = sorted([f for a in per_axe.values() for f in a["valid"]], key=sort_key)
    n_rejected = sum(len(a["rejected"]) for a in per_axe.values())
    target = meta.get("target", "?")
    origin = " @ ".join(x for x in [meta.get("target_remote"), meta.get("target_commit")] if x)
    out = [f"# Rapport d'audit : `{target}`", "",
           "| | |", "|---|---|",
           f"| Cible | `{target}`" + (f" ({origin})" if origin else "") + " |",
           f"| Scan | {meta.get('scanned_at', '?')} |",
           *([f"| Agent / modèle | {cell(meta['model'])} |"] if meta.get("model") else []),
           f"| Rapport généré | {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} |",
           f"| Findings retenus | **{len(all_valid)}**" + (f" ({n_rejected} rejetés par la validation, voir annexe)" if n_rejected else "") + " |",
           "", "## Résumé exécutif", ""]
    summary = RESULTS / audit / "executive_summary.md"
    out.append(summary.read_text(encoding="utf-8").strip() if summary.exists() and summary.read_text(encoding="utf-8").strip()
               else fallback_summary(per_axe, len(all_valid)))

    # Compteurs
    out += ["", "## Compteurs par axe et par gravité", "",
            "| Axe | " + " | ".join(f"{SEV_ICON[s]} {s}" for s in SEVERITIES) + " | Total |",
            "|---|" + "---:|" * (len(SEVERITIES) + 1)]
    for axe, (label, _) in AXES.items():
        a = per_axe[axe]
        if a["status"] != "ok":
            out.append(f"| {label} | " + " | ".join("–" for _ in SEVERITIES) + f" | non couvert ({a['status']}) |")
            continue
        c = [sum(1 for f in a["valid"] if f["severity"] == s) for s in SEVERITIES]
        out.append(f"| {label} | " + " | ".join(str(x) for x in c) + f" | **{sum(c)}** |")
    tot = [sum(1 for f in all_valid if f["severity"] == s) for s in SEVERITIES]
    out.append("| **Total** | " + " | ".join(f"**{x}**" for x in tot) + f" | **{sum(tot)}** |")
    out += ["", "Échelle du sujet : 🔴 critical = **critique** · 🟠 high et 🟡 medium = **majeure** · 🔵 low et ⚪ info = **mineure**."]

    # Top 10
    out += ["", "## Top 10 (tous axes confondus)", ""]
    if all_valid:
        out += ["| # | Gravité | Axe | ID | Problème | Emplacement | Source | Confiance |", "|---:|---|---|---|---|---|---|---|"]
        for i, f in enumerate(all_valid[:10], 1):
            out.append(f"| {i} | {SEV_ICON[f['severity']]} {f['severity']} | {AXES[f['axe']][0]} | [{f['id']}](#{f['id'].lower()}) "
                       f"| {cell(f['title'])} | {location(f)} | {cell(f['source'])} | {f['confidence']} |")
    else:
        out.append("Aucun finding retenu sur les trois axes : le top 10 est vide.")

    fixes = load_fixes(audit)
    fixed = {f["finding_id"]: f for f in fixes["fixes"]} if fixes else {}
    if fixes:
        out += ["", "## Correctifs proposés", ""] + render_fixes_table(fixes, "fixes/") + ["", "Détail et diffs : [`fixes/FIXES.md`](fixes/FIXES.md)."]

    # Détail
    out += ["", "## Détail par axe"]
    for axe, (label, _) in AXES.items():
        a = per_axe[axe]
        out += ["", f"### {label} ({len(a['valid'])} findings)", ""]
        if a["notes"]:
            out += ["> " + a["notes"].strip().replace("\n", "\n> "), ""]
        if a["status"] != "ok":
            out.append(f"⚠️ **Axe non couvert** : `results/{audit}/{axe}.json` {a['status']}. "
                       "Le sous-agent n'a pas produit de résultat exploitable ; l'absence de finding ne signifie PAS l'absence de problème.")
            continue
        if not a["valid"]:
            out.append("✅ **Aucun finding retenu pour cet axe.**"
                       + (" Des findings ont été proposés mais rejetés par la validation (voir annexe)." if a["rejected"] else
                          " L'analyse n'a relevé aucun problème étayé par une preuve dans le périmètre indiqué ci-dessus."))
            continue
        for f in sorted(a["valid"], key=sort_key):
            out += [f'<a id="{f["id"].lower()}"></a>', "",
                    f"#### {SEV_ICON[f['severity']]} {f['id']} : {cell(f['title'])}", "",
                    "| Gravité | Confiance | Source | Emplacement |", "|---|---|---|---|",
                    f"| {f['severity']} ({SUBJECT_SCALE[f['severity']]}) | {f['confidence']} | {cell(f['source'])} | {location(f)} |", "",
                    "**Preuve**", "", fenced(f["evidence"]), "",
                    f"**Remédiation** : {f['remediation'].strip()}", ""]
            if f["references"]:
                out += ["**Références** : " + ", ".join(f["references"]), ""]
            if f["id"] in fixed:
                fx = fixed[f["id"]]
                out += [f"**Correctif proposé** : {fx.get('message', '')} · [diff](fixes/{fx['diff']}) · "
                        f"{VERIF.get(fx.get('verification', {}).get('status'), '')}", ""]

    # Couverture & méthode
    out += ["", "## Couverture et méthode", "",
            "| Outil | Statut | Version |", "|---|---|---|"]
    for name, t in (meta.get("tools") or {}).items():
        icon = "✅" if t.get("status") == "ok" else ("⚠️" if t.get("status") in ("failed", "no-manifest") else "❌")
        out.append(f"| {name} | {icon} {t.get('status')} | {t.get('version') or ''} |")
    out += ["",
            f"1. **Scanners déterministes** (`scripts/scan.sh`) : Trivy, Semgrep, OSV-Scanner, API OSV (package.json sans lockfile), "
            f"inventaires a11y et green → [`raw/{audit}/`](../../raw/{audit}/).",
            "2. **Sous-agents LLM** (`.claude/agents/`) : trient les sorties d'outils, éliminent les faux positifs, "
            f"vérifient l'exploitabilité dans le code et complètent par une lecture ciblée → `results/{audit}/<axe>.json`.",
            f"3. **Validation et fusion** (`scripts/report.py`) : schéma ({validator_name}), fichier et ligne cités vérifiés "
            "dans la cible, findings invalides écartés → ce rapport.",
            "",
            "**Confiance** : `confirmed` = signalé par un outil et vérifié ; `likely` = très probable ; `possible` = à vérifier. "
            "Un finding issu uniquement de la lecture du code (`source: llm`) ne dépasse jamais `likely`.",
            f"Périmètre exclu : {', '.join(meta.get('excluded_dirs', []))}, devDependencies (sauf justification)."]

    # Annexe rejets
    if n_rejected:
        out += ["", "## Annexe : findings rejetés par la validation", "",
                "| Axe | ID | Titre | Raisons |", "|---|---|---|---|"]
        for axe, a in per_axe.items():
            for f, errs in a["rejected"]:
                fid = f.get("id", "?") if isinstance(f, dict) else "?"
                title = f.get("title", "") if isinstance(f, dict) else ""
                out.append(f"| {AXES[axe][0]} | {cell(fid)} | {cell(title)} | {cell('; '.join(errs))} |")
    return "\n".join(out) + "\n"


def write_index() -> None:
    """results/README.md : un tableau de tous les audits (GitHub l'affiche à l'ouverture du dossier)."""
    rows = []
    for rep_md in sorted(RESULTS.glob("*/REPORT.md")):
        audit = rep_md.parent.name
        meta = load_meta(audit)
        counts = {s: 0 for s in SEVERITIES}
        for axe in AXES:
            data, err = load_json(RESULTS / audit / f"{axe}.json")
            if err:
                continue
            for f in (data.get("findings", []) if isinstance(data, dict) else data):
                if isinstance(f, dict) and f.get("severity") in counts:
                    counts[f["severity"]] += 1
        rows.append(f"| [{audit}]({audit}/REPORT.md) | `{meta.get('target', '?')}` | {meta.get('scanned_at', '?')} | "
                    + " | ".join(str(counts[s]) for s in SEVERITIES) + f" | **{sum(counts.values())}** |")
    order = {"audit-finale": 0, "audit-05-piscine": 1}
    rows.sort(key=lambda r: order.get(r.split("]")[0][3:], 9))
    out = ["# Rapports d'audit", "",
           "Un dossier par dépôt audité. Les rapports **obligatoires** sont `audit-finale` et `audit-05-piscine`.", "",
           "| Audit | Cible | Scan | " + " | ".join(f"{SEV_ICON[s]} {s}" for s in SEVERITIES) + " | Total |",
           "|---|---|---|" + "---:|" * (len(SEVERITIES) + 1)] + rows + [
           "", "_Comptes avant validation. Les chiffres qui font foi sont dans chaque REPORT.md (findings validés)._",
           "", "Généré par `scripts/report.py`. Sorties brutes des scanners : [`raw/`](../raw/)."]
    (RESULTS / "README.md").write_text("\n".join(out) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- CLI

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audit", nargs="?", help="nom de l'audit (dossier results/<audit>/), ex. audit-finale")
    ap.add_argument("--check", metavar="RESULTS_JSON", help="valide un seul fichier results/<audit>/<axe>.json et sort (code 1 si erreur)")
    ap.add_argument("--target", help="chemin de la cible (par défaut : raw/<audit>/scan_meta.json)")
    args = ap.parse_args()

    if args.check:
        audit = Path(args.check).resolve().parent.name
    elif args.audit:
        audit = args.audit.rstrip("/").split("/")[-1]
    else:
        ap.error("indique le nom de l'audit (ex. audit-finale) ou --check results/<audit>/<axe>.json")
    meta = load_meta(audit)
    if not meta and not args.target:
        print(f"raw/{audit}/scan_meta.json introuvable : lance d'abord scripts/scan.sh <dépôt>")
        return 2
    tdir = target_dir(meta, args.target)
    if tdir is None or not tdir.is_dir():
        print(f"⚠️  cible introuvable ({tdir}) : l'existence des fichiers cités ne sera pas vérifiée", file=sys.stderr)
        tdir = None
    check_schema, validator_name = schema_errors_factory()

    if args.check:
        path = Path(args.check)
        axe = path.stem
        if axe not in AXES:
            print(f"nom de fichier inattendu : {path.name} (attendu results/<audit>/security.json, a11y.json ou green.json)")
            return 2
        data, err = load_json(path if path.is_absolute() else Path.cwd() / path)
        if err:
            print(f"{path} : {err}\n1 erreur")
            return 1
        valid, rejected, struct, _ = validate_results(axe, data, tdir, check_schema)
        n_err = len(struct) + sum(len(e) for _, e in rejected)
        for e in struct:
            print(f"  ✘ structure : {e}")
        for f, errs in rejected:
            fid = f.get("id", "?") if isinstance(f, dict) else "?"
            for e in errs:
                print(f"  ✘ {fid} : {e}")
        if len(valid) + len(rejected) > SOFT_MAX_FINDINGS:
            print(f"  ⚠️  {len(valid) + len(rejected)} findings (> {SOFT_MAX_FINDINGS}) : regroupe ou écarte les moins solides (CLAUDE.md §5)")
        print(f"{path} : {len(valid)} findings valides, {len(rejected)} rejetés ({validator_name})\n{n_err} erreur{'s' if n_err > 1 else ''}")
        return 1 if n_err else 0

    per_axe = {}
    for axe in AXES:
        data, err = load_json(RESULTS / audit / f"{axe}.json")
        if err:
            per_axe[axe] = {"status": err, "valid": [], "rejected": [], "notes": ""}
            continue
        valid, rejected, struct, notes = validate_results(axe, data, tdir, check_schema)
        if struct and not valid and not rejected:
            per_axe[axe] = {"status": "invalide : " + "; ".join(struct), "valid": [], "rejected": [], "notes": notes}
        else:
            per_axe[axe] = {"status": "ok", "valid": valid, "rejected": rejected, "notes": notes}

    (RESULTS / audit).mkdir(parents=True, exist_ok=True)
    (RESULTS / audit / "REPORT.md").write_text(render(audit, meta, per_axe, validator_name), encoding="utf-8")
    fixes = load_fixes(audit)
    if fixes:
        write_fixes_md(audit, fixes)
    write_index()
    for axe, a in per_axe.items():
        detail = f"{len(a['valid'])} retenus, {len(a['rejected'])} rejetés" if a["status"] == "ok" else a["status"]
        print(f"{AXES[axe][0]:<14} {detail}")
        for f, errs in a["rejected"]:
            print(f"   ✘ {f.get('id', '?') if isinstance(f, dict) else '?'} : {'; '.join(errs)}")
    print(f"→ results/{audit}/REPORT.md (index : results/README.md)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
