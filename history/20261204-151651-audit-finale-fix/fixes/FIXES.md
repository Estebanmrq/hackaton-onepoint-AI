# Correctifs proposés : `projets/audit-finale`

Générés à partir de l'audit [`REPORT.md`](../REPORT.md) par `/fix` (agent `fixer`) le 2026-12-04T14:17:55Z.

**6 correctifs proposés** : 2 vérifiés par un outil, 0 toujours signalés, 4 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-finale`, branche `fix/audit-finale`, un commit par finding). **Le code de `projets/audit-finale` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-finale results/audit-finale/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | critical | remplace eval par une liste blanche de filtres (`157302e`) | ✅ vérifié : Semgrep ne signale plus javascript.browser.security.eval-detected.eval-detected,javascript.lang.security.audit.code-string-concat.code-string-concat sur routes/trajets.js | `routes/trajets.js` (+7/−2), `views/index.ejs` (+2/−2) | [SEC-001.diff](SEC-001.diff) |
| SEC-002 | critical | paramètre la recherche SQL par ville (`b0ca9af`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `routes/trajets.js` (+2/−2) | [SEC-002.diff](SEC-002.diff) |
| SEC-003 | critical | limite les fichiers statiques au dossier public (`ba682be`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `server.js` (+2/−1) | [SEC-003.diff](SEC-003.diff) |
| SEC-004 | high | échappe le texte des commentaires (`4373d36`) | ✅ vérifié : Semgrep ne signale plus javascript.express.security.audit.xss.ejs.explicit-unescape.template-explicit-unescape sur views/trajet.ejs | `views/trajet.ejs` (+1/−1) | [SEC-004.diff](SEC-004.diff) |
| A11Y-001 | high | nomme les liens de la navigation principale (`bcb1c77`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `views/partials/entete.ejs` (+2/−2) | [A11Y-001.diff](A11Y-001.diff) |
| GREEN-003 | high | supprime le géocodage inutilisé de la liste des trajets (`5aae9df`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `routes/trajets.js` (+0/−9) | [GREEN-003.diff](GREEN-003.diff) |

## SEC-001 : Exécution de code arbitraire : eval() sur le paramètre de requête filtre

**Correctif** : remplace eval par une liste blanche de filtres · commit `157302e` · ✅ vérifié : Semgrep ne signale plus javascript.browser.security.eval-detected.eval-detected,javascript.lang.security.audit.code-string-concat.code-string-concat sur routes/trajets.js

```diff
diff --git a/routes/trajets.js b/routes/trajets.js
index 3348087..8c855f0 100644
--- a/routes/trajets.js
+++ b/routes/trajets.js
@@ -5,6 +5,11 @@ const db = require("../db");
 
 const router = express.Router();
 
+const FILTRES = {
+  petitPrix: function (trajet) { return trajet.prix <= 3; },
+  deuxPlaces: function (trajet) { return trajet.places >= 2; },
+};
+
 async function coordonnees(adresse) {
   const { data } = await axios.get(process.env.GEOCODAGE_URL, {
     params: { q: adresse, key: process.env.GEOCODAGE_CLE },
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
index b67d099..fb7a6df 100644
--- a/views/index.ejs
+++ b/views/index.ejs
@@ -9,8 +9,8 @@
     <input type="text" name="ville" value="<%= ville %>" placeholder="Ville de départ">
     <select name="filtre">
       <option value="">Tous les trajets</option>
-      <option value="trajet.prix <= 3">3 € ou moins</option>
-      <option value="trajet.places >= 2">Au moins 2 places</option>
+      <option value="petitPrix">3 € ou moins</option>
+      <option value="deuxPlaces">Au moins 2 places</option>
     </select>
     <button type="submit">Rechercher</button>
   </form>
```

## SEC-002 : Injection SQL non authentifiée via le paramètre ville de la recherche

**Correctif** : paramètre la recherche SQL par ville · commit `b0ca9af` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/routes/trajets.js b/routes/trajets.js
index 8c855f0..84a73e5 100644
--- a/routes/trajets.js
+++ b/routes/trajets.js
@@ -20,8 +20,8 @@ async function coordonnees(adresse) {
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

## SEC-003 : express.static sert la racine du projet : base SQLite et code source téléchargeables

**Correctif** : limite les fichiers statiques au dossier public · commit `ba682be` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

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

## SEC-004 : XSS stocké : texte des commentaires rendu sans échappement (<%- %>)

**Correctif** : échappe le texte des commentaires · commit `4373d36` · ✅ vérifié : Semgrep ne signale plus javascript.express.security.audit.xss.ejs.explicit-unescape.template-explicit-unescape sur views/trajet.ejs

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

## A11Y-001 : Liens de la navigation principale sans nom accessible (icônes Font Awesome seules)

**Correctif** : nomme les liens de la navigation principale · commit `bcb1c77` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/views/partials/entete.ejs b/views/partials/entete.ejs
index 8cc6bd8..4a7832b 100644
--- a/views/partials/entete.ejs
+++ b/views/partials/entete.ejs
@@ -13,8 +13,8 @@
   <header class="entete">
     <a href="/" class="marque"><img src="/public/img/logo.svg" alt="Covoit'Campus, accueil" width="150" height="36"></a>
     <nav>
-      <a href="/"><i class="fa-solid fa-car"></i></a>
-      <a href="/compte"><i class="fa-solid fa-user"></i></a>
+      <a href="/" aria-label="Trajets"><i class="fa-solid fa-car" aria-hidden="true"></i></a>
+      <a href="/compte" aria-label="Mon compte"><i class="fa-solid fa-user" aria-hidden="true"></i></a>
     </nav>
   </header>
   <div id="carte-fond" class="carte-fond"></div>
```

## GREEN-003 : Géocodage HTTP séquentiel pour chaque trajet de la liste (N+1), résultat jamais affiché

**Correctif** : supprime le géocodage inutilisé de la liste des trajets · commit `5aae9df` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/routes/trajets.js b/routes/trajets.js
index 84a73e5..02ee1f6 100644
--- a/routes/trajets.js
+++ b/routes/trajets.js
@@ -1,5 +1,4 @@
 const express = require("express");
-const axios = require("axios");
 const moment = require("moment");
 const db = require("../db");
 
@@ -10,13 +9,6 @@ const FILTRES = {
   deuxPlaces: function (trajet) { return trajet.places >= 2; },
 };
 
-async function coordonnees(adresse) {
-  const { data } = await axios.get(process.env.GEOCODAGE_URL, {
-    params: { q: adresse, key: process.env.GEOCODAGE_CLE },
-  });
-  return data.resultats[0];
-}
-
 router.get("/", function (req, res, next) {
   const ville = req.query.ville || "";
   const sql = "SELECT t.*, m.prenom, m.telephone, m.email, m.avatar FROM trajets t JOIN membres m ON m.id = t.conducteur_id " +
@@ -28,7 +20,6 @@ router.get("/", function (req, res, next) {
       liste = lignes.filter(FILTRES[req.query.filtre]);
     }
     for (const trajet of liste) {
-      trajet.position = await coordonnees(trajet.depart);
       trajet.dateLisible = moment(trajet.date).format("dddd D MMMM [à] HH[h]mm");
     }
     res.render("index", { trajets: liste, ville });
```
