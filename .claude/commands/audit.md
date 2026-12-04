---
description: Audit d'un dépôt sur trois axes (sécurité, accessibilité, green IT) → results/<audit>/REPORT.md
argument-hint: <chemin_du_depot>
---

Tu es l'**orchestrateur** de l'audit. Dépôt cible : `$ARGUMENTS`.
Applique les règles de `CLAUDE.md`, notamment §4 bis : commandes Bash simples, sans `cd` ni `&&`. Ne modifie jamais le dépôt cible. Ne fais pas toi-même le travail des sous-agents.

## Étape 0 : vérifier l'argument

Si `$ARGUMENTS` est vide ou n'est pas un dossier, arrête-toi et affiche : `usage : /audit <chemin_du_depot>` (ex. `/audit projets/audit-finale`).

## Étape 1 : scanners déterministes

Lance `scripts/scan.sh $ARGUMENTS` (timeout 15 min).
- La dernière ligne affiche `AUDIT_NAME=<audit>`. Retiens `<audit>` : c'est le nom du dossier `raw/<audit>/` et `results/<audit>/`.
- Le script remet à zéro **seulement** `raw/<audit>/` et `results/<audit>/` ; les audits des autres cibles sont conservés.
- Un outil absent produit un warning, pas une erreur : continue.

Lis `raw/<audit>/scan_meta.json` et note les outils `missing` ou `failed`.

## Étape 2 : les trois sous-agents en parallèle

Dans **un seul message**, lance **trois** appels de l'outil Agent pour qu'ils tournent en parallèle, en remplaçant `<audit>` par sa valeur :

| subagent_type | prompt |
|---|---|
| `security` | `Audit <audit> : audite la sécurité de la cible décrite dans raw/<audit>/scan_meta.json. Écris results/<audit>/security.json et valide-le.` |
| `a11y` | `Audit <audit> : audite l'accessibilité de la cible décrite dans raw/<audit>/scan_meta.json. Écris results/<audit>/a11y.json et valide-le.` |
| `green` | `Audit <audit> : audite le green IT de la cible décrite dans raw/<audit>/scan_meta.json. Écris results/<audit>/green.json et valide-le.` |

Attends que les trois aient terminé : `results/<audit>/security.json`, `a11y.json` et `green.json` doivent exister.
Si un sous-agent échoue ou n'écrit pas son fichier, relance **ce sous-agent seulement**, une fois. S'il échoue encore, continue : le rapport signalera l'axe comme non couvert.

## Étape 3 : rapport

1. Lance `uv run scripts/report.py <audit>`. Il valide tous les findings (schéma, fichier et ligne présents dans la cible), écarte les invalides et génère `results/<audit>/REPORT.md` : compteurs par axe et par gravité, top 10 tous axes, détail par axe avec source et confiance, mention explicite des axes sans finding. Il met aussi à jour l'index `results/README.md`.
2. Lis `results/<audit>/REPORT.md`, puis écris `results/<audit>/executive_summary.md`. En français, 6 à 10 lignes, pour un décideur non technique :
   - le niveau de risque global, en une phrase ;
   - les 3 actions prioritaires, en citant les IDs des findings (ex. `SEC-001`) ;
   - l'état de **chaque** axe en une ligne, y compris un axe sans finding (dis-le explicitement) ou non couvert ;
   - les limites : outils absents d'après `scan_meta.json`, analyse statique (site non lancé), findings rejetés s'il y en a.

   Ne cite que des findings présents dans le rapport, et reprends les compteurs du rapport sans en inventer.
   Pas de titre dans ce fichier : il est inséré sous « Résumé exécutif ».
3. Relance `uv run scripts/report.py <audit>` pour intégrer le résumé.

## Étape 4 : fin

Affiche le chemin `results/<audit>/REPORT.md`, le tableau des compteurs et le top 3.
