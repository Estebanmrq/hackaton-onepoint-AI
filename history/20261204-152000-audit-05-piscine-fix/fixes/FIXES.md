# Correctifs proposés : `projets/audit-05-piscine`

Générés à partir de l'audit [`REPORT.md`](../REPORT.md) par `/fix` (agent `fixer`) le 2026-12-04T14:20:04Z.

**6 correctifs proposés** : 1 vérifiés par un outil, 0 toujours signalés, 5 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-05-piscine`, branche `fix/audit-05-piscine`, un commit par finding). **Le code de `projets/audit-05-piscine` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-05-piscine results/audit-05-piscine/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | high | Met à jour compression vers 1.8.2 pour corriger GHSA-vc2v-76pw-4v95 (`fc445b7`) | ✅ vérifié : API OSV : compression@1.8.2 : 0 vulnérabilité(s) connue(s) | `package.json` (+1/−1) | [SEC-001.diff](SEC-001.diff) |
| A11Y-001 | high | Ajoute une alternative textuelle descriptive au plan d'accès (`1a8e856`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `public/index.html` (+1/−1) | [A11Y-001.diff](A11Y-001.diff) |
| SEC-002 | medium | Configure trust proxy et ajoute un limiteur par compte sur la connexion (`cf9aebe`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/routes/auth.js` (+12/−2), `src/server.js` (+1/−0) | [SEC-002.diff](SEC-002.diff) |
| SEC-003 | medium | Empêche les réservations en double, plafonne par nageur et ajoute un rate limit (`658112d`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `scripts/initialiser.js` (+1/−1), `src/routes/creneaux.js` (+22/−5) | [SEC-003.diff](SEC-003.diff) |
| A11Y-002 | medium | Renforce le contraste du focus clavier sur fond blanc et conserve l'ambre sur l'en-tête (`aebfc47`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `public/css/style.css` (+5/−1) | [A11Y-002.diff](A11Y-002.diff) |
| A11Y-003 | medium | Restaure le focus clavier sur le créneau ou le titre de section après une réservation (`75d864b`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `public/index.html` (+1/−1), `public/js/app.js` (+4/−1) | [A11Y-003.diff](A11Y-003.diff) |

## SEC-001 : compression@1.7.5 vulnérable à un déni de service par fuite mémoire (GHSA-vc2v-76pw-4v95)

**Correctif** : Met à jour compression vers 1.8.2 pour corriger GHSA-vc2v-76pw-4v95 · commit `fc445b7` · ✅ vérifié : API OSV : compression@1.8.2 : 0 vulnérabilité(s) connue(s)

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

## A11Y-001 : Plan d'accès (img/plan.svg) sans attribut alt dans le contenu principal

**Correctif** : Ajoute une alternative textuelle descriptive au plan d'accès · commit `1a8e856` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/public/index.html b/public/index.html
index ea884fe..f1e4f41 100644
--- a/public/index.html
+++ b/public/index.html
@@ -65,7 +65,7 @@
     <section id="acces" aria-labelledby="titre-acces">
       <h2 id="titre-acces">Accès</h2>
       <p>12 avenue des Tilleuls · bus 21 et 64, arrêt « Piscine ».</p>
-      <img src="img/plan.svg" width="480" height="300">
+      <img src="img/plan.svg" width="480" height="300" alt="Plan d'accès : l'arrêt de bus « Piscine » (lignes 21 et 64) est à l'angle opposé du carrefour, en diagonale de l'entrée de la piscine.">
       <p>
         <a href="https://www.transports.example/lignes/21" rel="noopener noreferrer" target="_blank">
           Horaires du bus 21<span class="sr-only"> (nouvelle fenêtre)</span>
```

## SEC-002 : Limiteur de connexion partagé par tous les clients derrière le proxy : blocage du login par un anonyme

**Correctif** : Configure trust proxy et ajoute un limiteur par compte sur la connexion · commit `cf9aebe` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/src/routes/auth.js b/src/routes/auth.js
index 8e560b6..92e37aa 100644
--- a/src/routes/auth.js
+++ b/src/routes/auth.js
@@ -5,10 +5,20 @@ const rateLimit = require("express-rate-limit");
 const db = require("../db");
 
 const router = express.Router();
-const limiteur = rateLimit({ windowMs: 15 * 60 * 1000, limit: 10, standardHeaders: "draft-7", legacyHeaders: false });
+const limiteurIp = rateLimit({ windowMs: 15 * 60 * 1000, limit: 10, standardHeaders: "draft-7", legacyHeaders: false });
+const limiteurCompte = rateLimit({
+  windowMs: 15 * 60 * 1000,
+  limit: 10,
+  standardHeaders: "draft-7",
+  legacyHeaders: false,
+  keyGenerator: function (req) {
+    const email = req.body && typeof req.body.email === "string" ? req.body.email.trim().toLowerCase() : "";
+    return email || req.ip;
+  },
+});
 const parEmail = db.prepare("SELECT id, email, mot_de_passe FROM nageurs WHERE email = ?");
 
-router.post("/connexion", limiteur, async function (req, res, next) {
+router.post("/connexion", limiteurIp, limiteurCompte, async function (req, res, next) {
   try {
     const { email, motDePasse } = req.body;
     if (typeof email !== "string" || typeof motDePasse !== "string") {
diff --git a/src/server.js b/src/server.js
index d5c3b75..5843b67 100644
--- a/src/server.js
+++ b/src/server.js
@@ -12,6 +12,7 @@ if (!process.env.JWT_SECRET) {
 }
 
 const app = express();
+app.set("trust proxy", 1);
 const origines = (process.env.ORIGINES_AUTORISEES || "").split(",").filter(Boolean);
 
 app.use(helmet());
```

## SEC-003 : Réservations sans limite par nageur : un seul compte peut vider toutes les places

**Correctif** : Empêche les réservations en double, plafonne par nageur et ajoute un rate limit · commit `658112d` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/scripts/initialiser.js b/scripts/initialiser.js
index 0b790af..d88fb74 100644
--- a/scripts/initialiser.js
+++ b/scripts/initialiser.js
@@ -4,7 +4,7 @@ const db = require("../src/db");
 db.exec(`
   CREATE TABLE IF NOT EXISTS nageurs (id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL, mot_de_passe TEXT NOT NULL);
   CREATE TABLE IF NOT EXISTS creneaux (id INTEGER PRIMARY KEY, bassin TEXT, debut TEXT, fin TEXT, places_restantes INTEGER);
-  CREATE TABLE IF NOT EXISTS reservations (id INTEGER PRIMARY KEY, creneau_id INTEGER, nageur_id INTEGER);
+  CREATE TABLE IF NOT EXISTS reservations (id INTEGER PRIMARY KEY, creneau_id INTEGER, nageur_id INTEGER, UNIQUE(creneau_id, nageur_id));
   CREATE TABLE IF NOT EXISTS affluence (id INTEGER PRIMARY KEY, presents INTEGER, capacite INTEGER);
   INSERT OR IGNORE INTO affluence (id, presents, capacite) VALUES (1, 0, 180);
 `);
diff --git a/src/routes/creneaux.js b/src/routes/creneaux.js
index 4ecfa99..5b3981a 100644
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
+const MAX_RESERVATIONS_ACTIVES = 3;
+const limiteurReservation = rateLimit({ windowMs: 15 * 60 * 1000, limit: 20, standardHeaders: "draft-7", legacyHeaders: false });
 
 router.get("/", function (req, res) {
   const colonne = TRI[req.query.tri] || "debut";
@@ -24,17 +27,31 @@ router.get("/affluence", function (req, res) {
 });
 
 const reserver = db.transaction(function (creneauId, nageurId) {
-  const maj = db.prepare("UPDATE creneaux SET places_restantes = places_restantes - 1 WHERE id = ? AND places_restantes > 0")
+  const deja = db.prepare("SELECT 1 FROM reservations WHERE creneau_id = ? AND nageur_id = ?").get(creneauId, nageurId);
+  if (deja) return "doublon";
+  const actives = db
+    .prepare(
+      `SELECT COUNT(*) AS n FROM reservations r
+       JOIN creneaux c ON c.id = r.creneau_id
+       WHERE r.nageur_id = ? AND c.debut >= datetime('now')`
+    )
+    .get(nageurId).n;
+  if (actives >= MAX_RESERVATIONS_ACTIVES) return "quota";
+  const maj = db
+    .prepare("UPDATE creneaux SET places_restantes = places_restantes - 1 WHERE id = ? AND places_restantes > 0 AND debut >= datetime('now')")
     .run(creneauId);
-  if (maj.changes === 0) return false;
+  if (maj.changes === 0) return "complet";
   db.prepare("INSERT INTO reservations (creneau_id, nageur_id) VALUES (?, ?)").run(creneauId, nageurId);
-  return true;
+  return "ok";
 });
 
-router.post("/:id/reservation", authentifier, function (req, res) {
+router.post("/:id/reservation", authentifier, limiteurReservation, function (req, res) {
   const id = Number(req.params.id);
   if (!Number.isInteger(id)) return res.status(400).json({ erreur: "Créneau invalide" });
-  if (!reserver(id, req.utilisateur.id)) return res.status(409).json({ erreur: "Créneau complet" });
+  const etat = reserver(id, req.utilisateur.id);
+  if (etat === "doublon") return res.status(409).json({ erreur: "Créneau déjà réservé" });
+  if (etat === "quota") return res.status(409).json({ erreur: "Nombre maximal de réservations atteint" });
+  if (etat !== "ok") return res.status(409).json({ erreur: "Créneau complet" });
   res.status(201).json({ ok: true });
 });
 
```

## A11Y-002 : Indicateur de focus #f2a900 trop peu contrasté sur fond blanc (2,01:1 au lieu de 3:1)

**Correctif** : Renforce le contraste du focus clavier sur fond blanc et conserve l'ambre sur l'en-tête · commit `aebfc47` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/public/css/style.css b/public/css/style.css
index a8dd406..8e1d638 100644
--- a/public/css/style.css
+++ b/public/css/style.css
@@ -17,10 +17,14 @@ a {
 }
 
 :focus-visible {
-  outline: 3px solid #f2a900;
+  outline: 3px solid var(--bleu);
   outline-offset: 2px;
 }
 
+.entete :focus-visible {
+  outline-color: #f2a900;
+}
+
 .lien-evitement {
   position: absolute;
   left: -9999px;
```

## A11Y-003 : Perte du focus après une réservation : la liste est reconstruite et le bouton activé disparaît

**Correctif** : Restaure le focus clavier sur le créneau ou le titre de section après une réservation · commit `75d864b` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/public/index.html b/public/index.html
index f1e4f41..7910ca0 100644
--- a/public/index.html
+++ b/public/index.html
@@ -49,7 +49,7 @@
     </section>
 
     <section id="creneaux" aria-labelledby="titre-creneaux">
-      <h2 id="titre-creneaux">Réserver un créneau de nage</h2>
+      <h2 id="titre-creneaux" tabindex="-1">Réserver un créneau de nage</h2>
       <form id="form-creneau">
         <input type="hidden" name="creneau" id="creneau-choisi">
         <label for="tri">Trier les créneaux par</label>
diff --git a/public/js/app.js b/public/js/app.js
index addecc3..9952e15 100644
--- a/public/js/app.js
+++ b/public/js/app.js
@@ -28,6 +28,7 @@ async function chargerCreneaux() {
     texte.textContent = formaterHeure(c.debut) + " · " + c.bassin + " · " + c.places_restantes + " places ";
     const bouton = document.createElement("button");
     bouton.type = "button";
+    bouton.dataset.id = c.id;
     bouton.textContent = "Réserver";
     bouton.setAttribute("aria-label", "Réserver le créneau du " + formaterHeure(c.debut) + ", " + c.bassin);
     bouton.addEventListener("click", function () { reserver(c.id); });
@@ -49,7 +50,9 @@ async function reserver(id) {
   });
   document.getElementById("texte-affluence").textContent =
     reponse.ok ? "Créneau réservé." : "Ce créneau n'est plus disponible.";
-  chargerCreneaux();
+  await chargerCreneaux();
+  const cible = document.querySelector('#liste-creneaux button[data-id="' + id + '"]') || document.getElementById("titre-creneaux");
+  if (cible) cible.focus();
 }
 
 document.getElementById("tri").addEventListener("change", chargerCreneaux);
```
