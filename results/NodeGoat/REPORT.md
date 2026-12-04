# Rapport d'audit : `target/NodeGoat`

| | |
|---|---|
| Cible | `target/NodeGoat` (https://github.com/OWASP/NodeGoat.git @ c5cb68a) |
| Scan | 2026-12-04T09:23:19Z |
| Rapport généré | 2026-12-04T10:30:22Z |
| Findings retenus | **44** |

## Résumé exécutif

**Risque global : critique.** Toute personne qui s'inscrit sur le site peut prendre le contrôle du serveur (SEC-001). Au total, l'audit retient 44 problèmes : 1 critical, 13 high, 20 medium et 10 low.

**Les 3 actions prioritaires :**
1. Bloquer les injections de code et de requêtes : SEC-001 (exécution de code), SEC-002 (injection NoSQL), SEC-003 (SSRF) et SEC-004 (XSS stocké).
2. Supprimer les comptes et secrets publics : comptes admin par défaut (SEC-007), clé privée TLS commitée (SEC-012), mots de passe stockés en clair (SEC-008).
3. Ajouter les contrôles d'accès manquants (SEC-005, SEC-006), puis mettre à jour les dépendances vulnérables (SEC-009, SEC-010, SEC-011).

**État par axe :**
- **Sécurité** : 15 findings (1 critical, 11 high, 3 medium). C'est l'axe le plus urgent.
- **Accessibilité** : 15 findings (2 high, 11 medium, 2 low). Avec un lecteur d'écran, les formulaires d'inscription et de cotisations n'ont pas d'étiquette (A11Y-001, A11Y-002). Les contrastes sont aussi insuffisants.
- **Green IT** : 14 findings (6 medium, 8 low), aucun high. Gains rapides : compression HTTP (GREEN-001), cache des fichiers statiques (GREEN-002) et favicon de 326 Ko (GREEN-004).

**Limites :** Trivy, Semgrep, OSV-Scanner et les deux inventaires ont tous tourné, mais Semgrep a eu 10 erreurs d'analyse. L'analyse est seulement statique : le site n'a pas été lancé. Aucun finding n'a été rejeté. La sécurité est plafonnée à 15 findings, et plusieurs problèmes medium ou low ne figurent que dans les notes de l'axe.

## Compteurs par axe et par gravité

| Axe | 🔴 critical | 🟠 high | 🟡 medium | 🔵 low | ⚪ info | Total |
|---|---:|---:|---:|---:|---:|---:|
| Sécurité | 1 | 11 | 3 | 0 | 0 | **15** |
| Accessibilité | 0 | 2 | 11 | 2 | 0 | **15** |
| Green IT | 0 | 0 | 6 | 8 | 0 | **14** |
| **Total** | **1** | **13** | **20** | **10** | **0** | **44** |

Échelle du sujet : 🔴 critical = **critique** · 🟠 high et 🟡 medium = **majeure** · 🔵 low et ⚪ info = **mineure**.

## Top 10 (tous axes confondus)

| # | Gravité | Axe | ID | Problème | Emplacement | Source | Confiance |
|---:|---|---|---|---|---|---|---|
| 1 | 🔴 critical | Sécurité | [SEC-001](#sec-001) | Exécution de code arbitraire côté serveur via eval() sur req.body (contributions) | `app/routes/contributions.js:32` | semgrep | confirmed |
| 2 | 🟠 high | Sécurité | [SEC-007](#sec-007) | Comptes par défaut (dont admin) avec mots de passe en dur, créés automatiquement au déploiement | `artifacts/db-reset.js:18` | semgrep | confirmed |
| 3 | 🟠 high | Sécurité | [SEC-009](#sec-009) | marked 0.3.5 : contournement de sanitize (XSS) et ReDoS sur les memos saisis par les utilisateurs | `package-lock.json` | trivy | confirmed |
| 4 | 🟠 high | Sécurité | [SEC-010](#sec-010) | Driver mongodb 2.2.36 et bson 1.0.9 vulnérables (désérialisation, DoS), alimentés par du JSON utilisateur | `package-lock.json` | trivy | confirmed |
| 5 | 🟠 high | Sécurité | [SEC-011](#sec-011) | Pile Express obsolète : express 4.16.4, body-parser 1.18.3 et leurs dépendances (qs, path-to-regexp…) | `package-lock.json` | trivy | confirmed |
| 6 | 🟠 high | Sécurité | [SEC-012](#sec-012) | Clé privée RSA du certificat TLS commitée dans le dépôt et copiée dans l'image Docker | `artifacts/cert/server.key:1` | trivy | confirmed |
| 7 | 🟠 high | Sécurité | [SEC-002](#sec-002) | Injection NoSQL (JavaScript côté serveur MongoDB) via $where construit avec le paramètre threshold | `app/data/allocations-dao.js:78` | llm | likely |
| 8 | 🟠 high | Sécurité | [SEC-003](#sec-003) | SSRF : URL contrôlée par l'utilisateur passée à needle.get, réponse renvoyée telle quelle en HTML | `app/routes/research.js:16` | llm | likely |
| 9 | 🟠 high | Sécurité | [SEC-004](#sec-004) | XSS stocké : échappement automatique des templates Swig désactivé pour toute l'application | `server.js:137` | llm | likely |
| 10 | 🟠 high | Sécurité | [SEC-005](#sec-005) | Contrôle d'accès manquant : /benefits, prévu pour l'admin, lisible et modifiable par tout utilisateur connecté | `app/routes/index.js:55` | llm | likely |

## Détail par axe

### Sécurité (15 findings)

> Outils : Trivy 0.76.2, Semgrep 1.186.0 (72 fichiers analysés, 10 erreurs d'analyse, 35 résultats) et OSV-Scanner 2.7.1, tous au statut ok. Code lu : server.js, config/, app/routes/*, app/data/*, les sorties {{ }} de app/views/*, artifacts/ (db-reset.js, cert/), Dockerfile, docker-compose.yml, app.json et Procfile. test/ et node_modules sont exclus. Dépendances : Trivy signale 35 paquets, 12 sont retenus (marked, mongodb/bson et la pile express). Paquets écartés parce qu'aucune entrée utilisateur ne les atteint : les transitifs de forever (outil CLI du Procfile) minimist 0.0.10, ini 1.3.5, mixin-deep 1.3.1, set-value 0.4.3 et y18n 3.2.1 (CVSS 9.8, prototype pollution sur des arguments CLI ou de la configuration), ainsi que nconf, utile/i, kind-of, braces, micromatch, decode-uri-component, minimatch et brace-expansion ; fsevents 1.2.9 et tar 4.4.8 (optionnels macOS, absents de l'image Docker Linux) ; debug 2.2.0, ms 0.7.1 et helmet-csp 1.2.2 via helmet (require commenté, server.js:10) ; semver 5.6.0 via mongodb-core ; uglify-js 2.4.24 via swig ; swig 1.4.2 (CVE-2023-25345 : aucun nom de template n'est contrôlé par l'utilisateur, la migration est recommandée dans SEC-004) ; underscore 1.9.1 (CVE-2021-23358 : requis dans config/config.js:1 mais aucune fonction _. n'est appelée). OSV : 49 paquets vus uniquement par OSV (lodash, request, grunt, handlebars, ws…), tous en devDependencies aux versions signalées, donc écartés. Semgrep écarté : 5 liens http:// dans les tutoriels (documentation), 6 tags d'actions GitHub mutables (.github/workflows), 2 durcissements docker-compose (no-new-privileges, read_only), tous de gravité low et hors de la limite de 15. Constats de revue non retenus faute de place (medium ou low) : ReDoS sur bankRouting (app/routes/profile.js:59 /([0-9]+)+\#/), en-têtes de sécurité absents (helmet commenté, server.js:38-65), SSN, date de naissance et compte bancaire stockés en clair (app/data/profile-dao.js), injection de logs (app/routes/session.js:64), énumération des comptes par messages d'erreur distincts (session.js:85/94), pas de limitation des tentatives sur POST /login.

<a id="sec-001"></a>

#### 🔴 SEC-001 : Exécution de code arbitraire côté serveur via eval() sur req.body (contributions)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | confirmed | semgrep | `app/routes/contributions.js:32` |

**Preuve**

```text
Semgrep eval-detected et code-string-concat (lignes 32, 33, 34) :
32: const preTax = eval(req.body.preTax);
33: const afterTax = eval(req.body.afterTax);
34: const roth = eval(req.body.roth);
Route : app/routes/index.js:52 app.post("/contributions", isLoggedIn, contributionsHandler.handleContributionsUpdate);. L'inscription est ouverte (index.js:38 app.post("/signup", sessionHandler.handleSignup);) : un anonyme peut créer un compte, puis envoyer du JavaScript arbitraire dans preTax (ex. require('child_process').execSync(...)). Résultat : exécution de code à distance sur le serveur Node.
```

**Remédiation** : Supprimer eval() et convertir explicitement : const preTax = parseInt(req.body.preTax, 10); (idem pour afterTax et roth), puis valider le type et les bornes (0 à 30). Activer la règle ESLint no-eval.

**Références** : CWE-95, CWE-94, OWASP A03:2021

<a id="sec-007"></a>

#### 🟠 SEC-007 : Comptes par défaut (dont admin) avec mots de passe en dur, créés automatiquement au déploiement

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | semgrep | `artifacts/db-reset.js:18` |

**Preuve**

```text
Semgrep detected-bcrypt-hash aux lignes 19, 28 et 36 : hachés bcrypt en commentaire, chacun suivi du mot de passe en clair. Le script insère pourtant les comptes en clair :
15: "userName": "admin",
18: "password": "Admi***",
19: //"password" : "$2a$***", // Admi***
27: "password": "User***" (user1) ; 35: "password": "User***" (user2)
Le script s'exécute en production : app.json "postdeploy": "node artifacts/db-reset.js" et docker-compose.yml command: ... node artifacts/db-reset.js && npm start. Ces identifiants sont publics sur GitHub : n'importe qui peut prendre le compte admin sans authentification préalable. Gravité high et non critical : les droits admin se limitent aujourd'hui à /benefits.
```

**Remédiation** : Ne pas créer de comptes de démonstration en production : réserver db-reset.js aux environnements de test (retirer postdeploy de app.json et l'appel de la commande docker-compose). Si un admin initial est nécessaire, lire son mot de passe aléatoire dans une variable d'environnement, le stocker haché (bcrypt) et forcer son changement à la première connexion.

**Références** : CWE-798, CWE-1392, OWASP A07:2021

<a id="sec-009"></a>

#### 🟠 SEC-009 : marked 0.3.5 : contournement de sanitize (XSS) et ReDoS sur les memos saisis par les utilisateurs

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | trivy | `package-lock.json` |

**Preuve**

```text
marked@0.3.5 : dépendance directe (package.json "marked": "0.3.5", node_modules/marked non dev). Trivy : 7 vulnérabilités, CVSS max 7.5. Le paquet traite une entrée utilisateur : server.js:129 app.locals.marked = marked; et app/views/memos.html:31 {{ marked(doc.memo) }}, sur des memos saisis par n'importe quel utilisateur et affichés à tous. L'option sanitize: true (server.js:127) est contournable : liens javascript: (CVE-2016-10531), CVE-2017-1000427, entités HTML (NSWG-ECO-101). Le paquet est aussi exposé au ReDoS (CVE-2017-16114, CVE-2022-21680, CVE-2022-21681, CVE-2018-25110).
```

**Remédiation** : Mettre à jour marked vers 4.0.10 ou plus (idéalement la dernière version majeure). L'option sanitize a disparu : assainir la sortie HTML avec DOMPurify (isomorphic-dompurify) ou sanitize-html avant de l'afficher.

**Références** : CVE-2016-10531, CVE-2017-1000427, NSWG-ECO-101, CVE-2017-16114, CVE-2022-21680, CVE-2022-21681, CVE-2018-25110, OWASP A06:2021

<a id="sec-010"></a>

#### 🟠 SEC-010 : Driver mongodb 2.2.36 et bson 1.0.9 vulnérables (désérialisation, DoS), alimentés par du JSON utilisateur

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | trivy | `package-lock.json` |

**Preuve**

```text
mongodb@2.2.36 : dépendance directe (GHSA-mh5c-679w-hh4r, DoS). bson@1.0.9 est tiré par mongodb → mongodb-core (CVE-2020-7610, CVSS 9.8 ; CVE-2019-2391, 5.4). Trivy : 3 vulnérabilités, CVSS max 9.8. Le code vulnérable est atteignable : server.js:71 app.use(bodyParser.json()); accepte des objets, et app/routes/memos.js:13 memosDAO.insert(req.body.memo, ...) insère l'objet brut, dont la clé _bsontype est contrôlable. Gravité abaissée d'un cran (critical → high) : l'exécution de code suppose une désérialisation avec evalFunctions, que l'application n'utilise pas. Restent l'atteinte à l'intégrité des données et le DoS.
```

**Remédiation** : Mettre à jour mongodb vers 3.1.13 ou plus (qui tire bson 1.1.4 ou plus), idéalement vers la version 6.x maintenue (adapter les appels connect et insert). Forcer le type des entrées avant insertion (String(req.body.memo)).

**Références** : CVE-2020-7610, CVE-2019-2391, GHSA-mh5c-679w-hh4r, CWE-502, OWASP A06:2021

<a id="sec-011"></a>

#### 🟠 SEC-011 : Pile Express obsolète : express 4.16.4, body-parser 1.18.3 et leurs dépendances (qs, path-to-regexp…)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | trivy | `package-lock.json` |

**Preuve**

```text
Dépendances directes, utilisées dans server.js:3 et server.js:5 : express@4.16.4 et body-parser@1.18.3. Transitives d'express : qs@6.5.2, path-to-regexp@0.1.7, proxy-addr@2.0.4, send@0.16.2, serve-static@1.13.2, cookie@0.3.1 ; on-headers@1.0.1 vient d'express-session. Trivy : 16 vulnérabilités, CVSS max 9.1 (proxy-addr CVE-2026-90711, usurpation d'IP via trust proxy). Gravité abaissée d'un cran (critical → high) car trust proxy n'est pas configuré : cette CVE n'est pas atteignable. Restent atteignables sans authentification :
- qs CVE-2022-24999 (7.5) : blocage du processus via req.query ;
- body-parser CVE-2024-45590 et CVE-2026-111181 (7.5) : DoS, car les parseurs urlencoded et json sont actifs (server.js:71-75) ;
- path-to-regexp CVE-2024-45296, CVE-2024-52798 et CVE-2026-4867 : ReDoS sur les routes ;
- express CVE-2024-29041 et CVE-2024-43796 : gestion des redirections.
```

**Remédiation** : Mettre à jour express vers la dernière 4.x (4.21.2 ou plus) et body-parser vers 1.20.9 ou plus. Vérifier ensuite avec npm ls les versions minimales : qs 6.16.0, path-to-regexp 0.1.13, proxy-addr 2.0.8, send 0.19.0, serve-static 1.16.0, cookie 0.7.0, on-headers 1.1.0. Utiliser des overrides npm si nécessaire.

**Références** : CVE-2026-90711, CVE-2022-24999, CVE-2024-45590, CVE-2026-111181, CVE-2024-45296, CVE-2024-52798, CVE-2026-4867, CVE-2024-29041, CVE-2024-43796, CVE-2024-43799, CVE-2024-43800, CVE-2024-47764, OWASP A06:2021

<a id="sec-012"></a>

#### 🟠 SEC-012 : Clé privée RSA du certificat TLS commitée dans le dépôt et copiée dans l'image Docker

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | trivy | `artifacts/cert/server.key:1` |

**Preuve**

```text
Trivy private-key (HIGH, ligne 2) et Semgrep detected-private-key (ligne 1) : -----BEGIN RSA PRIVATE KEY----- puis MIIC*** (15 lignes). C'est une vraie clé, pas un exemple. Elle accompagne artifacts/cert/server.crt et sert au serveur HTTPS prévu dans server.js:25 key: fs.readFileSync(path.resolve(__dirname, "./artifacts/cert/server.key")), (bloc commenté pour l'instant). Le Dockerfile la copie dans l'image (COPY --chown=node . $WORKDIR ; artifacts/ n'est pas exclu par .dockerignore). Comme elle est publique, toute personne peut usurper le serveur ou déchiffrer le trafic si ce certificat est déployé.
```

**Remédiation** : Retirer la clé du dépôt et de l'historique (git filter-repo) et la considérer comme compromise : générer une nouvelle paire. La fournir au runtime par un gestionnaire de secrets ou un volume monté, et ajouter *.key à .gitignore et à .dockerignore.

**Références** : CWE-321, CWE-798, OWASP A02:2021

<a id="sec-002"></a>

#### 🟠 SEC-002 : Injection NoSQL (JavaScript côté serveur MongoDB) via $where construit avec le paramètre threshold

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `app/data/allocations-dao.js:78` |

**Preuve**

```text
78: $where: `this.userId == ${parsedUserId} && this.stocks > '${threshold}'`
threshold vient de la query, sans validation : app/routes/allocations.js:19-21 const { threshold } = req.query;, transmis tel quel ligne 23 allocationsDAO.getByUserIdAndThreshold(userId, threshold, ...). Avec threshold=1'; return 1 == '1, la requête renvoie les allocations de tous les utilisateurs. Avec threshold=0';while(true){}', elle bloque le serveur MongoDB. GET /allocations/:userId est accessible à tout compte, et l'inscription est ouverte.
```

**Remédiation** : Ne jamais construire $where avec une entrée utilisateur. Écrire const t = parseInt(threshold, 10);, vérifier 0 <= t <= 99, puis utiliser une requête déclarative { userId: parsedUserId, stocks: { $gt: t } }. Désactiver le JavaScript côté serveur MongoDB (security.javascriptEnabled: false).

**Références** : CWE-943, OWASP A03:2021

<a id="sec-003"></a>

#### 🟠 SEC-003 : SSRF : URL contrôlée par l'utilisateur passée à needle.get, réponse renvoyée telle quelle en HTML

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `app/routes/research.js:16` |

**Preuve**

```text
15: const url = req.query.url + req.query.symbol;
16: return needle.get(url, (error, newResponse, body) => {
25: res.write(body);
Le serveur appelle n'importe quelle URL fournie par le client (ex. /research?url=http://169.254.169.254/latest/meta-data/&symbol=x ou http://mongo:27017/) et renvoie le corps tel quel en Content-Type text/html. Un attaquant peut ainsi lire des services internes et déclencher un XSS réfléchi. GET /research n'est protégée que par isLoggedIn (app/routes/index.js:76).
```

**Remédiation** : Ne pas accepter d'URL du client : fixer l'URL de base côté serveur et n'y ajouter que encodeURIComponent(symbol), après validation par liste blanche (/^[A-Z]{1,5}$/). Bloquer les adresses privées et link-local. Ne pas réécrire le corps brut dans la réponse : l'échapper ou renvoyer du JSON.

**Références** : CWE-918, CWE-79, OWASP A10:2021

<a id="sec-004"></a>

#### 🟠 SEC-004 : XSS stocké : échappement automatique des templates Swig désactivé pour toute l'application

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `server.js:137` |

**Preuve**

```text
135: swig.setDefaults({
136:     // Autoescape disabled
137:     autoescape: false
Aucune variable {{ }} n'est échappée. Données utilisateur stockées puis affichées à d'autres comptes :
- app/views/benefits.html:51 <td>{{user.firstName}}</td> (page /benefits vue par l'admin ; firstName est modifiable par POST /profile)
- app/views/layout.html:75 {{firstName}} {{lastName}}
- app/views/memos.html:31 {{ marked(doc.memo) }} (memos de tous les utilisateurs, insérés par app/routes/memos.js:13 memosDAO.insert(req.body.memo, ...))
- app/views/profile.html:78 <a href="{{firstNameSafeString}}">
- app/views/login.html:110 value="{{userName}}" (XSS réfléchi)
Le cookie de session n'est pas httpOnly (SEC-014) : il peut être volé.
```

**Remédiation** : Supprimer autoescape: false (Swig échappe par défaut) et réserver |safe au HTML assaini. Passer le rendu Markdown des memos par un assainisseur (DOMPurify, sanitize-html). Swig n'est plus maintenu (CVE-2023-25345 sans correctif) : migrer vers Nunjucks ou EJS avec échappement activé. Ajouter une CSP (helmet.contentSecurityPolicy).

**Références** : CWE-79, OWASP A03:2021

<a id="sec-005"></a>

#### 🟠 SEC-005 : Contrôle d'accès manquant : /benefits, prévu pour l'admin, lisible et modifiable par tout utilisateur connecté

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `app/routes/index.js:55` |

**Preuve**

```text
55: app.get("/benefits", isLoggedIn, benefitsHandler.displayBenefits);
56: app.post("/benefits", isLoggedIn, benefitsHandler.updateBenefits);
Le middleware de rôle est défini (ligne 27 const isAdmin = sessionHandler.isAdminUserMiddleware;) mais n'est appliqué à aucune route. app/routes/benefits.js:30-35 met à jour benefitStartDate pour n'importe quel userId lu dans req.body. displayBenefits liste tous les utilisateurs non admin.
```

**Remédiation** : Ajouter isAdmin aux deux routes : app.get("/benefits", isLoggedIn, isAdmin, benefitsHandler.displayBenefits); et app.post("/benefits", isLoggedIn, isAdmin, benefitsHandler.updateBenefits);. Centraliser le contrôle de rôle côté serveur pour toute route d'administration.

**Références** : CWE-285, CWE-862, OWASP A01:2021

<a id="sec-006"></a>

#### 🟠 SEC-006 : IDOR : /allocations/:userId affiche les données financières de n'importe quel utilisateur

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `app/routes/allocations.js:16` |

**Preuve**

```text
16: const {
17:     userId
18: } = req.params;
L'identifiant vient de l'URL (app/routes/index.js:63 app.get("/allocations/:userId", isLoggedIn, allocationsHandler.displayAllocations);) et n'est jamais comparé à req.session.userId. Un utilisateur connecté obtient le nom et les allocations d'un autre compte en changeant l'entier (/allocations/1, /allocations/2…). Les identifiants sont séquentiels (app/data/user-dao.js, getNextSequence).
```

**Remédiation** : Prendre l'identifiant de la session (const { userId } = req.session;). À défaut, vérifier que req.params.userId === String(req.session.userId) et renvoyer 403 sinon.

**Références** : CWE-639, OWASP A01:2021

<a id="sec-008"></a>

#### 🟠 SEC-008 : Mots de passe stockés et comparés en clair, politique de mot de passe quasi inexistante

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `app/data/user-dao.js:25` |

**Preuve**

```text
25: password //received from request param
61: return fromDB === fromUser;
À l'inscription, le mot de passe reçu est inséré tel quel dans la collection users (ligne 45 usersCol.insert(user, ...)). Au login, il est comparé en clair (ligne 75 if (comparePassword(password, user.password)) {). Toute fuite de la base (cf. SEC-002, SEC-003) expose donc directement les mots de passe. La politique accepte un seul caractère : app/routes/session.js:144 const PASS_RE = /^.{1,20}$/;. bcrypt-nodejs est importé (ligne 1) mais n'est pas utilisé.
```

**Remédiation** : Hacher avec bcrypt ou argon2 : await bcrypt.hash(password, 12) à l'inscription et await bcrypt.compare(password, user.password) au login. Utiliser le paquet bcrypt maintenu, pas bcrypt-nodejs abandonné. Migrer les mots de passe existants, exiger au moins 12 caractères et limiter les tentatives sur POST /login.

**Références** : CWE-256, CWE-916, CWE-521, OWASP A02:2021, OWASP A07:2021

<a id="sec-013"></a>

#### 🟡 SEC-013 : Aucune protection CSRF sur les formulaires qui modifient l'état (profil bancaire, contributions, benefits, memos)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | semgrep | `server.js:15` |

**Preuve**

```text
Signal Semgrep : express-check-csurf-middleware-usage (server.js:15 const app = express();) et django-no-csrf-token sur les formulaires app/views/benefits.html:54, login.html:107 et memos.html:15. La règle vise Django, mais le constat reste valide. Le middleware est désactivé : server.js:7 // const csrf = require('csurf'); et server.js:107 app.use(csrf()); dans un bloc /* */. Les champs <input type="hidden" name="_csrf" value="{{csrftoken}}" /> (profile.html:73, contributions.html:91) restent vides, car res.locals.csrftoken n'est jamais défini. Un site tiers peut donc faire soumettre à une victime connectée POST /profile (bankAcc, bankRouting), /contributions, /benefits ou /memos. Le cookie de session n'a pas de SameSite.
```

**Remédiation** : Activer une protection CSRF (csurf est déprécié : utiliser csrf-csrf ou lusca). Exposer le jeton dans res.locals.csrftoken et l'ajouter à tous les formulaires POST, y compris memos et benefits. Définir cookie.sameSite: 'lax' ou 'strict' sur la session.

**Références** : CWE-352, OWASP A01:2021

<a id="sec-014"></a>

#### 🟡 SEC-014 : Cookie de session non sécurisé (ni httpOnly, ni secure, nom par défaut), servi en HTTP clair avec un secret en dur

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | semgrep | `server.js:78` |

**Preuve**

```text
Signal Semgrep :
- express-cookie-session-no-httponly, no-secure, no-expires, no-domain, no-path et default-name (server.js:78 app.use(session({) ;
- using-http-server (server.js:145 http.createServer(app).listen(port, () => {).
Les options du cookie sont commentées (lignes 95-99 cookie: { httpOnly: true ...) : le cookie connect.sid est lisible en JavaScript (vol possible via les XSS de SEC-004) et circule en clair. Constats complémentaires lus dans le code :
- secret: cookieSecret (ligne 82) prend la valeur en dur de config/env/all.js:8 cookieSecret: "sess***". config/env/production.js est vide : ce secret sert donc en production, et config/config.js:13 l'écrit dans les logs ;
- aucun req.session.regenerate() au login (app/routes/session.js:116 req.session.userId = user._id;) : fixation de session possible.
```

**Remédiation** : Configurer session({ name: 'sessionId', secret: process.env.SESSION_SECRET, cookie: { httpOnly: true, secure: true, sameSite: 'lax', maxAge: 30 * 60 * 1000 } }). Servir en HTTPS, directement ou derrière un proxy TLS avec app.set('trust proxy', 1). Régénérer la session à la connexion (req.session.regenerate) et ne plus écrire la configuration dans les logs.

**Références** : CWE-1004, CWE-614, CWE-319, CWE-798, CWE-384, OWASP A07:2021, OWASP A02:2021

<a id="sec-015"></a>

#### 🟡 SEC-015 : Redirection ouverte via le paramètre url de /learn

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | semgrep | `app/routes/index.js:72` |

**Preuve**

```text
Semgrep express-open-redirect :
70: app.get("/learn", isLoggedIn, (req, res) => {
71:     // Insecure way to handle redirects by taking redirect url from query string
72:     return res.redirect(req.query.url);
Un lien /learn?url=https://<domaine-attaquant> envoyé à un utilisateur connecté le redirige depuis le domaine légitime vers un domaine arbitraire (hameçonnage, vol d'identifiants).
```

**Remédiation** : Rediriger seulement vers une liste blanche définie côté serveur (ex. const target = LEARN_LINKS[req.query.id]; if (!target) return res.status(400).end(); res.redirect(target);). À défaut, n'accepter que des chemins relatifs qui commencent par '/' et pas par '//'.

**Références** : CWE-601, OWASP A01:2021


### Accessibilité (15 findings)

> 11/24 fichiers d'interface lus en entier : app/views/layout.html, login.html, signup.html, dashboard.html, contributions.html, allocations.html, benefits.html, memos.html, profile.html, research.html, error-template.html. Les 13 pages app/views/tutorial/* sont ignorées : c'est la documentation pédagogique OWASP, et l'application a de vraies pages. Contrastes : lecture de app/assets/vendor/bootstrap/bootstrap.css (Bootstrap 3.0.0) et de app/assets/vendor/theme/sb-admin.css, inclus malgré vendor/ car servis en production (layout.html:13-16). sb-admin.css ne surcharge aucune des couleurs mises en cause. Tous les ratios ont été calculés avec scripts/contrast.py. Lu aussi : app/assets/js/chart/chart-data-morris.js (graphique du tableau de bord). Limites de l'analyse statique : pas de rendu. Le DOM produit par jQuery, bootstrap.js et Morris/Raphael n'a pas été évalué, ni l'ordre et la visibilité du focus, ni le zoom/reflow, ni les messages d'erreur dynamiques. Aucune gravité critical : aucun parcours n'est totalement bloqué, car les labels de la page de connexion sont corrects et les placeholders donnent un nom de secours à la plupart des champs.

<a id="a11y-001"></a>

#### 🟠 A11Y-001 : Inscription : les labels Password et Email pointent vers un mauvais id, deux champs sans étiquette

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `app/views/signup.html:90` |

**Preuve**

```text
app/views/signup.html:90-91
<label for="lastname">Password</label>
<input type="password" class="form-control" id="password" name="password" value="{{password}}" placeholder="Enter password">

app/views/signup.html:95-96
<label for="verify">Verify Password</label>
<input type="password" class="form-control" id="verify" name="verify" value="{{verify}}" placeholder="Enter password">

app/views/signup.html:101-102
<label for="verify">Email (Optional)</label>
<input type="email" class="form-control" id="email" name="email" value="{{email}}" placeholder="Enter email">

Aucun élément n'a l'id "lastname" : l'id du champ nom est "lastName", et les id sont sensibles à la casse. Le champ mot de passe n'a donc pas d'étiquette. Le champ email n'en a pas non plus. Le champ verify reçoit deux labels (nom accessible « Verify Password Email (Optional) »). Seul le placeholder sert de nom de secours.
```

**Remédiation** : Corriger les attributs for pour qu'ils correspondent aux id des champs :
<label for="password">Password</label>
<input type="password" class="form-control" id="password" name="password" placeholder="Enter password">
<label for="email">Email (Optional)</label>
<input type="email" class="form-control" id="email" name="email" placeholder="Enter email">

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 3.3.2 Étiquettes ou instructions (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 11.1, RGAA 4.1 — 11.2

<a id="a11y-002"></a>

#### 🟠 A11Y-002 : 7 champs sans étiquette dans 5 formulaires, dont les 3 champs de modification des cotisations

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `app/views/contributions.html:67` |

**Preuve**

```text
app/views/contributions.html:67 <input type="text" name="preTax" value="0"></input>
app/views/contributions.html:75 <input type="text" name="roth" value="0"></input>
app/views/contributions.html:83 <input type="text" name="afterTax" value="0"></input>
Ces trois champs n'ont ni id, ni label, ni aria-label, ni placeholder : un lecteur d'écran annonce seulement « zone de texte, 0 ». Les en-têtes du tableau ne sont pas associés aux champs.
app/views/allocations.html:22 <input type="text" class="form-control" placeholder="Stocks Threshold" name="threshold" />
app/views/research.html:18 <input type="text" class="form-control" placeholder="Stock Symbol" name="symbol" />
app/views/memos.html:18 <textarea class="form-control" name="memo"></textarea>
app/views/benefits.html:57 <input type="date" class="form-control" name="benefitStartDate" value="{{user.benefitStartDate}}"></input> (répété pour chaque ligne du tableau)
```

**Remédiation** : Associer une étiquette à chaque champ.
Contributions : <label for="preTax" class="sr-only">New Employee Pre-Tax contribution percent</label><input type="text" id="preTax" name="preTax" value="0">. Faire de même pour roth et afterTax, et passer la première cellule de chaque ligne en <th scope="row">.
Mémos : <label for="memo">Memo</label><textarea class="form-control" id="memo" name="memo"></textarea>
Allocations : <label for="threshold">Stocks Threshold (%)</label><input type="text" class="form-control" id="threshold" name="threshold">
Research : <label for="symbol">Stock Symbol</label><input type="text" class="form-control" id="symbol" name="symbol">
Benefits : <input type="date" class="form-control" name="benefitStartDate" aria-label="Benefits start date for {{user.firstName}} {{user.lastName}}">

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 3.3.2 Étiquettes ou instructions (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 11.1

<a id="a11y-003"></a>

#### 🟡 A11Y-003 : Logo OWASP sans attribut alt sur la page de connexion

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `app/views/login.html:67` |

**Preuve**

```text
app/views/login.html:66-67
<div style="text-align: center; padding: 30px">
    <img src="/images/owasplogo.png" height="80px">
C'est la seule balise <img> des vues applicatives. Sans alt, certains lecteurs d'écran lisent le nom du fichier (« owasplogo.png »).
```

**Remédiation** : <img src="/images/owasplogo.png" height="80" alt="OWASP">
Si le logo est jugé purement décoratif : alt="".

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 1.1

<a id="a11y-004"></a>

#### 🟡 A11Y-004 : 4 liens sans intitulé (icône seule ou contenu vide) sur la connexion et le tableau de bord

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `app/views/login.html:42` |

**Preuve**

```text
app/views/login.html:42 <a href="#" class="dropdown-toggle" data-toggle="dropdown" style="font-size: larger"><i class="fa fa-info-circle"></i></a>
L'icône Font Awesome 4 est injectée en CSS (::before) et le lien ne contient aucun texte : ce lien, qui ouvre la présentation de l'application, n'a pas de nom accessible.
app/views/dashboard.html:45-46
<a href="#">
    <div class="panel-footer announcement-bottom">
Les div enfants (lignes 48-53) sont vides.
app/views/dashboard.html:72-73 et app/views/dashboard.html:92-93 : même motif, un <a href="#"> contenant un <div class="panel-footer announcement-bottom"> vide. Ce sont trois arrêts de tabulation sans intitulé ni destination.
```

**Remédiation** : Connexion : <a href="#" class="dropdown-toggle" data-toggle="dropdown" aria-label="About OWASP NodeGoat"><i class="fa fa-info-circle" aria-hidden="true"></i></a>
Tableau de bord : supprimer les <a href="#"> vides (garder seulement <div class="panel-footer announcement-bottom"></div>), ou leur donner une vraie destination et un texte visible.

**Références** : WCAG 2.2 — 2.4.4 Fonction du lien (selon le contexte) (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 6.1, RGAA 4.1 — 6.2

<a id="a11y-005"></a>

#### 🟡 A11Y-005 : Aucune page n'a de h1 : titre du layout commenté, contenu qui commence en h3, faux titres

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `app/views/layout.html:95` |

**Preuve**

```text
app/views/layout.html:95 <!-- <h1> <small>{% block title %}{% endblock %}</small></h1> -->
app/views/layout.html:97 <li class="active"><i class="fa"></i> {% block title %}{% endblock %}</li> (le nom de la page n'apparaît que dans un fil d'Ariane)
Le premier titre de chaque page est un h3 : dashboard.html:107, contributions.html:35, profile.html:35, allocations.html:8, memos.html:8, research.html:8, signup.html:68 <h3 class="panel-title">Enter sign up information</h3>
benefits.html : aucun titre hN.
login.html : aucun titre hN. Le nom de l'application est un faux titre (login.html:87 <span style="font-size: x-large">).
Autres faux titres : contributions.html:109 <strong>Reminder:</strong> dans un .panel-heading, allocations.html:35 <strong>Asset Allocations for {{allocation.firstName}} {{allocation.lastName}}</strong>
```

**Remédiation** : layout.html : rétablir le titre principal, <h1>{% block title %}{% endblock %}</h1>.
Passer les titres de panneau en h2 : <h2 class="panel-title">Edit Profile</h2>.
login.html : <h1><span class="fa fa-bullseye" aria-hidden="true"></span>Retire<b>Easy</b></h1>
Remplacer <strong>Reminder:</strong> et <strong>Asset Allocations for …</strong> par des h2 ou h3 stylés avec la classe panel-title.

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 2.4.6 En-têtes et étiquettes (AA), RGAA 4.1 — 9.1

<a id="a11y-006"></a>

#### 🟡 A11Y-006 : Titre de page (&lt;title>) identique sur toutes les pages applicatives

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `app/views/layout.html:10` |

**Preuve**

```text
app/views/layout.html:10 <title>OWASP Node.js Goat Project</title>
Ce titre est statique et partagé par dashboard, contributions, allocations, memos, profile, research et benefits, qui font tous {% extends "./layout.html" %}. Le nom de chaque page existe pourtant déjà dans {% block title %} (layout.html:97).
app/views/login.html:10 et app/views/signup.html:10 : <title>OWASP Node Goat</title>. La connexion et l'inscription ont le même titre.
```

**Remédiation** : Rendre le titre propre à chaque page. Dans layout.html : <title>{% block pagetitle %}{% endblock %} - RetireEasy</title>. Dans chaque vue : {% block pagetitle %}Contributions{% endblock %}. On peut aussi passer une variable pageTitle depuis le contrôleur.
login.html : <title>Login - RetireEasy</title>. signup.html : <title>Sign up - RetireEasy</title>.

**Références** : WCAG 2.2 — 2.4.2 Titre de page (A), RGAA 4.1 — 8.6

<a id="a11y-007"></a>

#### 🟡 A11Y-007 : Ni lien d'évitement ni zone &lt;main> : la navigation latérale est à traverser sur chaque page

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `app/views/layout.html:91` |

**Preuve**

```text
app/views/layout.html:22-27
<body>

    <div id="wrapper">

        <!-- Sidebar -->
        <nav class="navbar navbar-inverse navbar-fixed-top" role="navigation">
app/views/layout.html:47 <ul class="nav navbar-nav side-nav">. Elle contient 8 liens pour un utilisateur non admin (lignes 52-67), plus le lien de marque, le bouton de menu et le menu utilisateur.
app/views/layout.html:91 <div id="page-wrapper">
Aucun lien d'évitement ni élément <main>/role="main" dans layout.html, login.html et signup.html (fichiers lus en entier).
```

**Remédiation** : Premier enfant de <body> : <a href="#page-wrapper" class="skip-link">Skip to main content</a>, masqué hors focus via CSS (.skip-link { position: absolute; left: -9999px; } .skip-link:focus { left: 10px; top: 10px; z-index: 2000; }).
Remplacer <div id="page-wrapper"> par <main id="page-wrapper" tabindex="-1">.

**Références** : WCAG 2.2 — 2.4.1 Contourner des blocs (A), RGAA 4.1 — 12.6, RGAA 4.1 — 12.7

<a id="a11y-008"></a>

#### 🟡 A11Y-008 : Contraste insuffisant des boutons et liens Bootstrap 3.0.0 (3.33:1 à 3.96:1), dont le Submit de la connexion

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `app/views/login.html:124` |

**Preuve**

```text
app/views/login.html:124 <button type="submit" class="btn btn-danger">Submit</button>
bootstrap.css:1962-1964 .btn-danger { color: #ffffff; background-color: #d9534f; } : 3.96:1 selon scripts/contrast.py (texte de 14px en graisse normale, seuil 4.5:1)
.btn-primary (bootstrap.css:1888-1890), #ffffff sur #428bca : 3.63:1. Concerne signup.html:105, allocations.html:26, memos.html:22, research.html:22.
a { color: #428bca; } (bootstrap.css:210-211) sur le fond .panel #ffffff (bootstrap.css:4463) : 3.63:1. Concerne login.html:120 « New user? Sign Up » et profile.html:78. Sur le fond .well #f5f5f5 (bootstrap.css:4647) : 3.33:1, signup.html:45 « Already a user? <a href="/login">Login</a> ».
Justification vendor/ : app/assets/vendor/bootstrap/bootstrap.css est servi en production (layout.html:13, login.html:13, signup.html:13) et sb-admin.css ne surcharge pas ces couleurs.
```

**Remédiation** : Surcharger ces couleurs dans une feuille propre à l'application, chargée après bootstrap.css :
.btn-danger { background-color: #c9302c; } /* 5.33:1 avec #ffffff */
.btn-primary { background-color: #337ab7; } /* 4.56:1 */
a { color: #2a6496; } /* 6.25:1 sur #ffffff, 5.73:1 sur #f5f5f5 */

**Références** : WCAG 2.2 — 1.4.3 Contraste (minimum) (AA), RGAA 4.1 — 3.2

<a id="a11y-009"></a>

#### 🟡 A11Y-009 : Messages d'alerte et en-têtes de panneaux sous 4.5:1 (2.50:1 à 3.94:1), dont l'erreur de connexion

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `app/views/login.html:99` |

**Preuve**

```text
app/views/login.html:99 <div class="alert alert-dismissable alert-danger"> (affiche {{loginError}})
.alert-danger (bootstrap.css:4254-4257), #b94a48 sur #f2dede : 3.94:1. Même couleur pour signup.html:55, contributions.html:18, profile.html:22, et pour .panel-danger (bootstrap.css:4618-4620) dans dashboard.html:4 et dashboard.html:80.
.panel-warning > .panel-heading (bootstrap.css:4604-4606), #c09853 sur #fcf8e3 : 2.50:1. Concerne dashboard.html:60, « Required Retirement Income / Month » en 14px. Le montant « $20,600 » en 50px échoue aussi au seuil de 3:1.
.panel-info > .panel-heading (bootstrap.css:4632-4634), #3a87ad sur #d9edf7 : 3.32:1. Concerne contributions.html:35 et profile.html:35 (h3.panel-title en 16px). Le lien #428bca sur #d9edf7 donne 3.01:1 (login.html:79 « Tutorial Guide: Learn OWASP Top 10 »).
.panel-success > .panel-heading et .alert-success (bootstrap.css:4590-4592 et 4221-4224), #468847 sur #dff0d8 : 3.61:1. Concerne dashboard.html:33, contributions.html:8, profile.html:8.
.panel-primary > .panel-heading (bootstrap.css:4576-4578), #ffffff sur #428bca : 3.63:1. Concerne dashboard.html:105.
Tous les ratios viennent de scripts/contrast.py. bootstrap.css (vendor/) est servi en production via layout.html:13.
```

**Remédiation** : Surcharger ces couleurs dans une feuille propre à l'application, chargée après bootstrap.css (valeurs reprises de Bootstrap 3.3+) :
.alert-danger, .panel-danger > .panel-heading { color: #a94442; } /* 4.53:1 sur #f2dede */
.panel-warning > .panel-heading { color: #8a6d3b; } /* 4.54:1 sur #fcf8e3 */
.panel-info > .panel-heading { color: #31708f; } /* 4.53:1 sur #d9edf7 */
.panel-info > .panel-heading a { color: #2a6496; } /* 5.18:1 */
.alert-success, .panel-success > .panel-heading { color: #3c763d; } /* 4.57:1 sur #dff0d8 */
.panel-primary > .panel-heading { background-color: #337ab7; } /* 4.56:1 avec #ffffff */

**Références** : WCAG 2.2 — 1.4.3 Contraste (minimum) (AA), RGAA 4.1 — 3.2

<a id="a11y-010"></a>

#### 🟡 A11Y-010 : Texte gris #999999 illisible : titre de page à 2.61:1 et placeholders à 2.85:1

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `app/views/layout.html:97` |

**Preuve**

```text
app/views/layout.html:97 <li class="active"><i class="fa"></i> {% block title %}{% endblock %}</li> (seul titre visible de chaque page)
.breadcrumb { background-color: #f5f5f5; } (bootstrap.css:3868) et .breadcrumb > .active { color: #999999; } (bootstrap.css:3879-3880) : 2.61:1 selon scripts/contrast.py (texte de 14px, seuil 4.5:1)
.form-control::-webkit-input-placeholder { color: #999999; } (bootstrap.css:1553-1554, idem pour -moz et -ms) sur .form-control { background-color: #ffffff; } (bootstrap.css:1565) : 2.85:1. Le placeholder est la seule indication visible des champs allocations.html:22 (« Stocks Threshold ») et research.html:18 (« Stock Symbol »).
bootstrap.css (vendor/) est servi en production via layout.html:13.
```

**Remédiation** : .breadcrumb > .active { color: #666666; } /* 5.27:1 sur #f5f5f5 */
.form-control::-webkit-input-placeholder, .form-control::-moz-placeholder, .form-control:-ms-input-placeholder { color: #767676; } /* 4.54:1 sur #ffffff */
Idéalement, afficher le nom de la page dans un vrai <h1> (voir A11Y-005) et ajouter des labels visibles (voir A11Y-002).

**Références** : WCAG 2.2 — 1.4.3 Contraste (minimum) (AA), RGAA 4.1 — 3.2

<a id="a11y-011"></a>

#### 🟡 A11Y-011 : Aucun attribut autocomplete sur les champs d'identité (inscription, connexion, profil)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `app/views/signup.html:75` |

**Preuve**

```text
Aucun attribut autocomplete dans app/views/*.html (grep sans résultat).
app/views/signup.html:75 <input type="text" class="form-control" id="userName" value="{{userName}}" name="userName" placeholder="Enter user name">
Autres champs concernés : signup.html:80 (firstName), signup.html:86 (lastName), signup.html:91 (password), signup.html:96 (verify), signup.html:102 (email), login.html:110 (userName), login.html:115 (password), profile.html:41 (firstName), profile.html:45 (lastName), profile.html:53 (dob), profile.html:66 (address), profile.html:70 (website).
```

**Remédiation** : Ajouter l'attribut autocomplete qui convient : userName -> autocomplete="username", firstName -> "given-name", lastName -> "family-name", email -> "email", password et verify de l'inscription -> "new-password", password de la connexion -> "current-password", dob -> "bday", address -> "street-address", website -> "url".
Exemple : <input type="text" class="form-control" id="firstName" name="firstName" autocomplete="given-name">

**Références** : WCAG 2.2 — 1.3.5 Identifier la finalité des champs (AA), RGAA 4.1 — 11.13

<a id="a11y-013"></a>

#### 🟡 A11Y-013 : Page d'erreur interne sans attribut lang sur &lt;html>

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `app/views/error-template.html:2` |

**Preuve**

```text
app/views/error-template.html:1-5
<!doctype HTML>
<html>

<head>
    <title>Internal Error</title>
Ce gabarit est rendu par app/routes/error.js:10 : res.render("error-template", {
```

**Remédiation** : <html lang="en">, comme dans layout.html, login.html et signup.html.

**Références** : WCAG 2.2 — 3.1.1 Langue de la page (A), RGAA 4.1 — 8.3

<a id="a11y-012"></a>

#### 🟡 A11Y-012 : Graphique de performance du tableau de bord sans alternative textuelle ni données équivalentes

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | possible | llm | `app/views/dashboard.html:110` |

**Preuve**

```text
app/views/dashboard.html:107 <h3 class="panel-title"><i class="fa fa-bar-chart-o"></i> Portfolio Performance Statistics</h3>
app/views/dashboard.html:110 <div id="morris-chart-area"></div>
app/assets/js/chart/chart-data-morris.js:11-13
Morris.Area({
    // ID of the element in which to draw the chart.
    element: "morris-chart-area",
Le graphique est dessiné en SVG par Morris/Raphael dans un div vide. Il n'a ni role="img", ni aria-label, ni tableau ou résumé textuel des valeurs (série de soldes « balance » par date). Le rendu JS n'a pas été évalué.
```

**Remédiation** : <div id="morris-chart-area" role="img" aria-label="Portfolio balance over the last three years"></div>
Ajouter ensuite les données sous forme accessible, par exemple : <details><summary>Chart data</summary><table><caption>Portfolio balance</caption><tr><th scope="col">Date</th><th scope="col">Balance</th></tr>…</table></details>, alimenté par le même tableau que chart-data-morris.js.

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 1.1, RGAA 4.1 — 1.6

<a id="a11y-014"></a>

#### 🔵 A11Y-014 : Boutons de fermeture des alertes nommés seulement par le caractère ×

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `app/views/login.html:100` |

**Preuve**

```text
app/views/login.html:100 <button type="button" class="close" data-dismiss="alert">&times;</button>
Le même bouton se trouve dans signup.html:56, contributions.html:9, contributions.html:19, profile.html:9, profile.html:23, benefits.html:9 et benefits.html:19. Son nom accessible est le caractère « × », que les lecteurs d'écran lisent « multiplication » ou « fois ».
```

**Remédiation** : <button type="button" class="close" data-dismiss="alert" aria-label="Close"><span aria-hidden="true">&times;</span></button>

**Références** : WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 11.9

<a id="a11y-015"></a>

#### 🔵 A11Y-015 : Formulaire d'envoi de mémo déclaré comme zone de recherche (role="search")

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `app/views/memos.html:15` |

**Preuve**

```text
app/views/memos.html:15 <form action="/memos" method="post" role="search">
Ce formulaire envoie un mémo (titre « Send a memo », memos.html:9), mais il apparaît comme zone de recherche dans la liste des régions des lecteurs d'écran.
```

**Remédiation** : Retirer role="search" et nommer le formulaire par son titre : <h3 class="panel-title" id="memo-title">Send a memo</h3> … <form action="/memos" method="post" aria-labelledby="memo-title">

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 12.6


### Green IT (14 findings)

> Mesuré : inventaire scan.sh (images > 200 Ko, JS/CSS > 100 Ko, dépendances npm de production avec tailles du registre). Le dossier app/assets/vendor/ est exclu par scan.sh mais servi en production par express.static (server.js:121) : ses fichiers ont été mesurés à part (wc -c, lecture seule). Code lu : server.js, config/, app/data/*, app/routes/*, app/views/* (layout.html, login, signup, tutorial/layout.html et pages du tutoriel), app/assets/js/*, Dockerfile, docker-compose.yml, app.json. Aucun polling ni timer réseau trouvé (setInterval/setTimeout n'apparaissent que dans le texte du tutoriel). Limites : aucune mesure à l'exécution (serveur non lancé, pas de Lighthouse ni de mesure réseau réelle), configuration de l'hébergement et d'un éventuel reverse proxy inconnue (compression ou cache possibles en amont), volumétrie MongoDB inconnue, tailles npm issues du registre (paquet seul, hors dépendances transitives). Dossiers test/ et devDependencies écartés.

<a id="green-004"></a>

#### 🟡 GREEN-004 : favicon.ico de 326 Ko servi à tous les visiteurs (format ICO > 50 Ko)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | scan.sh | `app/assets/favicon.ico` |

**Preuve**

```text
raw/green_inventory.json heavy_images : {"file": "app/assets/favicon.ico", "size_bytes": 334342, "size_kb": 326, "format": "ico"}.
Servi sur toutes les pages : server.js:68 `    app.use(favicon(__dirname + "/app/assets/favicon.ico"));`. Les navigateurs demandent /favicon.ico par défaut (aucune balise <link rel="icon"> dans les vues). serve-favicon fixe par défaut un cache d'un an : le coût est payé une fois par navigateur, mais il s'agit de 326 Ko pour une icône affichée en 16 à 32 px.
```

**Remédiation** : Régénérer favicon.ico avec uniquement les tailles 16x16, 32x32 et 48x48 (ex. `magick logo.png -define icon:auto-resize=48,32,16 favicon.ico`), visez moins de 10 Ko. Ajouter si besoin une icône vectorielle via `<link rel="icon" href="/favicon.svg" type="image/svg+xml">`.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Contenus, https://web.dev/articles/choose-the-right-image-format

<a id="green-001"></a>

#### 🟡 GREEN-001 : Aucune compression HTTP (gzip/brotli) des réponses du serveur Express

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `server.js:15` |

**Preuve**

```text
server.js, middlewares enregistrés :
15: const app = express(); // Web framework to handle routing requests
68:     app.use(favicon(__dirname + "/app/assets/favicon.ico"));
71:     app.use(bodyParser.json());
78:     app.use(session({
121:    app.use(express.static(`${__dirname}/app/assets`));
grep -iE "compression|gzip|brotli" sur server.js, package.json, config/ et app/routes/ : aucune occurrence. Le paquet compression ne figure pas dans les dependencies.
Texte servi non compressé sur chaque page du layout (wc -c) : bootstrap.css 125094 o, jquery.min.js 93099 o, raphael-min.js 92133 o, morris-0.4.3.min.js 32156 o, bootstrap.js 27913 o, bootstrap-tour.js 24020 o, font-awesome.min.css 18079 o, soit environ 412 Ko de JS/CSS, plus le HTML rendu par swig à chaque requête.
```

**Remédiation** : Ajouter le middleware compression juste après la création de l'app : `const compression = require("compression"); app.use(compression());` (avant favicon, static et les routes). Autre solution : activer gzip/brotli sur le reverse proxy (nginx : `gzip on; gzip_types text/css application/javascript image/svg+xml;`). Pour les assets statiques, servir des versions pré-compressées (.br/.gz) produites au build.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Backend, https://web.dev/articles/reduce-network-payloads-using-text-compression

<a id="green-002"></a>

#### 🟡 GREEN-002 : Assets statiques servis sans durée de cache (express.static sans maxAge)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `server.js:121` |

**Preuve**

```text
121:    app.use(express.static(`${__dirname}/app/assets`));
Aucune option maxAge/immutable ni en-tête Cache-Control dans server.js. La seule occurrence de maxAge est le commentaire ligne 94 `        // TODO: Add "maxAge"`, qui concerne le cookie de session. Par défaut serve-static envoie `Cache-Control: public, max-age=0`, donc chaque vue d'une page du layout (app/views/layout.html) revalide 11 ressources (4 CSS lignes 13-18, 7 JS lignes 111-122) plus la police Font Awesome, soit une douzaine de requêtes conditionnelles par page.
```

**Remédiation** : Déclarer une durée de cache longue pour les assets versionnés : `app.use(express.static(`${__dirname}/app/assets`, { maxAge: "365d", immutable: true }));` et versionner les URL (nom de fichier avec empreinte ou `?v=` dans les vues) pour invalider le cache lors d'une mise à jour. Sans versionnement, `maxAge: "7d"` supprime déjà les revalidations à chaque page.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Frontend, https://web.dev/articles/http-cache

<a id="green-003"></a>

#### 🟡 GREEN-003 : Raphael, Morris et Bootstrap Tour chargés sur toutes les pages alors qu'ils servent à une page ou à aucune

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `app/views/layout.html:116` |

**Preuve**

```text
app/views/layout.html, hérité par 7 vues (dashboard, contributions, allocations, memos, profile, research, benefits) :
113:    <script src="/vendor/bootstrap/bootstrap-tour.js"></script>
116:    <script src="/vendor/chart/raphael-min.js"></script>
117:    <script src="/vendor/chart/morris-0.4.3.min.js"></script>
119:    <script src="/js/chart/chart-data-morris.js"></script>
122:    <script src="/js/tour/redirects-steps.js"></script>
Le graphique n'existe que dans app/views/dashboard.html:110 `<div id="morris-chart-area"></div>`, et app/assets/js/chart/chart-data-morris.js:6 teste `if ($("#morris-chart-area").length > 0) {`. app/assets/js/tour/redirects-steps.js:25 écoute `$("#redirects-tour")`, un id absent de toutes les vues (grep "redirects-tour" app/views : 0 résultat).
Tailles (wc -c) : raphael-min.js 92133 o + morris-0.4.3.min.js 32156 o + chart-data-morris.js 3718 o, soit 128 Ko inutiles sur 6 pages sur 7. bootstrap-tour.js 24020 o + bootstrap-tour.css 1888 o (ligne 18) + redirects-steps.js 648 o, soit 26 Ko inutiles sur toutes les pages. Fichiers de vendor/ inclus malgré l'exclusion par défaut, car servis en production par express.static.
```

**Remédiation** : Retirer raphael-min.js, morris-0.4.3.min.js et chart-data-morris.js du layout et les charger uniquement depuis dashboard.html, via un bloc dédié (`{% block scripts %}{% endblock %}` dans layout.html, rempli par dashboard.html seulement). Supprimer bootstrap-tour.js, bootstrap-tour.css et redirects-steps.js tant qu'aucun élément #redirects-tour n'existe. À terme, remplacer Raphael+Morris par un graphique SVG natif ou une bibliothèque légère.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Frontend, https://web.dev/articles/remove-unused-code

<a id="green-005"></a>

#### 🟡 GREEN-005 : Page Memos : tous les mémos chargés sans limite ni pagination, Markdown re-rendu à chaque affichage

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `app/data/memos-dao.js:28` |

**Preuve**

```text
app/data/memos-dao.js:28-30 :
        memosCol.find({}).sort({
            timestamp: -1
        }).toArray((err, memos) => {
app/views/memos.html:28 et 31 :
        {% for doc in memosList %}
                {{ marked(doc.memo) }}
La collection memos est partagée par tous les utilisateurs et croît sans borne. Aucun limit()/skip() ni index sur timestamp dans le code (grep "limit(|createIndex" sur app/, artifacts/, config/ : 0 résultat). La route POST /memos relit et re-rend toute la liste après chaque insertion (app/routes/memos.js:15 `            this.displayMemos(req, res, next);`).
```

**Remédiation** : Paginer et limiter : `memosCol.find({}).sort({ timestamp: -1 }).skip(page * 20).limit(20)` avec un index `memosCol.createIndex({ timestamp: -1 })`. Convertir le Markdown une seule fois à l'insertion (stocker `html: marked(memo)` à côté de `memo` dans MemosDAO.insert) plutôt qu'à chaque rendu de la liste.

**Références** : creedengo GCI13 — Prefer API collections with pagination, creedengo GCI24 — Limit the number of returns for a SQL query

<a id="green-006"></a>

#### 🟡 GREEN-006 : 9 vidéos YouTube intégrées dans le tutoriel sans loading="lazy" ni façade

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `app/views/tutorial/a1.html:79` |

**Preuve**

```text
app/views/tutorial/a1.html:79 :
                        <iframe width="560" height="315" src="//www.youtube.com/embed/krOx9QWwcYw?rel=0" frameborder="0" allowfullscreen></iframe>
Autres occurrences, même motif sans attribut loading : a1.html:98, a3.html:157, a4.html:32, a5.html:86, a7.html:30, a8.html:42, a10.html:31, ssrf.html:23 (dossier app/views/tutorial/). Chaque iframe charge le lecteur YouTube complet (JS, CSS et polices tiers) dès l'ouverture de la page, même si la vidéo n'est jamais lue. a1.html en charge deux.
```

**Remédiation** : Ajouter `loading="lazy"` à chaque iframe, ex. `<iframe loading="lazy" width="560" height="315" src="https://www.youtube-nocookie.com/embed/krOx9QWwcYw?rel=0" frameborder="0" allowfullscreen></iframe>`. Mieux : remplacer l'iframe par une façade (miniature et bouton de lecture, ou composant lite-youtube-embed) qui n'injecte le lecteur qu'au clic.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Contenus, https://web.dev/articles/iframe-lazy-loading, https://web.dev/articles/third-party-facades

<a id="green-013"></a>

#### 🔵 GREEN-013 : Image nodegoat_logo.png de 598 Ko jamais référencée (poids du dépôt et de l'image Docker)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | confirmed | scan.sh | `app/assets/images/nodegoat_logo.png` |

**Preuve**

```text
raw/green_inventory.json heavy_images : {"file": "app/assets/images/nodegoat_logo.png", "size_bytes": 613270, "size_kb": 598, "format": "png"}. `grep -rn "nodegoat_logo"` sur la cible (hors node_modules, .git, vendor) : 0 résultat. Le fichier reste exposé par express.static (server.js:121) et copié dans l'image par `COPY --chown=node . $WORKDIR` (Dockerfile:13), que .dockerignore n'exclut pas. Il représente environ 19 % du poids du dépôt (repo.total_kb = 3180).
```

**Remédiation** : Supprimer le fichier s'il est inutile. Sinon, le convertir en WebP ou AVIF redimensionné à sa taille d'affichage (ex. `cwebp -q 80 -resize 400 0 nodegoat_logo.png -o nodegoat_logo.webp`).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Contenus, https://web.dev/articles/choose-the-right-image-format

<a id="green-007"></a>

#### 🔵 GREEN-007 : Requête utilisateur répétée pour chaque allocation (N+1) dans getByUserIdAndThreshold

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `app/data/allocations-dao.js:93` |

**Preuve**

```text
app/data/allocations-dao.js:86 et 93-94 :
        allocationsCol.find(searchCriteria()).toArray((err, allocations) => {
            allocations.forEach( alloc => {
                userDAO.getUserById(alloc.userId, (err, user) => {
Un findOne sur users par allocation, alors que toutes les allocations retournées ont le même userId (critère `userId: parsedUserId` ou `this.userId == ${parsedUserId}`). En usage normal, il n'y a qu'une allocation par utilisateur (upsert lignes 29-33), d'où la gravité faible. Le coût croît linéairement si la collection contient plusieurs documents par utilisateur. getUserById (app/data/user-dao.js:98) renvoie le document complet (mot de passe, ssn, coordonnées bancaires) alors que seuls userName, firstName et lastName sont utilisés.
```

**Remédiation** : Charger l'utilisateur une seule fois avant la boucle : `userDAO.getUserById(parsedUserId, (err, user) => { allocations.forEach(a => Object.assign(a, { userName: user.userName, firstName: user.firstName, lastName: user.lastName })); callback(null, allocations); });`. Si plusieurs userId sont possibles, faire une seule requête groupée avec projection : `usersCol.find({ _id: { $in: ids } }, { userName: 1, firstName: 1, lastName: 1 })` (signature find(query, fields) du driver mongodb 2.x).

**Références** : creedengo GCI72 — Avoid SQL request in loop

<a id="green-008"></a>

#### 🔵 GREEN-008 : Page Benefits : tous les utilisateurs chargés sans projection ni pagination

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `app/data/benefits-dao.js:16` |

**Preuve**

```text
app/data/benefits-dao.js:16-20 :
        usersCol.find({
            "isAdmin": {
                $ne: true
            }
        }).toArray((err, users) => callback(null, users));
app/views/benefits.html (lignes 50-57) n'affiche que user._id, user.firstName, user.lastName et user.benefitStartDate, mais les documents complets (password, ssn, dob, address, bankAcc, bankRouting) sont transférés depuis MongoDB. La liste entière est rechargée après chaque mise à jour (app/routes/benefits.js:39). Page d'administration peu fréquentée, d'où la gravité faible.
```

**Remédiation** : Projeter les seuls champs affichés et paginer : `usersCol.find({ isAdmin: { $ne: true } }, { firstName: 1, lastName: 1, benefitStartDate: 1 }).sort({ _id: 1 }).skip(page * 50).limit(50)` (signature find(query, fields) du driver mongodb 2.x).

**Références** : creedengo GCI74 — Avoid SELECT * FROM, creedengo GCI13 — Prefer API collections with pagination, creedengo GCI24 — Limit the number of returns for a SQL query

<a id="green-009"></a>

#### 🔵 GREEN-009 : bootstrap.css (125 Ko) servie non minifiée sur toutes les pages

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `app/assets/vendor/bootstrap/bootstrap.css:2` |

**Preuve**

```text
wc -lc app/assets/vendor/bootstrap/bootstrap.css : 5909 lignes, 125094 octets, environ 21 caractères par ligne, donc non minifiée. Ligne 2 : ` * Bootstrap v3.0.0`. Chargée par app/views/layout.html:13, login.html:13, signup.html:13 et tutorial/layout.html:13. Même constat pour bootstrap-tour.js (694 lignes, 24020 octets), traité dans GREEN-003. Fichier hors inventaire scan.sh (dossier vendor/ exclu) mais servi en production par express.static (server.js:121).
```

**Remédiation** : Servir bootstrap.min.css (fournie dans la distribution officielle de Bootstrap 3.0.0) ou minifier au build (cssnano, lightningcss). Idéalement, purger les règles inutilisées (PurgeCSS sur app/views/**/*.html), car l'application n'utilise qu'une partie des composants.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Frontend, https://web.dev/articles/minify-css

<a id="green-010"></a>

#### 🔵 GREEN-010 : Police d'icônes Font Awesome 4.0.1 complète (WOFF, sans WOFF2) chargée pour 18 icônes

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `app/views/layout.html:17` |

**Preuve**

```text
app/views/layout.html:17 :
    <link rel="stylesheet" href="/vendor/theme/font-awesome/css/font-awesome.min.css">
Aussi dans login.html:17, signup.html:17 et tutorial/layout.html:17. font-awesome.min.css (18079 o) déclare un @font-face avec fontawesome-webfont.woff?v=4.0.1 (44476 o), sans WOFF2. `grep -rhoE "fa-[a-z0-9-]+" app/views app/assets/js` trouve 18 icônes distinctes (fa-wrench, fa-user, fa-table, fa-power-off, fa-bullseye, fa-bar-chart-o, fa-chevron-down…) sur environ 370 dans la police. Les variantes .eot/.svg/.ttf/.otf (384494 o au total) ne sont pas téléchargées par les navigateurs récents, mais alourdissent le dépôt.
```

**Remédiation** : Remplacer la police par un sprite SVG ou des SVG inline des 18 icônes utilisées. Sinon, générer un sous-ensemble WOFF2 (fontello, pyftsubset) et supprimer les variantes eot/svg/ttf/otf.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Frontend, https://web.dev/articles/reduce-webfont-size

<a id="green-011"></a>

#### 🔵 GREEN-011 : Middleware de session exécuté, et session ré-enregistrée, pour chaque asset statique

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `server.js:78` |

**Preuve**

```text
server.js:78 et 82-85 :
    app.use(session({
        secret: cookieSecret,
        // Both mandatory in Express v4
        saveUninitialized: true,
        resave: true
server.js:119-121 :
    // Fix for A5 - Security MisConfig
    // TODO: make sure assets are declared before app.use(session())
    app.use(express.static(`${__dirname}/app/assets`));
express.static est déclaré après session. Les requêtes d'assets de chaque page (une douzaine) passent donc toutes par express-session, qui réécrit la session dans le store à chaque requête (resave: true). saveUninitialized: true crée en plus une session pour tout visiteur anonyme.
```

**Remédiation** : Déplacer `app.use(express.static(...))` avant `app.use(session(...))`, et passer `resave: false, saveUninitialized: false` pour n'écrire la session que lorsqu'elle est modifiée.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Backend

<a id="green-012"></a>

#### 🔵 GREEN-012 : Script livereload injecté sur chaque page quand NODE_ENV est vide (déploiement docker-compose)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `config/env/development.js:11` |

**Preuve**

```text
config/env/development.js:11 :
      `<script>document.write("<script src='http://" + (location.host || "localhost").split(":")[0] + ":35729/livereload.js'></" + "script>");</script>`
config/config.js:5 : `const finalEnv = process.env.NODE_ENV || "development";`
docker-compose.yml:7 : `      NODE_ENV:` (valeur vide). Le Dockerfile ne définit pas NODE_ENV (app.json le fixe à production pour Heroku seulement). Le script est rendu par layout.html:125, login.html:145, signup.html:125 et tutorial/layout.html:95 : chaque page tente un chargement synchrone (document.write, qui bloque le parseur) de livereload.js sur le port 35729, alors qu'aucun serveur livereload ne tourne en déploiement.
```

**Remédiation** : Fixer `NODE_ENV: production` dans docker-compose.yml et `ENV NODE_ENV=production` dans le Dockerfile. Faire de production la valeur par défaut dans config/config.js (`process.env.NODE_ENV || "production"`), et réserver le script livereload au lancement via `npm run dev`.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Frontend

<a id="green-014"></a>

#### 🔵 GREEN-014 : Dépendances superflues : underscore importé sans usage, needle (194 Ko) pour un seul GET

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | scan.sh | `config/config.js:1` |

**Preuve**

```text
raw/green_inventory.json dependencies.heaviest : underscore 1.9.1, size_kb 108, known_heavy_alternative "fonctions natives" ; needle 2.2.4, size_kb 194.
config/config.js:1 : `const _ = require("underscore");`, puis aucune référence à `_`. La fusion utilise déjà le spread natif, ligne 10 : `const config = { ...allConf, ...envConf };`. C'est le seul import d'underscore (grep "underscore" sur app/, config/, server.js, artifacts/).
app/routes/research.js:2 : `const needle = require("needle");`, avec un unique usage ligne 16 : `            return needle.get(url, (error, newResponse, body) => {`.
```

**Remédiation** : Supprimer `require("underscore")` de config/config.js et retirer underscore de package.json. Remplacer needle par le module natif (`require("https").get(url, res => ...)` sous le Node 12 du Dockerfile, ou `fetch` natif à partir de Node 18), puis retirer la dépendance. Gain : environ 300 Ko de dépendances de production en moins à installer et à charger en mémoire.

**Références** : creedengo GCI9 — No import all from library, RGESN (référentiel général d'écoconception de services numériques) — thème Backend


## Couverture et méthode

| Outil | Statut | Version |
|---|---|---|
| trivy | ✅ ok | 0.76.2 |
| semgrep | ✅ ok | 1.186.0 |
| osv-scanner | ✅ ok | 2.7.1 |
| a11y-inventory | ✅ ok |  |
| green-inventory | ✅ ok |  |

1. **Scanners déterministes** (`scripts/scan.sh`) : Trivy, Semgrep, OSV-Scanner, API OSV (package.json sans lockfile), inventaires a11y et green → [`raw/NodeGoat/`](../../raw/NodeGoat/).
2. **Sous-agents LLM** (`.claude/agents/`) : trient les sorties d'outils, éliminent les faux positifs, vérifient l'exploitabilité dans le code et complètent par une lecture ciblée → `results/NodeGoat/<axe>.json`.
3. **Validation et fusion** (`scripts/report.py`) : schéma (jsonschema), fichier et ligne cités vérifiés dans la cible, findings invalides écartés → ce rapport.

**Confiance** : `confirmed` = signalé par un outil et vérifié ; `likely` = très probable ; `possible` = à vérifier. Un finding issu uniquement de la lecture du code (`source: llm`) ne dépasse jamais `likely`.
Périmètre exclu : .git, node_modules, vendor, bower_components, test, tests, __tests__, spec, e2e, cypress, coverage, .venv, venv, __pycache__, devDependencies (sauf justification).
