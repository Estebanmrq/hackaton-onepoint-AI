# Correctifs proposés : `projets/audit-05-piscine`

Générés à partir de l'audit [`REPORT.md`](../REPORT.md) par `/fix` (agent `fixer`) le 2026-12-04T15:34:59Z.

**6 correctifs proposés** : 2 vérifiés par un outil, 0 toujours signalés, 4 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-05-piscine`, branche `fix/audit-05-piscine`, un commit par finding). **Le code de `projets/audit-05-piscine` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-05-piscine results/audit-05-piscine/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | high | passe compression en 1.8.2 (`bf09dc0`) | ✅ vérifié : API OSV : compression@1.8.2 : 0 vulnérabilité(s) connue(s) | `package.json` (+1/−1) | [SEC-001.diff](SEC-001.diff) |
| SEC-002 | high | limite les réservations : unicité, plafond, créneaux futurs et limiteur de débit (`6e7e5b5`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/routes/creneaux.js` (+16/−5) | [SEC-002.diff](SEC-002.diff) |
| SEC-003 | medium | ne crée le compte de démonstration que si DEMO_PASSWORD est fournie (`50566e1`) | ✅ vérifié : Semgrep ne signale plus generic.secrets.security.detected-bcrypt-hash.detected-bcrypt-hash sur scripts/initialiser.js | `scripts/initialiser.js` (+6/−3) | [SEC-003.diff](SEC-003.diff) |
| SEC-004 | medium | compare un hash factice quand l'e-mail est inconnu (`6f2920d`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/routes/auth.js` (+4/−1) | [SEC-004.diff](SEC-004.diff) |
| A11Y-001 | medium | contraste l'indicateur de focus sur fond clair et sur le bandeau bleu (`41ed515`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `public/css/style.css` (+7/−1) | [A11Y-001.diff](A11Y-001.diff) |
| A11Y-002 | medium | ajoute une alternative textuelle au plan d'accès (`0164ffe`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `public/index.html` (+1/−1) | [A11Y-002.diff](A11Y-002.diff) |

## SEC-001 : compression 1.7.5 : déni de service par fuite mémoire (GHSA-vc2v-76pw-4v95)

**Correctif** : passe compression en 1.8.2 · commit `bf09dc0` · ✅ vérifié : API OSV : compression@1.8.2 : 0 vulnérabilité(s) connue(s)

```diff
diff --git a/package.json b/package.json
index 9a2b80e..847f111 100644
--- a/package.json
+++ b/package.json
@@ -15,7 +15,7 @@
   "dependencies": {
     "bcrypt": "5.1.1",
     "better-sqlite3": "11.7.0",
-    "compression": "1.7.5",
+    "compression": "1.8.2",
     "express": "4.21.2",
     "express-rate-limit": "7.4.1",
     "helmet": "8.0.0",
```

## SEC-002 : Réservation sans limite ni unicité : un nageur peut vider tous les créneaux

**Correctif** : limite les réservations : unicité, plafond, créneaux futurs et limiteur de débit · commit `6e7e5b5` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/src/routes/creneaux.js b/src/routes/creneaux.js
index 4ecfa99..b19ffb4 100644
--- a/src/routes/creneaux.js
+++ b/src/routes/creneaux.js
@@ -1,10 +1,13 @@
 const express = require("express");
+const rateLimit = require("express-rate-limit");
 const db = require("../db");
 const { authentifier } = require("../middleware/authentification");
 
 const router = express.Router();
 const TRI = { date: "debut", bassin: "bassin", places: "places_restantes" };
 const PAR_PAGE = 20;
+const MAX_RESERVATIONS_ACTIVES = 5;
+const limiteur = rateLimit({ windowMs: 15 * 60 * 1000, limit: 20, standardHeaders: "draft-7", legacyHeaders: false });
 
 router.get("/", function (req, res) {
   const colonne = TRI[req.query.tri] || "debut";
@@ -24,17 +27,25 @@ router.get("/affluence", function (req, res) {
 });
 
 const reserver = db.transaction(function (creneauId, nageurId) {
-  const maj = db.prepare("UPDATE creneaux SET places_restantes = places_restantes - 1 WHERE id = ? AND places_restantes > 0")
+  const existante = db.prepare("SELECT 1 FROM reservations WHERE creneau_id = ? AND nageur_id = ?")
+    .get(creneauId, nageurId);
+  if (existante) return "Créneau déjà réservé";
+  const { actives } = db.prepare(`SELECT COUNT(*) AS actives FROM reservations r JOIN creneaux c ON c.id = r.creneau_id
+                                  WHERE r.nageur_id = ? AND c.debut >= datetime('now')`).get(nageurId);
+  if (actives >= MAX_RESERVATIONS_ACTIVES) return "Nombre maximal de réservations atteint";
+  const maj = db.prepare(`UPDATE creneaux SET places_restantes = places_restantes - 1
+                          WHERE id = ? AND places_restantes > 0 AND debut >= datetime('now')`)
     .run(creneauId);
-  if (maj.changes === 0) return false;
+  if (maj.changes === 0) return "Créneau complet ou indisponible";
   db.prepare("INSERT INTO reservations (creneau_id, nageur_id) VALUES (?, ?)").run(creneauId, nageurId);
-  return true;
+  return null;
 });
 
-router.post("/:id/reservation", authentifier, function (req, res) {
+router.post("/:id/reservation", authentifier, limiteur, function (req, res) {
   const id = Number(req.params.id);
   if (!Number.isInteger(id)) return res.status(400).json({ erreur: "Créneau invalide" });
-  if (!reserver(id, req.utilisateur.id)) return res.status(409).json({ erreur: "Créneau complet" });
+  const refus = reserver(id, req.utilisateur.id);
+  if (refus) return res.status(409).json({ erreur: refus });
   res.status(201).json({ ok: true });
 });
 
```

## SEC-003 : Compte de démonstration à mot de passe connu créé par le script d'initialisation

**Correctif** : ne crée le compte de démonstration que si DEMO_PASSWORD est fournie · commit `50566e1` · ✅ vérifié : Semgrep ne signale plus generic.secrets.security.detected-bcrypt-hash.detected-bcrypt-hash sur scripts/initialiser.js

```diff
diff --git a/scripts/initialiser.js b/scripts/initialiser.js
index 0b790af..acd6ba4 100644
--- a/scripts/initialiser.js
+++ b/scripts/initialiser.js
@@ -1,4 +1,5 @@
-// Crée le schéma et un compte de démonstration (mot de passe : demo-piscine, à changer)
+// Crée le schéma et, seulement si DEMO_PASSWORD est définie, un compte de démonstration
+const bcrypt = require("bcrypt");
 const db = require("../src/db");
 
 db.exec(`
@@ -9,7 +10,9 @@ db.exec(`
   INSERT OR IGNORE INTO affluence (id, presents, capacite) VALUES (1, 0, 180);
 `);
 
-db.prepare("INSERT OR IGNORE INTO nageurs (email, mot_de_passe) VALUES (?, ?)")
-  .run("demo@tilleuls.example", "$2b$12$Q9Zx0n0pM2s7mJbq3b3C1eS1wGq7l0JxWvZ7uS0kq5fJ3o9bX7H2u");
+if (process.env.DEMO_PASSWORD) {
+  db.prepare("INSERT OR IGNORE INTO nageurs (email, mot_de_passe) VALUES (?, ?)")
+    .run("demo@tilleuls.example", bcrypt.hashSync(process.env.DEMO_PASSWORD, 12));
+}
 
 console.log("Base initialisée.");
```

## SEC-004 : Énumération de comptes par temporisation sur la connexion (bcrypt sauté si e-mail inconnu)

**Correctif** : compare un hash factice quand l'e-mail est inconnu · commit `6f2920d` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/src/routes/auth.js b/src/routes/auth.js
index 8e560b6..2f5538b 100644
--- a/src/routes/auth.js
+++ b/src/routes/auth.js
@@ -7,6 +7,8 @@ const db = require("../db");
 const router = express.Router();
 const limiteur = rateLimit({ windowMs: 15 * 60 * 1000, limit: 10, standardHeaders: "draft-7", legacyHeaders: false });
 const parEmail = db.prepare("SELECT id, email, mot_de_passe FROM nageurs WHERE email = ?");
+// Comparé quand l'e-mail est inconnu, pour un temps de réponse identique (même coût que les vrais hash)
+const HASH_FACTICE = bcrypt.hashSync("compte-inexistant", 12);
 
 router.post("/connexion", limiteur, async function (req, res, next) {
   try {
@@ -15,7 +17,8 @@ router.post("/connexion", limiteur, async function (req, res, next) {
       return res.status(400).json({ erreur: "Requête invalide" });
     }
     const nageur = parEmail.get(email.trim().toLowerCase());
-    const valide = nageur && (await bcrypt.compare(motDePasse, nageur.mot_de_passe));
+    const correspond = await bcrypt.compare(motDePasse, nageur ? nageur.mot_de_passe : HASH_FACTICE);
+    const valide = nageur && correspond;
     if (!valide) return res.status(401).json({ erreur: "Identifiants incorrects" });
     const jeton = jwt.sign({ id: nageur.id }, process.env.JWT_SECRET, { algorithm: "HS256", expiresIn: "30d" });
     res.json({ jeton });
```

## A11Y-001 : Indicateur de focus (#f2a900) trop peu contraste sur fond blanc (2.01:1)

**Correctif** : contraste l'indicateur de focus sur fond clair et sur le bandeau bleu · commit `41ed515` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/public/css/style.css b/public/css/style.css
index a8dd406..07e4fa6 100644
--- a/public/css/style.css
+++ b/public/css/style.css
@@ -17,10 +17,16 @@ a {
 }
 
 :focus-visible {
-  outline: 3px solid #f2a900;
+  outline: 3px solid #0b4f7c;
   outline-offset: 2px;
 }
 
+/* Sur le bandeau bleu (le lien d'évitement s'affiche par-dessus), contour blanc */
+.entete :focus-visible,
+.lien-evitement:focus-visible {
+  outline-color: #fff;
+}
+
 .lien-evitement {
   position: absolute;
   left: -9999px;
```

## A11Y-002 : Image du plan d'acces sans attribut alt

**Correctif** : ajoute une alternative textuelle au plan d'accès · commit `0164ffe` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/public/index.html b/public/index.html
index ea884fe..57fff6b 100644
--- a/public/index.html
+++ b/public/index.html
@@ -65,7 +65,7 @@
     <section id="acces" aria-labelledby="titre-acces">
       <h2 id="titre-acces">Accès</h2>
       <p>12 avenue des Tilleuls · bus 21 et 64, arrêt « Piscine ».</p>
-      <img src="img/plan.svg" width="480" height="300">
+      <img src="img/plan.svg" width="480" height="300" alt="Plan : la piscine est au nord-est du carrefour, l'arrêt Piscine (bus 21 et 64) au sud-ouest">
       <p>
         <a href="https://www.transports.example/lignes/21" rel="noopener noreferrer" target="_blank">
           Horaires du bus 21<span class="sr-only"> (nouvelle fenêtre)</span>
```
