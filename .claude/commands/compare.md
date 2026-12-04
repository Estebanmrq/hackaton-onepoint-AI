---
description: Compare les audits et les correctifs d'un dépôt (historique) et désigne les meilleurs → results/<audit>/COMPARAISON.md
argument-hint: <chemin_du_projet>
---

Tu es l'**orchestrateur de la comparaison**. Projet : `$ARGUMENTS`.
Applique `CLAUDE.md`, notamment §4 bis : commandes Bash simples, sans `cd` ni `&&`. Ne modifie jamais le projet. Ne fais pas toi-même le travail de l'agent.
**Ne lance pas `scripts/scan.sh`** : il effacerait l'audit actuel.

## Étape 0 : vérifier l'argument

Si `$ARGUMENTS` est vide ou n'est pas un dossier, arrête-toi et affiche : `usage : /compare <chemin_du_projet>` (ex. `/compare projets/audit-finale`).

## Étape 1 : préparer les candidats

Lance `uv run scripts/compare.py $ARGUMENTS`. Il archive l'audit actuel dans `history/`, liste les audits et les runs de correctifs du projet, et écrit `raw/<audit>/compare_input.json`.
- Retiens `<audit>` dans la ligne `AUDIT_NAME=<audit>`.
- S'il sort avec le code 3, arrête-toi et affiche : `rien à comparer : il faut au moins deux audits ou deux runs de correctifs dans l'historique de $ARGUMENTS`.

## Étape 2 : l'agent arbitre

Lance **un** appel de l'outil Agent avec `subagent_type: arbitre` et ce prompt, en remplaçant `<audit>` :
`Compare les audits et les correctifs de <audit> : cible $ARGUMENTS. Lis raw/<audit>/compare_input.json, vérifie dans le code les findings qui départagent, puis écris results/<audit>/COMPARAISON.md et results/<audit>/comparison.json.`
Attends qu'il ait terminé.

## Étape 3 : valider

Lance `uv run scripts/compare.py --check <audit>`. S'il n'affiche pas `0 erreur`, relance l'agent une fois en lui donnant les erreurs.

## Étape 4 : fin

Affiche le meilleur audit et les meilleurs correctifs (date, modèle, note), et le chemin `results/<audit>/COMPARAISON.md`.
Rappelle que relancer `/audit` efface la comparaison.
