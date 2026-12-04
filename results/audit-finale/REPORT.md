# Rapport d'audit : `projets/audit-finale`

| | |
|---|---|
| Cible | `projets/audit-finale` (git@github.com:Estebanmrq/hackaton-onepoint-AI.git @ 288db92) |
| Scan | 2026-12-04T09:36:19.955Z |
| Agent / modèle | Claude Opus 5.5 |
| Rapport généré | 2026-12-04T14:59:30Z |
| Findings retenus | **42** |

## Résumé exécutif

**Risque global : critique.** N'importe quel visiteur, sans compte, peut exécuter du code sur le serveur (SEC-001), lire la table des membres, mots de passe compris, via une injection SQL (SEC-002) et télécharger la base SQLite et le code source servis comme fichiers statiques (SEC-003). L'audit retient 42 problèmes : 3 critical, 14 high, 17 medium et 8 low.

**Les 3 actions prioritaires :**
1. Fermer les trois accès sans authentification : supprimer l'`eval()` (SEC-001), passer la recherche en requête paramétrée (SEC-002) et ne servir que `public/` (SEC-003).
2. Révoquer la clé d'API et le secret de session commités dans `.env` (SEC-005), échapper les commentaires (SEC-004, XSS stocké) et mettre à jour ejs 3.1.6 (SEC-008).
3. Alléger la page d'accueil : remplacer l'image de 3,3 Mo et les avatars de 1 Mo (GREEN-001, GREEN-002), supprimer le polling toutes les 2 s (GREEN-004) et les appels de géocodage en boucle (GREEN-003).

**État par axe :**
- **Sécurité** : 15 findings (3 critical, 5 high, 6 medium, 1 low). S'y ajoutent un IDOR sur les profils (SEC-006), des mots de passe en SHA-1 sans sel (SEC-007) et 5 dépendances vulnérables trouvées par l'API OSV.
- **Accessibilité** : 14 findings (5 high, 7 medium, 2 low). Les champs de recherche n'ont pas d'étiquette (A11Y-001), la navigation est faite d'icônes seules (A11Y-002), des informations passent uniquement par la couleur (A11Y-003, A11Y-004) et le focus clavier est supprimé (A11Y-005).
- **Green IT** : 13 findings (4 high, 4 medium, 5 low). L'essentiel du poids vient des images, du polling et de bibliothèques chargées sur toutes les pages pour un usage minime (moment, Leaflet, Font Awesome, axios).

**Limites :** il n'y a pas de lockfile, donc Trivy et OSV-Scanner ne voient pas les dépendances. Les versions du `package.json` ont été vérifiées via l'API OSV. L'analyse est statique : le site n'a pas été lancé. Aucun finding n'a été rejeté par la validation.

_Résumé rédigé à partir de ce rapport après l'interruption du run, juste avant l'étape « résumé » de `/audit`._

## Compteurs par axe et par gravité

| Axe | 🔴 critical | 🟠 high | 🟡 medium | 🔵 low | ⚪ info | Total |
|---|---:|---:|---:|---:|---:|---:|
| Sécurité | 3 | 5 | 6 | 1 | 0 | **15** |
| Accessibilité | 0 | 5 | 7 | 2 | 0 | **14** |
| Green IT | 0 | 4 | 4 | 5 | 0 | **13** |
| **Total** | **3** | **14** | **17** | **8** | **0** | **42** |

Échelle du sujet : 🔴 critical = **critique** · 🟠 high et 🟡 medium = **majeure** · 🔵 low et ⚪ info = **mineure**.

## Top 10 (tous axes confondus)

| # | Gravité | Axe | ID | Problème | Emplacement | Source | Confiance |
|---:|---|---|---|---|---|---|---|
| 1 | 🔴 critical | Sécurité | [SEC-001](#sec-001) | Exécution de code à distance sans authentification : eval() sur req.query.filtre | `routes/trajets.js:23` | semgrep | confirmed |
| 2 | 🔴 critical | Sécurité | [SEC-002](#sec-002) | Injection SQL sans authentification dans la recherche de trajets (paramètre ville concaténé) | `routes/trajets.js:18` | llm | likely |
| 3 | 🔴 critical | Sécurité | [SEC-003](#sec-003) | express.static(__dirname) sert la racine du projet : base SQLite et code source téléchargeables | `server.js:12` | llm | likely |
| 4 | 🟠 high | Sécurité | [SEC-004](#sec-004) | XSS stocké : commentaires rendus sans échappement (<%- c.texte %>) et publiables sans compte | `views/trajet.ejs:22` | semgrep | confirmed |
| 5 | 🟠 high | Sécurité | [SEC-008](#sec-008) | ejs 3.1.6 vulnérable à l'injection de gabarit (CVE-2022-29078) et à la pollution de prototype | `package.json:12` | osv-api | confirmed |
| 6 | 🟠 high | Green IT | [GREEN-001](#green-001) | Image d'accroche campus.png de 3,3 Mo en PNG affichée sur la page d'accueil | `public/img/campus.png` | scan.sh | confirmed |
| 7 | 🟠 high | Sécurité | [SEC-005](#sec-005) | Secrets réels versionnés dans .env : clé d'API de géocodage live et secret de session | `.env:3` | llm | likely |
| 8 | 🟠 high | Sécurité | [SEC-006](#sec-006) | IDOR : un membre connecté peut modifier le prénom et le téléphone de n'importe quel autre membre | `routes/compte.js:30` | llm | likely |
| 9 | 🟠 high | Sécurité | [SEC-007](#sec-007) | Mots de passe hachés en SHA-1 sans sel et jeton de réinitialisation tiré de Math.random() | `routes/compte.js:8` | llm | likely |
| 10 | 🟠 high | Accessibilité | [A11Y-001](#a11y-001) | Formulaire de recherche de trajets : 2 champs sans étiquette (placeholder seul) | `views/index.ejs:9` | llm | likely |

## Correctifs proposés

**6 correctifs proposés** : 2 vérifiés par un outil, 0 toujours signalés, 4 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-finale`, branche `fix/audit-finale`, un commit par finding). **Le code de `projets/audit-finale` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-finale results/audit-finale/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | critical | remplace eval() par une liste blanche de filtres (`698fc64`) | ✅ vérifié : Semgrep ne signale plus javascript.browser.security.eval-detected.eval-detected,javascript.lang.security.audit.code-string-concat.code-string-concat sur routes/trajets.js | `routes/trajets.js` (+7/−2), `views/index.ejs` (+2/−2) | [SEC-001.diff](fixes/SEC-001.diff) |
| SEC-002 | critical | paramètre la recherche SQL par ville (`9b78f2d`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `routes/trajets.js` (+2/−2) | [SEC-002.diff](fixes/SEC-002.diff) |
| SEC-003 | critical | limite les fichiers statiques au dossier public (`cce9354`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `server.js` (+2/−1) | [SEC-003.diff](fixes/SEC-003.diff) |
| SEC-004 | high | échappe le texte des commentaires (`93dbd01`) | ✅ vérifié : Semgrep ne signale plus javascript.express.security.audit.xss.ejs.explicit-unescape.template-explicit-unescape sur views/trajet.ejs | `views/trajet.ejs` (+1/−1) | [SEC-004.diff](fixes/SEC-004.diff) |
| A11Y-001 | high | ajoute des étiquettes aux champs de recherche (`6abdaba`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `views/index.ejs` (+4/−2) | [A11Y-001.diff](fixes/A11Y-001.diff) |
| GREEN-003 | high | supprime le géocodage inutile par trajet sur la page d'accueil (`082000e`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `routes/trajets.js` (+0/−9) | [GREEN-003.diff](fixes/GREEN-003.diff) |

Détail et diffs : [`fixes/FIXES.md`](fixes/FIXES.md).

## Détail par axe

### Sécurité (15 findings)

> Outils : Trivy 0.76.2 (ok, 0 résultat : aucun lockfile et aucun secret au format reconnu par ses règles) ; Semgrep 1.186.0 (10 résultats sur 14 fichiers, 0 erreur ; extra.lines indisponible, tout le code a été relu) ; OSV-Scanner non exécuté faute de lockfile (statut no-manifest, pas de raw/audit-finale/osv.json) ; API OSV sur package.json (5 paquets vulnérables, tous en version exacte ; dotenv 16.0.0 et express-session 1.17.0 sans vulnérabilité remontée). Périmètre lu en entier : server.js, db.js, routes/trajets.js, routes/compte.js, views/*.ejs, views/partials/*.ejs, public/js/carte.js, package.json, .env, README.md. Les 6 règles Semgrep express-cookie-settings sont regroupées en SEC-010 ; aucun résultat Semgrep écarté comme faux positif. Limites : sans lockfile, les dépendances transitives (body-parser, qs, path-to-regexp, send…) ne sont pas analysées ; version de Node, NODE_ENV, HTTPS et répertoire de lancement inconnus ; le statut git de .env n'a pas pu être vérifié par commande (pas de .gitignore dans la cible, le fichier est présent dans le dépôt audité). Non retenus faute de place (15 max) : rejet de promesse non géré dans GET / (axios appelé en boucle sans try/catch, routes/trajets.js:19-26) qui peut arrêter le processus et épuiser le quota de l'API de géocodage ; scripts et CSS CDN sans attribut integrity (views/partials/entete.ejs:7-10) ; absence d'en-têtes de sécurité (pas de helmet ni de CSP). Le README indique « Projet pédagogique : ne pas déployer » : les gravités sont évaluées comme si l'application était exposée.

<a id="sec-001"></a>

#### 🔴 SEC-001 : Exécution de code à distance sans authentification : eval() sur req.query.filtre

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | confirmed | semgrep | `routes/trajets.js:23` |

**Preuve**

```text
Semgrep eval-detected et code-string-concat (routes/trajets.js:23) :
22:    if (req.query.filtre) {
23:      liste = lignes.filter(function (trajet) { return eval(req.query.filtre); });
La route GET / est publique (aucun contrôle de session). Le <select> de views/index.ejs:12-13 envoie déjà du code JS (value="trajet.prix <= 3"), mais le paramètre est libre : GET /?filtre=require('child_process').execSync('id') exécute une commande sur le serveur (eval direct, qui a accès au require du module). Le code s'exécute dès qu'un trajet est retourné, ou sur une ligne fabriquée via l'injection SQL SEC-002.
```

**Remédiation** : Supprimer eval. Utiliser une liste blanche de filtres côté serveur : const FILTRES = { "prix-max-3": t => t.prix <= 3, "places-min-2": t => t.places >= 2 }; const f = FILTRES[req.query.filtre]; if (f) liste = lignes.filter(f); puis remplacer les value des <option> par ces clés.

**Références** : CWE-95, CWE-94, OWASP A03:2021

**Correctif proposé** : remplace eval() par une liste blanche de filtres · [diff](fixes/SEC-001.diff) · ✅ vérifié

<a id="sec-002"></a>

#### 🔴 SEC-002 : Injection SQL sans authentification dans la recherche de trajets (paramètre ville concaténé)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `routes/trajets.js:18` |

**Preuve**

```text
16:  const ville = req.query.ville || "";
17:  const sql = "SELECT t.*, m.prenom, m.telephone, m.email, m.avatar FROM trajets t JOIN membres m ON m.id = t.conducteur_id " +
18:    "WHERE t.depart LIKE '%" + ville + "%' ORDER BY t.date";
19:  db.all(sql, async function (err, lignes) {
La route GET / est publique. Un UNION SELECT sur 11 colonnes lit toute la table membres (email, telephone, mot_de_passe, jeton_reinit) et l'affiche via views/index.ejs:27-28. Les erreurs SQL partent dans next(err) (ligne 20) : sans gestionnaire d'erreurs, Express renvoie la pile d'appel hors NODE_ENV=production, ce qui facilite l'injection par erreur. Semgrep (règles sans login) ne l'a pas détectée.
```

**Remédiation** : Utiliser une requête paramétrée : db.all("SELECT ... WHERE t.depart LIKE ? ORDER BY t.date", ["%" + ville + "%"], callback). Ajouter un gestionnaire d'erreurs final qui journalise côté serveur et renvoie un message générique au client.

**Références** : CWE-89, CWE-209, OWASP A03:2021

**Correctif proposé** : paramètre la recherche SQL par ville · [diff](fixes/SEC-002.diff) · ⚪ non vérifié (à relire)

<a id="sec-003"></a>

#### 🔴 SEC-003 : express.static(__dirname) sert la racine du projet : base SQLite et code source téléchargeables

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `server.js:12` |

**Preuve**

```text
server.js:12  app.use(express.static(__dirname));
db.js:3  const db = new sqlite3.Database("./covoit.db");
Le dossier servi est la racine du projet (les vues chargent d'ailleurs /public/css/style.css). Avec npm start, le répertoire courant est la racine : la base est créée à côté de server.js, et GET /covoit.db télécharge sans authentification toute la base (membres : email, telephone, mot_de_passe SHA-1, jeton_reinit). /server.js, /db.js, /routes/compte.js et /package.json sont aussi servis. /.env reste en principe bloqué, car serve-static ignore par défaut les fichiers commençant par un point, mais le secret de session de repli est lisible dans /server.js (ligne 14).
```

**Remédiation** : Ne servir que le dossier public : app.use("/public", express.static(path.join(__dirname, "public"))); (les URL /public/... des vues restent valides). Déplacer covoit.db hors de toute arborescence servie (ex. data/covoit.db, chemin construit avec path.join).

**Références** : CWE-552, CWE-538, OWASP A05:2021

**Correctif proposé** : limite les fichiers statiques au dossier public · [diff](fixes/SEC-003.diff) · ⚪ non vérifié (à relire)

<a id="sec-004"></a>

#### 🟠 SEC-004 : XSS stocké : commentaires rendus sans échappement (<%- c.texte %>) et publiables sans compte

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | semgrep | `views/trajet.ejs:22` |

**Preuve**

```text
Semgrep template-explicit-unescape (views/trajet.ejs:22) :
22:      <p><%- c.texte %></p>
Origine de la donnée : routes/trajets.js:44-46, route POST sans contrôle de session :
router.post("/trajet/:id/commentaire", function (req, res) {
  db.run("INSERT INTO commentaires (trajet_id, auteur, texte) VALUES (?, ?, ?)",
    [req.params.id, req.body.auteur, req.body.texte], function () {
Un visiteur anonyme injecte un script qui s'exécute chez chaque lecteur du trajet. Comme le cookie de session est en httpOnly: false (SEC-010), document.cookie suffit pour voler la session.
```

**Remédiation** : Remplacer par <%= c.texte %> (échappement EJS). Si un formatage est voulu, assainir côté serveur avec une liste blanche (sanitize-html ou DOMPurify) avant le stockage. Exiger une session pour commenter et ajouter une Content-Security-Policy.

**Références** : CWE-79, OWASP A03:2021

**Correctif proposé** : échappe le texte des commentaires · [diff](fixes/SEC-004.diff) · ✅ vérifié

<a id="sec-008"></a>

#### 🟠 SEC-008 : ejs 3.1.6 vulnérable à l'injection de gabarit (CVE-2022-29078) et à la pollution de prototype

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | osv-api | `package.json:12` |

**Preuve**

```text
package.json:12  "ejs": "3.1.6" (version exacte ; sans lockfile, Trivy et OSV-Scanner ne voient rien).
API OSV, 2 vulnérabilités : GHSA-phwq-j96m-2c2q / CVE-2022-29078 (CRITICAL, corrigée en 3.1.7), injection de gabarit menant à une RCE via settings[view options][outputFunctionName] ; GHSA-ghr5-ch3p-vcr6 / CVE-2024-33883 (MODERATE, corrigée en 3.1.10).
Usage : moteur de vues (server.js:10  app.set("view engine", "ejs");) et routes/trajets.js:29  res.render("index", { trajets: liste, ville }); Les options de rendu ne reprennent pas req.query tel quel : le vecteur publié n'est pas directement atteignable. Gravité baissée d'un cran (critical → high).
```

**Remédiation** : Passer à ejs 3.1.10 ou plus ("ejs": "^3.1.10") et committer le package-lock.json.

**Références** : CVE-2022-29078, GHSA-phwq-j96m-2c2q, CVE-2024-33883, GHSA-ghr5-ch3p-vcr6, OWASP A06:2021

<a id="sec-005"></a>

#### 🟠 SEC-005 : Secrets réels versionnés dans .env : clé d'API de géocodage live et secret de session

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `.env:3` |

**Preuve**

```text
.env:2  SESSION_SECRET=covo***
.env:3  GEOCODAGE_CLE=gk_l***  (préfixe « live », 40 caractères à forte entropie : ce n'est pas un placeholder)
server.js:14  secret: process.env.SESSION_SECRET || "covo***",  (même valeur en dur comme repli, lisible via /server.js, cf. SEC-003)
La cible n'a pas de .gitignore et .env est présent dans le dépôt audité. Trivy ne l'a pas signalé, car ce format de clé est inconnu de ses règles.
```

**Remédiation** : Révoquer et régénérer la clé de géocodage chez le fournisseur ; changer SESSION_SECRET (valeur aléatoire d'au moins 32 octets, ex. crypto.randomBytes(32).toString("hex")). Purger .env de l'historique git (git filter-repo), ajouter .env au .gitignore et fournir un .env.example. Supprimer le repli en dur : arrêter le démarrage si SESSION_SECRET est absent.

**Références** : CWE-798, CWE-540, OWASP A07:2021

<a id="sec-006"></a>

#### 🟠 SEC-006 : IDOR : un membre connecté peut modifier le prénom et le téléphone de n'importe quel autre membre

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `routes/compte.js:30` |

**Preuve**

```text
27: router.post("/:id/profil", function (req, res, next) {
28:   if (!req.session.membre) return res.redirect("/");
29:   db.run("UPDATE membres SET prenom = ?, telephone = ? WHERE id = ?",
30:     [req.body.prenom, req.body.telephone, req.params.id], function (err) {
Le code vérifie seulement qu'une session existe ; l'id vient de l'URL et n'est jamais comparé à req.session.membre.id. POST /compte/2/profil remplace donc le téléphone d'un conducteur, ce qui détourne les contacts de covoiturage. La route n'a pas non plus de jeton CSRF (SEC-011).
```

**Remédiation** : Prendre l'identité dans la session : db.run("UPDATE membres SET prenom = ?, telephone = ? WHERE id = ?", [req.body.prenom, req.body.telephone, req.session.membre.id], ...) et retirer :id de la route (POST /compte/profil). À défaut, renvoyer 403 si Number(req.params.id) !== req.session.membre.id.

**Références** : CWE-639, CWE-862, OWASP A01:2021

<a id="sec-007"></a>

#### 🟠 SEC-007 : Mots de passe hachés en SHA-1 sans sel et jeton de réinitialisation tiré de Math.random()

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `routes/compte.js:8` |

**Preuve**

```text
7: function hacher(mdp) {
8:   return crypto.createHash("sha1").update(mdp).digest("hex");
22:   const jeton = Math.random().toString(36).slice(2, 10);
SHA-1 est rapide et utilisé sans sel : les empreintes récupérées via SEC-002 ou SEC-003 se cassent avec des tables précalculées ou sur GPU. Le jeton de réinitialisation (8 caractères en base 36) vient d'un générateur non cryptographique et n'expire jamais ; aucune route qui le consomme n'est visible dans le dépôt. La connexion (ligne 11) n'a pas de limitation de tentatives.
```

**Remédiation** : Hacher les mots de passe avec bcrypt (coût ≥ 12) ou argon2id (paquet argon2), et migrer chaque compte à sa prochaine connexion. Générer le jeton avec crypto.randomBytes(32).toString("hex"), n'en stocker qu'un hash, avec une expiration courte (≤ 1 h) et un usage unique. Ajouter express-rate-limit sur /compte/connexion et /compte/mot-de-passe-oublie.

**Références** : CWE-916, CWE-759, CWE-338, CWE-307, OWASP A02:2021

<a id="sec-010"></a>

#### 🟡 SEC-010 : Cookie de session lisible en JavaScript et non sécurisé (httpOnly: false, secure: false), sans régénération à la connexion

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | semgrep | `server.js:17` |

**Preuve**

```text
Semgrep express-cookie-settings, 6 règles regroupées (no-httponly, no-secure, default-name, no-expires, no-domain, no-path), server.js:13 :
13: app.use(session({
14:   secret: process.env.SESSION_SECRET || "covo***",
15:   resave: true,
16:   saveUninitialized: true,
17:   cookie: { secure: false, httpOnly: false },
httpOnly est désactivé explicitement : le XSS stocké (SEC-004) peut voler le cookie connect.sid (nom par défaut, sans maxAge). À la lecture du code : routes/compte.js:16  req.session.membre = membre; sans req.session.regenerate() (fixation de session), et la ligne complète du membre (mot_de_passe, jeton_reinit) est stockée en session puis passée à toutes les vues via res.locals.membre (server.js:21).
```

**Remédiation** : Configurer cookie: { httpOnly: true, secure: true, sameSite: "lax", maxAge: 2 * 60 * 60 * 1000 }, name: "covoit.sid", resave: false, saveUninitialized: false, et app.set("trust proxy", 1) derrière un proxy HTTPS. À la connexion, appeler req.session.regenerate() puis ne stocker que { id, prenom }.

**Références** : CWE-1004, CWE-614, CWE-384, OWASP A07:2021

<a id="sec-011"></a>

#### 🟡 SEC-011 : Aucune protection CSRF sur les formulaires POST (connexion, profil, commentaires)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | semgrep | `server.js:8` |

**Preuve**

```text
Semgrep express-check-csurf-middleware-usage (server.js:8) :
8: const app = express();
Aucun middleware CSRF dans package.json ni dans server.js. Routes POST concernées : /compte/connexion, /compte/mot-de-passe-oublie, /compte/:id/profil (routes/compte.js:11, 21, 27) et /trajet/:id/commentaire (routes/trajets.js:44). Les formulaires (views/index.ejs:36, views/trajet.ejs:26) n'ont pas de jeton. Le cookie ne fixe pas sameSite (server.js:17) : seule la valeur Lax par défaut des navigateurs récents limite l'attaque.
```

**Remédiation** : Ajouter un jeton anti-CSRF (csrf-sync ou csrf-csrf ; csurf est abandonné), l'injecter dans chaque formulaire, et fixer cookie.sameSite à "lax" ou "strict".

**Références** : CWE-352, OWASP A01:2021

<a id="sec-012"></a>

#### 🟡 SEC-012 : axios 0.27.2 : 24 vulnérabilités connues (SSRF, fuite d'identifiants, pollution de prototype)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:10` |

**Preuve**

```text
package.json:10  "axios": "0.27.2" (version exacte, pas de lockfile).
API OSV : 24 vulnérabilités (10 HIGH, 13 MODERATE, 1 LOW), dont GHSA-jr5f-v2jv-69x6 / CVE-2025-27152 (SSRF et fuite d'identifiants via URL absolue), GHSA-3g43-6gmg-66jw / CVE-2026-44495 et GHSA-pf86-5x62-jrwf / CVE-2026-42033 (gadgets de pollution de prototype), GHSA-43fc-jf86-j433 / CVE-2026-25639 (DoS via __proto__ dans mergeConfig).
Usage : routes/trajets.js:9  const { data } = await axios.get(process.env.GEOCODAGE_URL, { L'URL est fixée par l'environnement, sans proxy ni baseURL, et seul le paramètre q dépend de données en base. La plupart des CVE exigent une URL contrôlée, un proxy ou une pollution de prototype préalable. Gravité baissée d'un cran (high → medium).
```

**Remédiation** : Passer à axios 1.20.0 ou plus (0.34.0 minimum si l'on reste en 0.x) et committer le package-lock.json.

**Références** : CVE-2025-27152, GHSA-jr5f-v2jv-69x6, CVE-2026-44495, CVE-2026-42033, CVE-2026-25639, OWASP A06:2021

<a id="sec-013"></a>

#### 🟡 SEC-013 : moment 2.29.3 vulnérable au ReDoS (CVE-2022-31129) et à une traversée de chemin par locale

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:15` |

**Preuve**

```text
package.json:15  "moment": "2.29.3" (version exacte).
API OSV : GHSA-wc69-rhjr-hc9g / CVE-2022-31129 (HIGH, ReDoS dans l'analyse RFC 2822, corrigée en 2.29.4) ; GHSA-4p3w-j4w9-5jqw / CVE-2026-17495 (MODERATE, traversée de chemin via un nom de locale non chaîne, corrigée en 2.31.0).
Usage : routes/trajets.js:27  trajet.dateLisible = moment(trajet.date).format("dddd D MMMM [à] HH[h]mm"); La chaîne vient de la base, pas directement de la requête : un attaquant ne la contrôle que via l'injection SQL SEC-002. moment.locale() n'est jamais appelé. Gravité baissée d'un cran (high → medium).
```

**Remédiation** : Passer à moment 2.31.0 ou plus, ou migrer vers Intl.DateTimeFormat ou date-fns (moment est en mode maintenance).

**Références** : CVE-2022-31129, GHSA-wc69-rhjr-hc9g, CVE-2026-17495, GHSA-4p3w-j4w9-5jqw, OWASP A06:2021

<a id="sec-014"></a>

#### 🟡 SEC-014 : sqlite3 5.0.2 : exécution de code et déni de service via les paramètres liés

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:16` |

**Preuve**

```text
package.json:16  "sqlite3": "5.0.2" (version exacte).
API OSV : GHSA-jqv5-7xpx-qj74 / CVE-2022-43441 (HIGH, exécution de code par coercition d'objet dans les liaisons, corrigée en 5.1.5) ; GHSA-9qrh-qjmc-5w2p / CVE-2022-21227 (HIGH, DoS sur paramètre lié invalide, corrigée en 5.0.3).
Usage : toutes les requêtes lient des entrées utilisateur, ex. routes/compte.js:12  db.get("SELECT * FROM membres WHERE email = ? AND mot_de_passe = ?", [req.body.email, hacher(req.body.mdp)], express.urlencoded({ extended: true }) (server.js:11) peut produire des objets et des tableaux, mais pas les objets à toString piégé ni les Function des déclencheurs publiés. Gravité baissée d'un cran (high → medium).
```

**Remédiation** : Passer à sqlite3 5.1.5 ou plus (dernière 5.x) et committer le package-lock.json ; vérifier typeof valeur === "string" sur les champs de req.body avant de les lier.

**Références** : CVE-2022-43441, GHSA-jqv5-7xpx-qj74, CVE-2022-21227, GHSA-9qrh-qjmc-5w2p, OWASP A06:2021

<a id="sec-009"></a>

#### 🟡 SEC-009 : Téléphone des conducteurs affiché aux visiteurs non connectés sur la page d'accueil

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/index.ejs:28` |

**Preuve**

```text
views/index.ejs:28  <p class="details"><%= t.dateLisible %> · <%= t.prix %> € · <%= t.prenom %> · <%= t.telephone %></p>
routes/trajets.js:17  const sql = "SELECT t.*, m.prenom, m.telephone, m.email, m.avatar FROM trajets t JOIN membres m ON m.id = t.conducteur_id " +
La route GET / ne vérifie aucune session : n'importe qui, robot compris, peut collecter les numéros de téléphone de tous les conducteurs. L'email est aussi chargé, sans être utilisé dans la vue.
```

**Remédiation** : Retirer m.telephone et m.email de la requête publique et n'afficher le téléphone qu'aux passagers ayant réservé le trajet, après vérification de la session (minimisation des données, RGPD).

**Références** : CWE-359, CWE-200, OWASP A01:2021

<a id="sec-015"></a>

#### 🔵 SEC-015 : express 4.17.1 : redirection ouverte (CVE-2024-29041) et XSS via res.redirect (CVE-2024-43796)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | confirmed | osv-api | `package.json:13` |

**Preuve**

```text
package.json:13  "express": "4.17.1" (version exacte).
API OSV : GHSA-rv95-896h-c2vc / CVE-2024-29041 (MODERATE, corrigée en 4.19.2) ; GHSA-qw6h-vgh9-j6wx / CVE-2024-43796 (LOW, corrigée en 4.20.0).
Usage : routes/trajets.js:47  res.redirect("/trajet/" + req.params.id); L'entrée utilisateur atteint res.redirect, mais derrière un préfixe relatif fixe : pas de redirection vers un autre domaine. Gravité baissée d'un cran (medium → low). Sans lockfile, les dépendances transitives d'express (body-parser, qs, path-to-regexp, send…) n'ont pas été analysées.
```

**Remédiation** : Passer à express 4.20.0 ou plus (idéalement la dernière 4.x ou la 5.x), ce qui met aussi à jour ses dépendances transitives, et committer le package-lock.json.

**Références** : CVE-2024-29041, GHSA-rv95-896h-c2vc, CVE-2024-43796, GHSA-qw6h-vgh9-j6wx, OWASP A06:2021


### Accessibilité (14 findings)

> 4/4 fichiers d'interface lus (views/index.ejs, views/trajet.ejs, views/partials/entete.ejs, views/partials/pied.ejs), plus public/css/style.css (seule feuille de style locale), public/js/carte.js et routes/*.js pour reconstituer les pages rendues (entete + page + pied). Contrastes calculés avec scripts/contrast.py. Limites : analyse statique sans rendu ni lecteur d'écran ; CSS externes (Leaflet, Font Awesome via CDN) non analysées ; contenu des images avatars et de l'iframe OpenStreetMap non vérifiable ; la page /compte liée depuis la navigation n'a pas de vue GET dans le dépôt (seules des routes POST existent), elle n'a donc pas pu être auditée.

<a id="a11y-001"></a>

#### 🟠 A11Y-001 : Formulaire de recherche de trajets : 2 champs sans étiquette (placeholder seul)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `views/index.ejs:9` |

**Preuve**

```text
views/index.ejs:9
    <input type="text" name="ville" value="<%= ville %>" placeholder="Ville de départ">
views/index.ejs:10
    <select name="filtre">
Aucun <label>, aria-label ni aria-labelledby dans le formulaire .recherche (lignes 8-16) ; le placeholder disparaît à la saisie et le <select> n'a aucun nom accessible.
```

**Remédiation** : Associer une étiquette visible à chaque champ :
<label for="ville">Ville de départ</label>
<input type="text" id="ville" name="ville" value="<%= ville %>">
<label for="filtre">Filtrer les trajets</label>
<select id="filtre" name="filtre">…</select>

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 3.3.2 Étiquettes ou instructions (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 11.1

**Correctif proposé** : ajoute des étiquettes aux champs de recherche · [diff](fixes/A11Y-001.diff) · ⚪ non vérifié (à relire)

<a id="a11y-002"></a>

#### 🟠 A11Y-002 : Navigation principale : liens composés d'une seule icône Font Awesome, sans intitulé

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `views/partials/entete.ejs:16` |

**Preuve**

```text
views/partials/entete.ejs:15-18 (inclus sur toutes les pages)
    <nav>
      <a href="/"><i class="fa-solid fa-car"></i></a>
      <a href="/compte"><i class="fa-solid fa-user"></i></a>
    </nav>
Les icônes sont des pseudo-éléments CSS sans texte : les deux liens n'ont aucun nom accessible (le lien « Mon compte » n'est accessible que par cette icône).
```

**Remédiation** : Donner un intitulé à chaque lien et masquer l'icône aux technologies d'assistance :
<nav aria-label="Navigation principale">
  <a href="/"><i class="fa-solid fa-car" aria-hidden="true"></i><span class="sr-only">Trajets</span></a>
  <a href="/compte"><i class="fa-solid fa-user" aria-hidden="true"></i><span class="sr-only">Mon compte</span></a>
</nav>
(ou aria-label="Mon compte" sur le <a>, avec une classe .sr-only de masquage visuel).

**Références** : WCAG 2.2 — 2.4.4 Fonction du lien (selon le contexte) (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 6.2

<a id="a11y-003"></a>

#### 🟠 A11Y-003 : Échec de connexion signalé uniquement par une barre rouge vide de 4 px, sans texte

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `views/index.ejs:19` |

**Preuve**

```text
views/index.ejs:18-20
  <% if (typeof erreur !== "undefined" && erreur) { %>
    <p class="message-erreur"></p>
  <% } %>
public/css/style.css:79-82
.message-erreur {
  height: 4px;
  background: #e53935;
}
routes/compte.js:15 : if (!membre) return res.status(401).render("index", { trajets: [], ville: "", erreur: true });
Le paragraphe d'erreur est vide : rien n'est restitué au lecteur d'écran et l'information repose sur la seule couleur.
```

**Remédiation** : Afficher un message textuel, annoncé et relié aux champs :
<p class="message-erreur" id="erreur-connexion" role="alert">E-mail ou mot de passe incorrect.</p>
<input type="email" id="email" name="email" autocomplete="email" aria-invalid="true" aria-describedby="erreur-connexion">
Côté CSS, supprimer height: 4px et utiliser un texte de couleur contrastée (≥ 4.5:1) plutôt qu'un simple fond rouge. Placer le message à proximité du formulaire de connexion.

**Références** : WCAG 2.2 — 3.3.1 Identification des erreurs (A), WCAG 2.2 — 1.4.1 Utilisation de la couleur (A), WCAG 2.2 — 4.1.3 Messages d'état (AA), RGAA 4.1 — 11.10, RGAA 4.1 — 3.1, RGAA 4.1 — 7.5

<a id="a11y-004"></a>

#### 🟠 A11Y-004 : Places disponibles indiquées uniquement par des pastilles vertes/rouges vides, sans texte

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `views/trajet.ejs:10` |

**Preuve**

```text
views/trajet.ejs:7-12
  <p>Places :</p>
  <div class="places" id="places" data-trajet="<%= trajet.id %>">
    <% for (let i = 0; i < 4; i++) { %>
      <span class="<%= i < trajet.places ? 'place libre' : 'place prise' %>"></span>
    <% } %>
  </div>
public/css/style.css:57-63 : .place.libre { background: #4caf50; } / .place.prise { background: #e53935; }
public/js/carte.js:12 (mise à jour toutes les 2 s, sans annonce) : points.forEach(function (p, i) { p.className = i < d.places ? "place libre" : "place prise"; });
scripts/contrast.py : #4caf50 sur #e53935 = 1.52:1 (vert/rouge indiscernables pour un daltonien) ; #4caf50 sur #ffffff = 2.78:1 (< 3:1 pour un composant graphique).
```

**Remédiation** : Donner le nombre de places en texte, mis à jour dans une zone live, et masquer les pastilles décoratives :
<p>Places libres : <span id="places-texte" aria-live="polite"><%= trajet.places %> sur 4</span></p>
<div class="places" id="places" data-trajet="<%= trajet.id %>" aria-hidden="true">…</div>
Dans carte.js, mettre aussi à jour places-texte.textContent. Distinguer les pastilles par la forme (pleine/contour, icône) en plus de la couleur et viser ≥ 3:1 avec le fond.

**Références** : WCAG 2.2 — 1.4.1 Utilisation de la couleur (A), WCAG 2.2 — 1.1.1 Contenu non textuel (A), WCAG 2.2 — 1.4.11 Contraste du contenu non textuel (AA), WCAG 2.2 — 4.1.3 Messages d'état (AA), RGAA 4.1 — 3.1, RGAA 4.1 — 3.3, RGAA 4.1 — 7.5

<a id="a11y-005"></a>

#### 🟠 A11Y-005 : Indicateur de focus supprimé sur tous les liens et boutons (outline: 0 sans remplacement)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `public/css/style.css:73` |

**Preuve**

```text
public/css/style.css:73-77
button:focus,
.bouton:focus,
a:focus {
  outline: 0;
}
Aucun autre style :focus ou :focus-visible dans la feuille. Touche la navigation principale (views/partials/entete.ejs:14-17), les boutons Rechercher et Connexion (views/index.ejs:15, :41), le lien Réserver et le bouton Publier (views/trajet.ejs:14, :31).
```

**Remédiation** : Supprimer la règle outline: 0 et définir un focus visible contrasté :
a:focus-visible,
button:focus-visible,
.bouton:focus-visible {
  outline: 3px solid #1b5e20; /* 7.87:1 sur #fff */
  outline-offset: 2px;
}
.entete a:focus-visible { outline-color: #fff; } /* 5.13:1 sur #2e7d32 */

**Références** : WCAG 2.2 — 2.4.7 Visibilité du focus (AA), RGAA 4.1 — 10.7

<a id="a11y-006"></a>

#### 🟡 A11Y-006 : Contraste insuffisant des détails de trajet : #a8a8a8 sur blanc (2.38:1) en petit texte

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `public/css/style.css:45` |

**Preuve**

```text
public/css/style.css:44-47
.details {
  color: #a8a8a8;
  font-size: 0.8rem;
}
Utilisé dans views/index.ejs:28 : <p class="details"><%= t.dateLisible %> · <%= t.prix %> € · <%= t.prenom %> · <%= t.telephone %></p>
Fond : aucun ancêtre (body, main, ul.trajets, li.trajet) ne définit de background, donc canevas blanc par défaut.
scripts/contrast.py : #a8a8a8 sur #ffffff : ratio 2.38:1 | AA texte normal (4.5) ÉCHEC
```

**Remédiation** : Assombrir le texte : .details { color: #666666; } (5.74:1 sur #ffffff). Ces informations (date, prix, conducteur) sont essentielles au choix du trajet.

**Références** : WCAG 2.2 — 1.4.3 Contraste (minimum) (AA), RGAA 4.1 — 3.2

<a id="a11y-007"></a>

#### 🟡 A11Y-007 : Contraste insuffisant du bouton Réserver : #fff sur #8bc34a (2.10:1)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `public/css/style.css:68` |

**Preuve**

```text
public/css/style.css:65-71
.bouton {
  display: inline-block;
  padding: 0.6rem 1.2rem;
  background: #8bc34a;
  color: #fff;
  text-decoration: none;
}
Utilisé dans views/trajet.ejs:14 (lien « Réserver », taille de police par défaut, non gras).
scripts/contrast.py : #ffffff sur #8bc34a : ratio 2.10:1 | AA texte normal (4.5) ÉCHEC | AA grand texte (3.0) ÉCHEC
```

**Remédiation** : Utiliser un fond plus foncé : .bouton { background: #2e7d32; color: #fff; } (5.13:1, déjà la couleur de l'en-tête).

**Références** : WCAG 2.2 — 1.4.3 Contraste (minimum) (AA), RGAA 4.1 — 3.2

<a id="a11y-008"></a>

#### 🟡 A11Y-008 : Langue de la page non déclarée : &lt;html> sans attribut lang sur toutes les pages

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/partials/entete.ejs:2` |

**Preuve**

```text
views/partials/entete.ejs:1-2 (en-tête commun inclus par views/index.ejs:1 et views/trajet.ejs:1)
<!DOCTYPE html>
<html>
```

**Remédiation** : Déclarer la langue principale : <html lang="fr">

**Références** : WCAG 2.2 — 3.1.1 Langue de la page (A), RGAA 4.1 — 8.3

<a id="a11y-009"></a>

#### 🟡 A11Y-009 : Avatars des conducteurs sans attribut alt dans la liste des trajets

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/index.ejs:25` |

**Preuve**

```text
views/index.ejs:25 (répété pour chaque trajet de la liste)
        <img src="/public/img/avatars/<%= t.avatar %>" class="avatar">
Sans alt, les lecteurs d'écran lisent le nom de fichier (ex. membre-1.png). À comparer avec views/trajet.ejs:4, correct : alt="".
```

**Remédiation** : Le prénom du conducteur est déjà en texte à côté : marquer l'image comme décorative.
<img src="/public/img/avatars/<%= t.avatar %>" alt="" class="avatar">

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 1.1, RGAA 4.1 — 1.2

<a id="a11y-010"></a>

#### 🟡 A11Y-010 : Hiérarchie de titres rompue sur l'accueil : passage de h1 à h3 pour la liste des trajets

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/index.ejs:27` |

**Preuve**

```text
views/index.ejs:5  <h1>Partagez la route jusqu'au campus</h1>
views/index.ejs:27          <h3><%= t.depart %> → <%= t.arrivee %></h3>
views/index.ejs:35  <h2>Se connecter</h2>
Aucun h2 entre le h1 et les h3 ; la liste des trajets n'a pas de titre de section.
```

**Remédiation** : Ajouter un titre de section avant la liste et garder les trajets en h3 :
<h2>Trajets disponibles</h2>
<ul class="trajets">…<h3><%= t.depart %> → <%= t.arrivee %></h3>…</ul>

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 2.4.6 En-têtes et étiquettes (AA), RGAA 4.1 — 9.1

<a id="a11y-011"></a>

#### 🟡 A11Y-011 : Carte OpenStreetMap intégrée dans une iframe sans attribut title

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/trajet.ejs:16` |

**Preuve**

```text
views/trajet.ejs:16
  <iframe src="https://www.openstreetmap.org/export/embed.html?bbox=-1.66,48.10,-1.62,48.13" width="100%" height="300"></iframe>
```

**Remédiation** : Donner un titre au cadre : <iframe title="Carte OpenStreetMap du campus de Beaulieu" src="…" width="100%" height="300"></iframe>, et proposer l'adresse de départ en texte à côté.

**Références** : WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 2.1

<a id="a11y-012"></a>

#### 🟡 A11Y-012 : Action « Réserver » codée comme un lien href="#" avec onclick, sans rôle bouton ni confirmation

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/trajet.ejs:14` |

**Preuve**

```text
views/trajet.ejs:14
  <a href="#" class="bouton" onclick="reserver(<%= trajet.id %>); return false;">Réserver</a>
public/js/carte.js:17-19
function reserver(id) {
  fetch("/api/reserver/" + id, { method: "POST" }).then(function () { location.reload(); });
}
Annoncé comme « lien » alors qu'il déclenche une action ; non activable avec Espace ; inopérant sans JavaScript ; aucun message de confirmation après le rechargement.
```

**Remédiation** : Utiliser un vrai bouton dans un formulaire (fonctionne aussi sans JS) :
<form method="post" action="/api/reserver/<%= trajet.id %>"><button type="submit" class="bouton">Réserver</button></form>
puis afficher un message de confirmation dans une zone role="status".

**Références** : WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), WCAG 2.2 — 4.1.3 Messages d'état (AA), RGAA 4.1 — 7.1, RGAA 4.1 — 7.5

<a id="a11y-013"></a>

#### 🔵 A11Y-013 : Titre de page identique sur toutes les pages (« Covoit'Campus »), y compris le détail d'un trajet

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `views/partials/entete.ejs:6` |

**Preuve**

```text
views/partials/entete.ejs:6
  <title>Covoit'Campus</title>
Ce titre codé en dur dans l'en-tête commun est rendu pour views/index.ejs et views/trajet.ejs ; routes/trajets.js:39 ne passe aucun titre : res.render("trajet", { trajet, commentaires: commentaires || [] });
```

**Remédiation** : Rendre le titre propre à chaque page :
<title><%= typeof titre !== "undefined" ? titre + " · " : "" %>Covoit'Campus</title>
et dans la route : res.render("trajet", { titre: "Trajet " + trajet.depart + " → " + trajet.arrivee, trajet, commentaires });

**Références** : WCAG 2.2 — 2.4.2 Titre de page (A), RGAA 4.1 — 8.6

<a id="a11y-014"></a>

#### 🔵 A11Y-014 : Dates des trajets générées en anglais par moment dans une page française

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `routes/trajets.js:27` |

**Preuve**

```text
routes/trajets.js:27
      trajet.dateLisible = moment(trajet.date).format("dddd D MMMM [à] HH[h]mm");
Aucun appel à moment.locale dans la cible : la locale par défaut de moment est "en" (ex. « Monday 4 December à 08h30 »), affichée dans views/index.ejs:28 sans attribut lang.
```

**Remédiation** : Charger la locale française une fois au démarrage :
require("moment/locale/fr");
moment.locale("fr");
(ou formater avec Intl.DateTimeFormat("fr-FR", { weekday: "long", day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" })).

**Références** : WCAG 2.2 — 3.1.2 Langue d'un passage (AA), RGAA 4.1 — 8.7


### Green IT (13 findings)

> Mesures lues dans raw/audit-finale/green_inventory.json (4 images PNG > 200 Ko, aucun JS/CSS > 100 Ko, 7 dépendances npm de production avec tailles du registre npm). Dimensions des images obtenues avec `file`. Lecture complète du code : server.js, db.js, routes/trajets.js, routes/compte.js, public/js/carte.js, public/css/style.css, views/*.ejs. Usages des dépendances lourdes comptés par grep. Limites : analyse statique seulement (aucune mesure à l'exécution, pas de Lighthouse ni de profil réseau), tailles npm = taille décompressée du paquet sur le registre (pas la taille réellement chargée en mémoire), contenu de la base covoit.db non visible (nombre de trajets et valeurs de la colonne avatar inconnus), poids exact des ressources CDN (Leaflet, Font Awesome) non mesuré, présence éventuelle d'un reverse proxy (cache, gzip) inconnue.

<a id="green-001"></a>

#### 🟠 GREEN-001 : Image d'accroche campus.png de 3,3 Mo en PNG affichée sur la page d'accueil

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | scan.sh | `public/img/campus.png` |

**Preuve**

```text
green_inventory.json : {"file": "public/img/campus.png", "size_bytes": 3408485, "size_kb": 3328, "format": "png"}
`file` : PNG image data, 1700 x 900, 8-bit/color RGB, non-interlaced
Référencée par views/index.ejs:4 : <img src="/public/img/campus.png" alt="Parking du campus de Beaulieu au petit matin">
C'est une photo ("Parking du campus ... au petit matin") stockée en PNG sans perte, affichée en pleine largeur (style.css:26-28 `.accroche img { width: 100%; }`) sans srcset ni attributs width/height. Chaque visite de la page d'accueil (route principale GET /) télécharge 3,3 Mo, y compris sur mobile.
```

**Remédiation** : Convertir la photo en AVIF ou WebP (qualité 70-80) et la redimensionner : par exemple campus-800.avif / campus-1600.avif (quelques dizaines à ~200 Ko). Servir avec <picture> ou srcset/sizes : <img src="/public/img/campus-800.webp" srcset="/public/img/campus-800.webp 800w, /public/img/campus-1600.webp 1600w" sizes="100vw" width="1700" height="900" fetchpriority="high" alt="...">. Supprimer le PNG d'origine du dépôt.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Contenus, https://web.dev/articles/serve-images-webp, https://web.dev/articles/serve-responsive-images

<a id="green-002"></a>

#### 🟠 GREEN-002 : Avatars PNG 700x700 de 0,8 à 1,25 Mo affichés en 48 px dans la liste des trajets, sans lazy loading

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | scan.sh | `views/index.ejs:25` |

**Preuve**

```text
views/index.ejs:25 (dans la boucle trajets.forEach) : <img src="/public/img/avatars/<%= t.avatar %>" class="avatar">
public/css/style.css:38-41 : .avatar { width: 48px; height: 48px; ... }
green_inventory.json : public/img/avatars/membre-2.png 1278621 octets, membre-1.png 1104901 octets, membre-3.png 860522 octets, format png ; `file` : PNG image data, 700 x 700, 8-bit/color RGB.
Une image de 700x700 affichée en 48x48 représente environ 200 fois trop de pixels. La page d'accueil charge un avatar par trajet listé (liste non paginée, voir GREEN-007) : N trajets = N x ~1 Mo. Aucun loading="lazy". Autre occurrence : views/trajet.ejs:4 <img src="/public/img/avatars/<%= trajet.avatar %>" alt="" class="avatar-grand"> (aucune règle CSS .avatar-grand, l'image est affichée à sa taille native). Le nom de fichier vient de la colonne membres.avatar (base non visible), d'où la confiance likely.
```

**Remédiation** : Générer des vignettes WebP/AVIF à la taille d'affichage (96x96 pour le 2x, quelques Ko chacune) et une version moyenne pour la page trajet (par ex. 256x256). Dans la liste : <img src="/public/img/avatars/<%= t.avatar %>" width="48" height="48" loading="lazy" decoding="async" class="avatar" alt="">. Redimensionner aussi les avatars à l'envoi (upload) pour ne jamais stocker de 700x700 en PNG.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Contenus, https://web.dev/articles/serve-responsive-images, https://web.dev/articles/browser-level-image-lazy-loading

<a id="green-003"></a>

#### 🟠 GREEN-003 : Appel HTTP de géocodage séquentiel par trajet (N+1) sur la page d'accueil, résultat jamais affiché

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `routes/trajets.js:25` |

**Preuve**

```text
routes/trajets.js:25-28 :
    for (const trajet of liste) {
      trajet.position = await coordonnees(trajet.depart);
      trajet.dateLisible = moment(trajet.date).format("dddd D MMMM [à] HH[h]mm");
    }
routes/trajets.js:8-13 : async function coordonnees(adresse) { const { data } = await axios.get(process.env.GEOCODAGE_URL, { params: { q: adresse, key: process.env.GEOCODAGE_CLE } }); ... }
Chaque affichage de GET / déclenche un appel réseau externe par trajet, en série (await dans la boucle), sans cache alors que les villes de départ se répètent. grep "position" dans views/ : aucune occurrence, trajet.position n'est jamais utilisé par index.ejs. Le travail réseau et le temps de réponse sont donc entièrement perdus.
```

**Remédiation** : Supprimer l'appel à coordonnees() dans la route GET / puisque la position n'est pas affichée. Si elle devient nécessaire : géocoder une seule fois à la création du trajet et stocker latitude/longitude dans la table trajets ; à défaut, dédupliquer les villes (new Set) et mémoïser les résultats (Map en mémoire avec durée de vie), puis lancer les appels restants en lot avec Promise.all.

**Références** : creedengo GCI72 — Avoid SQL request in loop, RGESN (référentiel général d'écoconception de services numériques) — thème Backend

**Correctif proposé** : supprime le géocodage inutile par trajet sur la page d'accueil · [diff](fixes/GREEN-003.diff) · ⚪ non vérifié (à relire)

<a id="green-004"></a>

#### 🟠 GREEN-004 : Polling toutes les 2 secondes de /api/places, sans arrêt quand l'onglet est masqué

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `public/js/carte.js:7` |

**Preuve**

```text
public/js/carte.js:6-15 :
if (zonePlaces) {
  setInterval(function () {
    fetch("/api/places/" + zonePlaces.dataset.trajet)
      .then(function (r) { return r.json(); })
      ...
  }, 2000);
}
Sur la page d'un trajet (views/trajet.ejs:8, div#places), chaque onglet ouvert envoie 30 requêtes par minute (1 800 par heure), y compris en arrière-plan : aucun clearInterval, aucun écouteur visibilitychange (grep : aucune occurrence). Chaque requête passe par le middleware de session configuré avec resave: true (server.js:15), donc une réécriture de session toutes les 2 s (voir GREEN-012). Le nombre de places d'un covoiturage change rarement.
```

**Remédiation** : Rafraîchir à la demande (au clic sur Réserver, ou au retour sur l'onglet) plutôt qu'en continu. Si le temps réel est nécessaire : Server-Sent Events poussés uniquement quand une réservation change les places. À défaut, intervalle d'au moins 30-60 s avec backoff, arrêt via document.addEventListener("visibilitychange", ...) quand document.hidden est vrai, et réponse 304/ETag côté serveur.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Frontend, https://developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API, https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events

<a id="green-008"></a>

#### 🟡 GREEN-008 : moment (4,1 Mo) importé pour un seul appel de formatage de date

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | scan.sh | `routes/trajets.js:27` |

**Preuve**

```text
green_inventory.json : {"name": "moment", "version": "2.29.3", "size_kb": 4130, "known_heavy_alternative": "dayjs, date-fns ou Intl natif"}
Usages (grep moment) : routes/trajets.js:3 const moment = require("moment"); et un seul appel, routes/trajets.js:27 : trajet.dateLisible = moment(trajet.date).format("dddd D MMMM [à] HH[h]mm");
Usage côté serveur uniquement : l'impact porte sur le poids d'installation, de l'image de déploiement et la mémoire du processus, pas sur le transfert vers le client. moment est en mode maintenance ; sans locale chargée, ce format produit d'ailleurs des jours et mois en anglais.
```

**Remédiation** : Supprimer la dépendance moment et utiliser Intl natif : const fmt = new Intl.DateTimeFormat("fr-FR", { weekday: "long", day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" }); (créé une seule fois hors de la boucle) puis trajet.dateLisible = fmt.format(new Date(trajet.date));

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Backend, https://momentjs.com/docs/#/-project-status/, https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/DateTimeFormat

<a id="green-005"></a>

#### 🟡 GREEN-005 : Leaflet chargé sur toutes les pages (script bloquant dans head) pour une carte masquée en CSS

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/partials/entete.ejs:10` |

**Preuve**

```text
views/partials/entete.ejs:7 : <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
views/partials/entete.ejs:10 : <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script> (dans <head>, sans defer ni async)
views/partials/entete.ejs:20 : <div id="carte-fond" class="carte-fond"></div>
public/css/style.css:21-24 : .carte-fond { display: none; height: 400px; }
public/js/carte.js:2-3 : var carte = L.map("carte-fond").setView([48.1173, -1.6383], 15); L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19 }).addTo(carte);
L'en-tête est inclus par index.ejs et trajet.ejs : chaque page télécharge, parse et exécute Leaflet (JS + CSS depuis un CDN tiers, script bloquant le rendu) et initialise une carte avec une couche de tuiles OSM dans un conteneur jamais affiché.
```

**Remédiation** : Supprimer la carte de fond masquée (div#carte-fond, lignes 2-3 de carte.js, leaflet.css et leaflet.js de l'en-tête). Si une carte est utile sur une seule page, n'y charger Leaflet que là, en fin de body ou avec defer, et l'initialiser au clic (« Afficher la carte »). Héberger la bibliothèque localement avec un cache long plutôt que via unpkg.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Frontend, https://developer.chrome.com/docs/lighthouse/performance/render-blocking-resources

<a id="green-006"></a>

#### 🟡 GREEN-006 : Feuille Font Awesome complète (all.css + police) chargée sur toutes les pages pour 2 icônes

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/partials/entete.ejs:8` |

**Preuve**

```text
views/partials/entete.ejs:8 : <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.css">
Usages dans tout le projet (grep "fa-") : uniquement views/partials/entete.ejs:16 <i class="fa-solid fa-car"></i> et :17 <i class="fa-solid fa-user"></i>.
La version non minifiée all.css (toutes les familles d'icônes) bloque le rendu sur chaque page, puis la police d'icônes solid complète est téléchargée pour afficher 2 pictogrammes.
```

**Remédiation** : Retirer Font Awesome et remplacer les 2 icônes par des SVG inline (quelques centaines d'octets chacun), par ex. <svg aria-hidden="true" width="24" height="24" viewBox="..."><path d="..."/></svg>, ou un petit sprite SVG local mis en cache.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Frontend, https://developer.chrome.com/docs/lighthouse/performance/render-blocking-resources

<a id="green-007"></a>

#### 🟡 GREEN-007 : Liste principale des trajets sans LIMIT ni pagination, filtrée en JavaScript après chargement complet

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `routes/trajets.js:17` |

**Preuve**

```text
routes/trajets.js:17-18 :
  const sql = "SELECT t.*, m.prenom, m.telephone, m.email, m.avatar FROM trajets t JOIN membres m ON m.id = t.conducteur_id " +
    "WHERE t.depart LIKE '%" + ville + "%' ORDER BY t.date";
routes/trajets.js:22-24 : liste = lignes.filter(function (trajet) { return eval(req.query.filtre); });
Tous les trajets (y compris passés) sont lus à chaque affichage de la page d'accueil, puis filtrés en mémoire au lieu d'une clause WHERE. Le coût se multiplie : un appel de géocodage (GREEN-003) et un avatar de ~1 Mo (GREEN-002) par ligne. Le LIKE '%...%' avec joker initial empêche aussi l'usage d'un index.
```

**Remédiation** : Paginer et limiter : ... WHERE t.date >= datetime('now') AND t.depart LIKE ? ORDER BY t.date LIMIT ? OFFSET ? (par ex. 20 par page, liens page suivante). Traduire les filtres prédéfinis en conditions SQL paramétrées (t.prix <= ?, t.places >= ?) au lieu de filtrer en JavaScript. Préférer une recherche par préfixe (LIKE ? avec 'ville%') et un index sur trajets(depart, date).

**Références** : creedengo GCI24 — Limit the number of returns for a SQL query, creedengo GCI13 — Prefer API collections with pagination

<a id="green-009"></a>

#### 🔵 GREEN-009 : axios (435 Ko) utilisé pour une seule requête GET, remplaçable par fetch natif

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | confirmed | scan.sh | `routes/trajets.js:9` |

**Preuve**

```text
green_inventory.json : {"name": "axios", "version": "0.27.2", "size_kb": 435, "known_heavy_alternative": "fetch natif"}
Usages (grep axios) : routes/trajets.js:2 const axios = require("axios"); et un seul appel, routes/trajets.js:9 : const { data } = await axios.get(process.env.GEOCODAGE_URL, {
Usage côté serveur uniquement (poids d'installation et de déploiement).
```

**Remédiation** : Si le géocodage est conservé (voir GREEN-003, sinon la dépendance disparaît), utiliser fetch natif (Node 18+) : const url = new URL(process.env.GEOCODAGE_URL); url.search = new URLSearchParams({ q: adresse, key: process.env.GEOCODAGE_CLE }); const data = await (await fetch(url)).json(); puis retirer axios de package.json.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Backend

<a id="green-010"></a>

#### 🔵 GREEN-010 : SELECT * et colonnes inutiles : ligne membre complète chargée et stockée en session

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `routes/compte.js:12` |

**Preuve**

```text
routes/compte.js:12 : db.get("SELECT * FROM membres WHERE email = ? AND mot_de_passe = ?", ... puis :16 req.session.membre = membre; (la ligne entière, avec mot_de_passe, jeton_reinit, telephone, est sérialisée dans la session et relue à chaque requête).
Autres occurrences : routes/trajets.js:17 SELECT t.*, m.prenom, m.telephone, m.email, m.avatar (m.email n'est pas affiché par views/index.ejs) ; routes/trajets.js:34 SELECT t.*, m.prenom, m.avatar ; routes/trajets.js:38 SELECT * FROM commentaires WHERE trajet_id = ? (sans limite).
```

**Remédiation** : Lister explicitement les colonnes utilisées : SELECT id, prenom, avatar FROM membres WHERE ... ; ne stocker en session que l'identifiant et le prénom (req.session.membre = { id: membre.id, prenom: membre.prenom }) ; SELECT auteur, texte FROM commentaires WHERE trajet_id = ? ORDER BY id DESC LIMIT 50 ; retirer m.email de la requête de liste.

**Références** : creedengo GCI74 — Avoid SELECT * FROM, creedengo GCI24 — Limit the number of returns for a SQL query

<a id="green-011"></a>

#### 🔵 GREEN-011 : Fichiers statiques servis sans durée de cache et réponses non compressées

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `server.js:12` |

**Preuve**

```text
server.js:12 : app.use(express.static(__dirname));
Aucune option maxAge/immutable (grep maxAge, Cache-Control : aucune occurrence) : express.static envoie Cache-Control: public, max-age=0, donc le navigateur revalide chaque asset (campus.png, avatars, style.css, carte.js, logo.svg) à chaque page. Aucun middleware de compression (package.json : pas de dépendance compression ; grep compression : aucune occurrence) : HTML, CSS, JS et JSON partent non compressés, sauf reverse proxy non visible dans le dépôt.
```

**Remédiation** : Servir uniquement le dossier public avec un cache long : app.use("/public", express.static(path.join(__dirname, "public"), { maxAge: "30d" })) et versionner les noms de fichiers (style.v2.css) pour pouvoir passer en immutable. Ajouter la compression : app.use(require("compression")()) avant les routes, ou activer gzip/brotli sur le reverse proxy.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Backend, https://developer.chrome.com/docs/lighthouse/performance/uses-long-cache-ttl, https://expressjs.com/en/advanced/best-practice-performance.html

<a id="green-012"></a>

#### 🔵 GREEN-012 : Session créée pour chaque visiteur anonyme et réécrite à chaque requête (resave, saveUninitialized)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `server.js:15` |

**Preuve**

```text
server.js:13-18 :
app.use(session({
  secret: ...,
  resave: true,
  saveUninitialized: true,
  ...
}));
Aucun store configuré (MemoryStore par défaut). Chaque visiteur, y compris les robots et les visiteurs non connectés, crée une session conservée en mémoire, et toute requête qui atteint le middleware de session (pages, formulaires, API) la réécrit, notamment les appels /api/places émis toutes les 2 s par onglet (GREEN-004).
```

**Remédiation** : Passer à resave: false et saveUninitialized: false (session créée seulement à la connexion), utiliser un store persistant avec expiration (connect-sqlite3, Redis) et définir cookie.maxAge pour purger les sessions inactives.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Backend, https://github.com/expressjs/session#resave

<a id="green-013"></a>

#### 🔵 GREEN-013 : Iframe de carte OpenStreetMap sans loading="lazy" sur la page trajet, identique pour tous les trajets

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `views/trajet.ejs:16` |

**Preuve**

```text
views/trajet.ejs:16 : <iframe src="https://www.openstreetmap.org/export/embed.html?bbox=-1.66,48.10,-1.62,48.13" width="100%" height="300"></iframe>
L'iframe est placée sous l'avatar, les places et le bouton (probablement hors du premier écran) et charge une carte interactive complète (scripts et tuiles OSM) dès l'ouverture de la page. La bbox est fixe : la même carte du campus est rechargée pour chaque trajet, en plus de Leaflet déjà chargé par l'en-tête (GREEN-005).
```

**Remédiation** : Ajouter loading="lazy" (et un title) à l'iframe, ou mieux remplacer la carte fixe par une image statique légère (WebP) du plan du campus avec un lien « Ouvrir la carte » vers openstreetmap.org.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Frontend, https://web.dev/articles/iframe-lazy-loading


## Couverture et méthode

| Outil | Statut | Version |
|---|---|---|
| trivy | ✅ ok | 0.76.2 |
| semgrep | ✅ ok | 1.186.0 |
| osv-scanner | ⚠️ no-manifest | 2.7.1 |
| osv-api | ✅ ok |  |
| a11y-inventory | ✅ ok |  |
| green-inventory | ✅ ok |  |

1. **Scanners déterministes** (`scripts/scan.sh`) : Trivy, Semgrep, OSV-Scanner, API OSV (package.json sans lockfile), inventaires a11y et green → [`raw/audit-finale/`](../../raw/audit-finale/).
2. **Sous-agents LLM** (`.claude/agents/`) : trient les sorties d'outils, éliminent les faux positifs, vérifient l'exploitabilité dans le code et complètent par une lecture ciblée → `results/audit-finale/<axe>.json`.
3. **Validation et fusion** (`scripts/report.py`) : schéma (jsonschema), fichier et ligne cités vérifiés dans la cible, findings invalides écartés → ce rapport.

**Confiance** : `confirmed` = signalé par un outil et vérifié ; `likely` = très probable ; `possible` = à vérifier. Un finding issu uniquement de la lecture du code (`source: llm`) ne dépasse jamais `likely`.
Périmètre exclu : .git, node_modules, vendor, bower_components, test, tests, __tests__, spec, e2e, cypress, coverage, .venv, venv, __pycache__, devDependencies (sauf justification).
