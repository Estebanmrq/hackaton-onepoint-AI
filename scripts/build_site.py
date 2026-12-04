#!/usr/bin/env python3
"""Génère la version statique, en lecture seule, de l'interface (publiée sur GitHub Pages).

    uv run scripts/build_site.py [dossier]      # par défaut _site/

Chaque route GET de l'API (ui/server.py, api_get) devient un fichier : api/state.json, api/timeline.json,
api/projects/<projet>.json, api/runs/<id>.json, et les rapports Markdown en .txt. index.html est celui de
l'interface, en mode statique : on consulte audits, correctifs, critiques, comparaisons et historique, mais
on ne lance rien (ni audit, ni correctifs, ni critique, ni comparaison, ni rétablissement).
Lecture seule sur le dépôt ; n'écrit que dans le dossier de sortie.
Publié par .github/workflows/pages.yml à chaque push sur main.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ui"))
import server as S  # noqa: E402

MARK = ".audit-site"  # le dossier de sortie n'est vidé que s'il a été produit par ce script


def main() -> int:
    out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "_site"
    if out == ROOT or out in ROOT.parents:
        print(f"dossier de sortie refusé : {out}", file=sys.stderr)
        return 2
    if out.exists() and any(out.iterdir()):
        if not (out / MARK).exists():
            print(f"{out} existe et n'a pas été produit par ce script : rien n'est écrit", file=sys.stderr)
            return 2
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / MARK).write_text("généré par scripts/build_site.py\n", encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")  # fichiers servis tels quels
    written = 0

    def put(route: str, ext: str):
        nonlocal written
        code, body, *_ = S.api_get(route)
        if code != 200:
            return None
        dest = out / (route.lstrip("/") + ext)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(body, bytes):
            dest.write_bytes(body)
        elif isinstance(body, str):
            dest.write_text(body, encoding="utf-8")
        else:
            dest.write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")
        written += 1
        return body

    code, state, *_ = S.api_get("/api/state")
    commit = os.environ.get("GITHUB_SHA") or subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    state.update(running=None, replay=False,
                 static={"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "commit": commit[:7]})
    (out / "api").mkdir()
    (out / "api" / "state.json").write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    written += 1

    for p in state["projects"]:
        put(f"/api/projects/{p['path']}", ".json")
        for kind in ("report", "fixes", "critique", "compare"):
            put(f"/api/{kind}/{p['audit']}", ".txt")
    put("/api/timeline", ".json")
    for r in S.list_runs():
        put(f"/api/runs/{r['id']}", ".json")
        put(f"/api/runs/{r['id']}/report", ".txt")

    html = (ROOT / "ui" / "index.html").read_text(encoding="utf-8")
    flag = '<meta charset="utf-8">'
    assert flag in html, "index.html : balise charset introuvable"
    html = html.replace(flag, flag + "\n<script>window.STATIC_SITE = true;</script>", 1)
    (out / "index.html").write_text(html, encoding="utf-8")
    written += 1
    print(f"site statique : {out} ({written} fichiers, {len(state['projects'])} projets)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
