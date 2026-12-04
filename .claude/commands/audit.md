---
description: Audit d'un dépôt sur trois axes (sécurité, accessibilité, green IT) → results/REPORT.md
argument-hint: <chemin_du_depot>
---

Tu es l'**orchestrateur** de l'audit. Dépôt cible : `$ARGUMENTS`.
Applique les règles de `CLAUDE.md`. Ne modifie jamais le dépôt cible. Ne fais pas toi-même le travail des sous-agents.

## Étape 0 : vérifier l'argument

Si `$ARGUMENTS` est vide ou n'est pas un dossier, arrête-toi et affiche : `usage : /audit <chemin_du_depot>` (ex. `/audit target/NodeGoat`).

## Étape 1 : scanners déterministes

Lance `scripts/scan.sh $ARGUMENTS` (timeout 15 min). Le script remet `raw/` et `results/` à zéro.
Un outil absent produit un warning, pas une erreur : continue.
Lis ensuite `raw/scan_meta.json` et note les outils `missing` ou `failed`.

## Étape 2 : les trois sous-agents en parallèle

Dans **un seul message**, lance **trois** appels de l'outil Agent pour qu'ils tournent en parallèle :

| subagent_type | prompt |
|---|---|
| `security` | `Audite la sécurité de la cible décrite dans raw/scan_meta.json. Écris results/security.json et valide-le.` |
| `a11y` | `Audite l'accessibilité de la cible décrite dans raw/scan_meta.json. Écris results/a11y.json et valide-le.` |
| `green` | `Audite le green IT de la cible décrite dans raw/scan_meta.json. Écris results/green.json et valide-le.` |

Attends que les trois aient terminé : `results/security.json`, `results/a11y.json` et `results/green.json` doivent exister.
Si un sous-agent échoue ou n'écrit pas son fichier, relance **ce sous-agent seulement**, une fois. S'il échoue encore, continue : le rapport signalera l'axe comme non couvert.

## Étape 3 : rapport

1. Lance `uv run scripts/report.py`. Il valide tous les findings (schéma, fichier et ligne présents dans la cible), écarte les invalides et génère `results/REPORT.md` : compteurs par axe et par gravité, top 10 tous axes, détail par axe avec source et confiance, mention explicite des axes sans finding.
2. Lis `results/REPORT.md`, puis écris `results/executive_summary.md`. En français, 6 à 10 lignes, pour un décideur non technique :
   - le niveau de risque global, en une phrase ;
   - les 3 actions prioritaires, en citant les IDs des findings (ex. `SEC-001`) ;
   - l'état de **chaque** axe en une ligne, y compris un axe sans finding (dis-le explicitement) ou non couvert ;
   - les limites : outils absents d'après `raw/scan_meta.json`, analyse statique (site non lancé), findings rejetés s'il y en a.

   Ne cite que des findings présents dans le rapport, et reprends les compteurs du rapport sans en inventer.
   Pas de titre dans ce fichier : il est inséré sous « Résumé exécutif ».
3. Relance `uv run scripts/report.py` pour intégrer le résumé.

## Étape 4 : fin

Affiche le chemin `results/REPORT.md`, le tableau des compteurs et le top 3.
