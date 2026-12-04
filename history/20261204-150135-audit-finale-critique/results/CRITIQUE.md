# Critique : `projets/audit-finale`

> Contre-expertise produite par l'agent `critic`. Elle ne remplace pas REPORT.md : elle conteste ses choix et ceux du projet.

## Verdict

Une maquette présentée comme une plateforme : le bouton Réserver appelle une route qui n'existe pas, et la page d'accueil dépend d'un géocodage dont la moindre erreur peut arrêter le processus. L'équipe a fait confiance au client (code JavaScript dans un paramètre d'URL, racine du projet publiée) et n'a posé ni gestion d'erreurs, ni lockfile, ni test. À changer d'abord : supprimer l'`eval()` et l'exposition de la racine, puis retirer le géocodage du rendu de la page d'accueil.

## Partie 1 : choix techniques

### C1 : un fournisseur tiers tient l'interrupteur du serveur

- **Le choix** : callbacks `async` dans Express 4, appel HTTP externe pendant le rendu, aucun `try/catch`, aucun middleware d'erreur.
- **Preuve** : `routes/trajets.js:19`, `db.all(sql, async function (err, lignes) {` ; `routes/trajets.js:26`, `trajet.position = await coordonnees(trajet.depart);` ; `.env:4`, `GEOCODAGE_URL=https://api.geocodage.example/v1/search`
- **Pourquoi c'est un mauvais choix** : un rejet dans ce callback n'est capté par personne, et Node 15 ou plus arrête alors le processus par défaut. Dès qu'un trajet est listé, un géocodage en échec suffit ; le domaine `.example` configuré est réservé et ne se résout pas (déduction statique, rien n'a été exécuté).
- **À la place** : supprimer l'appel (`position` n'est pas affiché). Sinon, `try/catch` avec `next(err)`, délai d'expiration et géocodage à l'écriture.
- **Lien avec l'audit** : GREEN-003 n'y voit qu'un gaspillage réseau. La disponibilité n'est couverte par aucun des trois axes.

### C2 : le produit annoncé n'est pas là

- **Le choix** : livrer l'interface de fonctionnalités qui n'ont pas de serveur.
- **Preuve** : `public/js/carte.js:18`, `fetch("/api/reserver/" + id, { method: "POST" }).then(function () { location.reload(); });` ; `views/partials/entete.ejs:17`, `<a href="/compte"><i class="fa-solid fa-user"></i></a>` ; `routes/compte.js:24`, `res.send("Si le compte existe, un lien a été envoyé.");` ; `README.md:3`, `Plateforme de covoiturage du campus de Beaulieu : les conducteurs publient leurs trajets, les passagers`
- **Pourquoi c'est un mauvais choix** : aucune route `/api/reserver`, `GET /compte`, de publication de trajet ou d'envoi de courriel n'existe dans `server.js` et `routes/`. La page se recharge après un 404 comme si la réservation avait réussi, et le message de réinitialisation est faux.
- **À la place** : implémenter la réservation (authentifiée, décrément atomique des places) ou retirer le bouton et les liens ; vérifier `r.ok` côté client.
- **Lien avec l'audit** : A11Y-006 recommande de transformer en `<button>` un contrôle qui ne fait rien. SEC-011 note l'absence de consommation du jeton, sans plus.

### C3 : le navigateur envoie du code, le serveur obéit

- **Le choix** : le contrat de l'API de recherche est une expression JavaScript écrite dans le HTML.
- **Preuve** : `views/index.ejs:12`, `<option value="trajet.prix <= 3">3 € ou moins</option>`
- **Pourquoi c'est un mauvais choix** : SEC-001 n'est pas un `eval()` oublié, c'est le format d'échange choisi. Le filtrage se fait en plus en mémoire, après avoir chargé toutes les lignes.
- **À la place** : paramètres typés (`prixMax`, `placesMin`), validés puis passés en paramètres SQL.
- **Lien avec l'audit** : SEC-001, SEC-002, GREEN-008

### C4 : le dossier du projet est le site web

- **Le choix** : code, `package.json`, base SQLite et dépendances vivent dans la racine publiée.
- **Preuve** : `server.js:12`, `app.use(express.static(__dirname));` ; `db.js:3`, `const db = new sqlite3.Database("./covoit.db");`
- **Pourquoi c'est un mauvais choix** : tout fichier non caché ajouté au projet devient public. Le chemin de la base dépend en plus du répertoire de lancement : démarré d'ailleurs, le serveur crée une base vide.
- **À la place** : publier uniquement `public/` sous `/public`, et mettre la base dans un dossier de données configuré par chemin absolu.
- **Lien avec l'audit** : SEC-003, GREEN-007

### C5 : versions figées à la main, rien de reproductible

- **Le choix** : versions exactes et anciennes, pas de lockfile, pas de champ `engines`.
- **Preuve** : `package.json:10`, `"axios": "0.27.2",` ; `package.json:6`, `"scripts": {`
- **Pourquoi c'est un mauvais choix** : les dépendances directes ne bougent jamais, les transitives changent à chaque installation. OSV-Scanner n'a rien pu analyser, et la version de Node (qui conditionne `fetch` natif et le comportement de C1) est inconnue.
- **À la place** : commiter `package-lock.json`, installer avec `npm ci`, déclarer `engines.node`, automatiser les mises à jour.
- **Lien avec l'audit** : SEC-007, SEC-008, SEC-014, SEC-015, GREEN-009, GREEN-010

### C6 : aucun filet

- **Le choix** : le seul script est le démarrage ; aucun test, aucune CI ni journalisation d'erreurs dans la cible.
- **Preuve** : `package.json:7`, `"start": "node server.js"`
- **Pourquoi c'est un mauvais choix** : un bouton qui appelle une route absente (C2) aurait été vu par un seul test de parcours. En cas d'arrêt (C1), rien n'est prévu pour diagnostiquer.
- **À la place** : tests HTTP sur les routes, CI avec `npm ci`, tests et audit des dépendances, middleware d'erreur journalisé.
- **Lien avec l'audit** : aucun : non couvert par les trois axes

### C7 : une sécurité par valeurs de repli

- **Le choix** : `.env` commité, secret recopié dans le code, session configurée au plus permissif, stockage en mémoire par défaut.
- **Preuve** : `server.js:14`, `secret: process.env.SESSION_SECRET || "covo***",` ; `server.js:17`, `cookie: { secure: false, httpOnly: false },`
- **Pourquoi c'est un mauvais choix** : l'application démarre sans protester avec un secret public. Faute d'option `store`, les sessions restent dans le `MemoryStore`, perdu au redémarrage et non prévu pour la production ; `saveUninitialized: true` l'alimente à chaque visiteur.
- **À la place** : refuser de démarrer sans secret, utiliser un store persistant, `saveUninitialized: false`.
- **Lien avec l'audit** : SEC-005, SEC-010, GREEN-012

## Partie 2 : contre-expertise de l'audit

### Faux positifs probables
| ID | Pourquoi | Preuve |
|---|---|---|
| SEC-012 (confiance seulement) | Le défaut est réel à la lecture, mais le `confirmed` repose sur une règle Semgrep générique qui constate l'absence de `csurf` sur la ligne de création de l'application. L'exploitation dépend du comportement `SameSite` du navigateur, que le finding ne discute pas : `likely` suffit. | `server.js:8`, `const app = express();` |

Aucun autre faux positif franc relevé. En revanche, la remédiation de A11Y-009 est fausse : `<%= erreur %>` afficherait `true`, car `routes/compte.js:15` passe `erreur: true`. Il faut écrire un message explicite. Elle vise aussi une « erreur de recherche » alors qu'il s'agit d'un échec de connexion.

### Gravités contestées
| ID | Gravité de l'audit | Gravité proposée | Argument |
|---|---|---|---|
| SEC-008 | high | low | Les deux `res.render` passent des objets construits côté serveur, sans `req.query` ni `req.body` comme options. L'audit reconnaît lui-même que l'exploitation n'est pas démontrée. La mise à jour reste à faire. |
| SEC-014 | medium | low | URL de géocodage fixée par l'environnement ; les scénarios avancés supposent une pollution de prototype ou un proxy non démontrés. Vingt-quatre CVE ne font pas une exploitabilité. |
| SEC-015 | medium | low | `trajet.date` vient de la base, aucune route ne l'écrit et aucune locale n'est choisie par l'utilisateur. |
| A11Y-010 | medium | low | Un saut de `h1` à `h3` gêne la navigation mais n'est pas à lui seul un échec WCAG net. |
| GREEN-003 | high | high, à reclasser en priorité 1 | La gravité tient, le diagnostic non : le même appel peut arrêter le serveur (C1). |

SEC-001, SEC-002, SEC-003 et SEC-006 tiennent à la relecture. Une réserve sur le résumé exécutif : l'exécution par SEC-001 exige au moins un trajet en base, or aucune route ni aucun script de la cible n'en crée. Le finding le dit, le résumé non.

### Angles morts
- **Arrêt du serveur par une requête anonyme** : `routes/trajets.js:23`, `liste = lignes.filter(function (trajet) { return eval(req.query.filtre); });`. Une expression invalide dans `filtre` lève une exception dans un callback `async` non protégé, donc un rejet non géré qui arrête Node 15 ou plus, dès qu'un trajet est listé. Une erreur de géocodage a le même effet (`routes/trajets.js:26`). Sécurité (disponibilité), high.
- **Réservation inexistante** : `public/js/carte.js:18`, `fetch("/api/reserver/" + id, { method: "POST" }).then(function () { location.reload(); });`. Aucune route ne répond et l'échec est silencieux ; l'utilisateur n'a aucun message d'état. Fonctionnel et accessibilité, high.
- **Commentaires anonymes avec auteur libre** : `routes/trajets.js:46`, `[req.params.id, req.body.auteur, req.body.texte], function () {`. Sans authentification, limite de taille ni de débit, n'importe qui peut signer du nom d'un autre et remplir la base. Corriger SEC-004 n'y change rien. Sécurité, medium.
- **Session non régénérée et ligne membre entière en session** : `routes/compte.js:16`, `req.session.membre = membre;`. Fixation de session possible, et le hash du mot de passe ainsi que le jeton de réinitialisation sont copiés en session. L'audit l'a vu et l'a enterré dans les notes. Sécurité, medium.
- **Même titre sur toutes les pages** : `views/partials/entete.ejs:6`, `<title>Covoit'Campus</title>`. La page trajet n'est pas identifiable (WCAG 2.4.2, niveau A). Accessibilité, medium.

### Doublons entre axes
- SEC-010, GREEN-012 : même configuration de `express-session` (`server.js:13-18`), un seul correctif.
- SEC-003, GREEN-007 : même ligne `express.static(__dirname)` ; défauts distincts, mais la remédiation est commune.
- SEC-015, GREEN-009 : la dépendance `moment` ; la retirer solde les deux.
- SEC-014, GREEN-010, GREEN-003 : le géocodage par `axios` ; supprimer l'appel et le paquet solde les trois.

## Note de fiabilité de l'audit : 6/10

Les failles de code majeures sont justes, prouvées et bien remédiées, et les doutes sur les dépendances sont honnêtement signalés. Mais l'audit a manqué l'arrêt possible du serveur et la réservation inexistante, surcote des CVE non atteignables et propose pour A11Y-009 un correctif qui afficherait `true`.
