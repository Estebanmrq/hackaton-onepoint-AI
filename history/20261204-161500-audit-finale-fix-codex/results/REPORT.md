# Revue Codex des correctifs : `audit-finale`

| | |
|---|---|
| Auditeur | **Codex** |
| Cible | `projets/audit-finale` |
| Lot revu | `20261204-151651-audit-finale-fix` |
| Date | 2026-12-04 |
| Méthode | Lecture des six diffs et vérification de leur contexte dans le code cible |
| Résultat | 6 correctifs cohérents à la lecture; 1 risque résiduel signalé |

# Synthèse — revue Codex des correctifs `audit-finale`

**Codex a relu statiquement les six correctifs** archivés sous `history/20261204-151651-audit-finale-fix/`. Les six changements sont cohérents avec leurs objectifs et aucun défaut introduit n’a été identifié à la lecture des diffs. Cette revue n’a ni appliqué les patchs au projet cible, ni exécuté le projet.

Un risque important du rapport initial reste hors de ces six changements : `server.js` conserve un secret de session de repli fixe. Les correctifs SEC-001 et SEC-004 sont les seuls dont Semgrep est consigné comme vérification réussie; les quatre autres sont à valider par des tests appropriés avant leur adoption.

## Revue des changements

| Finding | Verdict statique | Vérification enregistrée |
|---|---|---|
| SEC-001 — suppression de `eval` | Correct : choix par liste blanche, valeurs de formulaire adaptées | Semgrep : règles `eval-detected` et `code-string-concat` absentes après correction |
| SEC-002 — paramètre de recherche SQL | Correct : valeur `ville` passée comme paramètre SQL | Non exécuté |
| SEC-003 — restriction des fichiers statiques | Correct : seule `public/` est servie sur `/public`; les vues utilisent déjà ces chemins | Non exécuté |
| SEC-004 — échappement des commentaires | Correct : `<%=` échappe le contenu | Semgrep : règle EJS XSS absente après correction |
| A11Y-001 — nom accessible des liens | Correct : `aria-label` explicite et icônes décoratives masquées | Non exécuté avec lecteur d’écran |
| GREEN-003 — géocodage non utilisé | Correct : aucun gabarit ne consomme `trajet.position` | Non exécuté |

## Finding résiduel

### SEC-001 — Le secret de session de repli reste une valeur fixe connue

**Gravité :** high · **Confiance :** likely · **Source :** llm · **Emplacement :** `server.js:14`

**Preuve :** `secret: process.env.SESSION_SECRET || "covoit-beaulieu-2024",`. Si `SESSION_SECRET` n’est pas défini, l’application signe les sessions avec une valeur présente dans le dépôt. La restriction des fichiers statiques empêche son téléchargement via cette route, mais la valeur reste connue d’une personne ayant accès au dépôt.

**Remédiation :** supprimer le repli, échouer au démarrage si le secret est absent ou trop court, et fournir un secret aléatoire via l’environnement.

## Limites

Les six patchs sont seulement archivés dans le lot de correctifs et n’ont pas été appliqués à `projets/audit-finale`. Aucun test, lancement d’application ou contrôle par lecteur d’écran n’a été effectué. Cette revue porte uniquement sur ces six changements; les autres findings de l’audit d’origine restent à traiter séparément.
