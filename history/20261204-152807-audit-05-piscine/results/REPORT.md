# Rapport d'audit : `projets/audit-05-piscine`

| | |
|---|---|
| Cible | `projets/audit-05-piscine` (git@github.com:Estebanmrq/hackaton-onepoint-AI.git @ b24e4b4) |
| Scan | 2026-12-04T14:28:07Z |
| Agent / modèle | Claude Sonnet 5.5 |
| Rapport généré | 2026-12-04T14:45:59Z |
| Findings retenus | **23** |

## Résumé exécutif

**Risque global modéré** : 23 points retenus, aucun critique, 12 majeurs (2 high, 10 medium) et 11 mineurs (7 low, 4 info).

**Trois actions prioritaires :**
1. Mettre à jour `compression` vers la version corrigée 1.8.2 (déni de service à distance) et générer un lockfile pour figer les dépendances (SEC-001).
2. Empêcher un seul compte de vider tous les créneaux : unicité et plafond de réservations par nageur, avec limitation du débit, et supprimer le compte de démonstration à mot de passe connu (SEC-002, SEC-003).
3. Rendre le site utilisable au clavier et au lecteur d'écran : focus visible sur fond blanc, texte alternatif du plan d'accès, et focus conservé après une réservation (A11Y-001, A11Y-002, A11Y-005).

- **Sécurité** : 10 points (2 high, 5 medium, 3 low). Les bases sont saines (requêtes SQL préparées, mots de passe hachés, `helmet`, JWT vérifié), mais le risque porte sur une dépendance vulnérable, les abus de réservation, l'énumération de comptes et un jeton valable 30 jours.
- **Accessibilité** : 7 points (5 medium, 2 low), concentrés sur le focus clavier, le plan d'accès (sans `alt`, largeur fixe) et les messages de statut.
- **Green IT** : 6 points (2 low, 4 info), sans point majeur : le projet est sobre (3 SVG de 1 Ko, compression, cache et pagination déjà en place), seuls des gains d'optimisation légers sont possibles.
- **Limites** : analyse statique sans lancer le site. Trivy et Semgrep ne sont pas installés sur ce poste : leurs sorties viennent d'un scan précédent du même code (inchangé), et l'API OSV a vérifié les dépendances directes. La page `connexion.html` est référencée mais absente du dépôt et n'a pas été auditée. Aucun point n'a été rejeté à la validation.

## Compteurs par axe et par gravité

| Axe | 🔴 critical | 🟠 high | 🟡 medium | 🔵 low | ⚪ info | Total |
|---|---:|---:|---:|---:|---:|---:|
| Sécurité | 0 | 2 | 5 | 3 | 0 | **10** |
| Accessibilité | 0 | 0 | 5 | 2 | 0 | **7** |
| Green IT | 0 | 0 | 0 | 2 | 4 | **6** |
| **Total** | **0** | **2** | **10** | **7** | **4** | **23** |

Échelle du sujet : 🔴 critical = **critique** · 🟠 high et 🟡 medium = **majeure** · 🔵 low et ⚪ info = **mineure**.

## Top 10 (tous axes confondus)

| # | Gravité | Axe | ID | Problème | Emplacement | Source | Confiance |
|---:|---|---|---|---|---|---|---|
| 1 | 🟠 high | Sécurité | [SEC-001](#sec-001) | compression 1.7.5 : déni de service par fuite mémoire (GHSA-vc2v-76pw-4v95) | `package.json:18` | osv-api | confirmed |
| 2 | 🟠 high | Sécurité | [SEC-002](#sec-002) | Réservation sans limite ni unicité : un nageur peut vider tous les créneaux | `src/routes/creneaux.js:26` | llm | likely |
| 3 | 🟡 medium | Sécurité | [SEC-003](#sec-003) | Compte de démonstration à mot de passe connu créé par le script d'initialisation | `scripts/initialiser.js:13` | semgrep | likely |
| 4 | 🟡 medium | Sécurité | [SEC-004](#sec-004) | Énumération de comptes par temporisation sur la connexion (bcrypt sauté si e-mail inconnu) | `src/routes/auth.js:18` | llm | likely |
| 5 | 🟡 medium | Sécurité | [SEC-005](#sec-005) | Jeton JWT valable 30 jours, non révocable, stocké dans sessionStorage | `src/routes/auth.js:20` | llm | likely |
| 6 | 🟡 medium | Accessibilité | [A11Y-001](#a11y-001) | Indicateur de focus (#f2a900) trop peu contraste sur fond blanc (2.01:1) | `public/css/style.css:19` | llm | likely |
| 7 | 🟡 medium | Accessibilité | [A11Y-002](#a11y-002) | Image du plan d'acces sans attribut alt | `public/index.html:68` | llm | likely |
| 8 | 🟡 medium | Accessibilité | [A11Y-003](#a11y-003) | Image du plan en largeur fixe (480 px): debordement horizontal en reflow 320 px | `public/index.html:68` | llm | likely |
| 9 | 🟡 medium | Accessibilité | [A11Y-004](#a11y-004) | Messages de statut mal places et ecrases: confirmation de reservation dans le bloc « Affluence » | `public/js/app.js:50` | llm | likely |
| 10 | 🟡 medium | Accessibilité | [A11Y-005](#a11y-005) | Focus clavier perdu apres reservation: la liste de boutons est recreee | `public/js/app.js:23` | llm | likely |

## Correctifs proposés

**6 correctifs proposés** : 1 vérifiés par un outil, 0 toujours signalés, 5 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-05-piscine`, branche `fix/audit-05-piscine`, un commit par finding). **Le code de `projets/audit-05-piscine` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-05-piscine results/audit-05-piscine/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | high | Met à jour compression vers 1.8.2 pour corriger GHSA-vc2v-76pw-4v95 (`d1a7440`) | ✅ vérifié : API OSV : compression@1.8.2 : 0 vulnérabilité(s) connue(s) | `package.json` (+1/−1) | [SEC-001.diff](fixes/SEC-001.diff) |
| SEC-002 | high | Ajoute unicité, plafond par nageur, filtre futur et rate limit sur les réservations (`e5af9a0`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `scripts/initialiser.js` (+1/−1), `src/routes/creneaux.js` (+22/−5) | [SEC-002.diff](fixes/SEC-002.diff) |
| SEC-003 | medium | Supprime le compte de démonstration à mot de passe connu du script d'initialisation (`5887ad4`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source semgrep, code non exécuté) : correctif à relire | `scripts/initialiser.js` (+1/−4) | [SEC-003.diff](fixes/SEC-003.diff) |
| SEC-004 | medium | Exécute bcrypt.compare sur un hash factice pour éviter l'énumération par temps de réponse (`f9b85b9`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/routes/auth.js` (+4/−2) | [SEC-004.diff](fixes/SEC-004.diff) |
| A11Y-001 | medium | Renforce le contraste du focus clavier sur fond blanc et conserve l'ambre sur l'en-tête (`4be837f`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `public/css/style.css` (+5/−1) | [A11Y-001.diff](fixes/A11Y-001.diff) |
| A11Y-002 | medium | Ajoute une alternative textuelle descriptive au plan d'accès (`fa95aa8`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `public/index.html` (+1/−1) | [A11Y-002.diff](fixes/A11Y-002.diff) |

Détail et diffs : [`fixes/FIXES.md`](fixes/FIXES.md).

## Détail par axe

### Sécurité (10 findings)

> Périmètre lu intégralement : package.json, .env.example, README.md, scripts/initialiser.js, src/** (server, db, middleware, routes), public/** (index.html, mentions.html, js/app.js, css, svg). tests/ et devDependencies (eslint) hors périmètre. Aucun .github/ ni .gitlab-ci.yml (pas de CI/CD à auditer). trivy.json et semgrep.json proviennent d'un scan précédent (Trivy 0.76.2 / Semgrep 1.186.0) du MÊME code (cible inchangée : git status propre sur projets/audit-05-piscine, HEAD b24e4b4 selon scan_meta.json ; le brief mentionnait 92f7b41) ; trivy/semgrep ne sont pas installés sur ce poste Windows, ils n'ont donc pas été relancés. osv-api ok (1 paquet vulnérable : compression) ; osv-scanner no-manifest (pas de lockfile). Trivy : aucun résultat (ni vulnérabilité, ni secret, ni misconfiguration). Semgrep : 3 résultats, 1 retenu (SEC-003) et 2 écartés comme faux positifs : (a) express-check-csurf-middleware-usage (server.js:14) : l'authentification passe par l'en-tête Authorization: Bearer (jeton en sessionStorage), pas par cookie, donc pas de CSRF exploitable ; (b) cors-misconfiguration (server.js:23) : l'origine reflétée est d'abord validée contre une liste blanche (ORIGINES_AUTORISEES), ce n'est pas une réflexion libre. Revue manuelle : pas d'injection SQL (requêtes préparées ; ORDER BY via liste blanche, voir SEC-008 pour le contournement par clé de prototype), pas de XSS (textContent/append uniquement, innerHTML = "" sans donnée), pas de secret réel commité, JWT vérifié avec algorithms HS256 explicite, helmet actif, pas d'IDOR (l'identifiant du nageur vient du jeton). Limites : analyse statique seulement, rien exécuté ; configuration de déploiement (proxy inverse, TLS, JWT_SECRET réel) non visible ; public/connexion.html référencé par app.js n'existe pas dans le dépôt (page de connexion non auditable).

<a id="sec-001"></a>

#### 🟠 SEC-001 : compression 1.7.5 : déni de service par fuite mémoire (GHSA-vc2v-76pw-4v95)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | osv-api | `package.json:18` |

**Preuve**

```text
package.json:18  "compression": "1.7.5"  (version exacte, sans lockfile) ; utilisé dans src/server.js:18 `app.use(compression());` sur toutes les réponses. OSV : GHSA-vc2v-76pw-4v95 / CVE-2026-87776, HIGH, CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H, corrigé en 1.8.2 : « compression vulnerable to Denial of Service via memory leak on premature response close ».
```

**Remédiation** : Passer à "compression": "1.8.2" (ou plus récent) dans package.json, régénérer et commiter le lockfile (npm install --package-lock-only), puis relancer les tests.

**Références** : GHSA-vc2v-76pw-4v95, CVE-2026-87776, CWE-401, OWASP A06:2021

**Correctif proposé** : Met à jour compression vers 1.8.2 pour corriger GHSA-vc2v-76pw-4v95 · [diff](fixes/SEC-001.diff) · ✅ vérifié

<a id="sec-002"></a>

#### 🟠 SEC-002 : Réservation sans limite ni unicité : un nageur peut vider tous les créneaux

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/routes/creneaux.js:26` |

**Preuve**

```text
const reserver = db.transaction(function (creneauId, nageurId) {
  const maj = db.prepare("UPDATE creneaux SET places_restantes = places_restantes - 1 WHERE id = ? AND places_restantes > 0")
    .run(creneauId);
  if (maj.changes === 0) return false;
  db.prepare("INSERT INTO reservations (creneau_id, nageur_id) VALUES (?, ?)").run(creneauId, nageurId);
(creneaux.js:26-31). Aucune contrainte UNIQUE(creneau_id, nageur_id) dans scripts/initialiser.js:7 (`CREATE TABLE IF NOT EXISTS reservations (id INTEGER PRIMARY KEY, creneau_id INTEGER, nageur_id INTEGER)`), aucun quota par nageur, aucun rate-limit sur POST /:id/reservation (creneaux.js:34), aucune vérification que le créneau est futur (la liste filtre `debut >= datetime('now')` mais pas la réservation) ni route d'annulation. Un compte authentifié (ex. le compte de démonstration, SEC-003) peut boucler sur POST /api/creneaux/<id>/reservation jusqu'à places_restantes = 0.
```

**Remédiation** : Ajouter une contrainte UNIQUE(creneau_id, nageur_id) (et FOREIGN KEY) sur reservations ; dans la transaction, refuser avec 409 si le nageur a déjà réservé ce créneau, plafonner le nombre de réservations actives par nageur, vérifier `debut >= datetime('now')`, appliquer un express-rate-limit sur la route de réservation et prévoir une route d'annulation qui restitue la place.

**Références** : CWE-770, CWE-799, OWASP A04:2021

**Correctif proposé** : Ajoute unicité, plafond par nageur, filtre futur et rate limit sur les réservations · [diff](fixes/SEC-002.diff) · ⚪ non vérifié (à relire)

<a id="sec-003"></a>

#### 🟡 SEC-003 : Compte de démonstration à mot de passe connu créé par le script d'initialisation

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | semgrep | `scripts/initialiser.js:13` |

**Preuve**

```text
scripts/initialiser.js:1  // Crée le schéma et un compte de démonstration (mot de passe : demo***, à changer)
scripts/initialiser.js:12-13  db.prepare("INSERT OR IGNORE INTO nageurs (email, mot_de_passe) VALUES (?, ?)")
  .run("demo@tilleuls.example", "$2b$***");  (hash bcrypt masqué ; Semgrep generic.secrets.security.detected-bcrypt-hash, CWE-798, confidence LOW). Le mot de passe en clair figure dans le commentaire et le script est la procédure de démarrage du README (`node scripts/initialiser.js`).
```

**Remédiation** : Ne pas créer de compte par défaut avec un mot de passe public : le créer uniquement si une variable d'environnement (ex. DEMO_PASSWORD) est fournie, ou générer un mot de passe aléatoire affiché une seule fois ; supprimer le mot de passe du commentaire et ne jamais exécuter ce script en production.

**Références** : CWE-798, CWE-1392, OWASP A07:2021

**Correctif proposé** : Supprime le compte de démonstration à mot de passe connu du script d'initialisation · [diff](fixes/SEC-003.diff) · ⚪ non vérifié (à relire)

<a id="sec-004"></a>

#### 🟡 SEC-004 : Énumération de comptes par temporisation sur la connexion (bcrypt sauté si e-mail inconnu)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/routes/auth.js:18` |

**Preuve**

```text
const nageur = parEmail.get(email.trim().toLowerCase());
const valide = nageur && (await bcrypt.compare(motDePasse, nageur.mot_de_passe));
if (!valide) return res.status(401).json({ erreur: "Identifiants incorrects" });
(auth.js:17-19). Le message est identique, mais bcrypt.compare (coût 12, ~200-300 ms) n'est exécuté que si l'e-mail existe : un e-mail inconnu répond quasi instantanément, un e-mail connu après le calcul du hash.
```

**Remédiation** : Comparer systématiquement à un hash factice de même coût quand l'utilisateur n'existe pas : `const hash = nageur ? nageur.mot_de_passe : HASH_FACTICE; const valide = (await bcrypt.compare(motDePasse, hash)) && !!nageur;` (HASH_FACTICE calculé au démarrage avec le même coût).

**Références** : CWE-204, CWE-208, OWASP A07:2021

**Correctif proposé** : Exécute bcrypt.compare sur un hash factice pour éviter l'énumération par temps de réponse · [diff](fixes/SEC-004.diff) · ⚪ non vérifié (à relire)

<a id="sec-005"></a>

#### 🟡 SEC-005 : Jeton JWT valable 30 jours, non révocable, stocké dans sessionStorage

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/routes/auth.js:20` |

**Preuve**

```text
src/routes/auth.js:20  const jeton = jwt.sign({ id: nageur.id }, process.env.JWT_SECRET, { algorithm: "HS256", expiresIn: "30d" });
public/js/app.js:40  const jeton = sessionStorage.getItem("jeton");
src/middleware/authentification.js:8  req.utilisateur = jwt.verify(jeton, process.env.JWT_SECRET, { algorithms: ["HS256"] }); (aucune vérification que le nageur existe encore, pas de liste de révocation, pas de route de déconnexion).
```

**Remédiation** : Réduire la durée à 15-60 min avec un jeton de rafraîchissement, ou utiliser un cookie de session httpOnly/secure/sameSite=strict (avec protection CSRF) ; vérifier l'existence du nageur dans le middleware et prévoir une révocation (version de jeton, liste noire) et une route de déconnexion.

**Références** : CWE-613, CWE-922, OWASP A07:2021

<a id="sec-006"></a>

#### 🟡 SEC-006 : Limiteur de connexion par IP sans `trust proxy` : verrouillage global derrière un proxy inverse

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | possible | llm | `src/routes/auth.js:8` |

**Preuve**

```text
src/routes/auth.js:8  const limiteur = rateLimit({ windowMs: 15 * 60 * 1000, limit: 10, standardHeaders: "draft-7", legacyHeaders: false });
src/server.js:39  app.listen(port, "127.0.0.1", function () {  (écoute sur loopback : déploiement prévu derrière un proxy) ; aucun `app.set("trust proxy", ...)` dans src/server.js. Le compteur est uniquement par IP : pas de limite par compte.
```

**Remédiation** : Si l'application est derrière un proxy, ajouter `app.set("trust proxy", 1)` (nombre exact de proxys) pour que req.ip soit l'IP client ; ajouter un second limiteur par e-mail (keyGenerator) et un délai croissant après échecs.

**Références** : CWE-307, CWE-770, OWASP A07:2021

<a id="sec-007"></a>

#### 🟡 SEC-007 : JWT_SECRET : seule la présence est vérifiée, le placeholder de .env.example est accepté

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | possible | llm | `src/server.js:9` |

**Preuve**

```text
src/server.js:9  if (!process.env.JWT_SECRET) {
.env.example:4  JWT_SECRET=remplacer-par-une-valeur-aleatoire-de-32-octets
Un secret laissé à la valeur du placeholder (copie brute de .env.example, README : `cp .env.example .env`) ou trop court passe la vérification et permet de forger des jetons HS256 pour n'importe quel nageur.
```

**Remédiation** : Au démarrage, refuser un secret de moins de 32 caractères ou égal au placeholder (`process.exit(1)`), et documenter la génération : `node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"`.

**Références** : CWE-1391, CWE-798, OWASP A02:2021

<a id="sec-008"></a>

#### 🔵 SEC-008 : Liste blanche de tri contournable par clé de prototype (erreur SQL 500)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `src/routes/creneaux.js:10` |

**Preuve**

```text
const TRI = { date: "debut", bassin: "bassin", places: "places_restantes" };
const colonne = TRI[req.query.tri] || "debut";
...ORDER BY ${colonne} LIMIT ? OFFSET ?  (creneaux.js:6,10,14). `?tri=constructor` ou `?tri=__proto__` renvoie une valeur truthy héritée d'Object.prototype ; sa représentation textuelle est interpolée dans le SQL, ce qui provoque une erreur SQLite (500, trace journalisée par server.js:34). Pas d'injection exploitable (le contenu n'est pas contrôlé), mais la liste blanche n'est pas étanche et le gabarit SQL reste interpolé.
```

**Remédiation** : Utiliser `Object.hasOwn(TRI, req.query.tri) ? TRI[req.query.tri] : "debut"` (ou une Map / Object.create(null)) et rejeter les valeurs non-string.

**Références** : CWE-1321, CWE-89, OWASP A03:2021

<a id="sec-009"></a>

#### 🔵 SEC-009 : Aucun lockfile : dépendances transitives non figées, `npm ci` du README impossible

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `package.json:15` |

**Preuve**

```text
package.json:15  "dependencies": {  (7 dépendances directes en version exacte, mais pas de package-lock.json dans le dépôt) ; scan_meta.json : osv-scanner status "no-manifest" ; osv_manifest.json : "lockfile": false. README.md:11  npm ci  (exige un lockfile).
```

**Remédiation** : Générer et commiter package-lock.json (`npm install --package-lock-only`), garder `npm ci` dans le README et brancher `npm audit`/OSV-Scanner sur le lockfile.

**Références** : CWE-1357, OWASP A06:2021, OWASP A08:2021

<a id="sec-010"></a>

#### 🔵 SEC-010 : Aucun .gitignore : .env (JWT_SECRET) et la base SQLite peuvent être commités

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `.env.example:1` |

**Preuve**

```text
.env.example:1  # Copier en .env et renseigner les valeurs (ne jamais commiter .env)
.env.example:3  DB_PATH=./data/piscine.db
Aucun fichier .gitignore à la racine du projet audité : ni .env, ni data/*.db (emails et réservations des nageurs), ni node_modules ne sont exclus du suivi git.
```

**Remédiation** : Ajouter un .gitignore contenant au minimum `.env`, `data/`, `*.db`, `*.db-wal`, `*.db-shm` et `node_modules/`.

**Références** : CWE-540, CWE-312, OWASP A05:2021


### Accessibilité (7 findings)

> 3/3 fichiers front utiles lus + 3 SVG: public/index.html, public/mentions.html, public/css/style.css, public/js/app.js, public/img/{logo,plan,vague}.svg. Analyse statique uniquement (aucun rendu, aucun lecteur d'ecran). Tous les contrastes calcules avec scripts/contrast.py: texte (blanc/bleu 8.66, pied 8.86) conforme. connexion.html (cible de la redirection JS) absent du depot, non audite. plan.svg sans alt classe medium (et non high) car l'adresse et les lignes de bus sont deja donnees en texte juste au-dessus.

<a id="a11y-001"></a>

#### 🟡 A11Y-001 : Indicateur de focus (#f2a900) trop peu contraste sur fond blanc (2.01:1)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `public/css/style.css:19` |

**Preuve**

```text
:focus-visible {
  outline: 3px solid #f2a900;
  outline-offset: 2px;
}
/* fond de page: --fond: #ffffff ; scripts/contrast.py '#f2a900' '#ffffff' => 2.01:1 (seuil 3:1). Sur l'en-tete #0b4f7c: 4.31:1 (OK). Concerne les liens du contenu, le select #tri et les boutons .creneau button sur fond blanc. */
```

**Remédiation** : Utiliser une couleur de focus >= 3:1 contre le fond adjacent, par ex. le bleu de la charte: `:focus-visible { outline: 3px solid #0b4f7c; outline-offset: 2px; }` (8.66:1 sur blanc) et un contour clair (`#fff`) uniquement dans `.entete :focus-visible` (8.66:1 sur #0b4f7c).

**Références** : WCAG 2.2 — 1.4.11 Contraste du contenu non textuel (AA), WCAG 2.2 — 2.4.7 Focus visible (AA), RGAA 4.1 — 10.7

**Correctif proposé** : Renforce le contraste du focus clavier sur fond blanc et conserve l'ambre sur l'en-tête · [diff](fixes/A11Y-001.diff) · ⚪ non vérifié (à relire)

<a id="a11y-002"></a>

#### 🟡 A11Y-002 : Image du plan d'acces sans attribut alt

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `public/index.html:68` |

**Preuve**

```text
<img src="img/plan.svg" width="480" height="300">  (le SVG contient le texte « Piscine » et « Arrêt Piscine (21, 64) »; l'adresse et les lignes de bus sont deja en texte ligne 67)
```

**Remédiation** : Ajouter une alternative textuelle: `<img src="img/plan.svg" width="480" height="300" alt="Plan: la piscine est au nord-est du carrefour, l'arret Piscine (bus 21 et 64) est au sud-ouest du carrefour">` (ou `alt=""` si le paragraphe precedent est juge suffisant).

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 1.1

**Correctif proposé** : Ajoute une alternative textuelle descriptive au plan d'accès · [diff](fixes/A11Y-002.diff) · ⚪ non vérifié (à relire)

<a id="a11y-003"></a>

#### 🟡 A11Y-003 : Image du plan en largeur fixe (480 px): debordement horizontal en reflow 320 px

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `public/index.html:68` |

**Preuve**

```text
<img src="img/plan.svg" width="480" height="300">  — style.css ne contient aucune regle `img { max-width: 100% }` (seules `.separateur` et `progress` ont une largeur). A 320 px de viewport, main = 320 - 2×1rem < 480 px.
```

**Remédiation** : Ajouter dans style.css: `img { max-width: 100%; height: auto; }` pour que le plan s'adapte a la largeur du conteneur sans defilement horizontal.

**Références** : WCAG 2.2 — 1.4.10 Redimensionnement (reflow) (AA), RGAA 4.1 — 10.11

<a id="a11y-004"></a>

#### 🟡 A11Y-004 : Messages de statut mal places et ecrases: confirmation de reservation dans le bloc « Affluence »

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `public/js/app.js:50` |

**Preuve**

```text
document.getElementById("texte-affluence").textContent =
    reponse.ok ? "Créneau réservé." : "Ce créneau n'est plus disponible.";
--- index.html:47: <p id="texte-affluence" aria-live="polite">Chargement…</p>
--- app.js:58: setInterval(chargerAffluence, 60 * 1000);  (reecrit le meme paragraphe toutes les 60 s)
--- app.js:21-22 (chargerCreneaux): aucun try/catch, aucun message si le chargement echoue; changement du tri (#tri) sans annonce du nombre de resultats.
```

**Remédiation** : Creer une region de statut dediee dans la section Reserver un creneau (`<p id="statut-creneaux" role="status"></p>` apres le select) et y ecrire « Créneau réservé. », « Ce créneau n'est plus disponible. », les erreurs de chargement (try/catch dans chargerCreneaux) et « N créneaux affichés » apres un changement de tri. Laisser #texte-affluence a l'affluence seule.

**Références** : WCAG 2.2 — 4.1.3 Messages de statut (AA), WCAG 2.2 — 3.3.1 Identification des erreurs (A), RGAA 4.1 — 7.5

<a id="a11y-005"></a>

#### 🟡 A11Y-005 : Focus clavier perdu apres reservation: la liste de boutons est recreee

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `public/js/app.js:23` |

**Preuve**

```text
liste.innerHTML = "";
  for (const c of creneaux) { ... liste.appendChild(li); }
--- app.js:52 (fin de reserver): chargerCreneaux();  — le bouton « Réserver » qui avait le focus est detruit, le focus retombe sur <body>.
```

**Remédiation** : Apres la reconstruction, replacer le focus: memoriser `c.id` du bouton active puis `liste.querySelector('[data-id="' + id + '"] button')?.focus()` (ou, a defaut, sur le champ #statut-creneaux avec tabindex="-1"). Ajouter `li.dataset.id = c.id` lors de la creation.

**Références** : WCAG 2.2 — 2.4.3 Parcours du focus (A), RGAA 4.1 — 7.3

<a id="a11y-006"></a>

#### 🔵 A11Y-006 : Jauge d'affluence: max fixe a 180 et pas de valeur textuelle pour la progression

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | possible | llm | `public/index.html:48` |

**Preuve**

```text
<progress id="jauge-affluence" max="180" value="0" aria-labelledby="titre-affluence"></progress>
--- app.js:12: document.getElementById("jauge-affluence").value = presents;  (max jamais synchronise avec `capacite`; aucun aria-valuetext)
```

**Remédiation** : Synchroniser le max et fournir une valeur lisible: `jauge.max = capacite; jauge.value = presents; jauge.setAttribute('aria-valuetext', presents + ' nageurs sur ' + capacite + ' places');`.

**Références** : WCAG 2.2 — 4.1.2 Nom, role et valeur (A), RGAA 4.1 — 7.1

<a id="a11y-007"></a>

#### 🔵 A11Y-007 : Plan SVG: elements graphiques informatifs peu contrastes (route 1.90:1, arret 1.81:1)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | possible | llm | `public/img/plan.svg:1` |

**Preuve**

```text
<path d="M0 150h480M240 0v300" stroke="#9fb6c6" stroke-width="18"/> sur fond fill="#eef4f8" => 1.90:1 ; <circle cx="215" cy="175" r="10" fill="#f2a900"/> sur #eef4f8 => 1.81:1 (calcules avec scripts/contrast.py; seuil 3:1). Les textes du plan sont conformes (#fff/#0b4f7c 8.66:1, #1c1c1c/#eef4f8 15.36:1).
```

**Remédiation** : Foncer les routes (ex. `#5f7f94`) et le marqueur d'arret (ex. `#b36b00` ou contour `#1c1c1c`) pour atteindre >= 3:1 contre `#eef4f8`; l'arret est deja nomme par du texte, d'ou la gravite faible.

**Références** : WCAG 2.2 — 1.4.11 Contraste du contenu non textuel (AA), RGAA 4.1 — 3.3


### Green IT (6 findings)

> Analysé : inventaire raw/audit-05-piscine/green_inventory.json (aucune image lourde, 3 SVG = 1 Ko, aucun JS/CSS > 100 Ko, 7 dépendances de production) et lecture de src/**, public/** (index.html, mentions.html, app.js, style.css), scripts/initialiser.js, package.json. Le dossier tests/ est exclu du périmètre. Limites : pas de mesure à l'exécution (CPU, volumes SQL, poids réseau réel), tailles npm issues du registre, connexion.html référencée par app.js mais absente du dépôt. Projet globalement sobre : peu de constats, tous de faible impact.

<a id="green-001"></a>

#### 🔵 GREEN-001 : Polling de l'affluence toutes les 60 s sans pause quand l'onglet est masqué

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `public/js/app.js:58` |

**Preuve**

```text
setInterval(chargerAffluence, 60 * 1000);  // aucun écouteur visibilitychange dans public/js/app.js; chargerAffluence() fait fetch(API + "/affluence")
```

**Remédiation** : Suspendre le polling quand document.hidden est vrai (écouteur visibilitychange, rafraîchissement immédiat au retour), ou passer à SSE. Aligner l'intervalle sur le Cache-Control serveur (30 s) et éventuellement l'allonger (2-5 min).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Frontend/Services : limiter les requêtes réseau inutiles, web.dev — Page Visibility API

<a id="green-002"></a>

#### 🔵 GREEN-002 : Aucun index SQL sur creneaux.debut ni sur les clés étrangères de reservations

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | possible | llm | `scripts/initialiser.js:6` |

**Preuve**

```text
CREATE TABLE IF NOT EXISTS creneaux (id INTEGER PRIMARY KEY, bassin TEXT, debut TEXT, fin TEXT, places_restantes INTEGER);
CREATE TABLE IF NOT EXISTS reservations (id INTEGER PRIMARY KEY, creneau_id INTEGER, nageur_id INTEGER);  // aucun CREATE INDEX ; requête : WHERE debut >= datetime('now') ORDER BY ${colonne} (src/routes/creneaux.js:13-14)
```

**Remédiation** : Ajouter CREATE INDEX IF NOT EXISTS idx_creneaux_debut ON creneaux(debut) (et éventuellement (bassin), (places_restantes) selon le tri) et des index sur reservations(creneau_id) et reservations(nageur_id). Impact réel dépendant du volume, non mesuré ici.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Back-end : optimiser les requêtes et le stockage de données, creedengo GCI24 — Limit the number of returns for a SQL query (LIMIT déjà présent, l'index évite le scan complet)

<a id="green-003"></a>

#### ⚪ GREEN-003 : Images hors premier écran sans loading="lazy" (plan.svg, vague.svg)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| info (mineure) | likely | llm | `public/index.html:68` |

**Preuve**

```text
<img src="img/plan.svg" width="480" height="300">  // idem ligne 43 : <img src="img/vague.svg" alt="" class="separateur">. Inventaire scan.sh : 3 SVG, 1 Ko au total (plan.svg 551 o, vague.svg 198 o).
```

**Remédiation** : Ajouter loading="lazy" (et decoding="async") sur plan.svg et vague.svg. Gain très faible vu leur poids (< 1 Ko), à traiter si d'autres images sont ajoutées.

**Références** : web.dev — Browser-level image lazy-loading, RGESN (référentiel général d'écoconception de services numériques) — thème Contenus : images

<a id="green-004"></a>

#### ⚪ GREEN-004 : Intl.DateTimeFormat recréé à chaque appel de formaterHeure (2 fois par créneau)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| info (mineure) | likely | llm | `public/js/app.js:4` |

**Preuve**

```text
return new Intl.DateTimeFormat("fr-FR", { weekday: "long", hour: "2-digit", minute: "2-digit" }).format(new Date(iso));  // appelé lignes 28 et 32 pour chaque créneau (jusqu'à 20 par page, donc 40 instanciations)
```

**Remédiation** : Instancier le formateur une seule fois au niveau module : const FORMAT = new Intl.DateTimeFormat(...) puis FORMAT.format(new Date(iso)), et appeler formaterHeure une fois par créneau.

**Références** : MDN — Intl.DateTimeFormat : réutiliser l'instance pour de meilleures performances, RGESN (référentiel général d'écoconception de services numériques) — thème Frontend : limiter la consommation CPU côté client

<a id="green-005"></a>

#### ⚪ GREEN-005 : Dépendances natives lourdes pour un usage restreint (better-sqlite3 ~9,9 Mo, bcrypt)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| info (mineure) | likely | scan.sh | `package.json:17` |

**Preuve**

```text
better-sqlite3 11.7.0 : size_kb 9867 (npm-registry, inventaire scan.sh) ; bcrypt 5.1.1 : 108 Ko (package.json:16) utilisé uniquement via bcrypt.compare (src/routes/auth.js:18) ; engines node >=20.
```

**Remédiation** : Impact côté serveur uniquement (rien n'est servi au client). Sur Node >= 22.5, node:sqlite peut remplacer better-sqlite3 ; crypto.scrypt peut remplacer bcrypt mais impose une migration des hachages existants : à n'envisager que si l'empreinte de déploiement compte. Sinon, conserver.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — thème Back-end : limiter les dépendances

<a id="green-006"></a>

#### ⚪ GREEN-006 : Bonnes pratiques d'écoconception déjà en place (compression, cache, pagination, requêtes préparées)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| info (mineure) | likely | llm | `src/server.js:18` |

**Preuve**

```text
app.use(compression()); / express.static(..., { maxAge: "7d" }) (l.29) ; creneaux.js : SELECT avec colonnes explicites, LIMIT ? OFFSET ? (PAR_PAGE = 20), Cache-Control public max-age=60 / 30 ; requêtes préparées, pas d'appel SQL ou réseau dans une boucle ; aucun asset non minifié > 100 Ko.
```

**Remédiation** : Aucune action. Point de vigilance : l'interface (app.js) n'envoie jamais le paramètre page, seuls les 20 premiers créneaux sont accessibles ; ajouter une pagination côté client en conservant la limite serveur.

**Références** : creedengo GCI13 — Prefer API collections with pagination, creedengo GCI72 — Avoid SQL request in loop, creedengo GCI74 — Avoid SELECT * FROM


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
