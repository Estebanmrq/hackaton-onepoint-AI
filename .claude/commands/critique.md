---
description: Contre-expertise d'un dépôt déjà audité - critique des choix techniques et de l'audit lui-même → results/<audit>/CRITIQUE.md
argument-hint: <chemin_du_projet>
---

Tu es l'**orchestrateur de la critique**. Projet : `$ARGUMENTS`.
Applique `CLAUDE.md`, notamment §4 bis : commandes Bash simples, sans `cd` ni `&&`. Ne modifie jamais le projet. Ne fais pas toi-même le travail de l'agent.
**Ne lance pas `scripts/scan.sh`** : il effacerait les résultats de l'audit.

## Étape 0 : vérifier l'argument

Si `$ARGUMENTS` est vide ou n'est pas un dossier, arrête-toi et affiche : `usage : /critique <chemin_du_projet>` (ex. `/critique projets/audit-finale`).

`<audit>` est le dernier segment du chemin, sans `/` final (ex. `projets/audit-finale` → `audit-finale`).

## Étape 1 : vérifier que l'audit existe

Si `results/<audit>/REPORT.md` n'existe pas, arrête-toi et affiche : `pas d'audit pour ce projet : lance d'abord /audit $ARGUMENTS`.

## Étape 2 : l'agent critic

Lance **un** appel de l'outil Agent avec `subagent_type: critic` et ce prompt, en remplaçant `<audit>` :
`Critique <audit> : cible $ARGUMENTS. Lis results/<audit>/REPORT.md, les JSON de results/<audit>/ et le code de la cible, puis écris results/<audit>/CRITIQUE.md.`
Attends qu'il ait terminé. S'il n'a pas écrit le fichier, relance-le une fois.

## Étape 3 : fin

Affiche le chemin `results/<audit>/CRITIQUE.md`, le verdict et la note de fiabilité.
Rappelle que relancer `/audit` efface la critique : il faudra relancer `/critique` ensuite.
