# Critique : `projets/audit-05-piscine`

> Contre-expertise produite par l'agent `critic`. Elle ne remplace pas REPORT.md : elle conteste ses choix et ceux du projet.

## Verdict

L'équipe a soigné la vitrine (helmet, bcrypt, requêtes paramétrées, lien d'évitement) et n'a pas livré le produit : pas de page de connexion, rien qui crée un créneau, rien qui mette à jour l'affluence. La procédure du README ne peut pas aboutir telle qu'écrite et les tests n'importent pas une ligne de l'application. À faire en premier : rendre le parcours démarrable et complet, puis le tester, avant de polir des `db.prepare`.

## Partie 1 : choix techniques

### C1 : une « affluence en temps réel » que personne n'écrit

- **Le choix** : exposer et interroger chaque minute l'affluence et les créneaux sans aucun composant qui les alimente.
- **Preuve** : `scripts/initialiser.js:9`, `INSERT OR IGNORE INTO affluence (id, presents, capacite) VALUES (1, 0, 180);`. Aucun `UPDATE affluence` ni `INSERT INTO creneaux` dans la cible (grep). `public/index.html:48` recopie la capacité en dur : `<progress id="jauge-affluence" max="180" value="0" aria-labelledby="titre-affluence"></progress>`
- **Pourquoi c'est un mauvais choix** : avec ce seul dépôt, le site affiche toujours 0 nageur et une liste de créneaux vide. Une source externe écrivant dans la base est possible, mais rien ne la documente.
- **À la place** : livrer l'alimentation (route d'administration protégée, import des créneaux, script de comptage) ou la documenter, et prendre `capacite` depuis l'API pour `max`.
- **Lien avec l'audit** : aucun. GREEN-001 optimise le polling d'une valeur que rien ne modifie.

### C2 : une authentification sans porte d'entrée

- **Le choix** : protéger la réservation par un JWT sans livrer la page qui l'obtient, ni aucune inscription.
- **Preuve** : `public/js/app.js:42`, `window.location.href = "connexion.html?retour=" + encodeURIComponent("#creneaux");`. `connexion.html` n'existe pas et aucun `sessionStorage.setItem` n'est présent (grep).
- **Pourquoi c'est un mauvais choix** : depuis l'interface, personne ne peut réserver. Le clic sur « Réserver » mène à une 404.
- **À la place** : livrer la page de connexion et le provisionnement des comptes avant tout le reste.
- **Lien avec l'audit** : l'audit le relègue dans les notes a11y et green, sans aucun finding. C'est le défaut le plus visible du projet.

### C3 : un démarrage documenté qui n'a manifestement pas été rejoué

- **Le choix** : un README en quatre commandes, jamais confronté à un clone vierge.
- **Preuve** : `README.md:11`, `npm ci` (pas de lockfile). `src/db.js:3`, `const db = new Database(process.env.DB_PATH || "./data/piscine.db");` (aucun dossier `data/`, aucun `mkdir`). `README.md:12`, `node scripts/initialiser.js`, sans `--env-file`, alors que `package.json:11` dit `"start": "node --env-file=.env src/server.js",`
- **Pourquoi c'est un mauvais choix** : `npm ci` échoue ; `better-sqlite3` refuse d'ouvrir une base dont le dossier n'existe pas ; et si `DB_PATH` est personnalisé, l'initialisation crée une autre base que celle du serveur. Constat statique, non exécuté.
- **À la place** : commiter le lockfile, créer le dossier dans `db.js` (`fs.mkdirSync`), ajouter un script `init` avec `--env-file=.env`, rejouer le README en CI.
- **Lien avec l'audit** : SEC-005 ne voit que le premier des trois.

### C4 : des tests et un lint décoratifs

- **Le choix** : déclarer `test` et `lint` sans les brancher sur le code.
- **Preuve** : `tests/creneaux.test.js:7`, `const page = Math.max(0, parseInt("-3", 10) || 0);` (copie de la logique, aucun `require` de `src/`). `package.json:13`, `"lint": "eslint src public/js"`, avec ESLint 9.17.0 et aucun `eslint.config.*`. Aucune CI dans la cible.
- **Pourquoi c'est un mauvais choix** : les tests restent verts si toute l'application est supprimée, et `npm run lint` ne peut pas fonctionner sans fichier de configuration.
- **À la place** : exporter `app` sans `listen`, tester les routes sur une base en mémoire, ajouter `eslint.config.js` et une CI.
- **Lien avec l'audit** : aucun : non couvert par les trois axes.

### C5 : un schéma sans aucune règle métier

- **Le choix** : des tables sans clés étrangères, sans unicité, sans index, créées par un script sans migration, avec des dates en `TEXT` au format non défini.
- **Preuve** : `scripts/initialiser.js:7`, `CREATE TABLE IF NOT EXISTS reservations (id INTEGER PRIMARY KEY, creneau_id INTEGER, nageur_id INTEGER);`
- **Pourquoi c'est un mauvais choix** : l'intégrité repose entièrement sur une route. Il n'existe ni annulation ni consultation de ses réservations, et `CREATE TABLE IF NOT EXISTS` n'ajoutera jamais une contrainte à une base existante.
- **À la place** : `NOT NULL`, `REFERENCES`, `UNIQUE(creneau_id, nageur_id)`, format de date fixé, migrations versionnées (`PRAGMA user_version`).
- **Lien avec l'audit** : SEC-003 et GREEN-002 en sont des symptômes.

### C6 : un CORS fait main, à moitié

- **Le choix** : réécrire CORS en sept lignes qui ne posent que `Access-Control-Allow-Origin` et `Vary`.
- **Preuve** : `src/server.js:23`, `res.set("Access-Control-Allow-Origin", origine);`. Aucun `Access-Control-Allow-Headers` dans la cible (grep).
- **Pourquoi c'est un mauvais choix** : la prévolée d'un appel avec `Authorization` ou un corps JSON échoue, donc une origine autorisée ne peut ni se connecter ni réserver. De plus, `Vary: Origin` n'est posé qu'en cas de correspondance alors que les GET sont en `Cache-Control: public`.
- **À la place** : supprimer le bloc si le front est servi par la même origine ; sinon traiter `OPTIONS` avec les en-têtes autorisés et toujours émettre `Vary: Origin`.
- **Lien avec l'audit** : SEC écarte à raison le signal Semgrep (pas de faille), sans voir que le mécanisme est incomplet.

### C7 : un déploiement supposé mais jamais écrit

- **Le choix** : écouter sur `127.0.0.1`, ce qui suppose un proxy en production, sans le configurer ni le documenter.
- **Preuve** : `src/server.js:39`, `app.listen(port, "127.0.0.1", function () {`. `README.md:5`, `Projet pédagogique : ne pas déployer.`
- **Pourquoi c'est un mauvais choix** : TLS, `trust proxy` et journalisation restent implicites ; la seule observabilité est `console.error`. Le README interdit le déploiement alors que les mentions légales annoncent des « serveurs municipaux » (`public/mentions.html:12`).
- **À la place** : décrire la cible de déploiement et rendre `trust proxy` et l'adresse d'écoute configurables.
- **Lien avec l'audit** : SEC-002 en découle.

## Partie 2 : contre-expertise de l'audit

### Faux positifs probables
| ID | Pourquoi | Preuve |
|---|---|---|
| SEC-008 | Pas un contournement exploitable : l'attaquant ne choisit pas la chaîne interpolée, l'effet est une 500. La « pollution de prototype ailleurs » est hypothétique. Bug de robustesse réel, titre de sécurité gonflé. | `src/routes/creneaux.js:10`, `const colonne = TRI[req.query.tri] \|\| "debut";` |
| GREEN-005 | Constat vrai, finding sans objet : c'est le moteur de base de données, et la remédiation dit de le garder tant que Node 20 est supporté, ce que `engines` impose. Les 94 % excluent les dépendances transitives. | `package.json:17`, `"better-sqlite3": "11.7.0",` |
| GREEN-004 | Micro-optimisation côté client (40 instanciations par rendu) sans impact environnemental démontré. Relève de la revue de code. | `public/js/app.js:4`, `return new Intl.DateTimeFormat("fr-FR", ...` |

SEC-004 n'est pas rejeté, mais la correspondance entre le hash et le mot de passe commenté n'est pas vérifiée (l'audit le dit). La phrase de SEC-003 « l'attaque ne demande aucun compte légitime » en fait pourtant un fait acquis : à retirer ou à conditionner.

### Gravités contestées
| ID | Gravité de l'audit | Gravité proposée | Argument |
|---|---|---|---|
| A11Y-001 | high | medium | Le critère 1.1.1 est bien violé, mais l'adresse, les lignes et le nom de l'arrêt figurent en texte juste au-dessus (`public/index.html:67`). Seule la position relative est perdue. La remédiation invente en outre une « entrée » absente du SVG. |
| SEC-008 | low | info | Voir ci-dessus. |
| SEC-002 | medium, `likely` | medium, `possible` | Aucun proxy n'est dans le dépôt ; CLAUDE.md §2 réserve `possible` à ce qui dépend du déploiement, ce que la preuve reconnaît elle-même. |

SEC-001, A11Y-002, A11Y-003 et SEC-003 tiennent.

### Angles morts
- **La liste reste périmée après une réservation** : `src/routes/creneaux.js:16`, `res.set("Cache-Control", "public, max-age=60");`. `public/js/app.js:52` rappelle la même URL, que le navigateur sert depuis son cache pendant 60 s : le nombre de places ne bouge pas, l'utilisateur peut recliquer et réserver deux fois (aggrave SEC-003). Les notes green présentent ce cache comme une bonne pratique, et GREEN-002 affirme à tort que chaque réservation déclenche un parcours de table. Axe sécurité et fonctionnel, medium.
- **Toute erreur devient « créneau plus disponible » ou casse en silence** : `public/js/app.js:51`, `reponse.ok ? "Créneau réservé." : "Ce créneau n'est plus disponible.";`. Un jeton expiré (401) ou une 500 donnent le même message, sans reconnexion. `chargerCreneaux` n'a ni `try` ni test de `reponse.ok` (`public/js/app.js:22`, `const creneaux = await reponse.json();`) : aucune annonce en cas d'échec. Une 500 sur l'affluence afficherait « undefined nageurs ». Axe a11y (messages d'état), medium.
- **Créneaux au-delà du vingtième inaccessibles** : `public/js/app.js:21`, `const reponse = await fetch(API + "?tri=" + encodeURIComponent(tri));`. Le serveur pagine par 20 (`src/routes/creneaux.js:7`), le client n'envoie jamais `page` et n'offre aucune navigation. Les notes green saluent la pagination sans voir qu'elle tronque le service. Fonctionnel, medium.
- **Promesse RGPD sans aucun code** : `public/mentions.html:13`, `elle est supprimée après un an d'inactivité.`. La table `nageurs` n'a aucune date d'activité (`scripts/initialiser.js:5`) et aucune suppression n'existe (grep `DELETE`). Une purge externe n'est pas exclue, mais rien ne la montre. Conformité, medium, à vérifier.
- **Cache de 7 jours sur des fichiers non versionnés, HTML compris** : `src/server.js:29`, `app.use(express.static(path.join(__dirname, "../public"), { maxAge: "7d" }));`. Les correctifs proposés par cet audit (A11Y-001, A11Y-002, A11Y-003) pourraient rester invisibles une semaine chez les visiteurs revenants. L'audit compte ce réglage comme un point positif. Exploitation, low.

### Doublons entre axes
Rien à signaler.

## Note de fiabilité de l'audit : 6/10

Les preuves relues sont exactes et les écarts Semgrep (CSRF, CORS) sont justifiés. Mais l'audit examine les lignes une à une et rate le comportement de bout en bout : parcours de réservation impraticable relégué en note, liste périmée par le cache, erreurs mal restituées, tandis que des micro-optimisations occupent des findings.
