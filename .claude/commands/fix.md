---
description: Propose des correctifs pour les findings d'un audit, sur une copie du projet (le code réel n'est pas modifié) → results/<audit>/fixes/
argument-hint: <chemin_du_projet>
---

Tu es l'**orchestrateur des correctifs**. Projet : `$ARGUMENTS`.
Applique `CLAUDE.md` : commandes Bash simples, et §6 : **le code réel du projet n'est jamais modifié**.

## Étape 0 : vérifier l'argument

Si `$ARGUMENTS` est vide ou n'est pas un dossier, arrête-toi et affiche : `usage : /fix <chemin_du_projet>` (ex. `/fix projets/audit-finale`).

## Étape 1 : préparer la copie

Lance `scripts/fix.sh prepare $ARGUMENTS`.
- S'il répond qu'il n'y a pas d'audit, arrête-toi et dis de lancer d'abord `/audit $ARGUMENTS`.
- Sinon, retiens `<audit>` dans la ligne `AUDIT_NAME=<audit>`. La copie de travail est `.fixes/<audit>/`.

## Étape 2 : l'agent fixer

Lance **un** appel de l'outil Agent avec `subagent_type: fixer` et ce prompt, en remplaçant `<audit>` par sa valeur :
`Audit <audit> : propose des correctifs pour les findings de results/<audit>/ dans la copie .fixes/<audit>/, un commit par finding avec scripts/fix.sh commit.`
Attends qu'il ait terminé. Ne corrige rien toi-même.

## Étape 3 : finaliser

Lance `scripts/fix.sh finalize <audit>`. Il produit `results/<audit>/fixes/` (`fixes.json`, un `.diff` par finding, `all.patch`, `FIXES.md`) et ajoute la section « Correctifs proposés » à `results/<audit>/REPORT.md`.

## Étape 4 : fin

Affiche le nombre de correctifs, leur vérification (vérifié, toujours signalé, non vérifié) et le chemin `results/<audit>/fixes/FIXES.md`.
Rappelle que rien n'a été appliqué au projet. Pour appliquer : `git apply --directory=$ARGUMENTS results/<audit>/fixes/all.patch`.
