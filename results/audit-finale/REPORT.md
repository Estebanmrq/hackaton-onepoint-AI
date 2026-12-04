# Rapport d'audit : `projets/audit-finale`

| | |
|---|---|
| Cible | `projets/audit-finale` (git@github.com:Estebanmrq/hackaton-onepoint-AI.git @ 288db92) |
| Scan | 2026-12-04T14:01:35Z |
| Agent / modèle | Claude Opus |
| Rapport généré | 2026-12-04T14:17:56Z |
| Findings retenus | **38** |

## Résumé exécutif

**Risque global critique** : en l'état, un visiteur anonyme peut exécuter du code sur le serveur et lire la base de données. L'application ne doit pas être exposée sur un réseau avant correction.

**3 actions prioritaires :**
1. Supprimer l'`eval()` sur le filtre de recherche (SEC-001) et paramétrer la requête SQL de recherche (SEC-002).
2. Ne plus servir la racine du projet comme dossier statique, car la base et le code source sont téléchargeables (SEC-003).
3. Retirer le `.env` du dépôt et changer la clé d'API et le secret de session exposés (SEC-005).

**État par axe** (38 findings : 3 critical, 14 high, 17 medium, 4 low) :
- **Sécurité** : 15 findings, dont 3 critical et 6 high (injections, XSS stocké SEC-004, IDOR SEC-006, dépendances vulnérables SEC-007 et SEC-008, mots de passe mal hachés SEC-009).
- **Accessibilité** : 11 findings, aucun critique et 4 high. La navigation n'a pas de nom accessible (A11Y-001), le focus clavier est invisible, et la disponibilité des places n'est indiquée que par la couleur.
- **Green IT** : 12 findings, aucun critique et 4 high. Images très lourdes (GREEN-001, 3,3 Mo), appels de géocodage en série inutiles, et une requête vers le serveur toutes les 2 s, même quand l'onglet est masqué.

**Limites** : l'analyse est statique, le site n'a pas été lancé. OSV-Scanner n'a pas pu tourner faute de lockfile, et c'est l'API OSV qui a analysé les dépendances de `package.json`. Trivy n'a rien remonté. Plusieurs findings graves viennent de la lecture du code (confiance `likely`). Aucun finding n'a été rejeté à la validation.

## Compteurs par axe et par gravité

| Axe | 🔴 critical | 🟠 high | 🟡 medium | 🔵 low | ⚪ info | Total |
|---|---:|---:|---:|---:|---:|---:|
| Sécurité | 3 | 6 | 6 | 0 | 0 | **15** |
| Accessibilité | 0 | 4 | 6 | 1 | 0 | **11** |
| Green IT | 0 | 4 | 5 | 3 | 0 | **12** |
| **Total** | **3** | **14** | **17** | **4** | **0** | **38** |

Échelle du sujet : 🔴 critical = **critique** · 🟠 high et 🟡 medium = **majeure** · 🔵 low et ⚪ info = **mineure**.

## Top 10 (tous axes confondus)

| # | Gravité | Axe | ID | Problème | Emplacement | Source | Confiance |
|---:|---|---|---|---|---|---|---|
| 1 | 🔴 critical | Sécurité | [SEC-001](#sec-001) | Exécution de code arbitraire : eval() sur le paramètre de requête filtre | `routes/trajets.js:23` | semgrep | confirmed |
| 2 | 🔴 critical | Sécurité | [SEC-002](#sec-002) | Injection SQL non authentifiée via le paramètre ville de la recherche | `routes/trajets.js:18` | llm | likely |
| 3 | 🔴 critical | Sécurité | [SEC-003](#sec-003) | express.static sert la racine du projet : base SQLite et code source téléchargeables | `server.js:12` | llm | likely |
| 4 | 🟠 high | Sécurité | [SEC-004](#sec-004) | XSS stocké : texte des commentaires rendu sans échappement (<%- %>) | `views/trajet.ejs:22` | semgrep | confirmed |
| 5 | 🟠 high | Sécurité | [SEC-007](#sec-007) | sqlite3@5.0.2 vulnérable (exécution de code par coercition d'objet, DoS) | `package.json:16` | osv-api | confirmed |
| 6 | 🟠 high | Sécurité | [SEC-008](#sec-008) | ejs@3.1.6 vulnérable à l'injection de gabarit (CVE-2022-29078) | `package.json:12` | osv-api | confirmed |
| 7 | 🟠 high | Green IT | [GREEN-001](#green-001) | Image d'accroche PNG de 3,3 Mo chargée sur la page d'accueil | `views/index.ejs:4` | scan.sh | confirmed |
| 8 | 🟠 high | Sécurité | [SEC-005](#sec-005) | Fichier .env commité avec une clé d'API live et le secret de session | `.env:3` | llm | likely |
| 9 | 🟠 high | Sécurité | [SEC-006](#sec-006) | IDOR : tout membre connecté peut modifier le profil de n'importe quel autre membre | `routes/compte.js:29` | llm | likely |
| 10 | 🟠 high | Sécurité | [SEC-009](#sec-009) | Mots de passe hachés en SHA-1 sans sel, sans limitation des tentatives de connexion | `routes/compte.js:8` | llm | likely |

## Correctifs proposés

**6 correctifs proposés** : 2 vérifiés par un outil, 0 toujours signalés, 4 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-finale`, branche `fix/audit-finale`, un commit par finding). **Le code de `projets/audit-finale` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-finale results/audit-finale/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | critical | remplace eval par une liste blanche de filtres (`157302e`) | ✅ vérifié : Semgrep ne signale plus javascript.browser.security.eval-detected.eval-detected,javascript.lang.security.audit.code-string-concat.code-string-concat sur routes/trajets.js | `routes/trajets.js` (+7/−2), `views/index.ejs` (+2/−2) | [SEC-001.diff](fixes/SEC-001.diff) |
| SEC-002 | critical | paramètre la recherche SQL par ville (`b0ca9af`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `routes/trajets.js` (+2/−2) | [SEC-002.diff](fixes/SEC-002.diff) |
| SEC-003 | critical | limite les fichiers statiques au dossier public (`ba682be`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `server.js` (+2/−1) | [SEC-003.diff](fixes/SEC-003.diff) |
| SEC-004 | high | échappe le texte des commentaires (`4373d36`) | ✅ vérifié : Semgrep ne signale plus javascript.express.security.audit.xss.ejs.explicit-unescape.template-explicit-unescape sur views/trajet.ejs | `views/trajet.ejs` (+1/−1) | [SEC-004.diff](fixes/SEC-004.diff) |
| A11Y-001 | high | nomme les liens de la navigation principale (`bcb1c77`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `views/partials/entete.ejs` (+2/−2) | [A11Y-001.diff](fixes/A11Y-001.diff) |
| GREEN-003 | high | supprime le géocodage inutilisé de la liste des trajets (`5aae9df`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `routes/trajets.js` (+0/−9) | [GREEN-003.diff](fixes/GREEN-003.diff) |

Détail et diffs : [`fixes/FIXES.md`](fixes/FIXES.md).

## Détail par axe

### Sécurité (15 findings)

> Outils : Trivy 0.76.2 (ok, mais aucun lockfile ni secret de format connu détecté : rapport vide), Semgrep 1.186.0 (10 résultats, tous relus dans le code), OSV-Scanner (no-manifest : pas de lockfile), API OSV sur package.json (5 paquets vulnérables, versions exactes donc pinned=true). Périmètre lu en entier : server.js, db.js, routes/*.js, views/**/*.ejs, public/js/carte.js, package.json, .env, README.md (application Express + EJS + SQLite, 18 fichiers). Regroupements : les 6 règles Semgrep express-cookie-session-* = 1 finding ; eval-detected + code-string-concat (même ligne) = 1 finding. Non retenus faute de place ou d'impact : express@4.17.1 (GHSA-rv95-896h-c2vc open redirect, GHSA-qw6h-vgh9-j6wx XSS via res.redirect : seul res.redirect('/trajet/' + req.params.id) existe, préfixe fixe, gravité low), dotenv@16.0.0 et express-session@1.17.0 (aucune vulnérabilité OSV), scripts/CSS tiers chargés depuis unpkg/cdnjs sans attribut integrity (SRI) dans views/partials/entete.ejs (low), absence d'en-têtes de sécurité (pas de helmet, low), session non régénérée à la connexion et ligne membre complète (dont hash du mot de passe) stockée en session (routes/compte.js:16). Le .env n'est pas servi par express.static (dotfiles ignorés par défaut), mais il est commité dans git. Pas de CI/CD dans la cible. README : « Projet pédagogique : ne pas déployer », la gravité suppose néanmoins une exposition réseau.

<a id="sec-001"></a>

#### 🔴 SEC-001 : Exécution de code arbitraire : eval() sur le paramètre de requête filtre

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | confirmed | semgrep | `routes/trajets.js:23` |

**Preuve**

```text
liste = lignes.filter(function (trajet) { return eval(req.query.filtre); });
Route publique GET / sans authentification. Semgrep : javascript.browser.security.eval-detected.eval-detected + javascript.lang.security.audit.code-string-concat.code-string-concat (ERROR). Le <select name="filtre"> de views/index.ejs (valeurs 'trajet.prix <= 3', 'trajet.places >= 2') est contournable : ?filtre=require('child_process').execSync('id') exécute une commande sur le serveur dès qu'au moins un trajet existe.
```

**Remédiation** : Supprimer eval et utiliser une liste blanche de filtres : const FILTRES = { petitPrix: t => t.prix <= 3, places2: t => t.places >= 2 }; const f = FILTRES[req.query.filtre]; if (f) liste = lignes.filter(f); et mettre value="petitPrix" / "places2" dans le <select>.

**Références** : CWE-95, OWASP A03:2021

**Correctif proposé** : remplace eval par une liste blanche de filtres · [diff](fixes/SEC-001.diff) · ✅ vérifié

<a id="sec-002"></a>

#### 🔴 SEC-002 : Injection SQL non authentifiée via le paramètre ville de la recherche

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `routes/trajets.js:18` |

**Preuve**

```text
const ville = req.query.ville || "";
const sql = "SELECT t.*, m.prenom, m.telephone, m.email, m.avatar FROM trajets t JOIN membres m ON m.id = t.conducteur_id " +
    "WHERE t.depart LIKE '%" + ville + "%' ORDER BY t.date";
db.all(sql, ...)
Entrée utilisateur concaténée telle quelle. ?ville=' UNION SELECT ... FROM membres -- permet d'extraire email, mot_de_passe (SHA-1, cf. SEC-009) et jeton_reinit (prise de compte via réinitialisation). Non signalé par Semgrep.
```

**Remédiation** : Requête paramétrée : db.all("SELECT ... WHERE t.depart LIKE ? ORDER BY t.date", ['%' + ville + '%'], callback).

**Références** : CWE-89, OWASP A03:2021

**Correctif proposé** : paramètre la recherche SQL par ville · [diff](fixes/SEC-002.diff) · ⚪ non vérifié (à relire)

<a id="sec-003"></a>

#### 🔴 SEC-003 : express.static sert la racine du projet : base SQLite et code source téléchargeables

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `server.js:12` |

**Preuve**

```text
app.use(express.static(__dirname));
La base est créée dans db.js:3 : const db = new sqlite3.Database("./covoit.db"); (à la racine si le serveur est lancé via npm start depuis le projet). GET /covoit.db renvoie toute la base (emails, téléphones, hash SHA-1, jetons de réinitialisation) ; GET /server.js, /routes/compte.js, /package.json exposent le code. Le .env est épargné uniquement grâce à l'option par défaut dotfiles: 'ignore'.
```

**Remédiation** : Ne servir que le dossier public : app.use('/public', express.static(path.join(__dirname, 'public'))); et stocker covoit.db hors de l'arborescence servie.

**Références** : CWE-552, CWE-538, OWASP A01:2021, OWASP A05:2021

**Correctif proposé** : limite les fichiers statiques au dossier public · [diff](fixes/SEC-003.diff) · ⚪ non vérifié (à relire)

<a id="sec-004"></a>

#### 🟠 SEC-004 : XSS stocké : texte des commentaires rendu sans échappement (<%- %>)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | semgrep | `views/trajet.ejs:22` |

**Preuve**

```text
<p><%- c.texte %></p>
c.texte provient de req.body.texte (routes/trajets.js:46, POST /trajet/:id/commentaire, sans authentification ni filtrage). Semgrep : javascript.express.security.audit.xss.ejs.explicit-unescape.template-explicit-unescape. Le cookie de session étant httpOnly: false (SEC-010), un script injecté peut voler la session de tout visiteur.
```

**Remédiation** : Remplacer par <p><%= c.texte %></p> (échappement HTML automatique d'EJS).

**Références** : CWE-79, OWASP A03:2021

**Correctif proposé** : échappe le texte des commentaires · [diff](fixes/SEC-004.diff) · ✅ vérifié

<a id="sec-007"></a>

#### 🟠 SEC-007 : sqlite3@5.0.2 vulnérable (exécution de code par coercition d'objet, DoS)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | osv-api | `package.json:16` |

**Preuve**

```text
"sqlite3": "5.0.2" (version exacte, pas de lockfile). API OSV : 2 vulnérabilités HIGH (GHSA-jqv5-7xpx-qj74 / CVE-2022-43441 code execution due to Object coercion ; GHSA-9qrh-qjmc-5w2p / CVE-2022-21227 DoS sur paramètres invalides). Atteignable : db.js:1 require("sqlite3"), et routes/trajets.js:46 lie req.body.auteur/req.body.texte qui peuvent être des objets puisque server.js:11 active express.urlencoded({ extended: true }).
```

**Remédiation** : Passer à sqlite3 >= 5.1.5 (dernière 5.1.x) et générer un package-lock.json.

**Références** : GHSA-jqv5-7xpx-qj74, CVE-2022-43441, GHSA-9qrh-qjmc-5w2p, CVE-2022-21227, CWE-1321

<a id="sec-008"></a>

#### 🟠 SEC-008 : ejs@3.1.6 vulnérable à l'injection de gabarit (CVE-2022-29078)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | osv-api | `package.json:12` |

**Preuve**

```text
"ejs": "3.1.6" (version exacte). API OSV : 2 vulnérabilités, GHSA-phwq-j96m-2c2q / CVE-2022-29078 (CRITICAL, injection de gabarit via outputFunctionName) et GHSA-ghr5-ch3p-vcr6 / CVE-2024-33883 (MODERATE, pollution). Utilisé comme moteur de vues (server.js:10 app.set("view engine", "ejs")). Gravité abaissée d'un cran : les appels res.render("index", { trajets: liste, ville }) et res.render("trajet", { trajet, commentaires }) ne transmettent pas req.query/req.body en options, l'exploitation directe n'est donc pas démontrée.
```

**Remédiation** : Passer à ejs >= 3.1.10.

**Références** : GHSA-phwq-j96m-2c2q, CVE-2022-29078, GHSA-ghr5-ch3p-vcr6, CVE-2024-33883, CWE-94

<a id="sec-005"></a>

#### 🟠 SEC-005 : Fichier .env commité avec une clé d'API live et le secret de session

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `.env:3` |

**Preuve**

```text
GEOCODAGE_CLE=gk_l***
SESSION_SECRET=covo*** (ligne 2)
Le fichier est suivi par git (git ls-files le liste) et aucun .gitignore n'existe. Le préfixe gk_live_ indique une clé de production. Le même secret de session est aussi en dur comme valeur de repli dans server.js:14 : secret: process.env.SESSION_SECRET || "covo***", ce qui permet de forger des cookies de session signés. Trivy ne l'a pas détecté (format de clé non reconnu).
```

**Remédiation** : Révoquer la clé de géocodage et changer SESSION_SECRET (valeur aléatoire longue), retirer .env de git (git rm --cached .env, ajout à .gitignore, purge de l'historique), fournir un .env.example sans valeurs, et supprimer la valeur de repli dans server.js (refuser de démarrer si la variable est absente).

**Références** : CWE-798, CWE-540, OWASP A07:2021

<a id="sec-006"></a>

#### 🟠 SEC-006 : IDOR : tout membre connecté peut modifier le profil de n'importe quel autre membre

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `routes/compte.js:29` |

**Preuve**

```text
router.post("/:id/profil", function (req, res, next) {
  if (!req.session.membre) return res.redirect("/");
  db.run("UPDATE membres SET prenom = ?, telephone = ? WHERE id = ?",
    [req.body.prenom, req.body.telephone, req.params.id], ...
Seule la connexion est vérifiée, jamais que req.params.id correspond à req.session.membre.id.
```

**Remédiation** : Utiliser l'identifiant de session au lieu du paramètre d'URL : [req.body.prenom, req.body.telephone, req.session.membre.id], ou renvoyer 403 si String(req.params.id) !== String(req.session.membre.id).

**Références** : CWE-639, OWASP A01:2021

<a id="sec-009"></a>

#### 🟠 SEC-009 : Mots de passe hachés en SHA-1 sans sel, sans limitation des tentatives de connexion

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `routes/compte.js:8` |

**Preuve**

```text
return crypto.createHash("sha1").update(mdp).digest("hex");
Hash rapide et non salé, cassable par tables arc-en-ciel une fois la base extraite (SEC-002, SEC-003). La route POST /compte/connexion (ligne 11) n'a aucune limitation de débit ni verrouillage.
```

**Remédiation** : Utiliser bcrypt/argon2 ou au minimum crypto.scrypt avec sel aléatoire par utilisateur (re-hachage à la prochaine connexion), et ajouter une limitation des tentatives sur /compte/connexion.

**Références** : CWE-916, CWE-759, CWE-307, OWASP A02:2021, OWASP A07:2021

<a id="sec-010"></a>

#### 🟡 SEC-010 : Cookie de session lisible en JavaScript et transmis sans HTTPS

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | semgrep | `server.js:17` |

**Preuve**

```text
cookie: { secure: false, httpOnly: false },
Semgrep (6 règles regroupées, server.js:13) : express-cookie-session-no-httponly, -no-secure, -default-name, -no-expires, -no-domain, -no-path. httpOnly: false rend le cookie volable via le XSS de SEC-004. saveUninitialized: true crée aussi une session pour chaque visiteur anonyme.
```

**Remédiation** : cookie: { httpOnly: true, secure: true, sameSite: 'lax', maxAge: 2 * 60 * 60 * 1000 }, name: 'covoit.sid', saveUninitialized: false, resave: false (avec app.set('trust proxy', 1) derrière un proxy HTTPS).

**Références** : CWE-1004, CWE-614, CWE-522, OWASP A05:2021

<a id="sec-012"></a>

#### 🟡 SEC-012 : Absence de protection CSRF sur les formulaires POST (connexion, profil, commentaires)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | semgrep | `server.js:8` |

**Preuve**

```text
const app = express();
Semgrep : express-check-csurf-middleware-usage. Aucun jeton CSRF sur POST /compte/:id/profil, /compte/connexion, /trajet/:id/commentaire ; le cookie de session n'a pas sameSite (server.js:17), un site tiers peut donc modifier un profil au nom d'un membre connecté.
```

**Remédiation** : Ajouter sameSite: 'lax' (ou 'strict') au cookie de session et un jeton CSRF (synchronizer token ou double-submit, ex. csrf-csrf) vérifié sur toutes les routes POST.

**Références** : CWE-352, OWASP A01:2021

<a id="sec-014"></a>

#### 🟡 SEC-014 : axios@0.27.2 : 24 vulnérabilités (pollution de prototype, SSRF, fuite d'identifiants)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:10` |

**Preuve**

```text
"axios": "0.27.2" (version exacte). API OSV : 24 vulnérabilités (12 HIGH, 11 MODERATE, 1 LOW), dont GHSA-jr5f-v2jv-69x6 / CVE-2025-27152 (SSRF et fuite d'identifiants via URL absolue), GHSA-3g43-6gmg-66jw / CVE-2026-44495, GHSA-pf86-5x62-jrwf / CVE-2026-42033 (gadgets de pollution de prototype). Utilisé dans routes/trajets.js:9 axios.get(process.env.GEOCODAGE_URL, { params: { q: adresse, key: process.env.GEOCODAGE_CLE } }) : URL fixe, seul le paramètre q (adresse issue de la base) varie. Gravité abaissée à medium : l'exploitation suppose une pollution de prototype ou un proxy, non démontrés.
```

**Remédiation** : Passer à axios >= 1.20.0 (ou 0.34.0 minimum sur la branche 0.x).

**Références** : GHSA-jr5f-v2jv-69x6, CVE-2025-27152, GHSA-3g43-6gmg-66jw, GHSA-pf86-5x62-jrwf, GHSA-wf5p-g6vw-rhxx, CWE-1321, CWE-918

<a id="sec-015"></a>

#### 🟡 SEC-015 : moment@2.29.3 vulnérable au ReDoS (CVE-2022-31129) et path traversal de locale

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:15` |

**Preuve**

```text
"moment": "2.29.3" (version exacte). API OSV : GHSA-wc69-rhjr-hc9g / CVE-2022-31129 (HIGH, ReDoS dans le parsing RFC 2822) et GHSA-4p3w-j4w9-5jqw / CVE-2026-17495 (MODERATE, path traversal via nom de locale). Utilisé en routes/trajets.js:27 : moment(trajet.date).format(...) ; trajet.date vient de la base et non directement de la requête (aucune route de création de trajet), et aucune locale n'est chargée dynamiquement, d'où un cran de moins.
```

**Remédiation** : Passer à moment >= 2.31.0, ou migrer vers Intl.DateTimeFormat / date-fns.

**Références** : GHSA-wc69-rhjr-hc9g, CVE-2022-31129, GHSA-4p3w-j4w9-5jqw, CVE-2026-17495, CWE-1333

<a id="sec-011"></a>

#### 🟡 SEC-011 : Jeton de réinitialisation de mot de passe prévisible (Math.random, 8 caractères)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `routes/compte.js:22` |

**Preuve**

```text
const jeton = Math.random().toString(36).slice(2, 10);
Math.random n'est pas cryptographiquement sûr, le jeton est court, sans expiration, et stocké en clair dans membres.jeton_reinit (exposé par SEC-002/SEC-003). Aucune route de consommation du jeton n'est encore présente, d'où la gravité medium.
```

**Remédiation** : Générer le jeton avec crypto.randomBytes(32).toString('hex'), stocker uniquement son hash avec une date d'expiration courte (15-30 min) et l'invalider après usage.

**Références** : CWE-338, CWE-640, OWASP A07:2021

<a id="sec-013"></a>

#### 🟡 SEC-013 : Téléphone des conducteurs affiché publiquement, email chargé sans besoin

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/index.ejs:28` |

**Preuve**

```text
<p class="details"><%= t.dateLisible %> · <%= t.prix %> € · <%= t.prenom %> · <%= t.telephone %></p>
La page d'accueil (GET /, sans authentification) liste le numéro de téléphone de chaque conducteur ; la requête routes/trajets.js:17 sélectionne aussi m.email sans l'utiliser.
```

**Remédiation** : Ne pas sélectionner m.telephone ni m.email dans la liste publique ; n'afficher le téléphone qu'aux passagers ayant réservé et connectés.

**Références** : CWE-359, OWASP A01:2021


### Accessibilité (11 findings)

> 4/4 fichiers d'interface lus (views/index.ejs, views/trajet.ejs, views/partials/entete.ejs, views/partials/pied.ejs), plus public/css/style.css et public/js/carte.js pour les contrastes, le focus et le contenu dynamique. Analyse statique : le contenu injecté (avatars, commentaires) et les CSS externes (Leaflet, Font Awesome) ne sont pas évalués ; le fond de page n'est pas défini dans style.css, le blanc par défaut du navigateur est supposé pour le contraste de .details.

<a id="a11y-001"></a>

#### 🟠 A11Y-001 : Liens de la navigation principale sans nom accessible (icônes Font Awesome seules)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `views/partials/entete.ejs:16` |

**Preuve**

```text
<nav>
  <a href="/"><i class="fa-solid fa-car"></i></a>
  <a href="/compte"><i class="fa-solid fa-user"></i></a>
</nav>
Aucun texte, aria-label ni title : le lecteur d'écran annonce « lien » ou l'URL. Partial inclus dans toutes les pages (index.ejs:1, trajet.ejs:1).
```

**Remédiation** : Donner un nom à chaque lien et masquer l'icône : <a href="/" aria-label="Trajets"><i class="fa-solid fa-car" aria-hidden="true"></i></a> et <a href="/compte" aria-label="Mon compte"><i class="fa-solid fa-user" aria-hidden="true"></i></a> (ou un texte visible / classe sr-only).

**Références** : WCAG 2.2 — 2.4.4 Fonction du lien (selon le contexte) (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 6.2

**Correctif proposé** : nomme les liens de la navigation principale · [diff](fixes/A11Y-001.diff) · ⚪ non vérifié (à relire)

<a id="a11y-002"></a>

#### 🟠 A11Y-002 : Indicateur de focus supprimé sur les liens et boutons (outline: 0)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `public/css/style.css:73` |

**Preuve**

```text
button:focus,
.bouton:focus,
a:focus {
  outline: 0;
}
Aucun style de focus de remplacement dans la feuille : la navigation clavier devient invisible sur tout le site (navigation, recherche, connexion, réservation).
```

**Remédiation** : Supprimer la règle ou la remplacer par un focus visible : button:focus-visible, .bouton:focus-visible, a:focus-visible { outline: 3px solid #1b5e20; outline-offset: 2px; }

**Références** : WCAG 2.2 — 2.4.7 Visibilité du focus (AA), RGAA 4.1 — 10.7

<a id="a11y-003"></a>

#### 🟠 A11Y-003 : Champs de recherche sans étiquette (placeholder seul pour la ville, select sans label)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `views/index.ejs:9` |

**Preuve**

```text
<input type="text" name="ville" value="<%= ville %>" placeholder="Ville de départ">
<select name="filtre">
Aucun <label>, id, aria-label ni aria-labelledby (views/index.ejs:9 et views/index.ejs:10).
```

**Remédiation** : <label for="ville">Ville de départ</label>
<input type="text" id="ville" name="ville" value="<%= ville %>" placeholder="Ville de départ">
<label for="filtre">Filtrer les trajets</label>
<select id="filtre" name="filtre">

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 3.3.2 Étiquettes ou instructions (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 11.1

<a id="a11y-004"></a>

#### 🟠 A11Y-004 : Places disponibles indiquées uniquement par la couleur de pastilles vides, mises à jour sans annonce

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `views/trajet.ejs:10` |

**Preuve**

```text
<p>Places :</p>
<div class="places" id="places" data-trajet="<%= trajet.id %>">
  <span class="<%= i < trajet.places ? 'place libre' : 'place prise' %>"></span>
style.css:57-62 : .place.libre { background: #4caf50; } / .place.prise { background: #e53935; }
public/js/carte.js:7-14 : setInterval(... p.className = ...) toutes les 2 s, sans aria-live.
```

**Remédiation** : Ajouter une information textuelle et une zone d'état : <p id="places" data-trajet="<%= trajet.id %>" role="status">Places libres : <span class="nb-places"><%= trajet.places %></span> sur 4</p> ; garder les pastilles en décoration (aria-hidden="true") et mettre à jour le texte dans carte.js.

**Références** : WCAG 2.2 — 1.4.1 Utilisation de la couleur (A), WCAG 2.2 — 1.1.1 Contenu non textuel (A), WCAG 2.2 — 4.1.3 Messages d'état (AA), RGAA 4.1 — 3.1, RGAA 4.1 — 7.5

<a id="a11y-005"></a>

#### 🟡 A11Y-005 : Élément &lt;html> sans attribut lang sur toutes les pages

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/partials/entete.ejs:2` |

**Preuve**

```text
<!DOCTYPE html>
<html>
<head>
```

**Remédiation** : <html lang="fr">

**Références** : WCAG 2.2 — 3.1.1 Langue de la page (A), RGAA 4.1 — 8.3

<a id="a11y-006"></a>

#### 🟡 A11Y-006 : Bouton « Réserver » codé comme lien href="#" avec onclick

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/trajet.ejs:14` |

**Preuve**

```text
<a href="#" class="bouton" onclick="reserver(<%= trajet.id %>); return false;">Réserver</a>
Annoncé comme lien de navigation alors qu'il déclenche une action (POST /api/reserver), non activable avec Espace.
```

**Remédiation** : Utiliser un vrai bouton : <button type="button" class="bouton" onclick="reserver(<%= trajet.id %>)">Réserver</button> (ou un <form method="post"> avec <button type="submit">).

**Références** : WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), WCAG 2.2 — 2.1.1 Clavier (A), RGAA 4.1 — 7.1

<a id="a11y-007"></a>

#### 🟡 A11Y-007 : Contrastes insuffisants : détails des trajets (2.38:1) et bouton Réserver (2.10:1)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `public/css/style.css:44` |

**Preuve**

```text
.details { color: #a8a8a8; font-size: 0.8rem; } sur fond blanc par défaut → contrast.py : #a8a8a8 sur #ffffff : ratio 2.38:1 (AA 4.5 ÉCHEC)
style.css:65-71 .bouton { background: #8bc34a; color: #fff; } → #ffffff sur #8bc34a : ratio 2.10:1 (AA 4.5 et 3.0 ÉCHEC)
Utilisés dans views/index.ejs:28 (prix, date, prénom, téléphone) et views/trajet.ejs:14.
```

**Remédiation** : Assombrir les couleurs : .details { color: #595959; } (7.0:1 sur blanc) ; .bouton { background: #2e7d32; color: #fff; } (5.13:1, couleur déjà utilisée pour l'en-tête).

**Références** : WCAG 2.2 — 1.4.3 Contraste minimum (AA), RGAA 4.1 — 3.2

<a id="a11y-008"></a>

#### 🟡 A11Y-008 : Avatars des conducteurs sans attribut alt dans la liste des trajets

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/index.ejs:25` |

**Preuve**

```text
<img src="/public/img/avatars/<%= t.avatar %>" class="avatar">
```

**Remédiation** : Le prénom figure déjà dans le texte : marquer l'image décorative avec <img src="/public/img/avatars/<%= t.avatar %>" class="avatar" alt="">.

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 1.1

<a id="a11y-009"></a>

#### 🟡 A11Y-009 : Message d'erreur de recherche purement visuel (barre rouge vide)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/index.ejs:19` |

**Preuve**

```text
<% if (typeof erreur !== "undefined" && erreur) { %>
  <p class="message-erreur"></p>
style.css:79-82 : .message-erreur { height: 4px; background: #e53935; }
```

**Remédiation** : Afficher le texte de l'erreur et l'annoncer : <p class="message-erreur" role="alert"><%= erreur %></p> (et retirer height: 4px).

**Références** : WCAG 2.2 — 3.3.1 Identification des erreurs (A), WCAG 2.2 — 1.4.1 Utilisation de la couleur (A), RGAA 4.1 — 11.10

<a id="a11y-010"></a>

#### 🟡 A11Y-010 : Hiérarchie des titres : h3 des trajets directement après le h1

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/index.ejs:27` |

**Preuve**

```text
index.ejs:5 <h1>Partagez la route jusqu'au campus</h1>
index.ejs:27 <h3><%= t.depart %> → <%= t.arrivee %></h3>
index.ejs:35 <h2>Se connecter</h2> (le h2 arrive après les h3)
```

**Remédiation** : Ajouter un titre de section avant la liste et rétrograder les trajets : <h2>Trajets disponibles</h2> puis <h3><%= t.depart %> → <%= t.arrivee %></h3>.

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 2.4.6 En-têtes et étiquettes (AA), RGAA 4.1 — 9.1

<a id="a11y-011"></a>

#### 🔵 A11Y-011 : Iframe de carte OpenStreetMap sans attribut title

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `views/trajet.ejs:16` |

**Preuve**

```text
<iframe src="https://www.openstreetmap.org/export/embed.html?bbox=-1.66,48.10,-1.62,48.13" width="100%" height="300"></iframe>
```

**Remédiation** : <iframe title="Carte du trajet (OpenStreetMap)" src="..." width="100%" height="300"></iframe>

**Références** : WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 2.1


### Green IT (12 findings)

> J'ai lu l'inventaire scan.sh (images, JS/CSS, dépendances npm) et tout le code servi : server.js, db.js, routes/, views/, public/js/carte.js, public/css/style.css. Aucun bundle JS/CSS de plus de 100 Ko dans le dépôt. Limites : aucune mesure à l'exécution (pas de serveur lancé, pas de Lighthouse), les tailles npm viennent du registre (paquet décompressé), le poids des ressources CDN (Leaflet, Font Awesome) est estimé et non mesuré, et les avatars affichés dépendent de la valeur `avatar` en base.

<a id="green-001"></a>

#### 🟠 GREEN-001 : Image d'accroche PNG de 3,3 Mo chargée sur la page d'accueil

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | scan.sh | `views/index.ejs:4` |

**Preuve**

```text
scan.sh : public/img/campus.png, 3408485 octets (3328 Ko), format png.
views/index.ejs:4 : <img src="/public/img/campus.png" alt="Parking du campus de Beaulieu au petit matin">
C'est une photo, en haut de la page d'accueil (route GET /). Elle n'a ni srcset, ni width/height, ni format moderne.
```

**Remédiation** : Convertir en WebP ou AVIF, redimensionner à la largeur d'affichage maximale (environ 1600 px) et viser moins de 200 Ko. Servir plusieurs tailles avec <picture>/srcset et sizes="100vw", et ajouter width/height pour éviter les décalages de mise en page.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Contenus : compression et format adapté des images, https://web.dev/articles/serve-images-webp

<a id="green-002"></a>

#### 🟠 GREEN-002 : Avatars PNG de 0,8 à 1,2 Mo affichés en 48 px dans la liste des trajets

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | scan.sh | `views/index.ejs:25` |

**Preuve**

```text
scan.sh : public/img/avatars/membre-2.png 1248 Ko, membre-1.png 1079 Ko, membre-3.png 840 Ko (png).
views/index.ejs:25 : <img src="/public/img/avatars/<%= t.avatar %>" class="avatar"> (une image par trajet de la liste principale)
public/css/style.css:38-40 : .avatar { width: 48px; height: 48px; ... }
Aussi dans views/trajet.ejs:4 : <img src="/public/img/avatars/<%= trajet.avatar %>" alt="" class="avatar-grand">
Le nom du fichier vient de la base (colonne membres.avatar). Il n'y a pas de loading="lazy".
```

**Remédiation** : Générer des vignettes de 96x96 px (pour le 2x) en WebP ou AVIF, quelques Ko chacune, et les servir dans la liste. Garder une version moyenne pour .avatar-grand. Ajouter width="48" height="48" et loading="lazy" aux avatars de la liste.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Contenus : images redimensionnées à la taille d'affichage, https://web.dev/articles/serve-responsive-images

<a id="green-003"></a>

#### 🟠 GREEN-003 : Géocodage HTTP séquentiel pour chaque trajet de la liste (N+1), résultat jamais affiché

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `routes/trajets.js:25` |

**Preuve**

```text
routes/trajets.js:25-26 :
    for (const trajet of liste) {
      trajet.position = await coordonnees(trajet.depart);
Or coordonnees() fait un axios.get(process.env.GEOCODAGE_URL, ...) (ligne 9). Cela donne un appel réseau externe par trajet, en série, à chaque affichage de la page d'accueil. trajet.position n'est utilisé nulle part dans views/index.ejs.
```

**Remédiation** : Supprimer l'appel, puisque position n'est pas affiché. S'il faut des coordonnées, les calculer une fois à la création du trajet et les stocker en base (colonnes lat/lon), ou les mettre en cache par adresse (Map en mémoire). À défaut, géocoder les adresses distinctes en lot avec Promise.all.

**Références** : creedengo GCI72 — Avoid SQL request in loop

**Correctif proposé** : supprime le géocodage inutilisé de la liste des trajets · [diff](fixes/GREEN-003.diff) · ⚪ non vérifié (à relire)

<a id="green-004"></a>

#### 🟠 GREEN-004 : Polling toutes les 2 s de /api/places, sans arrêt quand l'onglet est masqué

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `public/js/carte.js:7` |

**Preuve**

```text
public/js/carte.js:7-14 :
  setInterval(function () {
    fetch("/api/places/" + zonePlaces.dataset.trajet)
    ...
  }, 2000);
Aucun écouteur visibilitychange, aucun backoff. Chaque onglet ouvert sur une page trajet envoie 30 requêtes HTTP et 30 lectures SQLite par minute, sans limite de durée.
```

**Remédiation** : Rafraîchir à la demande (au moment de la réservation) ou porter l'intervalle à 30 s ou plus, avec un backoff. Mettre en pause sur document.hidden (événement visibilitychange). Pour du temps réel, préférer Server-Sent Events.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Back-end / Architecture : limiter les échanges réseau et les rafraîchissements automatiques

<a id="green-009"></a>

#### 🟡 GREEN-009 : moment (4,1 Mo, plus maintenu) utilisé pour un seul formatage de date

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | scan.sh | `routes/trajets.js:27` |

**Preuve**

```text
scan.sh : moment 2.29.3, size_kb 4130, known_heavy_alternative "dayjs, date-fns ou Intl natif".
Usage unique dans le projet : routes/trajets.js:3 const moment = require("moment"); et ligne 27 trajet.dateLisible = moment(trajet.date).format("dddd D MMMM [à] HH[h]mm");
```

**Remédiation** : Remplacer par l'API native : new Intl.DateTimeFormat("fr-FR", { weekday: "long", day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" }).format(new Date(trajet.date)), puis retirer moment de package.json.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Architecture : limiter les dépendances, https://momentjs.com/docs/#/-project-status/

<a id="green-005"></a>

#### 🟡 GREEN-005 : Leaflet chargé en bloquant sur toutes les pages pour une carte masquée (display:none)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/partials/entete.ejs:10` |

**Preuve**

```text
views/partials/entete.ejs:7 : <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
views/partials/entete.ejs:10 : <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script> (dans <head>, sans defer/async)
views/partials/entete.ejs:20 : <div id="carte-fond" class="carte-fond"></div>
public/css/style.css:21-22 : .carte-fond { display: none; ...}
public/js/carte.js:2-3 : L.map("carte-fond")... L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png" ...).addTo(carte);
La bibliothèque et la carte sont initialisées sur chaque page, alors que la carte n'est jamais visible.
```

**Remédiation** : Retirer la carte de fond masquée, leaflet.css et leaflet.js de l'en-tête commun. Si une carte est utile, ne charger Leaflet que sur la page concernée, avec defer, et l'initialiser seulement quand le conteneur est visible.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Front-end : ne charger que les ressources nécessaires à la page, https://web.dev/articles/render-blocking-resources

<a id="green-006"></a>

#### 🟡 GREEN-006 : Font Awesome complet (all.css et ses polices) chargé sur toutes les pages pour 2 icônes

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `views/partials/entete.ejs:8` |

**Preuve**

```text
views/partials/entete.ejs:8 : <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.css">
Icônes utilisées dans tout le projet : views/partials/entete.ejs:16 <i class="fa-solid fa-car"></i> et ligne 17 <i class="fa-solid fa-user"></i>.
all.css (version non minifiée) déclare toutes les familles d'icônes et leurs polices web.
```

**Remédiation** : Remplacer les deux icônes par des SVG inline (quelques centaines d'octets) et supprimer le lien vers Font Awesome. À défaut, utiliser un sous-ensemble (kit ou fontawesome.min.css avec solid.min.css seulement).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Front-end : limiter les polices et ressources tierces

<a id="green-007"></a>

#### 🟡 GREEN-007 : Fichiers statiques servis sans cache HTTP ni compression

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `server.js:12` |

**Preuve**

```text
server.js:12 : app.use(express.static(__dirname));
Il n'y a ni option maxAge/immutable, ni middleware compression : server.js ne contient aucun require("compression"), et compression n'est pas dans package.json. Les images de plusieurs Mo, le CSS et le JS sont donc revalidés à chaque visite et le HTML/CSS/JS part sans gzip ni brotli.
```

**Remédiation** : Servir seulement le dossier public : app.use("/public", express.static(path.join(__dirname, "public"), { maxAge: "7d" })), avec des noms de fichiers versionnés pour un cache long. Activer la compression (middleware compression, ou gzip/brotli au niveau du reverse proxy).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Back-end : mise en cache et compression des ressources, https://web.dev/articles/http-cache

<a id="green-008"></a>

#### 🟡 GREEN-008 : Liste des trajets sans pagination et requêtes SELECT * / t.*

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `routes/trajets.js:17` |

**Preuve**

```text
routes/trajets.js:17-18 : "SELECT t.*, m.prenom, m.telephone, m.email, m.avatar FROM trajets t JOIN membres m ON m.id = t.conducteur_id " + "WHERE t.depart LIKE '%" + ville + "%' ORDER BY t.date" (ni LIMIT ni OFFSET, m.email est sélectionné mais jamais affiché)
Autres occurrences : routes/trajets.js:34 SELECT t.*, ... WHERE t.id = ? ; routes/trajets.js:38 SELECT * FROM commentaires WHERE trajet_id = ? (sans limite) ; routes/compte.js:12 SELECT * FROM membres WHERE email = ? AND mot_de_passe = ?
Le filtre facultatif s'applique en JavaScript sur toutes les lignes (ligne 23) au lieu d'une clause WHERE.
```

**Remédiation** : Lister explicitement les colonnes utilisées (t.id, t.depart, t.arrivee, t.date, t.prix, m.prenom, m.avatar), ajouter LIMIT ? OFFSET ? avec une pagination dans la vue, et faire les filtres prix/places en SQL. Paginer aussi les commentaires.

**Références** : creedengo GCI74 — Avoid SELECT * FROM, creedengo GCI24 — Limit the number of returns for a SQL query, creedengo GCI13 — Prefer API collections with pagination

<a id="green-010"></a>

#### 🔵 GREEN-010 : axios utilisé pour un seul GET, alors que fetch est natif dans Node 18+

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | scan.sh | `routes/trajets.js:9` |

**Preuve**

```text
scan.sh : axios 0.27.2, known_heavy_alternative "fetch natif" (taille non fournie par le registre).
Usage unique : routes/trajets.js:2 const axios = require("axios"); et lignes 9-11 const { data } = await axios.get(process.env.GEOCODAGE_URL, { params: { q: adresse, key: process.env.GEOCODAGE_CLE } });
```

**Remédiation** : Utiliser fetch natif : const url = new URL(process.env.GEOCODAGE_URL); url.search = new URLSearchParams({ q: adresse, key: process.env.GEOCODAGE_CLE }); const data = await (await fetch(url)).json(); puis retirer axios (ou supprimer l'appel, voir GREEN-003).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Architecture : limiter les dépendances

<a id="green-011"></a>

#### 🔵 GREEN-011 : Iframe OpenStreetMap sans loading="lazy" en bas de la page trajet

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `views/trajet.ejs:16` |

**Preuve**

```text
views/trajet.ejs:16 : <iframe src="https://www.openstreetmap.org/export/embed.html?bbox=-1.66,48.10,-1.62,48.13" width="100%" height="300"></iframe>
L'iframe est placée après le bloc des places et le bouton Réserver. La carte embarquée (HTML, JS, tuiles) est chargée même si l'utilisateur ne fait pas défiler la page.
```

**Remédiation** : Ajouter loading="lazy" à l'iframe, ou la remplacer par une image statique avec un lien « Ouvrir la carte ».

**Références** : https://web.dev/articles/iframe-lazy-loading

<a id="green-012"></a>

#### 🔵 GREEN-012 : Session créée et réécrite à chaque requête (resave et saveUninitialized à true)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `server.js:15` |

**Preuve**

```text
server.js:13-16 :
app.use(session({
  ...
  resave: true,
  saveUninitialized: true,
Toute visite, y compris celle d'un robot ou d'un visiteur anonyme, crée une session. Chaque requête, y compris le polling de GREEN-004, la réécrit dans le store.
```

**Remédiation** : Passer à resave: false et saveUninitialized: false pour ne créer une session qu'à la connexion. Monter le middleware session après les fichiers statiques et l'exclure de /api/places.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Back-end : limiter les traitements serveur inutiles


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
