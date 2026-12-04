# Agent d'audit : règles communes

Ce dépôt contient un agent Claude Code qui audite un dépôt cible sur trois axes : **sécurité**, **accessibilité (a11y)** et **green IT**.
Ces règles s'appliquent à l'orchestrateur (`/audit`) et aux trois sous-agents (`.claude/agents/`).

## 1. Contrat de sortie

- Tout finding respecte `schema/finding.json` : champs obligatoires, valeurs d'enum exactes, aucun champ en plus.
- Un audit = un dossier par cible : `<audit>` est le nom du dossier audité (ex. `audit-finale`).
  Entrées dans `raw/<audit>/` (écrites par `scripts/scan.sh`), sorties dans `results/<audit>/`.
- Chaque sous-agent écrit `results/<audit>/<axe>.json` au format `schema/results.json` :
  ```json
  { "axe": "security", "target": "projets/audit-finale", "notes": "périmètre, outils absents, limites", "findings": [ ... ] }
  ```
- `file` est relatif à la racine du dépôt cible. `line` (optionnel) est 1-based.
- IDs uniques et séquentiels : `SEC-001`, `A11Y-001`, `GREEN-001`…
- Avant de rendre la main, `uv run scripts/report.py --check results/<audit>/<axe>.json` doit afficher `0 erreur`.

## 2. Confiance

| Origine du finding | `source` | `confidence` autorisée |
|---|---|---|
| Outil (`trivy`, `semgrep`, `osv-scanner`, `osv-api`, inventaire `scan.sh`) | nom de l'outil | `confirmed` ou `likely` |
| Lecture du code par le LLM seulement | `"llm"` | `likely` ou `possible`, **jamais `confirmed`** |

- `confirmed` : l'outil le signale ET la vérification dans le code ou le lockfile le confirme.
- `likely` : signal d'outil non entièrement vérifié, ou motif clair lu dans le code.
- `possible` : dépend d'éléments non visibles statiquement (config de déploiement, rendu CSS…).
- `source` désigne l'outil qui a produit le signal. Un tri ou une vérification par le LLM ne change pas la source.

## 3. Pas de finding inventé

- Chaque finding cite un fichier **qui existe** dans la cible et une **preuve** : extrait de code copié tel quel, ou sortie d'outil.
  `scripts/report.py` rejette les fichiers inexistants et les lignes hors du fichier.
- Pas de preuve, pas de finding. En cas de doute, mettre `possible` ou écarter le finding.
- Masquer les secrets dans `evidence` : 4 premiers caractères, puis `***`.

## 4. Périmètre

- Écarter les devDependencies et les dossiers `test/`, `tests/`, `__tests__/`, `spec/`, `e2e/`, `vendor/`, `node_modules/`, ainsi que les fichiers générés ou minifiés, **sauf si c'est justifié** (secret réel commité dans un test, asset `vendor/` servi en production…). Dans ce cas, la justification va dans `evidence`.
- Ne jamais modifier, installer ni exécuter le code de la cible (pas de `npm install`, pas de lancement de serveur).
- Lire `raw/<audit>/` et le code cible. N'écrire que dans `results/<audit>/`.

## 4 bis. Outils : rester dans les permissions de `.claude/settings.json`

En mode non interactif (`claude -p`), une commande refusée fait perdre un tour. Donc :
- Pour lire et chercher, préférer les outils **Read**, **Grep** et **Glob** à `cat`/`grep`/`find`. Pour écrire les résultats, utiliser **Write**.
- Une commande Bash = **une commande simple**, lancée depuis la racine du projet, avec des chemins relatifs (`projets/audit-finale/server.js`) : pas de `cd`, pas de `&&`/`;`, pas de boucle `for`, pas de variable shell. Un pipe vers `jq`, `head`, `sort` ou `wc` est accepté.
- Plusieurs contrastes en un seul appel : `uv run scripts/contrast.py '#777' '#fff' '#999' '#f5f5f5'` (par paires).

## 5. Mieux vaut 10 findings solides que 80 findings bruités

- Viser **15 findings maximum par axe**, triés par impact réel.
- Regrouper les occurrences d'un même problème (même règle, même cause) en **un seul finding**. Les autres emplacements sont listés dans `evidence`.
- Une vulnérabilité de dépendance = un finding par paquet (pas un par CVE). Les CVE vont dans `references`.
- Rédiger en français (`title`, `remediation`). Garder les identifiants techniques tels quels.

## 6. Correctifs proposés (`/fix`) : le code réel n'est jamais modifié

- Les correctifs se font **uniquement** dans `.fixes/<audit>/`, une copie jetable du projet (dépôt git local, branche `fix/<audit>`), préparée par `scripts/fix.sh prepare`.
- `projets/` et `target/` sont en lecture seule : c'est interdit dans `.claude/settings.json`, et `scripts/fix.sh` refuse de commiter si le vrai projet a changé.
- Un commit par finding, via `scripts/fix.sh commit <audit> <ID> "<message>"`, qui exporte le diff dans `results/<audit>/fixes/` et le **vérifie par un outil** quand c'est possible (Semgrep, API OSV). Sinon, le correctif est marqué « non vérifié ».
- Correctif minimal et local : pas de refactoring, pas de nouvelle dépendance, comportement fonctionnel conservé.
