# Correctifs proposés : `projets/audit-finale`

Générés à partir de l'audit [`REPORT.md`](../REPORT.md) par `/fix` (agent `fixer`) le 2026-12-04T14:59:30Z.

**6 correctifs proposés** : 2 vérifiés par un outil, 0 toujours signalés, 4 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-finale`, branche `fix/audit-finale`, un commit par finding). **Le code de `projets/audit-finale` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-finale results/audit-finale/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | critical | remplace eval() par une liste blanche de filtres (`698fc64`) | ✅ vérifié : Semgrep ne signale plus javascript.browser.security.eval-detected.eval-detected,javascript.lang.security.audit.code-string-concat.code-string-concat sur routes/trajets.js | `routes/trajets.js` (+7/−2), `views/index.ejs` (+2/−2) | [SEC-001.diff](SEC-001.diff) |
| SEC-002 | critical | paramètre la recherche SQL par ville (`9b78f2d`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `routes/trajets.js` (+2/−2) | [SEC-002.diff](SEC-002.diff) |
| SEC-003 | critical | limite les fichiers statiques au dossier public (`cce9354`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `server.js` (+2/−1) | [SEC-003.diff](SEC-003.diff) |
| SEC-004 | high | échappe le texte des commentaires (`93dbd01`) | ✅ vérifié : Semgrep ne signale plus javascript.express.security.audit.xss.ejs.explicit-unescape.template-explicit-unescape sur views/trajet.ejs | `views/trajet.ejs` (+1/−1) | [SEC-004.diff](SEC-004.diff) |
| A11Y-001 | high | ajoute des étiquettes aux champs de recherche (`6abdaba`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `views/index.ejs` (+4/−2) | [A11Y-001.diff](A11Y-001.diff) |
| GREEN-003 | high | supprime le géocodage inutile par trajet sur la page d'accueil (`082000e`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `routes/trajets.js` (+0/−9) | [GREEN-003.diff](GREEN-003.diff) |

## SEC-001 : Exécution de code à distance sans authentification : eval() sur req.query.filtre

**Correctif** : remplace eval() par une liste blanche de filtres · commit `698fc64` · ✅ vérifié : Semgrep ne signale plus javascript.browser.security.eval-detected.eval-detected,javascript.lang.security.audit.code-string-concat.code-string-concat sur routes/trajets.js

```diff
diff --git a/routes/trajets.js b/routes/trajets.js
index 3348087..0d94d53 100644
--- a/routes/trajets.js
+++ b/routes/trajets.js
@@ -12,6 +12,11 @@ async function coordonnees(adresse) {
   return data.resultats[0];
 }
 
+const FILTRES = {
+  "prix-max-3": function (trajet) { return trajet.prix <= 3; },
+  "places-min-2": function (trajet) { return trajet.places >= 2; },
+};
+
 router.get("/", function (req, res, next) {
   const ville = req.query.ville || "";
   const sql = "SELECT t.*, m.prenom, m.telephone, m.email, m.avatar FROM trajets t JOIN membres m ON m.id = t.conducteur_id " +
@@ -19,8 +24,8 @@ router.get("/", function (req, res, next) {
   db.all(sql, async function (err, lignes) {
     if (err) return next(err);
     let liste = lignes;
-    if (req.query.filtre) {
-      liste = lignes.filter(function (trajet) { return eval(req.query.filtre); });
+    if (Object.prototype.hasOwnProperty.call(FILTRES, req.query.filtre)) {
+      liste = lignes.filter(FILTRES[req.query.filtre]);
     }
     for (const trajet of liste) {
       trajet.position = await coordonnees(trajet.depart);
diff --git a/views/index.ejs b/views/index.ejs
index b67d099..a1b3524 100644
--- a/views/index.ejs
+++ b/views/index.ejs
@@ -9,8 +9,8 @@
     <input type="text" name="ville" value="<%= ville %>" placeholder="Ville de départ">
     <select name="filtre">
       <option value="">Tous les trajets</option>
-      <option value="trajet.prix <= 3">3 € ou moins</option>
-      <option value="trajet.places >= 2">Au moins 2 places</option>
+      <option value="prix-max-3">3 € ou moins</option>
+      <option value="places-min-2">Au moins 2 places</option>
     </select>
     <button type="submit">Rechercher</button>
   </form>
```

## SEC-002 : Injection SQL sans authentification dans la recherche de trajets (paramètre ville concaténé)

**Correctif** : paramètre la recherche SQL par ville · commit `9b78f2d` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/routes/trajets.js b/routes/trajets.js
index 0d94d53..3e40742 100644
--- a/routes/trajets.js
+++ b/routes/trajets.js
@@ -20,8 +20,8 @@ const FILTRES = {
 router.get("/", function (req, res, next) {
   const ville = req.query.ville || "";
   const sql = "SELECT t.*, m.prenom, m.telephone, m.email, m.avatar FROM trajets t JOIN membres m ON m.id = t.conducteur_id " +
-    "WHERE t.depart LIKE '%" + ville + "%' ORDER BY t.date";
-  db.all(sql, async function (err, lignes) {
+    "WHERE t.depart LIKE ? ORDER BY t.date";
+  db.all(sql, ["%" + ville + "%"], async function (err, lignes) {
     if (err) return next(err);
     let liste = lignes;
     if (Object.prototype.hasOwnProperty.call(FILTRES, req.query.filtre)) {
```

## SEC-003 : express.static(__dirname) sert la racine du projet : base SQLite et code source téléchargeables

**Correctif** : limite les fichiers statiques au dossier public · commit `cce9354` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/server.js b/server.js
index 4c0d134..b0e8ec0 100644
--- a/server.js
+++ b/server.js
@@ -1,5 +1,6 @@
 require("dotenv").config();
 
+const path = require("path");
 const express = require("express");
 const session = require("express-session");
 const trajets = require("./routes/trajets");
@@ -9,7 +10,7 @@ const app = express();
 
 app.set("view engine", "ejs");
 app.use(express.urlencoded({ extended: true }));
-app.use(express.static(__dirname));
+app.use("/public", express.static(path.join(__dirname, "public")));
 app.use(session({
   secret: process.env.SESSION_SECRET || "covoit-beaulieu-2024",
   resave: true,
```

## SEC-004 : XSS stocké : commentaires rendus sans échappement (<%- c.texte %>) et publiables sans compte

**Correctif** : échappe le texte des commentaires · commit `93dbd01` · ✅ vérifié : Semgrep ne signale plus javascript.express.security.audit.xss.ejs.explicit-unescape.template-explicit-unescape sur views/trajet.ejs

```diff
diff --git a/views/trajet.ejs b/views/trajet.ejs
index 0887b98..6e89936 100644
--- a/views/trajet.ejs
+++ b/views/trajet.ejs
@@ -19,7 +19,7 @@
   <% commentaires.forEach(function (c) { %>
     <div class="commentaire">
       <strong><%= c.auteur %></strong>
-      <p><%- c.texte %></p>
+      <p><%= c.texte %></p>
     </div>
   <% }) %>
 
```

## A11Y-001 : Formulaire de recherche de trajets : 2 champs sans étiquette (placeholder seul)

**Correctif** : ajoute des étiquettes aux champs de recherche · commit `6abdaba` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/views/index.ejs b/views/index.ejs
index a1b3524..cf9dd87 100644
--- a/views/index.ejs
+++ b/views/index.ejs
@@ -6,8 +6,10 @@
   </section>
 
   <form action="/" method="get" class="recherche">
-    <input type="text" name="ville" value="<%= ville %>" placeholder="Ville de départ">
-    <select name="filtre">
+    <label for="ville">Ville de départ</label>
+    <input type="text" id="ville" name="ville" value="<%= ville %>">
+    <label for="filtre">Filtrer les trajets</label>
+    <select id="filtre" name="filtre">
       <option value="">Tous les trajets</option>
       <option value="prix-max-3">3 € ou moins</option>
       <option value="places-min-2">Au moins 2 places</option>
```

## GREEN-003 : Appel HTTP de géocodage séquentiel par trajet (N+1) sur la page d'accueil, résultat jamais affiché

**Correctif** : supprime le géocodage inutile par trajet sur la page d'accueil · commit `082000e` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/routes/trajets.js b/routes/trajets.js
index 3e40742..32aa21c 100644
--- a/routes/trajets.js
+++ b/routes/trajets.js
@@ -1,17 +1,9 @@
 const express = require("express");
-const axios = require("axios");
 const moment = require("moment");
 const db = require("../db");
 
 const router = express.Router();
 
-async function coordonnees(adresse) {
-  const { data } = await axios.get(process.env.GEOCODAGE_URL, {
-    params: { q: adresse, key: process.env.GEOCODAGE_CLE },
-  });
-  return data.resultats[0];
-}
-
 const FILTRES = {
   "prix-max-3": function (trajet) { return trajet.prix <= 3; },
   "places-min-2": function (trajet) { return trajet.places >= 2; },
@@ -28,7 +20,6 @@ router.get("/", function (req, res, next) {
       liste = lignes.filter(FILTRES[req.query.filtre]);
     }
     for (const trajet of liste) {
-      trajet.position = await coordonnees(trajet.depart);
       trajet.dateLisible = moment(trajet.date).format("dddd D MMMM [à] HH[h]mm");
     }
     res.render("index", { trajets: liste, ville });
```
