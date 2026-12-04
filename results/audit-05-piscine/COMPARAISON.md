# Comparaison : `projets/audit-05-piscine`

## Verdict

**Meilleur audit : 04/12 09:37, claude-opus-5-5** (`20261204-093719-audit-05-piscine`). Il couvre les trois problèmes graves vérifiés (`compression`, réservation sans limite, plan sans alternative) en 19 findings, avec des gravités plus mesurées que l'audit du 04/12 14:28, Claude Sonnet 5.5. L'audit Codex manque deux de ces trois problèmes, et l'audit Claude Sonnet ajoute surtout des findings faibles ou contestables.
**Meilleurs correctifs : 04/12 15:33, claude-sonnet-5-5** (`20261204-163348-audit-05-piscine-fix`). Il corrige les trois problèmes graves, avec deux correctifs vérifiés par un outil et sans la régression de focus des deux runs Antigravity ; son limiteur de réservation reste à relire avant application.

## Audits

Les heures sont en UTC.

| Rang | Audit | Findings | Uniques vérifiés | Graves manqués | Rejetés | Note |
|---|---|---|---|---|---|---|
| 1 | 04/12 09:37, claude-opus-5-5 | 19 | 0 / 0 | 0 | 0 | 8.5/10 |
| 2 | 04/12 14:28, Claude Sonnet 5.5 (`20261204-152807-audit-05-piscine`) | 23 | 1 / 4 | 0 | 0 | 8/10 |
| 3 | 04/12 09:02, codex (`20261204-100201-audit-05-piscine-codex`) | 8 | 2 / 2 | 2 (réservation, plan sans alternative) | 0 | 7/10 |

L'appariement automatique (même axe, même fichier, lignes à ±5) fausse deux points :

- Il annonce un seul grave manqué par Codex. Le plan sans alternative manque aussi : Codex `A11Y-003` porte sur la même ligne mais traite le reflow.
- Il compte Codex `SEC-002` (compte de démonstration) comme unique alors que les deux autres audits le signalent à la ligne 13. À l'inverse, le cache de Codex `GREEN-002` n'est signalé comme défaut par aucun finding des autres audits à cet emplacement.

La colonne « Uniques vérifiés » suit la liste de `compare_input.json`.

### Vérifications dans le code

- **Claude Sonnet · SEC-002** (high, manqué par Codex ; aussi Opus `SEC-003` en medium) : vrai positif. `src/routes/creneaux.js:30`, `db.prepare("INSERT INTO reservations (creneau_id, nageur_id) VALUES (?, ?)").run(creneauId, nageurId);`. La transaction ne contrôle ni doublon, ni quota, ni date du créneau. Un compte est nécessaire.
- **Opus · A11Y-001** (high ; aussi Claude Sonnet `A11Y-002` en medium) : vrai positif, manqué par Codex. `public/index.html:68`, `<img src="img/plan.svg" width="480" height="300">`. La gravité high est discutable, l'adresse et l'arrêt étant écrits juste au-dessus.
- **Claude Sonnet · A11Y-001** (medium ; aussi Opus `A11Y-002`) : vrai positif, manqué par Codex. `public/css/style.css:20`, `outline: 3px solid #f2a900;`. `scripts/contrast.py` donne 2.01:1 sur blanc.
- **Opus · SEC-002** (medium ; aussi Claude Sonnet `SEC-006`) : motif vrai, impact dépendant du déploiement, manqué par Codex. `src/routes/auth.js:8`, `const limiteur = rateLimit({ windowMs: 15 * 60 * 1000, limit: 10,`. Aucun `trust proxy` dans `src/server.js` ; la confiance `possible` de Claude Sonnet est plus juste que `likely`.
- **Claude Sonnet · SEC-004** (medium ; aussi Opus `SEC-006` en low) : vrai positif, manqué par Codex. `src/routes/auth.js:18`, `const valide = nageur && (await bcrypt.compare(motDePasse, nageur.mot_de_passe));`. Le temps de réponse n'a pas été mesuré.
- **Codex · SEC-002** (medium) : vrai positif, mais pas réellement unique. `scripts/initialiser.js:1`, `// Crée le schéma et un compte de démonstration`. La correspondance entre le hash et le mot de passe du commentaire n'est pas vérifiée, ce que le finding signale. Son `evidence` recopie le mot de passe sans le masquer.
- **Codex · GREEN-002** (low) : vrai positif. `src/routes/creneaux.js:16`, `res.set("Cache-Control", "public, max-age=60");`. `public/js/app.js` recharge la même URL après la réservation, le navigateur peut donc afficher l'ancien nombre de places.
- **Codex · GREEN-001** (low) : vrai positif. `public/js/app.js:21`, `const reponse = await fetch(API + "?tri=" + encodeURIComponent(tri));`. Le paramètre `page` n'est jamais envoyé ; le défaut est plus fonctionnel que green.
- **Claude Sonnet · A11Y-006** (low) : faux positif en pratique. `public/js/app.js:11`, `presents + " nageurs sur " + capacite + " places";`. La valeur est donnée en texte ; le `max` en dur ne poserait problème que si la capacité changeait.
- **Claude Sonnet · A11Y-007** (low) : non retenu comme non-conformité. `public/img/plan.svg:1`, `Arrêt Piscine (21, 64)`. Les ratios sont exacts (1.90:1 et 1.81:1), mais l'arrêt est nommé en texte dans le plan et la nécessité des formes pour le comprendre n'est pas établie.
- **Claude Sonnet · GREEN-003** (info) : vrai, effet négligeable. `public/index.html:68`, `<img src="img/plan.svg" width="480" height="300">`. Aucun `loading="lazy"`, pour un SVG de moins de 1 Ko.
- **Claude Sonnet · GREEN-006** (info) : faux positif, ce n'est pas un défaut. `src/server.js:18`, `app.use(compression());`. La remédiation commence par « Aucune action » et le cache de 60 s y figure comme bonne pratique.

## Correctifs

| Rang | Run | Base | Correctifs | Vérifiés par un outil | Note | Verdict |
|---|---|---|---|---|---|---|
| 1 | 04/12 15:33, claude-sonnet-5-5 | audit Claude Sonnet 04/12 14:28 | 6 | 2 | 8.5/10 | 3 graves sur 3. Focus correct, y compris le lien d'évitement. Limiteur de réservation par IP à revoir derrière un proxy. |
| 2 | 04/12 15:49, claude-sonnet-5-5 (`20261204-164943-audit-05-piscine-fix`) | audit Codex 04/12 09:02 | 6 | 1 | 7/10 | 1 grave sur 3 (le seul de son audit). Diffs courts, sans régression constatée à la lecture, cache après réservation corrigé. |
| 3 | 04/12 14:44, Antigravity (Gemini 4 Neon) (`20261204-154434-audit-05-piscine-fix`) | audit Claude Sonnet 04/12 14:28 | 6 | 1 | 6/10 | 3 graves sur 3. Régression de contraste sur le lien d'évitement ; plus aucun compte créé sur une base neuve. |
| 4 | 04/12 14:17, Antigravity (Gemini 4 Neon) (`20261204-152000-audit-05-piscine-fix`) | non renseignée | 6 | 1 | 5.5/10 | 3 graves sur 3. Même régression de contraste ; le limiteur par e-mail permet de verrouiller le compte d'un tiers. |

Constats à la lecture des diffs (aucun correctif n'a été exécuté) :

- **Réservation** (`SEC-002` des runs 15:33 et 14:44, `SEC-003` du run 14:17) : les trois diffs contrôlent doublon, quota et date dans la transaction. Tous ajoutent un limiteur indexé par IP sans `trust proxy` dans le même diff, et aucun n'adapte le message affiché par `public/js/app.js`. Le quota (5 ou 3) est une règle métier ajoutée.
- **Focus** : `public/index.html:11`, `<a href="#contenu" class="lien-evitement">Aller au contenu</a>`, place le lien hors de `.entete` alors qu'il s'affiche par-dessus le bandeau. Les deux runs Antigravity lui donnent un contour `var(--bleu)` sur fond bleu, soit 1.00:1. Le run 15:33 ajoute `.lien-evitement:focus-visible` en blanc (8.66:1).
- **Compte de démonstration** : les deux runs claude-sonnet-5-5 le rendent optionnel par variable d'environnement. Le run Antigravity 14:44 supprime sa création sans substitut. Aucun des trois diffs ne retire le compte d'une base déjà initialisée.
- **Critiques** : leur Partie 3 juge « risqué » deux correctifs du run 14:44 et trois du run 14:17, en accord avec les diffs relus. Les deux runs claude-sonnet-5-5 n'ont pas de critique.

## Méthode

Les audits sont notés sur l'exactitude (40 %), la couverture des problèmes graves (30 %), la justesse des gravités et de la confiance (15 %) et l'utilité du rapport (15 %) ; les runs sur la part des graves corrigés, les vérifications par outil, la lecture des diffs et les critiques disponibles. 12 findings ont été vérifiés dans le code ; les autres findings, dont l'essentiel de ceux communs à plusieurs audits, n'ont pas été recontrôlés un par un.
