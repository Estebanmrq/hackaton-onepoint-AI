# Agent d'audit Claude Code : sécurité · accessibilité · green IT

<h2 align="center"><a href="https://estebanmrq.github.io/hackaton-onepoint-AI/">→ Voir les résultats en ligne</a></h2>
<p align="center"><a href="https://estebanmrq.github.io/hackaton-onepoint-AI/"><b>estebanmrq.github.io/hackaton-onepoint-AI</b></a><br>
L'interface en lecture seule, rien à installer : audits, correctifs et leurs diffs, critiques, comparaisons et historique de chaque dépôt.<br>
Régénérée à chaque push sur <code>main</code>.</p>

`/audit <dépôt>` audite un dépôt de code sur trois axes et produit un rapport par dépôt, `results/<dépôt>/REPORT.md` :
résumé exécutif, compteurs par axe et par gravité, top 10 tous axes, puis le détail. Chaque finding indique son fichier et sa ligne, une **preuve**, sa gravité, sa **source** (outil ou `llm`), sa **confiance** et une remédiation.

| Rapport | Critique (`/critique`) | |
|---|---|---|
| **[`results/audit-finale/REPORT.md`](results/audit-finale/REPORT.md)** | [CRITIQUE.md](results/audit-finale/CRITIQUE.md) | dépôt de référence (obligatoire) |
| **[`results/audit-05-piscine/REPORT.md`](results/audit-05-piscine/REPORT.md)** | [CRITIQUE.md](results/audit-05-piscine/CRITIQUE.md) | obligatoire |
| [`results/04-poseeeee-au-spa/REPORT.md`](results/04-poseeeee-au-spa/REPORT.md) | [CRITIQUE.md](results/04-poseeeee-au-spa/CRITIQUE.md) | SPA React, CI GitHub Actions |
| [`results/README.md`](results/README.md) | | index de tous les audits, dont les autres dépôts fournis et OWASP NodeGoat |

## Notre démarche

### Outils d'analyse statique + intelligence des modèles

Un scanner est fiable et reproductible, mais bruyant et aveugle au contexte : il ne sait pas si une CVE est atteignable, et il ne voit presque rien en accessibilité ou en écoconception. Un LLM seul comprend le code, mais il peut inventer : une version vulnérable « de mémoire », une ligne qui n'existe pas. Nous avons donc séparé les rôles :

- **les outils trouvent les faits** : CVE des dépendances, secrets, motifs SAST, inventaire des pages et des assets ;
- **les agents jugent** : ils trient, écartent les faux positifs, vérifient l'exploitabilité dans le code, et couvrent ce que les outils ne voient pas (WCAG, écoconception, logique métier) ;
- **du code vérifie les agents** : chaque finding est validé (schéma, fichier et ligne qui existent, preuve, règle de confiance), et les compteurs sont calculés par un script, pas par le LLM.

Ensuite, nous ne nous arrêtons pas au rapport : on propose des correctifs vérifiés, on fait critiquer l'audit et les correctifs par un autre agent, et on compare les audits produits par **plusieurs modèles** pour garder le meilleur.

### Le pipeline

```mermaid
flowchart TD
    T["Dépôt cible<br/>(jamais modifié)"] --> S
    subgraph P1 ["1 · Analyse statique"]
        S["scripts/scan.sh<br/>Trivy · Semgrep · OSV-Scanner · API OSV<br/>inventaires a11y et green"]
    end
    subgraph P2 ["2 · Agents en parallèle"]
        SEC["security<br/>tri CVE et SAST, exploitabilité, revue du code"]
        A11Y["a11y<br/>WCAG / RGAA sur les gabarits"]
        GR["green<br/>écoconception, règles creedengo"]
    end
    S --> SEC & A11Y & GR
    subgraph P3 ["3 · Validation par du code"]
        V["scripts/report.py<br/>schéma, fichier et ligne existent, compteurs, top 10"]
    end
    SEC & A11Y & GR --> V
    V --> REP["REPORT.md"]
    REP --> FIX["4 · /fix : agent fixer<br/>copie jetable, un commit par finding,<br/>diff vérifié par Semgrep ou l'API OSV"]
    REP --> CRI["5 · /critique : agent critic<br/>conteste le projet, l'audit et les correctifs"]
    FIX --> CRI
    REP & FIX & CRI --> H[("history/<br/>audits et correctifs de plusieurs modèles")]
    H --> CMP["6 · /compare : agent arbitre<br/>métriques + vérification dans le code<br/>→ meilleur audit, meilleurs correctifs"]
```

1. **Analyse statique** (`scripts/scan.sh`, sans LLM) : Trivy (dépendances, secrets), Semgrep (SAST), OSV-Scanner, l'API OSV quand il n'y a pas de lockfile, et l'inventaire des fichiers d'interface et des assets. Les sorties brutes vont dans `raw/<dépôt>/`.
2. **Trois agents spécialisés en parallèle** : `security`, `a11y` et `green` partent des sorties d'outils, lisent le code ciblé et écrivent `results/<dépôt>/<axe>.json` au format de [`schema/finding.json`](schema/finding.json). Chaque finding porte sa source et sa confiance : un finding vu seulement par le LLM ne peut jamais être `confirmed`.
3. **Rapport validé par du code** : `scripts/report.py` rejette tout finding dont le fichier n'existe pas ou dont la ligne dépasse la fin du fichier, puis calcule compteurs et top 10, et produit `REPORT.md`.
4. **Correctifs proposés** (`/fix`) : l'agent `fixer` corrige les findings les plus graves **sans jamais toucher au vrai code**. `scripts/fix.sh` copie le projet dans `.fixes/<dépôt>/`, un dépôt git jetable : la branche `audit` fige l'état audité, la branche `fix/<dépôt>` reçoit **un commit par finding**. Chaque commit est exporté en `.diff` dans `results/<dépôt>/fixes/` et **vérifié par un outil** quand c'est possible (Semgrep relancé : la règle ne doit plus sortir ; API OSV : la nouvelle version n'est plus vulnérable). Sinon, il est marqué « à relire ».
5. **Contre-expertise** (`/critique`) : un autre agent, `critic`, avec son propre contexte et éventuellement un autre modèle, joue l'avocat du diable. Il critique les choix techniques du projet, puis l'audit (faux positifs, gravités, angles morts, note sur 10) et les correctifs (verdict par diff, note sur 10), avec les mêmes règles de preuve.
6. **Comparaison** (`/compare`) : chaque audit est archivé dans `history/` avec son modèle, ses correctifs et sa critique. `scripts/compare.py` calcule des métriques sans LLM (findings uniques, findings graves manqués, findings rejetés), puis l'agent `arbitre` vérifie dans le code ceux qui départagent et désigne le meilleur audit et les meilleurs correctifs. Le bouton **Rétablir** de l'interface en refait l'audit actuel.

### Plusieurs modèles, un seul contrat

Le contrat est dans des fichiers, pas dans un modèle : [`schema/`](schema/) (format d'un finding), `scripts/scan.sh` (entrées), `scripts/report.py` (validation). Tout agent qui le respecte produit un audit comparable. Nous avons audité les mêmes dépôts avec **Claude Opus 5.5 et Sonnet 5.5, Gemini (via Antigravity) et Codex** : l'historique les garde tous, avec le modèle de chacun, et l'arbitre les départage. Plus de findings ne veut pas dire meilleur audit : ce qui compte, ce sont les findings que les autres n'ont pas, et s'ils sont vrais.

### Claude Code comme harness

Le pipeline est un projet [Claude Code](https://docs.claude.com/claude-code), sans framework maison : il repose sur les mécanismes standards de Claude Code et en suit les règles.

| Mécanisme Claude Code | Chez nous |
|---|---|
| Commandes `.claude/commands/*.md` | Les orchestrateurs `/audit`, `/fix`, `/critique` et `/compare` : étapes, scripts à lancer, validation, relance en cas d'erreur |
| Sous-agents `.claude/agents/*.md` | `security`, `a11y`, `green`, `fixer`, `critic`, `arbitre` : chacun son contexte, sa consigne et des outils limités (`Read`, `Grep`, `Glob`, `Bash`, `Write`, et `Edit` pour le seul `fixer`). Les trois auditeurs sont lancés en parallèle. |
| `CLAUDE.md` | Les règles communes à l'orchestrateur et aux agents : contrat de sortie, confiance, preuve obligatoire, périmètre, 15 findings au plus par axe |
| `.claude/settings.json` | Les permissions, en liste blanche : seules les commandes du pipeline sont autorisées, et l'écriture dans `projets/` et `target/` est interdite. C'est ce qui permet `claude -p "/audit …"` de bout en bout sans confirmation, et qui garantit que le code audité n'est jamais modifié. |
| `claude -p --output-format stream-json` | Le mode non interactif. L'interface web lit ce flux pour le suivi en direct : étapes, activité des sous-agents, coût. |
| `--model` | Le choix du modèle (Sonnet ou Opus), depuis l'interface ou la ligne de commande |

## En bref : le sujet, point par point

| Demandé par le sujet | Où c'est fait |
|---|---|
| **Explorer** le dépôt seul, sans intervention | `scripts/scan.sh` inventorie l'arborescence, les pages, les dépendances et la configuration. Les sous-agents lisent ensuite eux-mêmes les fichiers ciblés. `claude -p "/audit <dépôt>"` tourne de bout en bout sans confirmation. |
| **Détecter** sur les 3 axes, avec fichier et ligne | Trivy, Semgrep et OSV, puis 3 sous-agents (`security`, `a11y`, `green`). Une preuve est obligatoire pour chaque finding, et `report.py` rejette ceux dont le fichier ou la ligne n'existe pas. |
| **Rapporter** : axe, sévérité, piste de correction | `REPORT.md` : compteurs, top 10, détail par axe, gravité alignée sur critique / majeure / mineure, et remédiation pour chaque finding. |
| Fonctionner sur **n'importe quel dépôt** | 6 dépôts fournis, OWASP NodeGoat et un projet de l'équipe (voir [`results/README.md`](results/README.md)). |
| Au-delà du sujet | `/fix` : correctifs sur une copie, vérifiés par Semgrep ou l'API OSV. `/critique` : contre-expertise du projet, de l'audit et des correctifs. `/compare` : un arbitre départage plusieurs audits (Claude, Gemini, Codex). |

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

**Avec un autre agent** (Gemini CLI, Antigravity…), le contrat est le même : `scripts/scan.sh`, puis `results/<dépôt>/<axe>.json` au format de `schema/`, puis `uv run scripts/report.py <dépôt>`.
Pour que l'interface et le rapport affichent l'agent ou le modèle utilisé, définis `AUDIT_MODEL` avant de lancer l'agent. Les scripts qu'il lance la reprennent.

```bash
export AUDIT_MODEL="Gemini 3 Pro"           # bash, Git Bash, WSL
$env:AUDIT_MODEL = "Antigravity (Gemini 3)"  # PowerShell
AUDIT_MODEL="Claude Opus 5.5" claude -p "/audit projets/audit-finale"
```

Sans `AUDIT_MODEL`, un audit lancé hors de l'interface apparaît avec « modèle non enregistré ».

## Correctifs proposés (`/fix`)

```bash
claude -p "/fix projets/audit-finale"   # après /audit, ou bouton « Proposer des correctifs » dans l'interface
```

- **Basé sur l'audit** : l'agent `fixer` reprend les findings les plus graves (6 au maximum, au moins un par axe) et écrit pour chacun un correctif minimal.
- **Le code du projet n'est jamais modifié.** Le travail se fait sur une copie jetable, `.fixes/<dépôt>/` : un dépôt git local avec une branche `audit` (état audité) et une branche `fix/<dépôt>` (un commit par finding). Écrire dans `projets/` et `target/` est interdit dans `.claude/settings.json`, et `scripts/fix.sh` refuse de commiter si le vrai projet a changé.
- **Chaque correctif est vérifié par un outil quand c'est possible** : Semgrep relancé sur le fichier corrigé (la règle d'origine ne doit plus sortir), ou API OSV pour une nouvelle version de dépendance. Sinon, il est marqué « non vérifié, à relire ».
- Sorties dans `results/<dépôt>/fixes/` : `FIXES.md`, un `.diff` par finding, `all.patch` et `fixes.json`. Le `REPORT.md` gagne une section « Correctifs proposés ».
  Pour appliquer : `git apply --directory=projets/audit-finale results/audit-finale/fixes/all.patch`.
- Relancer `/audit` efface les correctifs, car ils dépendent des findings.

## Contre-expertise (`/critique`)

```bash
claude -p "/critique projets/audit-finale"   # après /audit, et après /fix pour juger aussi les correctifs
```

L'agent `critic` est l'avocat du diable de l'équipe. Il produit `results/<dépôt>/CRITIQUE.md` en trois parties :
- **Les choix techniques du projet** : ce que les trois axes ne couvrent pas. Cohérence de la stack, dépendances, build et livraison, architecture, exploitation. Il remonte du symptôme (le finding) à la décision qui l'a causé.
- **La contre-expertise de l'audit** : faux positifs probables, gravités contestées, angles morts, doublons entre axes, et une note de fiabilité sur 10.
- **La contre-expertise des correctifs**, s'il y en a : pour chaque diff de `/fix`, corrige-t-il la cause, casse-t-il quelque chose, est-il minimal, sa vérification dit-elle vrai ? Verdict `correct`, `partiel`, `inefficace` ou `risqué`, findings graves laissés sans correctif, et une note des correctifs sur 10.

Le ton est volontairement sec, mais les règles anti-hallucination restent les mêmes : chaque critique cite un fichier, une ligne et un extrait relus avant écriture, et chaque ID cité doit exister dans `REPORT.md`. `/critique` ne relance pas les scanners et ne touche ni au projet ni aux findings. Relancer `/audit` archive la critique dans `history/`.

## Comparaison (`/compare`) : choisir le meilleur audit et les meilleurs correctifs

```bash
claude -p "/compare projets/audit-01-vitrine"   # au moins deux audits ou deux runs de correctifs dans l'historique
```

Quand un dépôt a été audité plusieurs fois (modèles différents, Claude, Gemini, Antigravity…) ou corrigé plusieurs fois, l'agent `arbitre` les départage :
1. `scripts/compare.py` liste les candidats de `history/` et calcule des métriques sans LLM : findings validés ou rejetés par `report.py`, findings **uniques** (trouvés par un seul audit : même axe, même fichier, lignes à ±5), findings `critical`/`high` des autres **manqués**, sources, confiance, note de la critique s'il y en a une → `raw/<dépôt>/compare_input.json`.
2. L'agent vérifie dans le code les findings qui départagent (au plus 12), lit les diffs des correctifs et les critiques, note chaque candidat sur 10 (exactitude 40 %, couverture des problèmes graves 30 %, gravités 15 %, utilité 15 %).
3. Il écrit `results/<dépôt>/COMPARAISON.md` et `comparison.json` (meilleur audit, meilleurs correctifs, classement), validé par `uv run scripts/compare.py --check <dépôt>`.

Plus de findings ne veut pas dire meilleur audit : ce qui compte, ce sont les findings que les autres n'ont pas, et s'ils sont vrais.

## Interface web

```bash
uv run ui/server.py     # → http://127.0.0.1:8765 (local uniquement)
```

La [version en ligne](https://estebanmrq.github.io/hackaton-onepoint-AI/) est la même interface, en lecture seule : on consulte tout, on ne lance rien.


- Liste les dépôts de `projets/` (et de `target/`). Sur chaque projet, une barre d'actions (modèle, **Lancer un audit**, **Proposer des correctifs**, **Critiquer l'audit**) et des onglets :
  **Audit actuel** (résumé, compteurs, findings filtrables), **Correctifs** (un commit par finding avec son diff, et l'audit dont ils partent), **Critique** (quand elle existe : `CRITIQUE.md` et sa note de fiabilité) et **Historique**. Chaque onglet indique la date et le modèle de ce qu'il affiche.
- **Lancer l'audit** : choix du modèle (Sonnet, économe, ou Opus), puis `claude -p "/audit <dépôt>"` en arrière-plan. Un seul run à la fois, avec un bouton d'arrêt.
- **Proposer des correctifs** : lance `/fix` sur un projet audité. Les commits de la branche `fix/<dépôt>` s'affichent avec leur diff et leur vérification, et chaque finding corrigé renvoie à son correctif.
- **Critiquer l'audit** : lance `/critique` sur un projet audité. L'agent `critic` écrit `results/<dépôt>/CRITIQUE.md` (audit et correctifs), affiché dans l'onglet **Critique**.
- **Comparer** (onglet **Historique**, dès qu'il y a deux audits ou deux runs de correctifs) : lance `/compare`. Le verdict de l'agent `arbitre` s'affiche en haut de l'historique, avec « ★ meilleur » et une note sur 10 sur chaque ligne.
- **Suivi en direct** : étapes (scanners → sous-agents → validation → résumé), activité de chaque sous-agent (actions, tokens, dernière action) et journal horodaté, lus dans le flux `stream-json` de Claude Code.
- **Historique** : chaque audit, et sous lui les correctifs et critiques basés sur cet audit (modèle, durée, coût estimé, résultat). Les audits lancés en ligne de commande y figurent aussi, marqués « CLI ». Relancer un audit **archive d'abord le précédent** (avec ses correctifs et sa critique) dans `history/` via `scripts/archive.py` : commitez `history/` avec `results/` pour que toute l'équipe le voie. Un audit déjà écrasé se récupère depuis un ancien commit : `uv run scripts/archive.py <dépôt> --rev <commit>`. **Rétablir** (sur chaque ancien audit, ou `uv run scripts/restore.py <id>`) en refait l'audit actuel, avec ses derniers correctifs et sa critique : l'audit actuel part d'abord dans l'historique, et « Proposer des correctifs » et « Critiquer l'audit » partent ensuite de l'audit rétabli. Seuls `results/<dépôt>/` et `raw/<dépôt>/scan_meta.json` changent, le code du projet n'est pas touché. Les runs lancés depuis l'interface sont gardés dans [`history/`](history/) : `meta.json` et une copie des résultats, le journal complet `events.jsonl` restant local.
- Test sans consommer de quota : `AUDIT_UI_REPLAY=<journal.jsonl>` (`AUDIT_UI_REPLAY_FIX` pour `/fix`, `AUDIT_UI_REPLAY_CRITIQUE` pour `/critique`) rejoue un journal enregistré au lieu d'appeler claude.

## Garde-fous contre les hallucinations

Appliqués par du code, et pas seulement par des consignes :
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
| `scripts/fix.sh` | Copie jetable du dépôt, un commit par correctif, vérification (Semgrep, API OSV) → `results/<dépôt>/fixes/` |
| `scripts/archive.py` | Archive l'audit précédent (et ses correctifs, sa critique) dans `history/` avant qu'un nouvel audit l'efface ; appelé par `scan.sh` |
| `.claude/agents/{security,a11y,green}.md` | Sous-agents LLM |
| `.claude/commands/audit.md` | Orchestrateur `/audit` |
| `.claude/agents/fixer.md`, `.claude/commands/fix.md` | Agent et orchestrateur `/fix` (correctifs proposés) |
| `.claude/agents/critic.md`, `.claude/commands/critique.md` | Agent et orchestrateur `/critique` (contre-expertise des choix techniques, de l'audit et des correctifs) |
| `.claude/agents/arbitre.md`, `.claude/commands/compare.md`, `scripts/compare.py` | `/compare` : métriques des audits et correctifs de l'historique, puis classement par l'agent `arbitre` |
| `.claude/settings.json` | Permissions pour un `claude -p` sans confirmation |
| `scripts/restore.py` | Rétablit un ancien audit de `history/` comme audit actuel (bouton « Rétablir ») |
| `scripts/build_site.py`, `.github/workflows/pages.yml` | Version statique, en lecture seule, de l'interface, publiée sur GitHub Pages à chaque push sur `main` |
| `ui/server.py`, `ui/index.html` | Interface web : projets, audit, correctifs et diffs, suivi en direct, historique |
| `history/` | Historique des audits (meta + copie des résultats) |

## Répartition par personne

| Personne | Rôle | Fichiers et livrables |
|---|---|---|
| **Abdallah Hammad** | Architecture et pipeline | `schema/`, `CLAUDE.md`, `scripts/` (`scan.sh`, `report.py`, `contrast.py`, `fix.sh`, `compare.py`, `archive.py`, `setup.sh`), sous-agents `security`, `a11y`, `green`, `fixer`, `arbitre`, orchestrateurs `/audit`, `/fix` et `/compare`, critique des correctifs, historique, `settings.json`, interface web `ui/` et sa version en ligne (GitHub Pages). Premiers rapports `audit-finale`, `audit-05-piscine`, NodeGoat |
| **Paul Hernandez** | Audits multi-modèles | Import d'`audit-00-echauffement`. Rapports `audit-00`, `audit-01`, `audit-02`, `04-poseeeee-au-spa`, `audit-05-piscine` (Claude Sonnet) et audits ou correctifs avec Antigravity (Gemini), pour `/compare` |
| **Clément** | Agent critique et CI/CD | Import de `04-poseeeee-au-spa` (avec sa CI), règle CI/CD de l'agent `security`, agent `critic` et `/critique`, rapport `audit-finale` final, critiques des dépôts évalués, documentation |
| **Esteban Marques** | Dépôt, cibles, Codex | Création du dépôt, import d'`audit-01-vitrine`, `audit-05-piscine` et `audit-finale`, audits `audit-00` et `audit-01` avec Codex (historique) |
| **Nokaine** | Correctifs | Import d'`audit-02-api-node`, correctifs `/fix` sur `audit-finale`, `audit-01`, `audit-02` et `04-poseeeee-au-spa` |

## Limites de la V1

- Analyse **statique** : le site n'est pas lancé, donc pas d'axe-core/Lighthouse ni de mesure réelle de poids de page.
- Tailles de dépendances mesurées pour npm seulement (registre npm, ou `node_modules` s'il est présent).
- Sans lockfile, l'API OSV est interrogée avec la version écrite dans `package.json` (la version minimale si c'est un range).
- Les correctifs ne sont pas exécutés (pas de tests lancés sur la cible) : seuls Semgrep et l'API OSV les vérifient, les autres sont à relire.
- Un audit Opus avec 3 sous-agents prend environ 8 minutes. Pour un test plus rapide : `claude -p --model sonnet "/audit …"`.
