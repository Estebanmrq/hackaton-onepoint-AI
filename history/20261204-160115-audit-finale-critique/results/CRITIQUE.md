# Critique : `projets/audit-finale`

> Contre-expertise produite par l'agent `critic` sur l'audit du `2026-12-04T09:36:19.955Z`. Elle ne remplace pas REPORT.md : elle conteste ses choix et ceux du projet.

## Verdict

Ce projet est une maquette présentée comme une plateforme : on ne peut pas réserver, la racine du dépôt est la racine web et le navigateur envoie du code au serveur. Les dépendances sont figées sur des versions trouées, sans lockfile, sans test et sans filet d'erreur. Fermer les trois accès anonymes, puis empêcher qu'une seule requête fasse tomber le processus, passe avant tout le reste ; le correctif proposé pour `eval()` ouvre justement une telle porte.

## Partie 1 : choix techniques

### C1 : le produit annoncé n'existe pas

- **Le choix** : livrer des boutons, des liens et une table sans le code serveur derrière.
- **Preuve** : `public/js/carte.js:18`, `fetch("/api/reserver/" + id, { method: "POST" }).then(function () { location.reload(); });`. Aucune route `/api/reserver` dans `server.js` ni `routes/`. La table `reservations` (`db.js:10`) n'est jamais utilisée. `README.md:3-4` promet pourtant que « les conducteurs publient leurs trajets, les passagers » réservent.
- **Pourquoi c'est un mauvais choix** : la fonction centrale d'un covoiturage répond 404, et la page se recharge comme si tout allait bien. Aucune route ne publie de trajet ni ne crée de compte, et le lien `/compte` (`views/partials/entete.ejs:17`) n'a pas de route GET.
- **À la place** : écrire la route de réservation (session obligatoire, décrément atomique de `places`) et traiter les réponses non 2xx côté client, ou retirer le bouton et corriger le README.
- **Lien avec l'audit** : A11Y-012 propose de poster un formulaire vers `/api/reserver/` sans voir que la route n'existe pas. Le reste n'est couvert par aucun des trois axes.

### C2 : aucune gestion d'erreur autour d'un serveur à processus unique

- **Le choix** : des callbacks sqlite transformés en `async`, un appel réseau dedans, aucun `try/catch`, aucun gestionnaire d'erreurs, aucun superviseur.
- **Preuve** : `routes/trajets.js:19`, `db.all(sql, async function (err, lignes) {` puis `routes/trajets.js:26`, `trajet.position = await coordonnees(trajet.depart);`. `package.json:7`, `"start": "node server.js"`.
- **Pourquoi c'est un mauvais choix** : un géocodeur en panne ou une réponse sans `resultats` (`routes/trajets.js:12`) produit un rejet non géré. À partir de Node 15, le processus s'arrête par défaut.
- **À la place** : handlers `async` avec accès base promisifié, `try/catch` ou wrapper vers `next(err)`, middleware d'erreur final, redémarrage supervisé.
- **Lien avec l'audit** : SEC-002 mentionne l'absence de gestionnaire d'erreurs. Le plantage lui-même n'est qu'une ligne dans les notes de l'axe sécurité.

### C3 : la racine du projet sert de dossier web, de dossier de données et de coffre à secrets

- **Le choix** : un seul répertoire pour le code, la base, le `.env` et les fichiers publics.
- **Preuve** : `server.js:12`, `app.use(express.static(__dirname));` et `db.js:3`, `const db = new sqlite3.Database("./covoit.db");`
- **Pourquoi c'est un mauvais choix** : SEC-003 n'est qu'un symptôme. La base suit le répertoire de lancement, et tout fichier ajouté à la racine devient public sauf s'il commence par un point. Sans `.gitignore`, le `.env` part avec le reste (SEC-005).
- **À la place** : `public/` seul exposé, base dans un `data/` désigné par une variable d'environnement et un chemin absolu, `.gitignore` et `.env.example`.
- **Lien avec l'audit** : SEC-003, SEC-005.

### C4 : le client dicte la logique, le serveur obéit

- **Le choix** : le HTML envoie des expressions JavaScript comme valeurs de filtre, et l'URL désigne le compte à modifier.
- **Preuve** : `views/index.ejs:12`, `<option value="trajet.prix <= 3">3 € ou moins</option>` et `routes/compte.js:30`, `[req.body.prenom, req.body.telephone, req.params.id], function (err) {`
- **Pourquoi c'est un mauvais choix** : SEC-001 et SEC-006 sont la même décision : aucune frontière de confiance entre le navigateur et le serveur. Aucune entrée n'est validée en type, avec `extended: true` (`server.js:11`) qui fabrique des objets à la demande.
- **À la place** : des clés de filtre, l'identité prise dans la session, et une validation de type sur chaque champ de `req.query` et `req.body`.
- **Lien avec l'audit** : SEC-001, SEC-006, SEC-014.

### C5 : versions figées au numéro près, sans lockfile

- **Le choix** : sept dépendances épinglées à des versions anciennes, aucun `package-lock.json`.
- **Preuve** : `package.json:10`, `"axios": "0.27.2",` et `package.json:12`, `"ejs": "3.1.6",`
- **Pourquoi c'est un mauvais choix** : on cumule les deux défauts. Les paquets directs ne reçoivent aucun correctif, les transitives changent à chaque installation, et Trivy comme OSV-Scanner n'ont rien à lire.
- **À la place** : lockfile commité, `npm ci`, plages `^` et mise à jour automatisée.
- **Lien avec l'audit** : SEC-008, SEC-012, SEC-013, SEC-014, SEC-015.

### C6 : une configuration de poste de développement, sans autre mode

- **Le choix** : secret de repli en dur, cookie ouvert, sessions en mémoire, aucune distinction dev/prod.
- **Preuve** : `server.js:14`, `secret: process.env.SESSION_SECRET || "covo***",` et `server.js:17`, `cookie: { secure: false, httpOnly: false },`
- **Pourquoi c'est un mauvais choix** : l'application démarre sans configuration, avec un secret public, au lieu de refuser. « Projet pédagogique : ne pas déployer. » (`README.md:6`) n'est pas un contrôle.
- **À la place** : échec au démarrage si `SESSION_SECRET` manque, options de cookie sûres par défaut, store persistant.
- **Lien avec l'audit** : SEC-005, SEC-010, GREEN-012.

### C7 : deux cartes chargées, aucune utile

- **Le choix** : Leaflet depuis un CDN pour une carte en `display: none`, puis une iframe OpenStreetMap fixe, et un géocodage dont le résultat est jeté.
- **Preuve** : `public/js/carte.js:2`, `var carte = L.map("carte-fond").setView([48.1173, -1.6383], 15);` et `views/trajet.ejs:16`, `bbox=-1.66,48.10,-1.62,48.13`
- **Pourquoi c'est un mauvais choix** : trois mécanismes cartographiques, zéro information sur le trajet. En prime, `carte.js` mêle la carte, le polling et la réservation : si le CDN Leaflet tombe, la ligne 2 lève une erreur et le reste du script ne s'exécute plus.
- **À la place** : supprimer Leaflet et le géocodage, garder au plus une image statique avec un lien.
- **Lien avec l'audit** : GREEN-003, GREEN-005, GREEN-013.

## Partie 2 : contre-expertise de l'audit

Solide : SEC-001, SEC-002, SEC-003, SEC-004 et SEC-006 sont réels et se lisent directement dans le code. Les findings d'images (GREEN-001, GREEN-002) sont mesurés.

### Faux positifs probables
| ID | Pourquoi | Preuve |
|---|---|---|
| SEC-015 | Faux positif d'exploitabilité, que le finding reconnaît lui-même : la redirection reste sur un préfixe relatif fixe. À garder au plus en note de la mise à jour des dépendances. | `routes/trajets.js:47`, `res.redirect("/trajet/" + req.params.id);` |

### Gravités contestées
| ID | Gravité de l'audit | Gravité proposée | Argument |
|---|---|---|---|
| SEC-014 | medium | high | La baisse repose sur « pas les objets à toString piégé ». C'est faux à notre connaissance : `express.urlencoded({ extended: true })` (`server.js:11`) accepte `texte[toString]=x`, le déclencheur de CVE-2022-21227 (corrigée en 5.0.3, version installée 5.0.2). La route `routes/trajets.js:46` est anonyme : arrêt du processus probable. Bibliothèques absentes de la cible, rien n'a été exécuté. |
| SEC-008 | high | medium | L'audit écrit que « le vecteur publié n'est pas directement atteignable » : `routes/trajets.js:29` passe un objet construit à la main. axios, dans le même cas, descend à medium. |
| GREEN-008 | medium | low | Poids sur disque côté serveur, un seul appel, aucun octet envoyé au client, comme l'admet la preuve. GREEN-009, même situation, est classé low. |

### Angles morts
- **Un visiteur anonyme ou une panne du géocodeur arrête le serveur** : `routes/trajets.js:26`, `trajet.position = await coordonnees(trajet.depart);`. Rejet non géré dans un callback `async`. De même, une erreur levée par le filtre (`routes/trajets.js:23`) tue le processus. L'audit l'a vu puis écarté « faute de place », tout en gardant SEC-015 qu'il juge lui-même non exploitable. Sécurité, high.
- **La réservation appelle une route inexistante** : `public/js/carte.js:18`, `fetch("/api/reserver/" + id, { method: "POST" })`. La réponse n'est pas lue : l'échec est silencieux pour tous, lecteurs d'écran compris. Aucun des trois axes ne le signale. Qualité et a11y (message d'état), high.
- **La réinitialisation de mot de passe annonce un envoi qui n'a pas lieu** : `routes/compte.js:24`, `res.send("Si le compte existe, un lien a été envoyé.");`. Le handler écrit un jeton (`routes/compte.js:23`) et n'envoie rien. SEC-007 note l'absence de consommateur, pas le mensonge à l'utilisateur. Qualité, medium.
- **Erreurs d'écriture avalées sur les commentaires** : `routes/trajets.js:46`, `[req.params.id, req.body.auteur, req.body.texte], function () {`. Le callback ignore `err`, rien ne vérifie que le trajet existe, ni la taille ni la présence des champs, et le nom d'auteur est libre : usurpation et remplissage de la base. SEC-004 ne traite que l'échappement et la session. Sécurité, medium.
- **Scripts tiers sans contrôle d'intégrité** : `views/partials/entete.ejs:10`, `<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>`. Aucun `integrity`, sur la page qui porte le formulaire de connexion. Relégué en note. Sécurité, medium.

### Doublons entre axes
- SEC-010, GREEN-012 : même bloc `session()` (`server.js:13-18`), une seule correction.
- SEC-010, GREEN-010 : la ligne membre complète stockée en session (`routes/compte.js:16`) est comptée deux fois.
- GREEN-003, GREEN-009, SEC-012 : axios n'existe que pour le géocodage inutile. Le supprimer règle les trois.
- SEC-013, GREEN-008, A11Y-014 : moment pour un seul formatage (`routes/trajets.js:27`). Le remplacer par `Intl` règle les trois.

## Partie 3 : contre-expertise des correctifs

| ID | Correctif | Verdict | Argument |
|---|---|---|---|
| SEC-001 | remplace eval() par une liste blanche de filtres | risqué | La RCE disparaît, mais `if (Object.prototype.hasOwnProperty.call(FILTRES, req.query.filtre)) {` convertit en clé une valeur non typée. `GET /?filtre[toString]=x` donne un objet non convertible (le parseur de requête d'Express 4 l'autorise, à notre connaissance) : `TypeError` dans le callback `async`, hors de portée d'Express, donc arrêt du processus à partir de Node 15, même base vide. Il manque `typeof req.query.filtre === "string"`. La vérification Semgrep ne teste que la disparition d'`eval`. Lecture statique, non exécuté. |
| SEC-002 | paramètre la recherche SQL par ville | correct | `WHERE t.depart LIKE ?` avec `["%" + ville + "%"]` supprime l'injection. Les jokers `%` et `_` restent saisissables, sans gravité. Le diff dépend de SEC-001 (voir sous le tableau). |
| SEC-003 | limite les fichiers statiques au dossier public | correct | `app.use("/public", express.static(path.join(__dirname, "public")));` garde les URL des vues et ne sert plus la base ni le code. `covoit.db` reste en chemin relatif, hors du périmètre de ce correctif. |
| SEC-004 | échappe le texte des commentaires | correct | `<p><%= c.texte %></p>` traite la cause du XSS. La publication reste anonyme et les contenus déjà stockés s'afficheront en texte, ce qui est voulu. |
| A11Y-001 | ajoute des étiquettes aux champs de recherche | correct | Deux `label for` liés aux `id` `ville` et `filtre`. Le retrait du placeholder est acceptable. Rendu visuel non vérifié (aucune règle CSS pour `.recherche`). Le diff dépend de SEC-001. |
| GREEN-003 | supprime le géocodage inutile par trajet sur la page d'accueil | partiel | La boucle réseau et `coordonnees()` partent, et `position` n'est lu par aucune vue. Mais `"axios": "0.27.2"` reste dans `package.json` sans aucun import (SEC-012, GREEN-009 intacts), et les variables `GEOCODAGE_URL` et `GEOCODAGE_CLE` deviennent orphelines, la clé commitée restant à révoquer. |

**Livraison** : REPORT.md annonce `git apply ... <ID>.diff` finding par finding. C'est faux pour trois d'entre eux. `SEC-002.diff` et `GREEN-003.diff` portent en contexte le bloc `FILTRES` introduit par SEC-001, et `A11Y-001.diff` les `<option value="prix-max-3">` : ces lignes n'existent pas dans le code réel. Il faut appliquer SEC-001 d'abord, ou `all.patch`, donc embarquer le défaut de SEC-001. Constat tiré de la lecture des diffs, `git apply --check` n'ayant pas été autorisé.

### Correctifs manquants
- SEC-006 : remplacer `req.params.id` par `req.session.membre.id` en `routes/compte.js:30` ferme l'IDOR en une ligne.
- SEC-008 : une ligne de `package.json` (`"ejs": "3.1.10"`), sans nouvelle dépendance. La vérification par l'API OSV est prévue pour ce cas.
- A11Y-005 : supprimer la règle `outline: 0` de `public/css/style.css:73-77` rétablit le focus natif.

## Note de fiabilité de l'audit : 7/10

Les failles majeures sont justes, sourcées et correctement hiérarchisées en tête. L'audit rate la réservation inexistante, relègue en note un arrêt anonyme du serveur et sous-évalue SEC-014 sur un argument contestable.

## Note des correctifs : 6/10

Quatre correctifs sont propres et minimaux, mais celui de la faille la plus grave introduit un déni de service que la mention « vérifié » masque. Trois diffs ne s'appliquent pas seuls, contrairement à ce qu'annonce le rapport.
