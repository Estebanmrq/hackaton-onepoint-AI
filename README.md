# Agent d'audit Claude Code : sécurité · accessibilité · green IT

`/audit <dépôt>` audite un dépôt de code sur trois axes et produit un rapport par dépôt, `results/<dépôt>/REPORT.md` :
résumé exécutif, compteurs par axe et par gravité, top 10 tous axes, puis le détail. Chaque finding indique son fichier et sa ligne, une **preuve**, sa gravité, sa **source** (outil ou `llm`), sa **confiance** et une remédiation.

| Rapport | |
|---|---|
| **[`results/audit-finale/REPORT.md`](results/audit-finale/REPORT.md)** | dépôt de référence (obligatoire) |
| **[`results/audit-05-piscine/REPORT.md`](results/audit-05-piscine/REPORT.md)** | obligatoire |
| [`results/README.md`](results/README.md) | index de tous les audits, dont les autres dépôts fournis et OWASP NodeGoat |

Les dépôts à auditer sont dans [`projets/`](projets/) (`audit-00-echauffement/` … `audit-finale/`, `04-poseeeee-au-spa/`).

## Installation

Prérequis : [uv](https://docs.astral.sh/uv/), [Claude Code](https://docs.claude.com/claude-code), `jq`, `curl`.

```bash
scripts/setup.sh        # tout est installé DANS le projet, rien sur le système :
                        #  - semgrep + jsonschema → .venv/ via uv (verrouillé par uv.lock)
                        #  - trivy 0.76.2 + osv-scanner 2.7.1 → .tools/bin/ (versions épinglées, SHA256 vérifiés)
scripts/check_tools.sh  # état des outils
```

Pour tout désinstaller : `rm -rf .venv .tools`.

## Lancer un audit

```bash
claude -p "/audit projets/audit-finale"  # non interactif (permissions dans .claude/settings.json)
# ou, dans une session claude :  /audit projets/audit-finale

# Tout autre dépôt : le cloner dans target/ (ignoré par git)
git clone --depth 1 https://github.com/OWASP/NodeGoat target/NodeGoat
claude -p "/audit target/NodeGoat"
```

La cible doit se trouver sous le dossier du projet pour que les agents puissent la lire sans demander de permission.

## Interface web

```bash
uv run ui/server.py     # → http://127.0.0.1:8765 (local uniquement)
```

- Liste les dépôts de `projets/` (et de `target/`), avec leur dernier audit : résumé exécutif, compteurs, findings validés filtrables par axe et par gravité.
- **Lancer l'audit** : choix du modèle (Sonnet, économe, ou Opus), puis `claude -p "/audit <dépôt>"` en arrière-plan. Un seul audit à la fois, avec un bouton d'arrêt.
- **Suivi en direct** : étapes (scanners → sous-agents → validation → résumé), activité de chaque sous-agent (actions, tokens, dernière action) et journal horodaté, lus dans le flux `stream-json` de Claude Code.
- **Historique** dans [`history/`](history/) : un dossier par audit, avec `meta.json` (modèle, durée, coût estimé, compteurs) et une copie des résultats. Le journal complet `events.jsonl` reste local.
- Test sans consommer de quota : `AUDIT_UI_REPLAY=<journal.jsonl> uv run ui/server.py` rejoue un audit enregistré au lieu d'appeler claude.

## Architecture

```
                 ┌──────────────────────── 1. déterministe ────────────────────────┐
 <dépôt>       ─►│ scripts/scan.sh : Trivy (deps + secrets) · Semgrep · OSV-Scanner │─► raw/<dépôt>/
                 │   API OSV (package.json sans lockfile) · inventaires a11y, green │
                 └──────────────────────────────────────────────────────────────────┘
                                                  │  /audit lance 3 sous-agents en parallèle
                 ┌──────────────────────── 2. LLM : tri + revue ciblée ────────────┐
                 │ security : trie CVE et SAST, vérifie l'exploitabilité, revue code │─► results/<dépôt>/security.json
                 │ a11y     : WCAG/RGAA sur les gabarits (alt, labels, contrastes…)  │─► results/<dépôt>/a11y.json
                 │ green    : images, N+1, polling, deps lourdes, cache (creedengo)  │─► results/<dépôt>/green.json
                 └──────────────────────────────────────────────────────────────────┘
                                                  │
                 ┌──────────────────────── 3. déterministe ────────────────────────┐
                 │ scripts/report.py : validation + fusion                          │─► results/<dépôt>/REPORT.md
                 └──────────────────────────────────────────────────────────────────┘
```

**Garde-fous contre les hallucinations**, appliqués par du code et pas seulement par des consignes :
- chaque finding est validé contre [`schema/finding.json`](schema/finding.json) ;
- `report.py` **rejette** tout finding dont le fichier n'existe pas dans la cible, ou dont la ligne dépasse la fin du fichier ;
- un finding de source `llm` ne peut pas être `confirmed` (règle encodée dans le schéma) ;
- les compteurs et le top 10 sont calculés par le script, pas par le LLM ;
- un axe sans finding, ou non couvert, est signalé explicitement dans le rapport ;
- les vulnérabilités de dépendances viennent d'outils (Trivy/OSV, ou l'API OSV quand il n'y a pas de lockfile), pas de la mémoire du LLM.

Gravités : `critical` / `high` / `medium` / `low` / `info`. Correspondance avec l'échelle du sujet : critical = **critique**, high et medium = **majeure**, low et info = **mineure**.

Les règles communes à tous les agents sont dans [`CLAUDE.md`](CLAUDE.md).

## Fichiers

| Fichier | Rôle |
|---|---|
| `schema/finding.json`, `schema/results.json` | Contrat commun entre les agents |
| `CLAUDE.md` | Règles communes (confiance, preuve obligatoire, périmètre, qualité > quantité) |
| `scripts/setup.sh`, `scripts/check_tools.sh` | Installation locale (uv) et diagnostic des outils |
| `scripts/scan.sh` | Scanners déterministes → `raw/<dépôt>/` |
| `scripts/report.py` | Validation et fusion → `results/<dépôt>/REPORT.md` et l'index `results/README.md` |
| `scripts/contrast.py` | Ratio de contraste WCAG (utilisé par l'agent a11y) |
| `.claude/agents/{security,a11y,green}.md` | Sous-agents LLM |
| `.claude/commands/audit.md` | Orchestrateur `/audit` |
| `.claude/settings.json` | Permissions pour un `claude -p` sans confirmation |
| `ui/server.py`, `ui/index.html` | Interface web : projets, lancement, suivi en direct, historique |
| `history/` | Historique des audits (meta + copie des résultats) |

## Répartition par personne

| Personne | Fichiers |
|---|---|
| _Personne 1_ | `.claude/agents/security.md`, partie sécurité de `scripts/scan.sh` (Trivy, Semgrep, OSV) |
| _Personne 2_ | `.claude/agents/a11y.md`, `scripts/contrast.py`, inventaire a11y de `scan.sh` |
| _Personne 3_ | `.claude/agents/green.md`, inventaire green IT de `scan.sh` |
| _Personne 4_ | `.claude/commands/audit.md`, `scripts/report.py`, `schema/`, `CLAUDE.md`, `setup.sh`, `settings.json` |

## Limites de la V1

- Analyse **statique** : le site n'est pas lancé, donc pas d'axe-core/Lighthouse ni de mesure réelle de poids de page.
- Tailles de dépendances mesurées pour npm seulement (registre npm, ou `node_modules` s'il est présent).
- Sans lockfile, l'API OSV est interrogée avec la version écrite dans `package.json` (la version minimale si c'est un range).
- Un audit Opus avec 3 sous-agents prend environ 8 minutes. Pour un test plus rapide : `claude -p --model sonnet "/audit …"`.
