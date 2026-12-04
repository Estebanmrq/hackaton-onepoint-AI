# Correctifs proposés : `projets/audit-02-api-node`

Générés à partir de l'audit [`REPORT.md`](../REPORT.md) par `/fix` (agent `fixer`) le 2026-12-04T13:52:30Z.

**6 correctifs proposés** : 1 vérifiés par un outil, 0 toujours signalés, 5 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-02-api-node`, branche `fix/audit-02-api-node`, un commit par finding). **Le code de `projets/audit-02-api-node` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-02-api-node results/audit-02-api-node/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | critical | Remplace node-serialize par JSON pour lire le cookie de préférences (`5b59267`) | ⚪ non vérifié (à relire) : aucune version de dépendance vérifiable modifiée dans package.json | `package.json` (+0/−1), `src/utils/preferences.js` (+9/−5) | [SEC-001.diff](SEC-001.diff) |
| SEC-005 | critical | Met à jour nodemailer en 10.1.4 (`42774d5`) | ✅ vérifié : API OSV : nodemailer@10.1.4 : 0 vulnérabilité(s) connue(s) | `package.json` (+1/−1) | [SEC-005.diff](SEC-005.diff) |
| SEC-002 | critical | Vérifie la signature du jeton JWT avec jwt.verify (`5c21451`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/middleware/authentification.js` (+6/−2) | [SEC-002.diff](SEC-002.diff) |
| SEC-004 | critical | Paramètre les requêtes SQL de connexion et de recherche de salles (`a1215f8`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/routes/auth.js` (+2/−2), `src/routes/salles.js` (+1/−1) | [SEC-004.diff](SEC-004.diff) |
| A11Y-001 | high | Ajoute un texte alternatif au logo de l'e-mail de confirmation (`b9a3b02`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/templates/confirmation.html` (+1/−1) | [A11Y-001.diff](A11Y-001.diff) |
| GREEN-002 | high | Espace le job de rappels à 15 minutes et filtre les réservations déjà rappelées (`3e1026e`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/jobs/rappels.js` (+2/−2) | [GREEN-002.diff](GREEN-002.diff) |

## SEC-001 : Désérialisation non sécurisée via node-serialize@0.0.4 permettant l'exécution de code à distance

**Correctif** : Remplace node-serialize par JSON pour lire le cookie de préférences · commit `5b59267` · ⚪ non vérifié (à relire) : aucune version de dépendance vérifiable modifiée dans package.json

```diff
diff --git a/package.json b/package.json
index 1fe4be1..64fac25 100644
--- a/package.json
+++ b/package.json
@@ -17,7 +17,6 @@
     "lodash": "4.17.11",
     "moment": "2.24.0",
     "morgan": "1.9.0",
-    "node-serialize": "0.0.4",
     "nodemailer": "6.4.2",
     "nodemon": "2.0.2",
     "request": "2.88.0",
diff --git a/src/utils/preferences.js b/src/utils/preferences.js
index 2d598e5..3e7c58b 100644
--- a/src/utils/preferences.js
+++ b/src/utils/preferences.js
@@ -1,17 +1,21 @@
-const serialize = require("node-serialize");
-
 // Préférences d'affichage (langue, vue calendrier) conservées dans un cookie
 function lire(req, res, next) {
   req.preferences = { langue: "fr", vue: "mois" };
   if (req.cookies && req.cookies.prefs) {
-    const brut = Buffer.from(req.cookies.prefs, "base64").toString();
-    req.preferences = serialize.unserialize(brut);
+    try {
+      const brut = Buffer.from(req.cookies.prefs, "base64").toString();
+      const prefs = JSON.parse(brut);
+      if (typeof prefs.langue === "string") req.preferences.langue = prefs.langue;
+      if (typeof prefs.vue === "string") req.preferences.vue = prefs.vue;
+    } catch (err) {
+      // Cookie illisible : on garde les préférences par défaut
+    }
   }
   next();
 }
 
 function ecrire(res, prefs) {
-  res.cookie("prefs", Buffer.from(serialize.serialize(prefs)).toString("base64"));
+  res.cookie("prefs", Buffer.from(JSON.stringify(prefs)).toString("base64"));
 }
 
 module.exports = { lire, ecrire };
```

## SEC-005 : Dépendance nodemailer@6.4.2 vulnérable à une injection de commandes (CVE-2020-7769) et 23 autres failles

**Correctif** : Met à jour nodemailer en 10.1.4 · commit `42774d5` · ✅ vérifié : API OSV : nodemailer@10.1.4 : 0 vulnérabilité(s) connue(s)

```diff
diff --git a/package.json b/package.json
index 64fac25..6c43779 100644
--- a/package.json
+++ b/package.json
@@ -17,7 +17,7 @@
     "lodash": "4.17.11",
     "moment": "2.24.0",
     "morgan": "1.9.0",
-    "nodemailer": "6.4.2",
+    "nodemailer": "10.1.4",
     "nodemon": "2.0.2",
     "request": "2.88.0",
     "serve-index": "1.9.1",
```

## SEC-002 : Contournement total de l'authentification JWT par utilisation de jwt.decode() sans vérification de signature

**Correctif** : Vérifie la signature du jeton JWT avec jwt.verify · commit `5c21451` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/src/middleware/authentification.js b/src/middleware/authentification.js
index 1e73d73..4f51c37 100644
--- a/src/middleware/authentification.js
+++ b/src/middleware/authentification.js
@@ -5,8 +5,12 @@ function authentifier(req, res, next) {
   const jeton = entete.replace("Bearer ", "");
   if (!jeton) return res.status(401).json({ erreur: "Jeton manquant" });
 
-  const charge = jwt.decode(jeton);
-  if (!charge) return res.status(401).json({ erreur: "Jeton invalide" });
+  let charge;
+  try {
+    charge = jwt.verify(jeton, process.env.JWT_SECRET, { algorithms: ["HS256"] });
+  } catch (err) {
+    return res.status(401).json({ erreur: "Jeton invalide" });
+  }
 
   req.utilisateur = charge;
   next();
```

## SEC-004 : Injections SQL sur la route de connexion et la recherche de salles par concaténation de chaînes

**Correctif** : Paramètre les requêtes SQL de connexion et de recherche de salles · commit `a1215f8` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/src/routes/auth.js b/src/routes/auth.js
index b6217d7..e71f2ba 100644
--- a/src/routes/auth.js
+++ b/src/routes/auth.js
@@ -26,8 +26,8 @@ router.post("/register", function (req, res, next) {
 
 router.post("/login", function (req, res, next) {
   const { email, motDePasse } = req.body;
-  const sql = "SELECT * FROM utilisateurs WHERE email = '" + email + "' AND mot_de_passe = '" + hacher(motDePasse) + "'";
-  db.get(sql, function (err, utilisateur) {
+  const sql = "SELECT * FROM utilisateurs WHERE email = ? AND mot_de_passe = ?";
+  db.get(sql, [email, hacher(motDePasse)], function (err, utilisateur) {
     if (err) return next(err);
     if (!utilisateur) {
       db.get("SELECT id FROM utilisateurs WHERE email = ?", [email], function (err2, existe) {
diff --git a/src/routes/salles.js b/src/routes/salles.js
index 8a0d912..cc45a80 100644
--- a/src/routes/salles.js
+++ b/src/routes/salles.js
@@ -22,7 +22,7 @@ router.get("/", function (req, res, next) {
 
 router.get("/recherche", function (req, res, next) {
   const q = req.query.q || "";
-  db.all("SELECT * FROM salles WHERE nom LIKE '%" + q + "%'", function (err, salles) {
+  db.all("SELECT * FROM salles WHERE nom LIKE ?", ["%" + q + "%"], function (err, salles) {
     if (err) return next(err);
     res.json(salles);
   });
```

## A11Y-001 : Image du logo sans attribut alt dans le gabarit d'e-mail

**Correctif** : Ajoute un texte alternatif au logo de l'e-mail de confirmation · commit `b9a3b02` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/src/templates/confirmation.html b/src/templates/confirmation.html
index 93cdf8d..401e1a4 100644
--- a/src/templates/confirmation.html
+++ b/src/templates/confirmation.html
@@ -7,7 +7,7 @@
   <table width="600" cellpadding="0" cellspacing="0" align="center" style="background:#ffffff;">
     <tr>
       <td style="padding:24px;background:#003b6f;">
-        <img src="https://reservsalles.villebrune.example/img/logo-mairie.png" width="180">
+        <img src="https://reservsalles.villebrune.example/img/logo-mairie.png" width="180" alt="Mairie de Villebrune">
       </td>
     </tr>
     <tr>
```

## GREEN-002 : Polling toutes les 10 secondes déclenchant un scan complet de la table reservations

**Correctif** : Espace le job de rappels à 15 minutes et filtre les réservations déjà rappelées · commit `3e1026e` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/src/jobs/rappels.js b/src/jobs/rappels.js
index 812b9d3..91a7fc0 100644
--- a/src/jobs/rappels.js
+++ b/src/jobs/rappels.js
@@ -4,7 +4,7 @@ const mail = require("../utils/mail");
 
 // Envoie un rappel la veille de chaque réservation
 function verifier() {
-  db.all("SELECT * FROM reservations", function (err, resas) {
+  db.all("SELECT * FROM reservations WHERE rappel_envoye = 0", function (err, resas) {
     if (err) return console.error(err);
     resas.forEach(function (resa) {
       db.get("SELECT * FROM utilisateurs WHERE id = ?", [resa.utilisateur_id], function (err2, utilisateur) {
@@ -20,7 +20,7 @@ function verifier() {
 }
 
 function demarrer() {
-  setInterval(verifier, 10 * 1000);
+  setInterval(verifier, 15 * 60 * 1000);
 }
 
 module.exports = { demarrer, verifier };
```
