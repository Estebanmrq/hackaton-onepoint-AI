# Rapport d'audit : `projets/audit-05-piscine`

| | |
|---|---|
| Cible | `projets/audit-05-piscine` (https://github.com/Estebanmrq/hackaton-onepoint-AI.git @ 92f7b41) |
| Scan | 2026-12-04T09:37:34Z |
| Rapport généré | 2026-12-04T14:20:04Z |
| Findings retenus | **19** |

## Résumé exécutif

**Risque global modéré** : 19 points retenus, aucun critique, 6 majeurs (2 high, 4 medium) et 13 mineurs (9 low, 4 info).

**Trois actions prioritaires :**
1. Mettre à jour la bibliothèque de compression, vulnérable à une mise hors service à distance, et figer les dépendances avec un lockfile (SEC-001, SEC-005).
2. Empêcher un seul compte de réserver toutes les places, et éviter qu'un anonyme bloque la connexion de tous les nageurs (SEC-003, SEC-002).
3. Rendre le plan d'accès lisible par les lecteurs d'écran et le focus clavier visible et conservé après une réservation (A11Y-001, A11Y-002, A11Y-003).

- **Sécurité** : 10 points (1 high, 2 medium, 6 low, 1 info). Les bases sont saines (requêtes SQL préparées, mots de passe hachés), mais le risque porte sur une dépendance vulnérable et sur des abus des réservations et de la connexion.
- **Accessibilité** : 4 points (1 high, 2 medium, 1 low), concentrés sur le plan d'accès et la navigation au clavier.
- **Green IT** : 5 points mineurs seulement (2 low, 3 info) et aucun point majeur. Seuls des gains d'optimisation légers sont possibles.
- **Limites** : analyse statique, sans lancer le site. Faute de lockfile, OSV-Scanner n'a rien pu analyser : les dépendances directes ont été vérifiées par l'API OSV, mais pas les dépendances transitives. La page `connexion.html` est absente du dépôt et n'a pas été auditée. Aucun point n'a été rejeté à la validation.

## Compteurs par axe et par gravité

| Axe | 🔴 critical | 🟠 high | 🟡 medium | 🔵 low | ⚪ info | Total |
|---|---:|---:|---:|---:|---:|---:|
| Sécurité | 0 | 1 | 2 | 6 | 1 | **10** |
| Accessibilité | 0 | 1 | 2 | 1 | 0 | **4** |
| Green IT | 0 | 0 | 0 | 2 | 3 | **5** |
| **Total** | **0** | **2** | **4** | **9** | **4** | **19** |

Échelle du sujet : 🔴 critical = **critique** · 🟠 high et 🟡 medium = **majeure** · 🔵 low et ⚪ info = **mineure**.

## Top 10 (tous axes confondus)

| # | Gravité | Axe | ID | Problème | Emplacement | Source | Confiance |
|---:|---|---|---|---|---|---|---|
| 1 | 🟠 high | Sécurité | [SEC-001](#sec-001) | compression@1.7.5 vulnérable à un déni de service par fuite mémoire (GHSA-vc2v-76pw-4v95) | `package.json:18` | osv-api | confirmed |
| 2 | 🟠 high | Accessibilité | [A11Y-001](#a11y-001) | Plan d'accès (img/plan.svg) sans attribut alt dans le contenu principal | `public/index.html:68` | llm | likely |
| 3 | 🟡 medium | Sécurité | [SEC-002](#sec-002) | Limiteur de connexion partagé par tous les clients derrière le proxy : blocage du login par un anonyme | `src/routes/auth.js:8` | llm | likely |
| 4 | 🟡 medium | Sécurité | [SEC-003](#sec-003) | Réservations sans limite par nageur : un seul compte peut vider toutes les places | `src/routes/creneaux.js:27` | llm | likely |
| 5 | 🟡 medium | Accessibilité | [A11Y-002](#a11y-002) | Indicateur de focus #f2a900 trop peu contrasté sur fond blanc (2,01:1 au lieu de 3:1) | `public/css/style.css:20` | llm | likely |
| 6 | 🟡 medium | Accessibilité | [A11Y-003](#a11y-003) | Perte du focus après une réservation : la liste est reconstruite et le bouton activé disparaît | `public/js/app.js:23` | llm | likely |
| 7 | 🔵 low | Sécurité | [SEC-005](#sec-005) | Aucun lockfile : dépendances transitives non figées et non analysées, `npm ci` du README échoue | `package.json` | scan.sh | confirmed |
| 8 | 🔵 low | Sécurité | [SEC-004](#sec-004) | Compte de démonstration avec mot de passe documenté créé par le script d'initialisation | `scripts/initialiser.js:13` | semgrep | likely |
| 9 | 🔵 low | Sécurité | [SEC-006](#sec-006) | Énumération des e-mails par mesure du temps de réponse à la connexion | `src/routes/auth.js:18` | llm | likely |
| 10 | 🔵 low | Sécurité | [SEC-007](#sec-007) | Jeton JWT valable 30 jours, sans révocation ni contrôle de l'existence du compte | `src/routes/auth.js:20` | llm | likely |

## Correctifs proposés

**6 correctifs proposés** : 1 vérifiés par un outil, 0 toujours signalés, 5 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-05-piscine`, branche `fix/audit-05-piscine`, un commit par finding). **Le code de `projets/audit-05-piscine` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-05-piscine results/audit-05-piscine/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | high | Met à jour compression vers 1.8.2 pour corriger GHSA-vc2v-76pw-4v95 (`fc445b7`) | ✅ vérifié : API OSV : compression@1.8.2 : 0 vulnérabilité(s) connue(s) | `package.json` (+1/−1) | [SEC-001.diff](fixes/SEC-001.diff) |
| A11Y-001 | high | Ajoute une alternative textuelle descriptive au plan d'accès (`1a8e856`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `public/index.html` (+1/−1) | [A11Y-001.diff](fixes/A11Y-001.diff) |
| SEC-002 | medium | Configure trust proxy et ajoute un limiteur par compte sur la connexion (`cf9aebe`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/routes/auth.js` (+12/−2), `src/server.js` (+1/−0) | [SEC-002.diff](fixes/SEC-002.diff) |
| SEC-003 | medium | Empêche les réservations en double, plafonne par nageur et ajoute un rate limit (`658112d`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `scripts/initialiser.js` (+1/−1), `src/routes/creneaux.js` (+22/−5) | [SEC-003.diff](fixes/SEC-003.diff) |
| A11Y-002 | medium | Renforce le contraste du focus clavier sur fond blanc et conserve l'ambre sur l'en-tête (`aebfc47`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `public/css/style.css` (+5/−1) | [A11Y-002.diff](fixes/A11Y-002.diff) |
| A11Y-003 | medium | Restaure le focus clavier sur le créneau ou le titre de section après une réservation (`75d864b`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `public/index.html` (+1/−1), `public/js/app.js` (+4/−1) | [A11Y-003.diff](fixes/A11Y-003.diff) |

Détail et diffs : [`fixes/FIXES.md`](fixes/FIXES.md).

## Détail par axe

### Sécurité (10 findings)

> Outils : trivy ok (aucun lockfile, donc 0 dépendance et 0 secret détectés), semgrep ok (3 résultats : 1 gardé, 2 écartés), osv-scanner no-manifest (osv.json absent), osv-api ok (1 paquet vulnérable sur 7 dépendances directes : compression ; bcrypt 5.1.1, better-sqlite3 11.7.0, express 4.21.2, express-rate-limit 7.4.1, helmet 8.0.0 et jsonwebtoken 9.0.2 n'ont aucune vulnérabilité OSV à la version épinglée). Périmètre : les 17 fichiers de la cible ont été lus (src/, scripts/, public/, package.json, .env.example, README). Écartés : semgrep express-check-csurf-middleware-usage (src/server.js:14), car l'authentification passe par un jeton Bearer dans l'en-tête Authorization lu depuis sessionStorage, sans aucun cookie, donc la CSRF ne s'applique pas ; semgrep cors-misconfiguration (src/server.js:23), car l'Origin n'est renvoyée que si elle figure exactement dans la liste blanche ORIGINES_AUTORISEES, sans Access-Control-Allow-Credentials : faux positif ; eslint (devDependency) ; la fixture de tests/creneaux.test.js (mot de passe de test, pas un secret réel) ; le JWT_SECRET de .env.example (valeur d'exemple, traitée seulement comme défaut accepté en SEC-009). Pas de fichier .env, *.pem, *.key ni config* commité. Points positifs vérifiés : helmet, requêtes SQL préparées, bcrypt, algorithme JWT épinglé à HS256, textContent côté client, gestionnaire d'erreurs sans stack trace, écoute sur 127.0.0.1. Limites : sans lockfile, les dépendances transitives ne sont pas analysées ; la correspondance entre le hash bcrypt du compte de démo et le mot de passe du commentaire n'a pas été vérifiée (pas d'exécution) ; CVE-2026-87776 provient de l'API OSV et n'a pas été recoupée par une autre source.

<a id="sec-001"></a>

#### 🟠 SEC-001 : compression@1.7.5 vulnérable à un déni de service par fuite mémoire (GHSA-vc2v-76pw-4v95)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | osv-api | `package.json:18` |

**Preuve**

```text
package.json:18 "compression": "1.7.5" (version exacte, pinned=true, package.json sans lockfile). API OSV : 1 vulnérabilité, GHSA-vc2v-76pw-4v95 / CVE-2026-87776, "compression vulnerable to Denial of Service via memory leak on premature response close", severity HIGH, CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H (7.5), corrigée en 1.8.2. Dépendance directe utilisée globalement : src/server.js:18 `app.use(compression());`. Toutes les réponses (fichiers statiques et API, sans authentification) passent par le middleware. Gravité maintenue : l'écoute sur 127.0.0.1 (server.js:39) suppose un reverse proxy, mais celui-ci propage par défaut les fermetures prématurées du client (ex. nginx proxy_ignore_client_abort off).
```

**Remédiation** : Passer compression à 1.8.2 ou plus ("compression": "1.8.2"), générer et commiter le package-lock.json, puis relancer le scan.

**Références** : GHSA-vc2v-76pw-4v95, CVE-2026-87776, CWE-401, OWASP A06:2021

**Correctif proposé** : Met à jour compression vers 1.8.2 pour corriger GHSA-vc2v-76pw-4v95 · [diff](fixes/SEC-001.diff) · ✅ vérifié

<a id="sec-002"></a>

#### 🟡 SEC-002 : Limiteur de connexion partagé par tous les clients derrière le proxy : blocage du login par un anonyme

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/routes/auth.js:8` |

**Preuve**

```text
src/routes/auth.js:8 `const limiteur = rateLimit({ windowMs: 15 * 60 * 1000, limit: 10, standardHeaders: "draft-7", legacyHeaders: false });` (clé par défaut : req.ip) ; src/server.js:39 `app.listen(port, "127.0.0.1", function () {` ; aucun `app.set("trust proxy", ...)` dans la cible (grep). Comme l'application n'écoute que sur 127.0.0.1, tout accès public passe par un reverse proxy local. req.ip vaut alors 127.0.0.1 pour tous les nageurs, et le quota de 10 tentatives par 15 minutes devient global : 10 POST /api/auth/connexion anonymes toutes les 15 minutes renvoient 429 à tout le monde. Dépend du déploiement derrière un proxy.
```

**Remédiation** : Déclarer le proxy dans src/server.js avant les routes : `app.set("trust proxy", 1);` (nombre exact de proxys de confiance). Ajouter un second limiteur par compte (keyGenerator sur l'e-mail normalisé) pour freiner le bruteforce distribué sans bloquer tous les utilisateurs.

**Références** : CWE-645, CWE-348, OWASP A07:2021

**Correctif proposé** : Configure trust proxy et ajoute un limiteur par compte sur la connexion · [diff](fixes/SEC-002.diff) · ⚪ non vérifié (à relire)

<a id="sec-003"></a>

#### 🟡 SEC-003 : Réservations sans limite par nageur : un seul compte peut vider toutes les places

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/routes/creneaux.js:27` |

**Preuve**

```text
src/routes/creneaux.js:27-30 :
  const maj = db.prepare("UPDATE creneaux SET places_restantes = places_restantes - 1 WHERE id = ? AND places_restantes > 0")
    .run(creneauId);
  if (maj.changes === 0) return false;
  db.prepare("INSERT INTO reservations (creneau_id, nageur_id) VALUES (?, ?)").run(creneauId, nageurId);
scripts/initialiser.js:7 `CREATE TABLE IF NOT EXISTS reservations (id INTEGER PRIMARY KEY, creneau_id INTEGER, nageur_id INTEGER);` sans UNIQUE(creneau_id, nageur_id). La route `router.post("/:id/reservation", authentifier, ...)` (ligne 34) n'a ni limiteur ni contrôle de doublon, et l'UPDATE ne vérifie pas `debut >= datetime('now')`. Un utilisateur authentifié qui rappelle la route en boucle prend toutes les places de tous les créneaux, y compris les créneaux passés. Avec le compte de démo (SEC-004), l'attaque ne demande aucun compte légitime.
```

**Remédiation** : Dans la transaction reserver, refuser si une réservation existe déjà pour (creneau_id, nageur_id), et ajouter la contrainte `UNIQUE(creneau_id, nageur_id)`. Plafonner le nombre de réservations actives par nageur, ajouter `AND debut >= datetime('now')` à l'UPDATE et appliquer un rateLimit sur POST /:id/reservation.

**Références** : CWE-799, CWE-840, OWASP A04:2021

**Correctif proposé** : Empêche les réservations en double, plafonne par nageur et ajoute un rate limit · [diff](fixes/SEC-003.diff) · ⚪ non vérifié (à relire)

<a id="sec-005"></a>

#### 🔵 SEC-005 : Aucun lockfile : dépendances transitives non figées et non analysées, `npm ci` du README échoue

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | confirmed | scan.sh | `package.json` |

**Preuve**

```text
raw/audit-05-piscine/osv_manifest.json : `"manifest": "package.json", "lockfile": false` ; scan_meta : osv-scanner `no-manifest` ; trivy.json ne contient aucun Results (aucune dépendance résolue). Aucun package-lock.json dans la cible (ls -la). README.md:11 `npm ci` exige un package-lock.json et échoue sans lui ; une installation par `npm install` résout les transitifs (dépendances d'express, de bcrypt, de better-sqlite3…) à la dernière version des ranges, sans traçabilité ni contrôle d'intégrité.
```

**Remédiation** : Générer le package-lock.json (`npm install --package-lock-only`), le commiter et installer en CI et en production avec `npm ci`. Relancer ensuite Trivy ou OSV-Scanner pour auditer les dépendances transitives.

**Références** : CWE-829, CWE-1104, OWASP A06:2021, OWASP A08:2021

<a id="sec-004"></a>

#### 🔵 SEC-004 : Compte de démonstration avec mot de passe documenté créé par le script d'initialisation

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | semgrep | `scripts/initialiser.js:13` |

**Preuve**

```text
semgrep generic.secrets.security.detected-bcrypt-hash (scripts/initialiser.js:13, CWE-798). Code : `.run("demo@tilleuls.example", "$2b$***");` et ligne 1 : `// Crée le schéma et un compte de démonstration (mot de passe : demo***, à changer)`. Le hash bcrypt (coût 12) n'est pas un secret exploitable en soi. Le risque vient de l'identifiant par défaut : ce script est le seul moyen de créer le schéma, donc tout déploiement qui suit le README crée ce compte, et aucune route ne permet de changer le mot de passe. Impact limité à la réservation (cf. SEC-003). Le README (« Projet pédagogique : ne pas déployer ») réduit l'exposition. La correspondance du hash avec le mot de passe du commentaire n'a pas été vérifiée.
```

**Remédiation** : Ne créer le compte de démo que sur demande explicite hors production (ex. `if (process.env.CREER_COMPTE_DEMO === "1" && process.env.NODE_ENV !== "production")`). Générer le mot de passe aléatoirement à l'initialisation (crypto.randomBytes), l'afficher une seule fois et le retirer du commentaire.

**Références** : CWE-798, CWE-1392, OWASP A07:2021

<a id="sec-006"></a>

#### 🔵 SEC-006 : Énumération des e-mails par mesure du temps de réponse à la connexion

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `src/routes/auth.js:18` |

**Preuve**

```text
src/routes/auth.js:17-19 :
    const nageur = parEmail.get(email.trim().toLowerCase());
    const valide = nageur && (await bcrypt.compare(motDePasse, nageur.mot_de_passe));
    if (!valide) return res.status(401).json({ erreur: "Identifiants incorrects" });
bcrypt.compare (coût 12, quelques centaines de ms) ne s'exécute que si l'e-mail existe. Un e-mail inconnu répond presque immédiatement, ce qui révèle les adresses inscrites malgré le message d'erreur identique. L'énumération reste lente grâce au limiteur (10 essais par 15 min et par IP).
```

**Remédiation** : Toujours exécuter bcrypt.compare, avec un hash factice précalculé de même coût si l'e-mail est inconnu : `const hash = nageur ? nageur.mot_de_passe : HASH_FACTICE; const valide = (await bcrypt.compare(motDePasse, hash)) && Boolean(nageur);`.

**Références** : CWE-208, CWE-204, OWASP A07:2021

<a id="sec-007"></a>

#### 🔵 SEC-007 : Jeton JWT valable 30 jours, sans révocation ni contrôle de l'existence du compte

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `src/routes/auth.js:20` |

**Preuve**

```text
src/routes/auth.js:20 `const jeton = jwt.sign({ id: nageur.id }, process.env.JWT_SECRET, { algorithm: "HS256", expiresIn: "30d" });`. src/middleware/authentification.js:8 se contente de `jwt.verify(...)`, sans vérifier que le nageur existe encore ni consulter une liste de révocation. Il n'existe pas de route de déconnexion. Le jeton est conservé dans sessionStorage (public/js/app.js:40 `const jeton = sessionStorage.getItem("jeton");`). Un jeton volé reste utilisable 30 jours, même après la suppression du compte.
```

**Remédiation** : Réduire expiresIn à 15–60 min et ajouter un refresh token révocable (cookie httpOnly, secure, SameSite=Strict), ou un identifiant jti vérifié contre une liste de révocation. Dans authentifier, vérifier que req.utilisateur.id existe toujours en base.

**Références** : CWE-613, OWASP A07:2021

<a id="sec-008"></a>

#### 🔵 SEC-008 : Liste blanche du tri contournable par les propriétés héritées, interpolée dans ORDER BY

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `src/routes/creneaux.js:10` |

**Preuve**

```text
src/routes/creneaux.js:10 `const colonne = TRI[req.query.tri] || "debut";` puis lignes 13-14 `... WHERE debut >= datetime('now') ORDER BY ${colonne} LIMIT ? OFFSET ?`. TRI est un objet littéral : `?tri=constructor`, `?tri=toString` ou `?tri=__proto__` renvoient une propriété héritée de Object.prototype (ex. "function Object() { [native code] }"), qui est interpolée dans le SQL. better-sqlite3 lève alors une SqliteError, la requête répond 500 et la pile est journalisée (src/server.js:34 `console.error(err);`). Pas d'injection exploitable aujourd'hui (valeurs non contrôlées par l'attaquant), mais la liste blanche n'est pas stricte et une pollution de prototype ailleurs ouvrirait une injection SQL.
```

**Remédiation** : Ne lire que les propriétés propres : `const colonne = Object.hasOwn(TRI, req.query.tri) ? TRI[req.query.tri] : "debut";`. Autre option : définir TRI avec `new Map([...])` ou `Object.freeze(Object.assign(Object.create(null), {...}))`.

**Références** : CWE-20, CWE-89, OWASP A03:2021

<a id="sec-009"></a>

#### 🔵 SEC-009 : JWT_SECRET contrôlé seulement en présence : la valeur d'exemple publique est acceptée

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | possible | llm | `src/server.js:9` |

**Preuve**

```text
src/server.js:9-12 :
if (!process.env.JWT_SECRET) {
  console.error("JWT_SECRET manquant : voir .env.example");
  process.exit(1);
}
.env.example:4 `JWT_SECRET=remp***` (valeur d'exemple publique) et README.md:10 `cp .env.example .env    # puis renseigner JWT_SECRET`. Si la copie est déployée sans modifier la valeur, n'importe qui peut forger un jeton HS256 `{ id: N }` et réserver au nom de n'importe quel nageur. Ni la longueur ni l'entropie du secret ne sont vérifiées. L'exploitation dépend de la configuration de déploiement.
```

**Remédiation** : Au démarrage, refuser un secret trop court ou égal à l'exemple : `if (!s || Buffer.byteLength(s) < 32 || s.startsWith("remplacer-")) process.exit(1);`. Documenter la génération du secret, par exemple avec `openssl rand -base64 32`.

**Références** : CWE-1188, CWE-321, OWASP A02:2021

<a id="sec-010"></a>

#### ⚪ SEC-010 : Pas de .gitignore : .env et la base SQLite (e-mails, hash) peuvent être commités

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| info (mineure) | likely | llm | `.env.example:1` |

**Preuve**

```text
.env.example:1 `# Copier en .env et renseigner les valeurs (ne jamais commiter .env)`. Aucun .gitignore dans la cible (ls -la). src/db.js:3 `new Database(process.env.DB_PATH || "./data/piscine.db")` crée la base (e-mails et hash bcrypt des nageurs) dans l'arborescence du projet. Un `git add .` commiterait le JWT_SECRET et les données personnelles.
```

**Remédiation** : Ajouter un .gitignore contenant au minimum `.env`, `data/`, `*.db`, `*.db-wal`, `*.db-shm` et `node_modules/`.

**Références** : CWE-538, OWASP A05:2021


### Accessibilité (4 findings)

> 2/2 fichiers d'interface lus (public/index.html, public/mentions.html), plus public/css/style.css (contrastes calculés avec scripts/contrast.py), public/js/app.js (DOM généré : liste des créneaux, messages) et les 3 SVG de public/img. Points conformes vérifiés : lang="fr" et <title> distincts sur les deux pages, un seul h1 et des h2 sans saut, select#tri étiqueté, tableau des horaires avec caption, th et scope, lien d'évitement, cibles aria-labelledby existantes, boutons « Réserver » natifs avec aria-label qui commence par le texte visible, logo et séparateur avec un alt correct, tous les textes contrastés (au moins 8,66:1). Limites : analyse statique, sans rendu ni test avec un lecteur d'écran. La page connexion.html vers laquelle redirige app.js:42 n'existe pas dans public/, donc le formulaire de connexion n'a pas pu être audité. Le contenu de la liste des créneaux dépend de l'API.

<a id="a11y-001"></a>

#### 🟠 A11Y-001 : Plan d'accès (img/plan.svg) sans attribut alt dans le contenu principal

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `public/index.html:68` |

**Preuve**

```text
public/index.html:68 : <img src="img/plan.svg" width="480" height="300">
L'image porte de l'information (public/img/plan.svg:1) : <text ...>Piscine</text> et <text ...>Arrêt Piscine (21, 64)</text>, avec la position de l'arrêt et de la piscine de part et d'autre du carrefour. Sans alt, un lecteur d'écran lit le nom du fichier (« plan.svg »). Les autres images sont correctes : logo (alt="Piscine des Tilleuls", ligne 14) et séparateur décoratif (alt="", ligne 43).
```

**Remédiation** : Ajouter une alternative qui décrit l'information du plan, par exemple : <img src="img/plan.svg" width="480" height="300" alt="Plan d'accès : l'arrêt de bus « Piscine » (lignes 21 et 64) est à l'angle opposé du carrefour, en diagonale de l'entrée de la piscine.">

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 1.1, RGAA 4.1 — 1.3

**Correctif proposé** : Ajoute une alternative textuelle descriptive au plan d'accès · [diff](fixes/A11Y-001.diff) · ⚪ non vérifié (à relire)

<a id="a11y-002"></a>

#### 🟡 A11Y-002 : Indicateur de focus #f2a900 trop peu contrasté sur fond blanc (2,01:1 au lieu de 3:1)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `public/css/style.css:20` |

**Preuve**

```text
public/css/style.css:19-22 :
:focus-visible {
  outline: 3px solid #f2a900;
  outline-offset: 2px;
}
Le fond de page est blanc (style.css:3 --fond: #ffffff; style.css:11 background: var(--fond);). Sortie de scripts/contrast.py : « #f2a900 sur #ffffff : ratio 2.01:1 », sous le seuil de 3:1. Sont concernés tous les éléments focusables du contenu principal : select#tri (index.html:56), boutons « Réserver » (app.js:29), lien « Horaires du bus 21 » (index.html:70) et lien « Mentions légales » (index.html:78). Dans l'en-tête bleu, le contraste est suffisant (« #f2a900 sur #0b4f7c : ratio 4.31:1 »).
```

**Remédiation** : Utiliser une couleur de focus contrastée sur fond blanc et garder l'ambre sur le fond bleu :
:focus-visible { outline: 3px solid #0b4f7c; outline-offset: 2px; } /* 8,66:1 sur #ffffff */
.entete :focus-visible, .lien-evitement:focus-visible { outline-color: #f2a900; } /* 4,31:1 sur #0b4f7c */

**Références** : WCAG 2.2 — 1.4.11 Contraste du contenu non textuel (AA), WCAG 2.2 — 2.4.7 Visibilité du focus (AA), RGAA 4.1 — 3.3, RGAA 4.1 — 10.7

**Correctif proposé** : Renforce le contraste du focus clavier sur fond blanc et conserve l'ambre sur l'en-tête · [diff](fixes/A11Y-002.diff) · ⚪ non vérifié (à relire)

<a id="a11y-003"></a>

#### 🟡 A11Y-003 : Perte du focus après une réservation : la liste est reconstruite et le bouton activé disparaît

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `public/js/app.js:23` |

**Preuve**

```text
public/js/app.js:52, à la fin de reserver() déclenché par le bouton focalisé : chargerCreneaux();
public/js/app.js:23, dans chargerCreneaux() : liste.innerHTML = "";
Le bouton « Réserver » qui a le focus (app.js:29-33) est supprimé du DOM puis recréé, et aucun appel à focus() n'existe dans le fichier. Le focus revient au <body>, et l'utilisateur clavier ou lecteur d'écran perd sa position dans la liste des créneaux, sur le parcours de réservation. Le changement de tri (app.js:55) n'est pas concerné, car le focus reste sur le select.
```

**Remédiation** : Attendre la reconstruction de la liste, puis replacer le focus. Dans chargerCreneaux() : bouton.dataset.id = c.id;
Dans reserver() :
await chargerCreneaux();
const cible = document.querySelector('#liste-creneaux button[data-id="' + id + '"]') || document.getElementById("titre-creneaux");
cible.focus();
Ajouter aussi tabindex="-1" au titre : <h2 id="titre-creneaux" tabindex="-1">Réserver un créneau de nage</h2>

**Références** : WCAG 2.2 — 2.4.3 Parcours du focus (A), RGAA 4.1 — 12.8, RGAA 4.1 — 7.1

**Correctif proposé** : Restaure le focus clavier sur le créneau ou le titre de section après une réservation · [diff](fixes/A11Y-003.diff) · ⚪ non vérifié (à relire)

<a id="a11y-004"></a>

#### 🔵 A11Y-004 : Confirmation de réservation affichée dans la zone d'affluence, loin du bouton et écrasée au rafraîchissement suivant (60 s)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | possible | llm | `public/js/app.js:50` |

**Preuve**

```text
public/js/app.js:50-51 :
document.getElementById("texte-affluence").textContent =
    reponse.ok ? "Créneau réservé." : "Ce créneau n'est plus disponible.";
public/index.html:47, dans la section « Affluence en ce moment » : <p id="texte-affluence" aria-live="polite">Chargement…</p>
public/js/app.js:58 : setInterval(chargerAffluence, 60 * 1000); réécrit cette zone (app.js:11) au plus tard 60 s après. La même région live annonce aussi l'affluence à chaque rafraîchissement. Le message est bien annoncé, mais il s'affiche hors du champ de vision quand l'utilisateur est dans la section des créneaux (utilisateur d'une loupe ou du clavier) et il disparaît sans action de sa part.
```

**Remédiation** : Créer une zone de statut propre à la réservation, dans la section #creneaux : <p id="statut-reservation" role="status"></p>, puis y écrire le message : document.getElementById("statut-reservation").textContent = reponse.ok ? "Créneau réservé." : "Ce créneau n'est plus disponible.";. Dans chargerAffluence(), ne réécrire #texte-affluence que si la valeur a changé, pour éviter une annonce chaque minute.

**Références** : WCAG 2.2 — 4.1.3 Messages d'état (AA), RGAA 4.1 — 7.5


### Green IT (5 findings)

> Lu : tout le code servi et serveur (src/, public/, scripts/initialiser.js, package.json) ; tests/ exclu (périmètre). Inventaire scan.sh : aucune image > 200 Ko (3 SVG, 1 Ko au total : logo.svg 283 o, plan.svg 551 o, vague.svg 198 o, lazy loading sans intérêt à cette taille), aucun JS/CSS > 100 Ko (app.js 2,2 Ko, style.css 1,6 Ko : minification sans gain notable), 7 dépendances de production. Bonnes pratiques constatées : compression() active (src/server.js:18), express.static avec maxAge 7d (src/server.js:29), Cache-Control sur les routes API, pagination LIMIT 20 et colonnes explicites (ni SELECT *, ni N+1), script en defer, polices système, aucune librairie chargée depuis un CDN. Dépendances express, helmet, compression, express-rate-limit, jsonwebtoken et bcrypt utilisées pour leur fonction principale : pas de finding (bcrypt n'a pas d'équivalent natif sans migration des empreintes de mots de passe). Limites : analyse statique uniquement, aucune mesure à l'exécution (volumétrie réelle de la base inconnue), tailles npm issues du registre (paquet seul, hors dépendances transitives et binaires natifs), pas de lockfile. Hors axe, pour information : app.js:42 redirige vers connexion.html, absent de public/.

<a id="green-001"></a>

#### 🔵 GREEN-001 : Polling de l'affluence toutes les 60 s sans pause quand l'onglet est masqué ni hors des horaires d'ouverture

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `public/js/app.js:58` |

**Preuve**

```text
public/js/app.js:9    const reponse = await fetch(API + "/affluence");
public/js/app.js:58  setInterval(chargerAffluence, 60 * 1000);
Aucun écouteur visibilitychange ni test de document.hidden dans app.js (fichier lu en entier, 59 lignes). La réponse porte `res.set("Cache-Control", "public, max-age=30");` (src/routes/creneaux.js:22), plus court que l'intervalle : chaque tick atteint le serveur (1 requête HTTP + 1 SELECT par minute et par onglet ouvert). Un timer de 60 s n'est quasiment pas ralenti par le bridage des onglets en arrière-plan. Le polling continue aussi pendant la fermeture de la piscine (index.html : 21 h 00 à 7 h 00 en semaine), où l'affluence ne change pas.
```

**Remédiation** : Suspendre le rafraîchissement quand la page est masquée et le relancer au retour :
let minuteur = setInterval(chargerAffluence, 60 * 1000);
document.addEventListener("visibilitychange", function () {
  clearInterval(minuteur);
  if (!document.hidden) { chargerAffluence(); minuteur = setInterval(chargerAffluence, 60 * 1000); }
});
Ne pas programmer le polling en dehors des horaires d'ouverture (ou espacer fortement les appels). Si le besoin de temps réel est confirmé, préférer un flux SSE (EventSource) poussé uniquement quand l'affluence change.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Frontend, https://developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API

<a id="green-002"></a>

#### 🔵 GREEN-002 : Aucun index sur creneaux.debut : parcours complet de la table à chaque affichage de la liste

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `scripts/initialiser.js:6` |

**Preuve**

```text
scripts/initialiser.js:6   CREATE TABLE IF NOT EXISTS creneaux (id INTEGER PRIMARY KEY, bassin TEXT, debut TEXT, fin TEXT, places_restantes INTEGER);
src/routes/creneaux.js:13-14
    .prepare(`SELECT id, bassin, debut, fin, places_restantes FROM creneaux
              WHERE debut >= datetime('now') ORDER BY ${colonne} LIMIT ? OFFSET ?`)
Aucun CREATE INDEX dans le dépôt (initialiser.js est le seul schéma). Les créneaux passés ne sont jamais supprimés : la table grossit et chaque GET /api/creneaux (chargement de la page d'accueil, changement de tri, après chaque réservation) fait un parcours complet puis un tri. Gain modeste à l'échelle d'une piscine, mais croissant avec le temps.
```

**Remédiation** : Ajouter dans scripts/initialiser.js : CREATE INDEX IF NOT EXISTS idx_creneaux_debut ON creneaux(debut); (le tri par défaut ORDER BY debut est alors servi par l'index, sans tri en mémoire). Archiver ou supprimer périodiquement les créneaux passés au-delà de la durée de conservation utile.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Backend, https://www.sqlite.org/queryplanner.html

<a id="green-003"></a>

#### ⚪ GREEN-003 : Requêtes SQLite recompilées (db.prepare) à chaque requête HTTP au lieu d'être préparées une fois

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| info (mineure) | likely | llm | `src/routes/creneaux.js:13` |

**Preuve**

```text
src/routes/creneaux.js:12-15
  const creneaux = db
    .prepare(`SELECT id, bassin, debut, fin, places_restantes FROM creneaux
              WHERE debut >= datetime('now') ORDER BY ${colonne} LIMIT ? OFFSET ?`)
    .all(PAR_PAGE, page * PAR_PAGE);
src/routes/creneaux.js:21  const { presents, capacite } = db.prepare("SELECT presents, capacite FROM affluence WHERE id = 1").get();
src/routes/creneaux.js:27  const maj = db.prepare("UPDATE creneaux SET places_restantes = places_restantes - 1 WHERE id = ? AND places_restantes > 0")
src/routes/creneaux.js:30  db.prepare("INSERT INTO reservations (creneau_id, nageur_id) VALUES (?, ?)").run(creneauId, nageurId);
La route /affluence est appelée chaque minute par chaque onglet ouvert (GREEN-001). À l'inverse, src/routes/auth.js:9 prépare sa requête une seule fois au chargement du module.
```

**Remédiation** : Préparer les requêtes au chargement du module, comme dans auth.js :
const lireAffluence = db.prepare("SELECT presents, capacite FROM affluence WHERE id = 1");
const decrementer = db.prepare("UPDATE creneaux SET places_restantes = places_restantes - 1 WHERE id = ? AND places_restantes > 0");
const inserer = db.prepare("INSERT INTO reservations (creneau_id, nageur_id) VALUES (?, ?)");
Pour la liste, préparer une requête par colonne de TRI (3 variantes) dans un objet indexé par la colonne, puis appeler listes[colonne].all(PAR_PAGE, page * PAR_PAGE).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Backend, https://github.com/WiseLibs/better-sqlite3/blob/master/docs/api.md

<a id="green-004"></a>

#### ⚪ GREEN-004 : Intl.DateTimeFormat recréé à chaque appel, deux fois par créneau affiché

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| info (mineure) | likely | llm | `public/js/app.js:4` |

**Preuve**

```text
public/js/app.js:3-5
function formaterHeure(iso) {
  return new Intl.DateTimeFormat("fr-FR", { weekday: "long", hour: "2-digit", minute: "2-digit" }).format(new Date(iso));
}
public/js/app.js:28    texte.textContent = formaterHeure(c.debut) + " · " + c.bassin + " · " + c.places_restantes + " places ";
public/js/app.js:32    bouton.setAttribute("aria-label", "Réserver le créneau du " + formaterHeure(c.debut) + ", " + c.bassin);
Soit 40 instanciations du formateur (20 créneaux x 2) à chaque rendu de la liste, refait à chaque changement de tri et après chaque réservation.
```

**Remédiation** : Créer le formateur une seule fois et réutiliser le résultat dans la boucle :
const FORMAT_HEURE = new Intl.DateTimeFormat("fr-FR", { weekday: "long", hour: "2-digit", minute: "2-digit" });
function formaterHeure(iso) { return FORMAT_HEURE.format(new Date(iso)); }
puis, dans la boucle : const heure = formaterHeure(c.debut); utilisé pour le texte et pour l'aria-label.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Frontend, https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Date/toLocaleDateString

<a id="green-005"></a>

#### ⚪ GREEN-005 : better-sqlite3 (9,6 Mo, module natif) représente 94 % du poids des dépendances ; node:sqlite intégré à évaluer

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| info (mineure) | likely | scan.sh | `package.json:17` |

**Preuve**

```text
green_inventory.json : {"name": "better-sqlite3", "version": "11.7.0", "size_kb": 9867, "known_heavy_alternative": null}, soit 9867 Ko sur 10470 Ko pour les 7 dépendances de production.
package.json:17    "better-sqlite3": "11.7.0",
Usages : src/db.js:3 `const db = new Database(process.env.DB_PATH || "./data/piscine.db");`, src/db.js:4 `db.pragma("journal_mode = WAL");`, src/routes/creneaux.js:26 `const reserver = db.transaction(function (creneauId, nageurId) {`, plus prepare/get/all/run et db.exec (scripts/initialiser.js:4). Le paquet est un module natif (binaire précompilé téléchargé ou compilation au moment de l'installation). Usage légitime (c'est le moteur de base de données) : le gain porte sur l'installation, le stockage et la CI, pas sur chaque requête.
```

**Remédiation** : Garder better-sqlite3 tant que Node 20 doit être supporté ("engines": {"node": ">=20"}). Lors d'un passage à Node >= 22.13 (node:sqlite disponible sans option), évaluer le module intégré node:sqlite (DatabaseSync, prepare().get/all/run, exec) pour supprimer la dépendance native : remplacer db.pragma(...) par db.exec("PRAGMA journal_mode = WAL") et db.transaction(...) par BEGIN IMMEDIATE / COMMIT / ROLLBACK explicites. Vérifier au préalable le niveau de stabilité de node:sqlite dans la version de Node retenue.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Architecture, https://nodejs.org/api/sqlite.html


## Couverture et méthode

| Outil | Statut | Version |
|---|---|---|
| trivy | ✅ ok | 0.76.2 |
| semgrep | ✅ ok | 1.186.0 |
| osv-scanner | ⚠️ no-manifest | 2.7.1 |
| osv-api | ✅ ok |  |
| a11y-inventory | ✅ ok |  |
| green-inventory | ✅ ok |  |

1. **Scanners déterministes** (`scripts/scan.sh`) : Trivy, Semgrep, OSV-Scanner, API OSV (package.json sans lockfile), inventaires a11y et green → [`raw/audit-05-piscine/`](../../raw/audit-05-piscine/).
2. **Sous-agents LLM** (`.claude/agents/`) : trient les sorties d'outils, éliminent les faux positifs, vérifient l'exploitabilité dans le code et complètent par une lecture ciblée → `results/audit-05-piscine/<axe>.json`.
3. **Validation et fusion** (`scripts/report.py`) : schéma (contrôle minimal (jsonschema absent)), fichier et ligne cités vérifiés dans la cible, findings invalides écartés → ce rapport.

**Confiance** : `confirmed` = signalé par un outil et vérifié ; `likely` = très probable ; `possible` = à vérifier. Un finding issu uniquement de la lecture du code (`source: llm`) ne dépasse jamais `likely`.
Périmètre exclu : .git, node_modules, vendor, bower_components, test, tests, __tests__, spec, e2e, cypress, coverage, .venv, venv, __pycache__, devDependencies (sauf justification).
