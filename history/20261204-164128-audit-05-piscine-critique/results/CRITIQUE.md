# Critique : `projets/audit-05-piscine`

> Contre-expertise produite par l'agent `critic` sur l'audit du `2026-12-04T09:37:19.954Z`. Elle ne remplace pas REPORT.md : elle conteste ses choix et ceux du projet.

## Verdict

L'équipe a soigné la vitrine (helmet, requêtes préparées, lien d'évitement) et n'a pas branché le produit : pas de page de connexion, pas de création de compte, rien qui alimente les créneaux ni l'affluence. Le démarrage documenté ne peut pas aboutir et les tests ne testent pas le code. À changer en premier : rendre le parcours installable et complet, puis corriger le cache qui ressert une liste périmée après réservation.

## Partie 1 : choix techniques

### C1 : un service de réservation sans connexion, sans comptes et sans données

- **Le choix** : livrer une version `1.2.0` qui redirige vers une page inexistante et lit des tables qu'aucun code du dépôt ne remplit.
- **Preuve** : `public/js/app.js:42`, `window.location.href = "connexion.html?retour=" + encodeURIComponent("#creneaux");` ; `scripts/initialiser.js:9`, `INSERT OR IGNORE INTO affluence (id, presents, capacite) VALUES (1, 0, 180);`
- **Pourquoi c'est un mauvais choix** : `connexion.html` est absente, aucun `setItem` n'enregistre le jeton, aucune route ne crée de compte : personne ne peut réserver depuis le site. Aucun `INSERT` dans `creneaux` ni `UPDATE` de `affluence` : sans alimentation externe non documentée, la liste reste vide et l'affluence « en temps réel » reste à 0. Le front n'envoie jamais `page`, donc tout créneau au-delà du vingtième est inaccessible.
- **À la place** : écrire la page de connexion et la création de comptes, fournir ou documenter la source des créneaux et de l'affluence, paginer côté front.
- **Lien avec l'audit** : GREEN-001 optimise le rafraîchissement d'une valeur que rien dans le dépôt ne modifie. `connexion.html` n'est citée qu'en « limites », jamais comme problème.

### C2 : un démarrage documenté qui ne peut pas fonctionner

- **Le choix** : pas de lockfile, et une base placée dans un dossier `data/` que ni le dépôt, ni le README, ni le script ne créent.
- **Preuve** : `README.md:11`, `npm ci` ; `src/db.js:3`, `const db = new Database(process.env.DB_PATH || "./data/piscine.db");`
- **Pourquoi c'est un mauvais choix** : `npm ci` échoue sans lockfile. Ensuite `node scripts/initialiser.js` (`README.md:12`) ouvre `./data/piscine.db` alors que `data/` n'existe pas, et `better-sqlite3` ne crée pas le dossier parent (déduit de la bibliothèque, non exécuté). Personne n'a suivi ce README sur un clone propre.
- **À la place** : commiter `package-lock.json`, créer le dossier dans `src/db.js` (`fs.mkdirSync(..., { recursive: true })`), rejouer le README en CI.
- **Lien avec l'audit** : SEC-005 ne voit que la première des deux pannes.

### C3 : le schéma, la migration et le compte de démo dans un même script

- **Le choix** : un script d'initialisation unique, en `CREATE TABLE IF NOT EXISTS`, sans clé étrangère, avec des dates en `TEXT` sans format imposé.
- **Preuve** : `scripts/initialiser.js:7`, `CREATE TABLE IF NOT EXISTS reservations (id INTEGER PRIMARY KEY, creneau_id INTEGER, nageur_id INTEGER);` ; `scripts/initialiser.js:6`, `debut TEXT, fin TEXT`
- **Pourquoi c'est un mauvais choix** : aucune évolution de schéma n'atteint une base existante, et l'intégrité repose entièrement sur le code. `debut` est comparé à `datetime('now')` (UTC, séparateur espace) alors que rien ne fixe son format ni son fuseau. On ne peut pas créer les tables sans créer le compte de démo.
- **À la place** : migrations versionnées (`PRAGMA user_version`), contraintes `NOT NULL`, `REFERENCES`, `UNIQUE`, dates en UTC dans un format unique, seed séparé.
- **Lien avec l'audit** : SEC-003, SEC-004 et GREEN-002 sont des symptômes de ce script.

### C4 : un jeton de 30 jours rangé dans un stockage qui meurt avec l'onglet

- **Le choix** : JWT sans état, valable 30 jours, lu depuis `sessionStorage`, pour un monolithe qui a sa base sous la main.
- **Preuve** : `src/routes/auth.js:20`, `const jeton = jwt.sign({ id: nageur.id }, process.env.JWT_SECRET, { algorithm: "HS256", expiresIn: "30d" });` ; `public/js/app.js:40`, `const jeton = sessionStorage.getItem("jeton");`
- **Pourquoi c'est un mauvais choix** : l'utilisateur perd sa session en fermant l'onglet, les 30 jours ne profitent donc qu'à celui qui vole le jeton. Ni déconnexion ni révocation.
- **À la place** : session serveur en base avec cookie `HttpOnly`, `Secure`, `SameSite=Strict`, ou à défaut un JWT d'une heure.
- **Lien avec l'audit** : SEC-007, SEC-009.

### C5 : un CORS écrit à la main et à moitié

- **Le choix** : une liste blanche `ORIGINES_AUTORISEES` implémentée par un middleware maison qui ne pose que `Access-Control-Allow-Origin` et `Vary`.
- **Preuve** : `src/server.js:23`, `res.set("Access-Control-Allow-Origin", origine);`
- **Pourquoi c'est un mauvais choix** : aucun `Access-Control-Allow-Headers`. Depuis une origine autorisée, le preflight de la réservation (`Authorization`) et de la connexion en JSON (`Content-Type`) échoue : seules les lectures passent. Soit le besoin existe et il est cassé, soit il n'existe pas et c'est du code mort.
- **À la place** : supprimer le middleware si le front est servi par la même origine, sinon utiliser `cors` avec méthodes et en-têtes déclarés.
- **Lien avec l'audit** : aucun. L'audit a écarté le signal semgrep `cors-misconfiguration` (à raison côté sécurité) sans voir que le dispositif ne fonctionne pas.

### C6 : des tests et un lint de façade

- **Le choix** : un fichier de tests qui recopie une expression au lieu d'importer le code, un script `lint` sans configuration, aucune CI.
- **Preuve** : `tests/creneaux.test.js:7`, `const page = Math.max(0, parseInt("-3", 10) || 0);` ; `package.json:13`, `"lint": "eslint src public/js"`
- **Pourquoi c'est un mauvais choix** : `npm test` reste vert même si `src/` est supprimé. ESLint 9 exige un `eslint.config.js`, absent du dépôt. `app.listen` au chargement de `src/server.js` empêche tout test d'intégration simple.
- **À la place** : exporter `app` sans l'écouter, tester la réservation sur une base `:memory:`, ajouter la configuration ESLint et une CI qui lance `npm ci`, `npm test`, `npm run lint`.
- **Lien avec l'audit** : aucun : non couvert par les trois axes.

## Partie 2 : contre-expertise de l'audit

Les findings SEC-001, SEC-003, SEC-006, SEC-009 et A11Y-003 tiennent à la relecture. Le rejet des deux signaux semgrep (CSRF, CORS) est correct côté sécurité.

### Faux positifs probables
| ID | Pourquoi | Preuve |
|---|---|---|
| GREEN-005 | Ce n'est pas un défaut : le finding dit lui-même « Usage légitime » et recommande de garder la dépendance tant que Node 20 est supporté, ce qu'impose le projet. | `package.json:8`, `"node": ">=20"` |
| GREEN-004 | Bruit : 40 instanciations d'un formateur dans le navigateur, sans impact mesurable ni démontré. | `public/js/app.js:24`, `for (const c of creneaux) {` sur 20 éléments au plus (`PAR_PAGE = 20`) |
| A11Y-004 (référence WCAG 4.1.3) | Le critère invoqué est respecté : le message est dans une région `aria-live`, l'audit le reconnaît (« Le message est bien annoncé »). Reste un défaut d'ergonomie, pas une non-conformité 4.1.3. | `public/index.html:47`, `<p id="texte-affluence" aria-live="polite">Chargement…</p>` |

### Gravités contestées
| ID | Gravité de l'audit | Gravité proposée | Argument |
|---|---|---|---|
| A11Y-001 | high | medium | L'échec 1.1.1 est réel, mais l'adresse, les lignes et le nom de l'arrêt sont déjà en texte juste au-dessus (`public/index.html:67`). Seule la position relative est perdue, et aucun parcours n'est bloqué. |
| SEC-002 | medium, `likely` | medium, `possible` | Aucun proxy n'est décrit dans le dépôt, le README ouvre `localhost:3000` et dit « ne pas déployer ». La preuve écrit elle-même « Dépend du déploiement » : CLAUDE.md §2 impose `possible`. Le résumé exécutif le présente pourtant comme acquis. |
| SEC-008 | low | info | Les valeurs interpolées ne sont pas contrôlées par l'attaquant, l'effet est une erreur 500. Le scénario d'injection suppose une pollution de prototype que rien ne montre. |
| GREEN-002 | low | info | Aucun code du dépôt n'insère de créneau et la volumétrie est inconnue : l'argument de croissance est une hypothèse. |
| GREEN-003 | info | à écarter | Micro-optimisation sur des requêtes SQLite locales, sans mesure, à l'échelle d'une piscine municipale. |

### Angles morts
- **La liste des créneaux est resservie depuis le cache après réservation** : `src/routes/creneaux.js:16`, `res.set("Cache-Control", "public, max-age=60");`. `chargerCreneaux()` rappelle la même URL juste après le `POST` : le navigateur peut répondre depuis son cache pendant 60 s, avec l'ancien nombre de places. L'utilisateur croit à un échec et reclique. L'audit Green compte cet en-tête comme bonne pratique. Axe Green IT / Sécurité, gravité medium.
- **Promesse de suppression des données que rien n'exécute** : `public/mentions.html:13`, `l'adresse e-mail sert uniquement à la réservation des créneaux, elle est supprimée après un an d'inactivité.`. Aucun `DELETE` dans le code, et `nageurs` n'a aucune colonne de dernière activité (`scripts/initialiser.js:5`). Engagement RGPD intenable en l'état. Axe Sécurité, gravité medium.
- **HTML, JS et CSS figés 7 jours sans versionnement des fichiers** : `src/server.js:29`, `app.use(express.static(path.join(__dirname, "../public"), { maxAge: "7d" }));`. Les URL (`js/app.js`, `css/style.css`) ne changent jamais : un correctif, y compris A11Y-002 ou A11Y-003, peut mettre une semaine à atteindre un visiteur. L'audit Green le range dans les bonnes pratiques. Axe Green IT / exploitation, gravité medium.
- **Toute erreur de réservation devient « plus disponible »** : `public/js/app.js:51`, `reponse.ok ? "Créneau réservé." : "Ce créneau n'est plus disponible.";`. Un 401 (jeton expiré), un 429 ou un 500 produisent le même message faux. Le jeton refusé n'est jamais retiré de `sessionStorage`, donc l'utilisateur n'est jamais renvoyé vers la connexion tant que l'onglet reste ouvert. Axe Accessibilité (identification des erreurs, WCAG 3.3.1), gravité medium.
- **Créneaux affichés sans date** : `public/js/app.js:4`, `return new Intl.DateTimeFormat("fr-FR", { weekday: "long", hour: "2-digit", minute: "2-digit" }).format(new Date(iso));`. Deux mardis à la même heure donnent le même texte et le même `aria-label` de bouton : on réserve à l'aveugle dès que la liste couvre plus d'une semaine. Axe Accessibilité, gravité low.

### Doublons entre axes
- GREEN-001, A11Y-004 : même cause, le `setInterval` d'une minute qui réécrit `#texte-affluence`. La remédiation doit être unique (zone de statut séparée et réécriture seulement en cas de changement).
- Pas d'autre doublon net entre axes.

## Partie 3 : contre-expertise des correctifs

| ID | Correctif | Verdict | Argument |
|---|---|---|---|
| SEC-001 | Met à jour compression vers 1.8.2 pour corriger GHSA-vc2v-76pw-4v95 | correct | Un seul changement, `"compression": "1.8.2"`, sur la version corrigée citée par l'audit. La vérification OSV porte bien sur la cause. Le lockfile reste absent (SEC-005). |
| A11Y-001 | Ajoute une alternative textuelle descriptive au plan d'accès | correct | La position décrite en diagonale concorde avec `plan.svg`. Réserve : le texte parle de « l'entrée de la piscine » alors que le SVG ne montre aucune entrée. Classé « à relire » alors qu'une simple recherche pouvait confirmer la présence de l'`alt`. |
| SEC-002 | Configure trust proxy et ajoute un limiteur par compte sur la connexion | risqué | `limiteurCompte` (`limit: 10`, clé = e-mail, sans `skipSuccessfulRequests`) permet à un anonyme de verrouiller le compte d'un tiers avec 10 requêtes par quart d'heure : le blocage ciblé remplace le blocage global. `app.set("trust proxy", 1)` est codé en dur, non documenté, et sans effet si le proxy n'envoie pas `X-Forwarded-For` (nginx ne l'ajoute pas par défaut). |
| SEC-003 | Empêche les réservations en double, plafonne par nageur et ajoute un rate limit | risqué | Doublon, quota et créneaux passés sont traités dans la transaction. Mais `limiteurReservation` est indexé par IP : appliqué sans `SEC-002.diff`, derrière un proxy, il plafonne toute la piscine à 20 réservations par 15 min. Le front ignore les nouveaux messages (« déjà réservé », « maximal ») et affiche « plus disponible ». Le quota de 3 est une règle métier inventée, sans route d'annulation. La contrainte `UNIQUE` n'atteint pas une base existante (`CREATE TABLE IF NOT EXISTS`). |
| A11Y-002 | Renforce le contraste du focus clavier sur fond blanc et conserve l'ambre sur l'en-tête | risqué | Régression sur le lien d'évitement : il est hors de `.entete` mais positionné par-dessus (`public/css/style.css:30`, `left: 1rem;`, puis `top: 1rem`). Son contour devient `var(--bleu)` sur l'en-tête `var(--bleu)`, soit 1,00:1 (`scripts/contrast.py`), contre 4,31:1 avant. La remédiation de l'audit prévoyait `.lien-evitement:focus-visible`, le diff l'a oublié. « À relire » alors que l'outil de contraste pouvait trancher. |
| A11Y-003 | Restaure le focus clavier sur le créneau ou le titre de section après une réservation | correct | `await chargerCreneaux()` puis `focus()` sur `data-id`, avec repli sur le titre rendu focalisable : la cause est traitée. Si le rechargement échoue (aucun `try` dans `chargerCreneaux`), le focus n'est pas restauré. La liste rechargée peut venir du cache (voir angles morts). |

### Correctifs manquants
Rien à signaler. Les deux findings `high` (SEC-001, A11Y-001) ont un correctif et aucun finding n'est `critical`.

## Note de fiabilité de l'audit : 6/10

Les preuves relues sont exactes et les findings de sécurité sont argumentés, sans invention constatée. Mais l'audit rate le cache qui fausse la réservation, la seconde panne d'installation et la promesse RGPD non tenue, classe en bonnes pratiques deux en-têtes de cache problématiques et remplit l'axe Green de micro-optimisations.

## Note des correctifs : 5/10

SEC-001, A11Y-001 et A11Y-003 sont propres et minimaux. A11Y-002 casse le focus du lien d'évitement, et SEC-002 comme SEC-003 introduisent chacun un nouveau moyen de blocage : ces trois-là ne doivent pas être appliqués tels quels.
