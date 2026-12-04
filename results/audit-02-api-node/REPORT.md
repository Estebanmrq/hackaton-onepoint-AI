# Rapport d'audit : `projets/audit-02-api-node`

| | |
|---|---|
| Cible | `projets/audit-02-api-node` (git@github.com:Estebanmrq/hackaton-onepoint-AI.git @ 56d14aa) |
| Scan | 2026-12-04T13:07:55Z |
| Agent / modèle | Antigravity (Gemini 4 Hydrogen) |
| Rapport généré | 2026-12-04T13:52:31Z |
| Findings retenus | **34** |

## Résumé exécutif

**Risque global critique** : 34 points retenus, dont 5 critiques, 24 majeurs (11 high, 13 medium) et 5 mineurs (5 low).

**Trois actions prioritaires :**
1. Supprimer immédiatement `node-serialize` et l'exécution de commandes OS dans l'export, puis remplacer `jwt.decode()` par `jwt.verify()` pour restaurer le contrôle d'accès (SEC-001, SEC-002, SEC-003).
2. Corriger les injections SQL par concaténation et mettre à jour ou remplacer les dépendances critiques/majeures (`nodemailer`, `jsonwebtoken`, `lodash`, `moment`, `body-parser`) (SEC-004, SEC-005, SEC-010).
3. Éliminer les requêtes SQL en boucle (N+1) et réduire la fréquence du job de rappels de 10 s (GREEN-001, GREEN-002), tout en ajoutant `alt` et `lang` au gabarit d'e-mail (A11Y-001).

- **Sécurité** : 15 points (5 critical, 8 high, 2 medium), exposant l'API à l'exécution de code à distance, au contournement complet de l'authentification, aux injections SQL, à la fuite de secrets commités dans `.env` et à de nombreuses dépendances obsolètes.
- **Accessibilité** : 8 points (1 high, 5 medium, 2 low), limités au seul gabarit HTML d'e-mail de confirmation (`alt` manquant, absence de `lang`, tableau de mise en page, contrastes et titres).
- **Green IT** : 11 points (2 high, 6 medium, 3 low), pénalisés par des requêtes N+1, un polling toutes les 10 s, des `SELECT *` sans pagination, l'absence de compression/cache et des dépendances lourdes (`moment`, `lodash`, `nodemon` en prod).
- **Limites** : analyse statique sans exécuter le serveur Node.js ni mesurer la charge réelle. Les scanners Trivy, Semgrep et OSV-Scanner étaient absents sur ce poste (pas de lockfile npm non plus) et ont été compensés par l'API OSV et une revue complète du code ; les dépendances secondaires ont été regroupées (SEC-015) pour respecter le plafond de 15 points. Aucun point n'a été rejeté à la validation.

## Compteurs par axe et par gravité

| Axe | 🔴 critical | 🟠 high | 🟡 medium | 🔵 low | ⚪ info | Total |
|---|---:|---:|---:|---:|---:|---:|
| Sécurité | 5 | 8 | 2 | 0 | 0 | **15** |
| Accessibilité | 0 | 1 | 5 | 2 | 0 | **8** |
| Green IT | 0 | 2 | 6 | 3 | 0 | **11** |
| **Total** | **5** | **11** | **13** | **5** | **0** | **34** |

Échelle du sujet : 🔴 critical = **critique** · 🟠 high et 🟡 medium = **majeure** · 🔵 low et ⚪ info = **mineure**.

## Top 10 (tous axes confondus)

| # | Gravité | Axe | ID | Problème | Emplacement | Source | Confiance |
|---:|---|---|---|---|---|---|---|
| 1 | 🔴 critical | Sécurité | [SEC-001](#sec-001) | Désérialisation non sécurisée via node-serialize@0.0.4 permettant l'exécution de code à distance | `package.json:20` | osv-api | confirmed |
| 2 | 🔴 critical | Sécurité | [SEC-005](#sec-005) | Dépendance nodemailer@6.4.2 vulnérable à une injection de commandes (CVE-2020-7769) et 23 autres failles | `package.json:21` | osv-api | confirmed |
| 3 | 🔴 critical | Sécurité | [SEC-002](#sec-002) | Contournement total de l'authentification JWT par utilisation de jwt.decode() sans vérification de signature | `src/middleware/authentification.js:8` | llm | likely |
| 4 | 🔴 critical | Sécurité | [SEC-003](#sec-003) | Injection de commandes OS dans l'export d'archive via exec() et le paramètre req.query.nom | `src/routes/export.js:24` | llm | likely |
| 5 | 🔴 critical | Sécurité | [SEC-004](#sec-004) | Injections SQL sur la route de connexion et la recherche de salles par concaténation de chaînes | `src/routes/auth.js:29` | llm | likely |
| 6 | 🟠 high | Sécurité | [SEC-010](#sec-010) | Dépendance jsonwebtoken@8.5.0 vulnérable au contournement de validation et à l'usage de clés faibles | `package.json:16` | osv-api | confirmed |
| 7 | 🟠 high | Sécurité | [SEC-011](#sec-011) | Dépendance lodash@4.17.11 exposée à la pollution de prototype, injection de commande et ReDoS | `package.json:17` | osv-api | confirmed |
| 8 | 🟠 high | Sécurité | [SEC-012](#sec-012) | Dépendance moment@2.24.0 vulnérable à un ReDoS directement atteignable via req.body | `package.json:18` | osv-api | confirmed |
| 9 | 🟠 high | Sécurité | [SEC-013](#sec-013) | Dépendance body-parser@1.18.2 vulnérable à plusieurs dénis de service (extended: true et limite 50mb) | `package.json:12` | osv-api | confirmed |
| 10 | 🟠 high | Sécurité | [SEC-006](#sec-006) | Secrets réels commités dans .env et secrets de repli codés en dur dans le code source | `.env:3` | llm | likely |

## Correctifs proposés

**6 correctifs proposés** : 1 vérifiés par un outil, 0 toujours signalés, 5 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-02-api-node`, branche `fix/audit-02-api-node`, un commit par finding). **Le code de `projets/audit-02-api-node` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-02-api-node results/audit-02-api-node/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | critical | Remplace node-serialize par JSON pour lire le cookie de préférences (`5b59267`) | ⚪ non vérifié (à relire) : aucune version de dépendance vérifiable modifiée dans package.json | `package.json` (+0/−1), `src/utils/preferences.js` (+9/−5) | [SEC-001.diff](fixes/SEC-001.diff) |
| SEC-005 | critical | Met à jour nodemailer en 10.1.4 (`42774d5`) | ✅ vérifié : API OSV : nodemailer@10.1.4 : 0 vulnérabilité(s) connue(s) | `package.json` (+1/−1) | [SEC-005.diff](fixes/SEC-005.diff) |
| SEC-002 | critical | Vérifie la signature du jeton JWT avec jwt.verify (`5c21451`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/middleware/authentification.js` (+6/−2) | [SEC-002.diff](fixes/SEC-002.diff) |
| SEC-004 | critical | Paramètre les requêtes SQL de connexion et de recherche de salles (`a1215f8`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/routes/auth.js` (+2/−2), `src/routes/salles.js` (+1/−1) | [SEC-004.diff](fixes/SEC-004.diff) |
| A11Y-001 | high | Ajoute un texte alternatif au logo de l'e-mail de confirmation (`b9a3b02`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/templates/confirmation.html` (+1/−1) | [A11Y-001.diff](fixes/A11Y-001.diff) |
| GREEN-002 | high | Espace le job de rappels à 15 minutes et filtre les réservations déjà rappelées (`3e1026e`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/jobs/rappels.js` (+2/−2) | [GREEN-002.diff](fixes/GREEN-002.diff) |

Détail et diffs : [`fixes/FIXES.md`](fixes/FIXES.md).

## Détail par axe

### Sécurité (15 findings)

> Outils absents sur ce poste Windows : trivy, semgrep, osv-scanner (status: missing), compensés par une revue manuelle complète de tous les fichiers de projets/audit-02-api-node/ (.env, .env.example, Dockerfile, package.json, src/**). Outil utilisé : osv-api (osv_manifest.json, sans lockfile, toutes les versions sont pinned). Les paquets secondaires (express@4.16.0 non exposé via res.redirect, request@2.88.0 non importé, morgan@1.9.0 en format prédéfini "dev") ont été regroupés pour rester sous 15 findings. Points de durcissement supplémentaires notés hors quota : Dockerfile (node:latest, exécution root avec nodemon), énumération de comptes et absence de rate-limiting sur /api/auth/login, cookie prefs sans flags httpOnly/secure/sameSite.

<a id="sec-001"></a>

#### 🔴 SEC-001 : Désérialisation non sécurisée via node-serialize@0.0.4 permettant l'exécution de code à distance

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | confirmed | osv-api | `package.json:20` |

**Preuve**

```text
"node-serialize": "0.0.4" (pinned: true). CVE-2017-5941 (CRITICAL, aucun correctif). Appelé sur chaque requête via app.use(preferences.lire) (src/server.js:26) et serialize.unserialize(brut) sur le cookie req.cookies.prefs décodé en base64 (src/utils/preferences.js:8).
```

**Remédiation** : Supprimer node-serialize (aucune version corrigée disponible) et remplacer serialize.unserialize/serialize dans src/utils/preferences.js par JSON.parse et JSON.stringify avec validation stricte du schéma.

**Références** : CVE-2017-5941, GHSA-q4v7-4rhw-9hqm, CWE-502, OWASP A08:2021

**Correctif proposé** : Remplace node-serialize par JSON pour lire le cookie de préférences · [diff](fixes/SEC-001.diff) · ⚪ non vérifié (à relire)

<a id="sec-005"></a>

#### 🔴 SEC-005 : Dépendance nodemailer@6.4.2 vulnérable à une injection de commandes (CVE-2020-7769) et 23 autres failles

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | confirmed | osv-api | `package.json:21` |

**Preuve**

```text
"nodemailer": "6.4.2" (pinned: true). 24 vulnérabilités signalées par osv-api (max CRITICAL: CVE-2020-7769, HIGH: CVE-2026-82659, CVE-2026-82662, CVE-2025-14874, CVE-2026-92596, CVE-2026-100700). Utilisé dans src/utils/mail.js:5-15 (transport.sendMail avec des adresses utilisateurs).
```

**Remédiation** : Mettre à jour nodemailer vers la dernière version corrigée (>= 10.1.4 ou a minima >= 6.4.16 pour CVE-2020-7769) et valider les adresses e-mail avant envoi.

**Références** : CVE-2020-7769, GHSA-48ww-j4fc-435p, CVE-2026-82659, CVE-2026-82662, CVE-2025-14874

**Correctif proposé** : Met à jour nodemailer en 10.1.4 · [diff](fixes/SEC-005.diff) · ✅ vérifié

<a id="sec-002"></a>

#### 🔴 SEC-002 : Contournement total de l'authentification JWT par utilisation de jwt.decode() sans vérification de signature

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `src/middleware/authentification.js:8` |

**Preuve**

```text
const charge = jwt.decode(jeton);
if (!charge) return res.status(401).json({ erreur: "Jeton invalide" });
req.utilisateur = charge;
```

**Remédiation** : Remplacer jwt.decode(jeton) par jwt.verify(jeton, SECRET, { algorithms: ["HS256"] }) dans un bloc try/catch en utilisant la même variable d'environnement JWT_SECRET sans valeur de repli faible.

**Références** : CWE-347, CWE-287, OWASP A07:2021

**Correctif proposé** : Vérifie la signature du jeton JWT avec jwt.verify · [diff](fixes/SEC-002.diff) · ⚪ non vérifié (à relire)

<a id="sec-003"></a>

#### 🔴 SEC-003 : Injection de commandes OS dans l'export d'archive via exec() et le paramètre req.query.nom

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `src/routes/export.js:24` |

**Preuve**

```text
const nom = req.query.nom || "reservations";
...
exec("cd " + DOSSIER + " && zip " + nom + ".zip " + nom + ".csv", function (err2) {
```

**Remédiation** : Valider strictement req.query.nom avec une liste blanche alphanumérique (/^[a-zA-Z0-9_-]+$/) et remplacer exec() par execFile("zip", [nom + ".zip", nom + ".csv"], { cwd: DOSSIER }) ou une bibliothèque JavaScript pure (archiver).

**Références** : CWE-78, OWASP A03:2021

<a id="sec-004"></a>

#### 🔴 SEC-004 : Injections SQL sur la route de connexion et la recherche de salles par concaténation de chaînes

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `src/routes/auth.js:29` |

**Preuve**

```text
const sql = "SELECT * FROM utilisateurs WHERE email = '" + email + "' AND mot_de_passe = '" + hacher(motDePasse) + "'";
Autre occurrence : src/routes/salles.js:25 ("SELECT * FROM salles WHERE nom LIKE '%" + q + "%'").
```

**Remédiation** : Utiliser exclusivement des requêtes paramétrées SQLite : db.get("SELECT * FROM utilisateurs WHERE email = ? AND mot_de_passe = ?", [email, hacher(motDePasse)], ...) et db.all("SELECT * FROM salles WHERE nom LIKE ?", ["%" + q + "%"], ...).

**Références** : CWE-89, OWASP A03:2021

**Correctif proposé** : Paramètre les requêtes SQL de connexion et de recherche de salles · [diff](fixes/SEC-004.diff) · ⚪ non vérifié (à relire)

<a id="sec-010"></a>

#### 🟠 SEC-010 : Dépendance jsonwebtoken@8.5.0 vulnérable au contournement de validation et à l'usage de clés faibles

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | osv-api | `package.json:16` |

**Preuve**

```text
"jsonwebtoken": "8.5.0" (pinned: true). 3 vulnérabilités signalées par osv-api (HIGH: CVE-2022-23539, MODERATE: CVE-2022-23540, CVE-2022-23541). Utilisé dans src/routes/auth.js:38 et src/middleware/authentification.js:8.
```

**Remédiation** : Mettre à jour jsonwebtoken vers >= 9.0.0 et utiliser jwt.verify() avec algorithmes explicitement restreints.

**Références** : CVE-2022-23539, GHSA-8cf7-32gw-wr33, CVE-2022-23540, CVE-2022-23541

<a id="sec-011"></a>

#### 🟠 SEC-011 : Dépendance lodash@4.17.11 exposée à la pollution de prototype, injection de commande et ReDoS

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | osv-api | `package.json:17` |

**Preuve**

```text
"lodash": "4.17.11" (pinned: true). 6 vulnérabilités (CRITICAL CVE-2019-10744, HIGH CVE-2021-23337, CVE-2020-8203, CVE-2026-4800). Gravité ramenée à high car seul _.sortBy(salles, "nom") est appelé dans src/routes/salles.js:17.
```

**Remédiation** : Mettre à jour lodash vers >= 4.18.0 (ou >= 4.17.23) ou remplacer _.sortBy par Array.prototype.sort() natif.

**Références** : CVE-2019-10744, GHSA-jf85-cpcp-j695, CVE-2021-23337, CVE-2020-8203, CVE-2026-4800

<a id="sec-012"></a>

#### 🟠 SEC-012 : Dépendance moment@2.24.0 vulnérable à un ReDoS directement atteignable via req.body

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | osv-api | `package.json:18` |

**Preuve**

```text
"moment": "2.24.0" (pinned: true). 2 vulnérabilités HIGH (CVE-2022-31129 ReDoS, CVE-2022-24785 Path Traversal). Utilisé directement sur des entrées utilisateur dans src/routes/reservations.js:20-21 (moment(req.body.debut), moment(req.body.fin)).
```

**Remédiation** : Mettre à jour moment vers >= 2.29.4 ou migrer vers une alternative maintenue (luxon, date-fns ou Date/Temporal natif) avec validation préalable du format ISO-8601.

**Références** : CVE-2022-31129, GHSA-wc69-rhjr-hc9g, CVE-2022-24785, GHSA-8hfj-j24r-96c4

<a id="sec-013"></a>

#### 🟠 SEC-013 : Dépendance body-parser@1.18.2 vulnérable à plusieurs dénis de service (extended: true et limite 50mb)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | osv-api | `package.json:12` |

**Preuve**

```text
"body-parser": "1.18.2" (pinned: true). 2 vulnérabilités HIGH (CVE-2026-111181, CVE-2024-45590 sur urlencoded) et 1 LOW (CVE-2026-12590). Configuré avec extended: true et limit: "50mb" dans src/server.js:23-24.
```

**Remédiation** : Mettre à jour body-parser vers >= 1.20.9 (ou >= 2.4.0) ou utiliser express.json()/express.urlencoded() d'Express à jour avec une limite raisonnable (ex. 100kb).

**Références** : CVE-2024-45590, GHSA-qwcr-r2fm-qrc7, CVE-2026-111181, GHSA-27r3-jxmh-p828, CVE-2026-12590

<a id="sec-006"></a>

#### 🟠 SEC-006 : Secrets réels commités dans .env et secrets de repli codés en dur dans le code source

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `.env:3` |

**Preuve**

```text
JWT_SECRET=vB9!*** (.env:3) et SMTP_PASSWORD=Mair*** (.env:6).
Autres occurrences : src/routes/auth.js:8 (const SECRET = process.env.JWT_SECRET || "rese***") et src/utils/mail.js:10 (pass: process.env.SMTP_PASSWORD || "Mair***").
```

**Remédiation** : Retirer .env du dépôt Git, révoquer et régénérer JWT_SECRET et SMTP_PASSWORD, supprimer les valeurs de repli en dur dans auth.js et mail.js, et exiger ces variables au démarrage.

**Références** : CWE-798, CWE-312, OWASP A07:2021

<a id="sec-007"></a>

#### 🟠 SEC-007 : Traversée de répertoire (Path Traversal) dans la lecture et l'écriture de fichiers d'export

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/routes/export.js:32` |

**Preuve**

```text
const fichier = path.join(DOSSIER, req.query.nom);
const contenu = fs.readFileSync(fichier);
Autre occurrence : src/routes/export.js:23 (fs.writeFileSync(path.join(DOSSIER, nom + ".csv"), csv)).
```

**Remédiation** : Extraire path.basename(String(req.query.nom || "")), rejeter tout caractère hors [a-zA-Z0-9._-] et vérifier que path.resolve(DOSSIER, nom) commence par path.resolve(DOSSIER) + path.sep.

**Références** : CWE-22, OWASP A01:2021

<a id="sec-008"></a>

#### 🟠 SEC-008 : IDOR et assignation de masse sur les réservations permettant lecture, modification et suppression arbitraires

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/routes/reservations.js:40` |

**Preuve**

```text
const maj = Object.assign(resa, req.body);
db.run("UPDATE reservations SET salle_id = ?, debut = ?, fin = ?, motif = ?, statut = ?, tarif = ?, utilisateur_id = ? WHERE id = ?", ...)
Autres occurrences sans contrôle de propriété : GET /:id (ligne 12) et DELETE /:id (ligne 53).
```

**Remédiation** : Vérifier que resa.utilisateur_id === req.utilisateur.id (ou role === "admin") sur GET, PUT et DELETE /:id, et restreindre les champs modifiables par l'utilisateur (exclure statut, tarif, utilisateur_id).

**Références** : CWE-639, CWE-915, OWASP A01:2021

<a id="sec-009"></a>

#### 🟠 SEC-009 : Hachage de mots de passe par MD5 sans sel et journalisation du mot de passe en clair à l'inscription

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/routes/auth.js:11` |

**Preuve**

```text
return crypto.createHash("md5").update(motDePasse).digest("hex");
Autre occurrence : src/routes/auth.js:21 passe motDePasse en clair à mail.bienvenue(...), qui le journalise dans src/utils/mail.js:20 (console.log("Nouveau compte :", JSON.stringify(utilisateur));).
```

**Remédiation** : Remplacer MD5 par bcrypt ou argon2 avec sel unique par utilisateur, et supprimer motDePasse de l'objet transmis à mail.bienvenue() et des logs.

**Références** : CWE-916, CWE-328, CWE-532, OWASP A02:2021

<a id="sec-015"></a>

#### 🟡 SEC-015 : Dépendances secondaires vulnérables (morgan@1.9.0, express@4.16.0, request@2.88.0)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:19` |

**Preuve**

```text
morgan@1.9.0 (ligne 19, CVE-2019-5413 CRITICAL mais utilisé uniquement avec le format prédéfini "dev" dans src/server.js:22 + 3 log forging MODERATE) ; express@4.16.0 (ligne 15, CVE-2024-29041 MODERATE, CVE-2024-43796 LOW, res.redirect non utilisé) ; request@2.88.0 (ligne 23, CVE-2023-28155 MODERATE, non importé dans src/).
```

**Remédiation** : Mettre à jour morgan >= 1.12.1, express >= 4.20.0 (ou >= 5.0.0) et supprimer la dépendance inutilisée request.

**Références** : CVE-2019-5413, GHSA-gwg9-rgvj-4h5j, CVE-2024-29041, CVE-2024-43796, CVE-2023-28155

<a id="sec-014"></a>

#### 🟡 SEC-014 : CORS permissif avec credentials, exposition publique de /exports via serveIndex et traces d'erreurs

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/server.js:21` |

**Preuve**

```text
app.use(cors({ origin: "*", credentials: true }));
Autres occurrences dans src/server.js : ligne 28 (app.use("/exports", ..., serveIndex(...)) sans authentification) et ligne 41 (res.status(500).json({ erreur: err.message, pile: err.stack })).
```

**Remédiation** : Restreindre cors() aux origines autorisées, protéger /exports par authentifier + exigerAdmin sans serveIndex, ajouter helmet(), et ne pas renvoyer err.stack en production.

**Références** : CWE-942, CWE-548, CWE-209, OWASP A05:2021


### Accessibilité (8 findings)

> 1/1 fichier d'interface listé dans a11y_files.txt lu (src/templates/confirmation.html), ainsi que src/utils/mail.js qui le charge et l'injecte. Le dépôt est une API Node.js sans autre vue HTML/CSS/JS front-end. Limites : analyse statique uniquement, sans rendu dans un client de messagerie ni test avec lecteur d'écran ; le rendu final dépend des clients mail (support CSS, mode sombre, affichage des images distantes).

<a id="a11y-001"></a>

#### 🟠 A11Y-001 : Image du logo sans attribut alt dans le gabarit d'e-mail

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/templates/confirmation.html:10` |

**Preuve**

```text
<img src="https://reservsalles.villebrune.example/img/logo-mairie.png" width="180">
```

**Remédiation** : Ajouter un attribut alt décrivant le logo de la mairie : <img src="https://reservsalles.villebrune.example/img/logo-mairie.png" width="180" alt="Mairie de Villebrune">

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 1.1

**Correctif proposé** : Ajoute un texte alternatif au logo de l'e-mail de confirmation · [diff](fixes/A11Y-001.diff) · ⚪ non vérifié (à relire)

<a id="a11y-002"></a>

#### 🟡 A11Y-002 : Balise &lt;html> sans attribut lang

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/templates/confirmation.html:2` |

**Preuve**

```text
<html>
```

**Remédiation** : Déclarer la langue principale du document sur la balise html : <html lang="fr">

**Références** : WCAG 2.2 — 3.1.1 Langue de la page (A), RGAA 4.1 — 8.3

<a id="a11y-003"></a>

#### 🟡 A11Y-003 : Contraste insuffisant du texte de pied de page (#bbbbbb sur #ffffff)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/templates/confirmation.html:25` |

**Preuve**

```text
<td style="padding:16px 24px;color:#bbbbbb;font-size:10px;"> (dans <table ... style="background:#ffffff;">, ligne 7) — ratio calculé par scripts/contrast.py : 1.92:1 (< 4.5:1)
```

**Remédiation** : Assombrir la couleur du texte pour atteindre au moins 4.5:1 sur fond blanc, par exemple #595959 (ratio 7.0:1) : <td style="padding:16px 24px;color:#595959;font-size:12px;">

**Références** : WCAG 2.2 — 1.4.3 Contraste minimum (AA), RGAA 4.1 — 3.2

<a id="a11y-004"></a>

#### 🟡 A11Y-004 : Indicateur de statut véhiculé uniquement par la couleur et au contraste insuffisant

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/templates/confirmation.html:18` |

**Preuve**

```text
<span style="display:inline-block;width:12px;height:12px;background:#f39c12;"></span>
          Statut de la demande (fond #ffffff, ratio #f39c12/#ffffff calculé par scripts/contrast.py : 2.19:1 < 3:1)
```

**Remédiation** : Exprimer explicitement le statut en texte (comme dans la version texte de src/utils/mail.js) et utiliser une couleur d'indicateur contrastée à au moins 3:1 sur #ffffff (ex. #b45309) avec aria-hidden="true" sur la pastille décorative : <span aria-hidden="true" style="display:inline-block;width:12px;height:12px;background:#b45309;"></span> Statut : en attente de validation

**Références** : WCAG 2.2 — 1.4.1 Utilisation de la couleur (A), WCAG 2.2 — 1.4.11 Contraste du contenu non textuel (AA), RGAA 4.1 — 3.1, RGAA 4.1 — 3.3

<a id="a11y-005"></a>

#### 🟡 A11Y-005 : Intitulé de lien non explicite (« cliquez ici »)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/templates/confirmation.html:21` |

**Preuve**

```text
<p>Pour suivre ou annuler votre demande, <a href="https://reservsalles.villebrune.example/mes-reservations">cliquez ici</a>.</p>
```

**Remédiation** : Donner au lien un intitulé explicite décrivant sa destination : <p><a href="https://reservsalles.villebrune.example/mes-reservations">Suivre ou annuler votre demande</a>.</p>

**Références** : WCAG 2.2 — 2.4.4 Fonction du lien (selon le contexte) (A), RGAA 4.1 — 6.1

<a id="a11y-006"></a>

#### 🟡 A11Y-006 : Titre principal balisé avec &lt;p> au lieu d'un élément &lt;h1>

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/templates/confirmation.html:15` |

**Preuve**

```text
<p style="font-size:20px;font-weight:bold;">Réservation n°{{numero}}</p>
```

**Remédiation** : Remplacer le paragraphe stylé par un véritable titre de niveau 1 : <h1 style="margin:0 0 16px;font-size:20px;font-weight:bold;">Réservation n°{{numero}}</h1>

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 2.4.6 En-têtes et étiquettes (AA), RGAA 4.1 — 9.1

<a id="a11y-007"></a>

#### 🔵 A11Y-007 : Balise &lt;title> absente dans l'en-tête du document HTML

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `src/templates/confirmation.html:3` |

**Preuve**

```text
<head>
  <meta charset="utf-8">
</head>
```

**Remédiation** : Ajouter une balise <title> descriptive dans <head> : <title>Confirmation de réservation — ReservSalles</title>

**Références** : WCAG 2.2 — 2.4.2 Titre de page (A), RGAA 4.1 — 8.5

<a id="a11y-008"></a>

#### 🔵 A11Y-008 : Tableau de mise en page sans role="presentation"

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | possible | llm | `src/templates/confirmation.html:7` |

**Preuve**

```text
<table width="600" cellpadding="0" cellspacing="0" align="center" style="background:#ffffff;">
```

**Remédiation** : Ajouter role="presentation" sur le tableau utilisé uniquement pour la mise en page : <table role="presentation" width="600" cellpadding="0" cellspacing="0" align="center" style="background:#ffffff;">

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), RGAA 4.1 — 5.8


### Green IT (11 findings)

> Inventaire déterministe green_inventory.json (tailles npm du registre) et lecture complète des 10 fichiers JS, du package.json, du Dockerfile et du template HTML. Limites : aucune exécution ni mesure dynamique (CPU, RAM, bande passante) effectuée.

<a id="green-001"></a>

#### 🟠 GREEN-001 : Requêtes SQL en boucle (N+1) sur /api/salles et le job de rappels

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/routes/salles.js:14` |

**Preuve**

```text
src/routes/salles.js:13-18 : salles.forEach(function (salle) { db.all("SELECT * FROM reservations WHERE salle_id = " + salle.id, ...); });
Autre occurrence : src/jobs/rappels.js:9-10 : resas.forEach(function (resa) { db.get("SELECT * FROM utilisateurs WHERE id = ?", [resa.utilisateur_id], ...); });
```

**Remédiation** : Remplacer les requêtes en boucle par une jointure SQL (LEFT JOIN) ou une requête groupée avec WHERE ... IN (...), puis regrouper les résultats en mémoire.

**Références** : creedengo GCI72 — Avoid SQL request in loop

<a id="green-002"></a>

#### 🟠 GREEN-002 : Polling toutes les 10 secondes déclenchant un scan complet de la table reservations

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/jobs/rappels.js:23` |

**Preuve**

```text
src/jobs/rappels.js:22-24 : function demarrer() { setInterval(verifier, 10 * 1000); }
src/jobs/rappels.js:7 : db.all("SELECT * FROM reservations", function (err, resas) {
```

**Remédiation** : Espacer la fréquence d'exécution (ex. toutes les 15 à 60 minutes) pour des rappels envoyés 24 h à l'avance, et filtrer directement en SQL (WHERE rappel_envoye = 0 AND debut BETWEEN ...).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Hébergement et backend / Traitement asynchrone et polling

**Correctif proposé** : Espace le job de rappels à 15 minutes et filtre les réservations déjà rappelées · [diff](fixes/GREEN-002.diff) · ⚪ non vérifié (à relire)

<a id="green-003"></a>

#### 🟡 GREEN-003 : Dépendance lourde moment (2 726 Ko) pour de simples calculs de durée

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | scan.sh | `package.json:18` |

**Preuve**

```text
green_inventory.json : { "name": "moment", "version": "2.24.0", "size_kb": 2726, "known_heavy_alternative": "dayjs, date-fns ou Intl natif" }
Usages : src/jobs/rappels.js:12 (moment(resa.debut).diff(moment(), "hours")) et src/routes/reservations.js:20-27 (diff en heures et toISOString()).
```

**Remédiation** : Remplacer moment par l'API native Date de JavaScript (ou dayjs ~2 Ko) pour calculer les écarts en heures et formater en ISO 8601, puis désinstaller moment.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Architecture / Choix des dépendances

<a id="green-004"></a>

#### 🟡 GREEN-004 : Import global de lodash (1 366 Ko) utilisé uniquement pour sortBy

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | scan.sh | `src/routes/salles.js:2` |

**Preuve**

```text
green_inventory.json : { "name": "lodash", "version": "4.17.11", "size_kb": 1366, "known_heavy_alternative": "fonctions natives ou imports ciblés (lodash-es)" }
src/routes/salles.js:2 : const _ = require("lodash");
src/routes/salles.js:17 : if (restantes === 0) res.json(_.sortBy(salles, "nom"));
```

**Remédiation** : Remplacer _.sortBy(salles, "nom") par salles.sort((a, b) => a.nom.localeCompare(b.nom)) et supprimer la dépendance lodash de package.json.

**Références** : creedengo GCI9 — No import all from library, RGESN (référentiel général d'écoconception de services numériques) — Architecture / Choix des dépendances

<a id="green-005"></a>

#### 🟡 GREEN-005 : Requêtes SQL SELECT * récupérant des colonnes inutiles

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/routes/salles.js:9` |

**Preuve**

```text
src/routes/salles.js:9 : db.all("SELECT * FROM salles", ...)
Autres occurrences : src/routes/salles.js:14,25,32 ; src/routes/reservations.js:12,37 ; src/routes/auth.js:29 (SELECT * FROM utilisateurs inclut mot_de_passe) ; src/routes/export.js:16 ; src/jobs/rappels.js:7,10.
```

**Remédiation** : Lister explicitement les colonnes nécessaires dans chaque requête SELECT (en excluant notamment mot_de_passe sur utilisateurs).

**Références** : creedengo GCI74 — Avoid SELECT * FROM

<a id="green-006"></a>

#### 🟡 GREEN-006 : Absence de pagination et de limite sur les endpoints de listes

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/routes/salles.js:9` |

**Preuve**

```text
src/routes/salles.js:9 : db.all("SELECT * FROM salles", ...)
src/routes/salles.js:25 : db.all("SELECT * FROM salles WHERE nom LIKE '%" + q + "%'", ...)
Autre occurrence : src/routes/export.js:16 : db.all("SELECT * FROM reservations", ...).
```

**Remédiation** : Ajouter des paramètres de pagination (limit, offset) bornés côté serveur sur les routes de consultation et utiliser LIMIT/OFFSET dans les requêtes SQL.

**Références** : creedengo GCI13 — Prefer API collections with pagination, creedengo GCI24 — Limit the number of returns for a SQL query

<a id="green-007"></a>

#### 🟡 GREEN-007 : Absence de compression HTTP et de cache sur les fichiers statiques

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/server.js:28` |

**Preuve**

```text
src/server.js:28 : app.use("/exports", express.static(path.join(__dirname, "../exports")), serveIndex(path.join(__dirname, "../exports")));
Aucun middleware compression (gzip/brotli) ni option maxAge/Cache-Control configuré dans src/server.js.
```

**Remédiation** : Activer le middleware compression sur Express (ou au niveau du reverse proxy) et configurer maxAge sur express.static (ex. { maxAge: "1d" }).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Hébergement et backend / Compression et mise en cache

<a id="green-008"></a>

#### 🟡 GREEN-008 : Utilisation de nodemon en production dans le Dockerfile

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `Dockerfile:8` |

**Preuve**

```text
Dockerfile:8 : CMD ["npm", "run", "dev"]
package.json:8 : "dev": "nodemon src/server.js"
green_inventory.json : "nodemon" (103 Ko) présent dans dependencies de production.
```

**Remédiation** : Utiliser CMD ["npm", "start"] (node src/server.js) dans le Dockerfile et déplacer nodemon dans devDependencies.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Hébergement et backend / Sobriété de l'environnement d'exécution

<a id="green-009"></a>

#### 🔵 GREEN-009 : Dépendance request (202 Ko) déclarée en production mais inutilisée

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | confirmed | scan.sh | `package.json:23` |

**Preuve**

```text
green_inventory.json : { "name": "request", "version": "2.88.0", "size_kb": 202, "known_heavy_alternative": "fetch natif (Node 18+)" }
Aucune occurrence de require("request") dans src/.
```

**Remédiation** : Supprimer la dépendance inutilisée request de package.json.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Architecture / Suppression du code et des dépendances inutilisées

<a id="green-010"></a>

#### 🔵 GREEN-010 : Lecture disque synchrone du template HTML à chaque e-mail de confirmation

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `src/utils/mail.js:26` |

**Preuve**

```text
src/utils/mail.js:25-26 : function confirmation(email, idReservation) { const modele = fs.readFileSync(path.join(__dirname, "../templates/confirmation.html"), "utf8");
```

**Remédiation** : Charger le template confirmation.html une seule fois au démarrage du module plutôt qu'à chaque appel à confirmation().

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Hébergement et backend / Mise en cache des ressources

<a id="green-011"></a>

#### 🔵 GREEN-011 : Image Docker de base node:latest non allégée

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `Dockerfile:1` |

**Preuve**

```text
Dockerfile:1 : FROM node:latest
```

**Remédiation** : Utiliser une image de base épinglée et allégée telle que node:20-alpine ou node:20-slim, et ajouter un fichier .dockerignore.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Hébergement et backend / Conteneurisation sobre


## Couverture et méthode

| Outil | Statut | Version |
|---|---|---|
| trivy | ❌ missing |  |
| semgrep | ❌ missing |  |
| osv-scanner | ❌ missing |  |
| osv-api | ✅ ok |  |
| a11y-inventory | ✅ ok |  |
| green-inventory | ✅ ok |  |

1. **Scanners déterministes** (`scripts/scan.sh`) : Trivy, Semgrep, OSV-Scanner, API OSV (package.json sans lockfile), inventaires a11y et green → [`raw/audit-02-api-node/`](../../raw/audit-02-api-node/).
2. **Sous-agents LLM** (`.claude/agents/`) : trient les sorties d'outils, éliminent les faux positifs, vérifient l'exploitabilité dans le code et complètent par une lecture ciblée → `results/audit-02-api-node/<axe>.json`.
3. **Validation et fusion** (`scripts/report.py`) : schéma (jsonschema), fichier et ligne cités vérifiés dans la cible, findings invalides écartés → ce rapport.

**Confiance** : `confirmed` = signalé par un outil et vérifié ; `likely` = très probable ; `possible` = à vérifier. Un finding issu uniquement de la lecture du code (`source: llm`) ne dépasse jamais `likely`.
Périmètre exclu : .git, node_modules, vendor, bower_components, test, tests, __tests__, spec, e2e, cypress, coverage, .venv, venv, __pycache__, devDependencies (sauf justification).
