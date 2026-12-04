# Comparaison : `projets/audit-finale`

## Verdict

**Meilleur audit : 04/12 09:36, claude-opus-5-5** (`20261204-093619-audit-finale`). Il ne manque aucun problème grave confirmé et ajoute des constats a11y (titre de page identique, dates en anglais). L'audit du 04/12 14:01, Claude Opus (`20261204-150135-audit-finale`) le suit de près mais propose une remédiation fausse sur le message d'erreur ; la revue du 04/12 14:10, codex (`20261204-161500-audit-finale-fix-codex`) ne contient qu'un finding.
**Meilleurs correctifs : 04/12 14:58, claude-sonnet-5-5** (`20261204-155840-audit-finale-fix`). Il est à égalité avec le run du 04/12 14:16, claude-sonnet-5-5 (`20261204-151651-audit-finale-fix`) et l'emporte parce qu'il est le plus récent.

## Audits

| Rang | Audit | Findings | Uniques vérifiés | Graves manqués | Rejetés | Note |
|---|---|---|---|---|---|---|
| 1 | 04/12 09:36, claude-opus-5-5 | 42 | 1 / 1 | 0 confirmé (1 signalé, doublon) | 0 | 8.5/10 |
| 2 | 04/12 14:01, Claude Opus | 38 | 2 / 2 | 0 confirmé (1 signalé, doublon) | 0 | 8/10 |
| 3 | 04/12 14:10, codex | 1 | 0 / 0 | 11 confirmés parmi ceux vérifiés (16 signalés) | 0 | 4/10 |

Les « uniques vérifiés » portent sur les gravités `medium` et plus. Les deux `GREEN-001` signalés comme manqués par chacun des audits Opus désignent le même problème, rattaché à deux fichiers différents (`views/index.ejs` et `public/img/campus.png`) : ni l'un ni l'autre ne l'a manqué.

### Vérifications dans le code
- **04/12 09:36 et 04/12 14:01 · GREEN-001** (high) : vrai positif, même problème dans les deux audits. `views/index.ejs:4`, `<img src="/public/img/campus.png" alt="Parking du campus de Beaulieu au petit matin">` ; le fichier pèse 3408485 octets.
- **04/12 14:01 · SEC-011** (medium) : vrai positif, mais pas réellement unique, car le `SEC-007` de l'audit de 09:36 le regroupe avec SHA-1. `routes/compte.js:22`, `const jeton = Math.random().toString(36).slice(2, 10);`.
- **Manqué par codex · SEC-001** (critical) : vrai positif. `routes/trajets.js:23`, `liste = lignes.filter(function (trajet) { return eval(req.query.filtre); });`.
- **Manqué par codex · SEC-004** (high) : vrai positif. `views/trajet.ejs:22`, `<p><%- c.texte %></p>`.
- **Manqué par codex · SEC-005** (high) : vrai positif. `.env:3`, `GEOCODAGE_CLE=gk_l***`.
- **Manqué par codex · SEC-006** (high) : vrai positif. `routes/compte.js:30`, `[req.body.prenom, req.body.telephone, req.params.id], function (err) {`. Seule la connexion est contrôlée à la ligne 28.
- **Manqué par codex · SEC-007 de 14:01** (high) : vrai positif pour la version installée, les avis OSV n'ayant pas été réinterrogés. `package.json:16`, `"sqlite3": "5.0.2"`. Le `SEC-014` de 09:36 le classe `medium` en écartant les objets à `toString` piégé ; `server.js:11` active `extended: true`, ce qui, à notre connaissance du parseur (dépendances absentes de la cible), les autorise. La gravité `high` de 14:01 est mieux fondée.
- **Manqué par codex · SEC-009 de 14:01** (high) : vrai positif. `routes/compte.js:8`, `return crypto.createHash("sha1").update(mdp).digest("hex");`.
- **Manqué par codex · A11Y-002 de 14:01** (high) : vrai positif. `public/css/style.css:76`, `outline: 0;`.
- **Manqué par codex · A11Y-003 de 09:36** (high) : vrai positif. `views/index.ejs:19`, `<p class="message-erreur"></p>`. Le même défaut est le `A11Y-009` de 14:01, classé `medium`, intitulé à tort « erreur de recherche », avec une remédiation `<%= erreur %>` qui afficherait `true` : `routes/compte.js:15`, `if (!membre) return res.status(401).render("index", { trajets: [], ville: "", erreur: true });`.
- **Manqué par codex · A11Y-004** (high) : vrai positif. `views/trajet.ejs:10`, `<span class="<%= i < trajet.places ? 'place libre' : 'place prise' %>"></span>`.
- **Manqué par codex · GREEN-003** (high) : vrai positif. `routes/trajets.js:26`, `trajet.position = await coordonnees(trajet.depart);`.

Les autres graves signalés comme manqués par codex ne sont pas comptés ici, la limite de 12 vérifications étant atteinte. Son unique finding est rapproché par `compare.py` d'un autre finding à quelques lignes près ; il porte sur `server.js:14`, `secret: process.env.SESSION_SECRET || "covo***",`, et ne décrit pas l'exposition de la racine à la ligne 12.

Aucun des trois candidats ne remonte en finding l'absence de route `/api/reserver`, appelée en `public/js/carte.js:18`, `fetch("/api/reserver/" + id, { method: "POST" }).then(function () { location.reload(); });`. Les deux critiques la signalent comme angle mort.

## Correctifs

| Rang | Run | Base | Correctifs | Vérifiés par un outil | Note | Verdict |
|---|---|---|---|---|---|---|
| 1 | 04/12 14:58, claude-sonnet-5-5 | `20261204-093619-audit-finale` | 6 | 2 / 6 | 6/10 | 3 critiques et 3 high traités ; défaut résiduel sur le filtre. |
| 2 | 04/12 14:16, claude-sonnet-5-5 | `20261204-150135-audit-finale` | 6 | 2 / 6 | 6/10 | Même qualité, même défaut résiduel. |

- **Couverture** : chaque run traite 6 des 17 findings `critical` ou `high` de son audit de base. Aucun `not_fixed` ; seuls `SEC-001` et `SEC-004` sont `verified`. L'IDOR (`SEC-006`) n'est traité par aucun.
- **SEC-001, les deux runs** : `eval()` disparaît, mais le diff ajoute `if (Object.prototype.hasOwnProperty.call(FILTRES, req.query.filtre)) {` sans contrôle de type. D'après la lecture statique, `filtre[toString]=x` lèverait un `TypeError` dans le callback `async`, avec arrêt probable du processus sous Node 15 ou plus. La vérification par outil ne couvre pas ce cas, et la revue codex, qui juge ce diff « correct », ne le relève pas.
- **Autres diffs** : le paramétrage SQL, la restriction à `public/`, l'échappement des commentaires et le retrait du géocodage traitent la cause. Dans les deux runs, des diffs unitaires dépendent du contexte introduit par `SEC-001.diff` (par exemple `SEC-002.diff` et `GREEN-003.diff`).
- **Différence** : le run de 14:58 étiquette les champs de recherche, celui de 14:16 nomme les liens de navigation. Les deux corrigent un défaut `high`.
- **Critique (Partie 3, run de 14:58)** : note de 6/10. Son argument sur `SEC-001` concorde avec le diff lu ; le run de 14:16 contient le même code.

## Méthode

Les audits sont notés sur l'exactitude (40 %), la couverture des problèmes graves (30 %), la justesse des gravités et de la confiance (15 %) et l'utilité du rapport (15 %) ; les correctifs sur la part des findings graves corrigés, les vérifications par outil et la lecture des diffs. 12 findings ont été vérifiés dans le code, par lecture statique uniquement.
