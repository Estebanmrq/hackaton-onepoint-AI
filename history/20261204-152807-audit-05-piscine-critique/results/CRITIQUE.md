# Critique : `projets/audit-05-piscine`

> Contre-expertise produite par l'agent `critic` sur l'audit du `2026-12-04T14:28:07Z`. Elle ne remplace pas REPORT.md : elle conteste ses choix et ceux du projet.

## Verdict

L'équipe a soigné la vitrine (helmet, bcrypt, requêtes préparées, lien d'évitement) et n'a pas livré le produit : pas de page de connexion, rien qui crée un créneau, rien qui mette à jour l'affluence. La procédure du README ne peut pas aboutir telle qu'écrite et les tests n'importent pas une ligne de l'application. À faire en premier : rendre le parcours démarrable et complet, puis le tester.

## Partie 1 : choix techniques

### C1 : une affluence et des créneaux que personne n'alimente

- **Le choix** : exposer l'affluence et les créneaux, et interroger la première chaque minute, sans aucun composant qui les écrit.
- **Preuve** : `scripts/initialiser.js:9`, `INSERT OR IGNORE INTO affluence (id, presents, capacite) VALUES (1, 0, 180);`. La cible ne contient ni `UPDATE affluence` ni `INSERT INTO creneaux`. `public/index.html:48` recopie la capacité en dur : `max="180"`.
- **Pourquoi c'est un mauvais choix** : avec ce seul dépôt, le site affiche 0 nageur et une liste vide. Une source externe écrivant dans la base reste possible, mais rien ne la documente.
- **À la place** : livrer l'alimentation (import des créneaux, comptage, route d'administration protégée) ou la documenter.
- **Lien avec l'audit** : aucun. GREEN-001 optimise le polling d'une valeur que rien dans le dépôt ne modifie.

### C2 : une authentification sans porte d'entrée

- **Le choix** : protéger la réservation par un JWT sans livrer la page qui l'obtient, ni aucune inscription.
- **Preuve** : `public/js/app.js:42`, `window.location.href = "connexion.html?retour=" + encodeURIComponent("#creneaux");`. `connexion.html` n'existe pas et aucun code n'écrit `jeton` dans `sessionStorage`.
- **Pourquoi c'est un mauvais choix** : depuis l'interface, personne ne peut réserver. Le clic sur « Réserver » mène à une 404.
- **À la place** : livrer la page de connexion et un provisionnement des comptes.
- **Lien avec l'audit** : relégué dans les notes des trois axes, sans aucun finding. C'est le défaut le plus visible du projet.

### C3 : un démarrage documenté qui ne tient pas sur un clone vierge

- **Le choix** : un README en quatre commandes, jamais confronté au dépôt tel qu'il est.
- **Preuve** : `README.md:11`, `npm ci` (aucun lockfile). `src/db.js:3`, `const db = new Database(process.env.DB_PATH || "./data/piscine.db");` (aucun dossier `data/`, aucun `mkdir`). `README.md:12`, `node scripts/initialiser.js`, sans `--env-file`, alors que `package.json:11` utilise `node --env-file=.env src/server.js`.
- **Pourquoi c'est un mauvais choix** : `npm ci` échoue, `better-sqlite3` n'ouvre pas une base dont le dossier manque, et un `DB_PATH` personnalisé fait initialiser une autre base que celle du serveur. Constat statique, non exécuté.
- **À la place** : commiter le lockfile, créer le dossier dans `db.js`, ajouter un script `init` avec `--env-file=.env`, rejouer le README en CI.
- **Lien avec l'audit** : SEC-009 ne voit que le premier des trois.

### C4 : des tests et un lint décoratifs

- **Le choix** : déclarer `test` et `lint` sans les brancher réellement.
- **Preuve** : `tests/creneaux.test.js:7`, `const page = Math.max(0, parseInt("-3", 10) || 0);` (copie de la logique, aucun `require` de `src/`). `package.json:13`, `"lint": "eslint src public/js"`, avec ESLint 9.17.0 et aucun `eslint.config.*`. Aucune CI dans la cible.
- **Pourquoi c'est un mauvais choix** : les tests resteraient verts si toute l'application disparaissait, et le lint ne peut pas démarrer sans fichier de configuration. Aucun correctif proposé n'a donc de filet.
- **À la place** : exporter `app` sans `listen`, tester les routes sur une base en mémoire, ajouter `eslint.config.js` et une CI.
- **Lien avec l'audit** : aucun : non couvert par les trois axes.

### C5 : un schéma sans règle métier ni migration

- **Le choix** : des tables sans clés étrangères, sans unicité des réservations, avec des dates en `TEXT` au format non défini, créées par `CREATE TABLE IF NOT EXISTS`.
- **Preuve** : `scripts/initialiser.js:7`, `CREATE TABLE IF NOT EXISTS reservations (id INTEGER PRIMARY KEY, creneau_id INTEGER, nageur_id INTEGER);`
- **Pourquoi c'est un mauvais choix** : l'intégrité repose sur une seule route, et aucune contrainte ajoutée plus tard n'atteindra une base existante. La comparaison `debut >= datetime('now')` n'est juste que si `debut` suit exactement le format de SQLite, ce que rien n'impose.
- **À la place** : `NOT NULL`, `REFERENCES`, `UNIQUE`, format de date fixé, migrations versionnées (`PRAGMA user_version`).
- **Lien avec l'audit** : SEC-002 et GREEN-002 en sont des symptômes.

### C6 : un CORS fait main, à moitié

- **Le choix** : réécrire CORS avec les seuls `Access-Control-Allow-Origin` et `Vary`.
- **Preuve** : `src/server.js:23`, `res.set("Access-Control-Allow-Origin", origine);`. Aucun `Access-Control-Allow-Headers` dans la cible.
- **Pourquoi c'est un mauvais choix** : la prévolée d'un appel avec `Authorization` ou un corps JSON échoue, donc une origine autorisée ne peut ni se connecter ni réserver. `Vary: Origin` n'est posé qu'en cas de correspondance, alors que des GET sont en `Cache-Control: public`.
- **À la place** : supprimer le bloc si le front est servi par la même origine ; sinon traiter `OPTIONS` et toujours émettre `Vary: Origin`.
- **Lien avec l'audit** : l'audit écarte à raison le signal Semgrep (pas de faille), sans voir que le mécanisme est incomplet.

### C7 : un déploiement supposé mais jamais écrit

- **Le choix** : écouter sur `127.0.0.1`, ce qui suppose un proxy, sans le configurer ni le documenter.
- **Preuve** : `src/server.js:39`, `app.listen(port, "127.0.0.1", function () {`. `README.md:5`, `Projet pédagogique : ne pas déployer.` alors que `public/mentions.html:12` annonce `Hébergement : serveurs municipaux.`
- **Pourquoi c'est un mauvais choix** : TLS, `trust proxy` et journalisation restent implicites ; la seule trace d'erreur est `console.error`.
- **À la place** : décrire la cible de déploiement, rendre `trust proxy` et l'adresse d'écoute configurables.
- **Lien avec l'audit** : SEC-006 en découle.

## Partie 2 : contre-expertise de l'audit

### Faux positifs probables
| ID | Pourquoi | Preuve |
|---|---|---|
| A11Y-006 | `<progress>` expose nativement sa valeur, le paragraphe voisin la donne en texte, et `max` vaut la capacité initialisée. L'écart n'existe que si la capacité change : bug de robustesse, pas une violation de 4.1.2. | `public/js/app.js:11`, `presents + " nageurs sur " + capacite + " places";` |
| A11Y-007 | L'arrêt est nommé en texte dans le plan et les routes se devinent sans porter d'information propre. Une non-conformité à 1.4.11 est très discutable. | `public/img/plan.svg:1`, `Arrêt Piscine (21, 64)` |
| GREEN-005 | `better-sqlite3` est le moteur de base de données, pas un « usage restreint ». `node:sqlite` demande Node 22.5 alors que le projet accepte Node 20. | `package.json:8`, `"node": ">=20"` |
| GREEN-006 | Ce n'est pas un finding : « Aucune action ». Il gonfle le total et enterre un vrai défaut (pagination) dans sa remédiation. | `src/server.js:18`, `app.use(compression());` |

GREEN-003 et GREEN-004 sont exacts mais relèvent de la micro-optimisation, sans effet mesurable.

### Gravités contestées
| ID | Gravité de l'audit | Gravité proposée | Argument |
|---|---|---|---|
| SEC-002 | high | medium | Il faut un compte, et le dépôt n'offre ni inscription ni page de connexion. L'abus est réel, mais limité aux comptes provisionnés. |
| SEC-003 | medium, `likely` | medium, `possible` | Semgrep signale un hash, pas un mot de passe connu. La correspondance entre le hash et le commentaire de `scripts/initialiser.js:1` n'a pas été vérifiée. |
| SEC-005 | medium | low | L'audit ne trouve aucune XSS, donc aucun vecteur de vol du jeton n'est montré. `sessionStorage` est vidé à la fermeture de l'onglet. La durée de 30 jours reste à réduire. |
| SEC-008 | low | info | La chaîne interpolée n'est pas choisie par l'attaquant, l'effet est une 500. Bug de robustesse. |

SEC-001, SEC-004, A11Y-001, A11Y-003 et A11Y-005 tiennent à la relecture.

Traçabilité : le tableau « Couverture et méthode » affiche Trivy et Semgrep en « ok », alors que les notes de l'axe sécurité disent qu'ils n'ont pas été relancés et que leurs sorties viennent d'un scan précédent.

### Angles morts
- **La liste reste périmée après une réservation** : `src/routes/creneaux.js:16`, `res.set("Cache-Control", "public, max-age=60");`. `public/js/app.js:52` rappelle la même URL, que le navigateur peut servir depuis son cache pendant 60 s : le nombre de places ne bouge pas et l'utilisateur reclique. L'audit compte ce cache comme une bonne pratique (GREEN-006). Fonctionnel et sécurité (aggrave SEC-002), medium.
- **Tout échec devient « créneau plus disponible »** : `public/js/app.js:51`, `reponse.ok ? "Créneau réservé." : "Ce créneau n'est plus disponible.";`. Un jeton expiré (401) ou une erreur 500 donnent le même message, et le jeton périmé n'est jamais retiré. A11Y-004 traite l'emplacement du message, pas son contenu faux. Axe a11y (identification des erreurs), medium.
- **Créneaux au-delà du vingtième inaccessibles** : `public/js/app.js:21`, `const reponse = await fetch(API + "?tri=" + encodeURIComponent(tri));`. Le serveur pagine par 20, le client n'envoie jamais `page` et n'offre aucune navigation. Vu mais enfoui dans la remédiation de GREEN-006. Fonctionnel, medium.
- **Promesse RGPD sans aucun code** : `public/mentions.html:13`, `elle est supprimée après un an d'inactivité.`. La table `nageurs` n'a aucune date d'activité (`scripts/initialiser.js:5`) et le dépôt ne contient aucune suppression. Une purge externe n'est pas exclue. Conformité, medium, à vérifier.
- **Cache de 7 jours sur des fichiers non versionnés, HTML compris** : `src/server.js:29`, `app.use(express.static(path.join(__dirname, "../public"), { maxAge: "7d" }));`. Les correctifs A11Y-001 et A11Y-002 pourraient rester invisibles une semaine chez les visiteurs revenants. Exploitation, low.

### Doublons entre axes
Rien à signaler.

## Partie 3 : contre-expertise des correctifs

| ID | Correctif | Verdict | Argument |
|---|---|---|---|
| SEC-001 | Met à jour compression vers 1.8.2 pour corriger GHSA-vc2v-76pw-4v95 | correct | Une ligne, vérifiée par l'API OSV. Aucun lockfile n'est généré (SEC-009) et rien n'a été exécuté. |
| SEC-002 | Ajoute unicité, plafond par nageur, filtre futur et rate limit sur les réservations | risqué | Le limiteur ajouté compte par IP sans `trust proxy` : derrière le proxy que suppose SEC-006, 20 réservations par 15 min seraient partagées par tous les nageurs. Le `UNIQUE` n'atteint pas une base existante (`CREATE TABLE IF NOT EXISTS`), le plafond de 3 s'applique sans route d'annulation, et `public/js/app.js:51` affiche « plus disponible » pour doublon, quota et 429. |
| SEC-003 | Supprime le compte de démonstration à mot de passe connu du script d'initialisation | risqué | Le diff retire le seul code qui crée un compte : sur une base neuve, plus personne ne peut se connecter, et aucun substitut n'est fourni, contrairement à la remédiation. Sur une base déjà initialisée, le compte de démonstration reste présent. |
| SEC-004 | Exécute bcrypt.compare sur un hash factice pour éviter l'énumération par temps de réponse | correct | Hash factice de 60 caractères au coût 12, et `!nageur` interdit toute connexion par ce chemin. Local et minimal ; le temps de réponse n'a pas été mesuré. |
| A11Y-001 | Renforce le contraste du focus clavier sur fond blanc et conserve l'ambre sur l'en-tête | correct | `var(--bleu)` donne 8.66:1 sur blanc et l'ambre 4.31:1 sur l'en-tête, selon les ratios de l'audit. Le lien d'évitement, hors `.entete`, prend bien le bleu. |
| A11Y-002 | Ajoute une alternative textuelle descriptive au plan d'accès | correct | La position en diagonale correspond au SVG. Réserve : le texte parle de « l'entrée de la piscine », que le plan ne représente pas. |

La mention « non vérifié (à relire) » des cinq correctifs sans contrôle automatique est honnête.

### Correctifs manquants
Rien à signaler. Les deux findings `high` ont un correctif, et l'audit ne compte aucun `critical`.

## Note de fiabilité de l'audit : 6/10

Les extraits relus sont exacts et les rejets Semgrep (CSRF, CORS) sont justifiés. Mais l'audit examine les lignes une à une et rate le comportement de bout en bout (parcours impraticable, liste périmée, erreurs mal restituées), tandis que des micro-optimisations et un constat « Aucune action » occupent des findings.

## Note des correctifs : 6/10

Quatre correctifs sont courts et justes. Les deux qui touchent la réservation et les comptes peuvent bloquer des utilisateurs légitimes et ne devraient pas être appliqués tels quels.
