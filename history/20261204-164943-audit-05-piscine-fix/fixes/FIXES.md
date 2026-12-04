# Correctifs proposés : `projets/audit-05-piscine`

Générés à partir de l'audit [`REPORT.md`](../REPORT.md) par `/fix` (agent `fixer`) le 2026-12-04T15:50:45Z.

**6 correctifs proposés** : 1 vérifiés par un outil, 0 toujours signalés, 5 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-05-piscine`, branche `fix/audit-05-piscine`, un commit par finding). **Le code de `projets/audit-05-piscine` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-05-piscine results/audit-05-piscine/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | high | Met à jour compression vers 1.8.2 (`5c6642a`) | ✅ vérifié : API OSV : compression@1.8.2 : 0 vulnérabilité(s) connue(s) | `package.json` (+1/−1) | [SEC-001.diff](SEC-001.diff) |
| SEC-002 | medium | Rend le compte de démonstration opt-in avec un mot de passe fourni hors du dépôt (`18d35d1`) | ⚪ non vérifié (à relire) : règle Semgrep d'origine introuvable à scripts/initialiser.js:1 | `README.md` (+2/−0), `scripts/initialiser.js` (+6/−3) | [SEC-002.diff](SEC-002.diff) |
| SEC-003 | medium | Refuse au démarrage un secret JWT d'exemple ou trop court (`2e0445f`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `.env.example` (+1/−0), `src/server.js` (+3/−2) | [SEC-003.diff](SEC-003.diff) |
| A11Y-001 | medium | Annonce le résultat de la réservation dans une région de statut dédiée (`1219511`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `public/index.html` (+1/−0), `public/js/app.js` (+1/−1) | [A11Y-001.diff](A11Y-001.diff) |
| A11Y-002 | medium | Replace le focus sur le bouton du créneau après le rechargement de la liste (`b00f9b7`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `public/index.html` (+1/−1), `public/js/app.js` (+5/−1) | [A11Y-002.diff](A11Y-002.diff) |
| GREEN-002 | low | Revalide la liste des créneaux au lieu de la mettre en cache 60 secondes (`c8919ce`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/routes/creneaux.js` (+1/−1) | [GREEN-002.diff](GREEN-002.diff) |

## SEC-001 : compression 1.7.5 est vulnérable à un déni de service distant

**Correctif** : Met à jour compression vers 1.8.2 · commit `5c6642a` · ✅ vérifié : API OSV : compression@1.8.2 : 0 vulnérabilité(s) connue(s)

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

## SEC-002 : Le compte de démonstration expose un identifiant et un mot de passe connus

**Correctif** : Rend le compte de démonstration opt-in avec un mot de passe fourni hors du dépôt · commit `18d35d1` · ⚪ non vérifié (à relire) : règle Semgrep d'origine introuvable à scripts/initialiser.js:1

````diff
diff --git a/README.md b/README.md
index 4c7a4e6..b3a4117 100644
--- a/README.md
+++ b/README.md
@@ -15,6 +15,8 @@ npm start
 
 Puis ouvrir http://localhost:3000.
 
+En local uniquement, pour créer le compte de démonstration `demo@tilleuls.example`, définir la variable d'environnement `DEMO_MOT_DE_PASSE` (valeur choisie hors du dépôt) au lancement de `node scripts/initialiser.js`.
+
 ## Tests
 
 ```
diff --git a/scripts/initialiser.js b/scripts/initialiser.js
index 0b790af..b647aea 100644
--- a/scripts/initialiser.js
+++ b/scripts/initialiser.js
@@ -1,4 +1,5 @@
-// Crée le schéma et un compte de démonstration (mot de passe : demo-piscine, à changer)
+// Crée le schéma ; le compte de démonstration n'est créé que si DEMO_MOT_DE_PASSE est défini
+const bcrypt = require("bcrypt");
 const db = require("../src/db");
 
 db.exec(`
@@ -9,7 +10,9 @@ db.exec(`
   INSERT OR IGNORE INTO affluence (id, presents, capacite) VALUES (1, 0, 180);
 `);
 
-db.prepare("INSERT OR IGNORE INTO nageurs (email, mot_de_passe) VALUES (?, ?)")
-  .run("demo@tilleuls.example", "$2b$12$Q9Zx0n0pM2s7mJbq3b3C1eS1wGq7l0JxWvZ7uS0kq5fJ3o9bX7H2u");
+if (process.env.DEMO_MOT_DE_PASSE) {
+  db.prepare("INSERT OR IGNORE INTO nageurs (email, mot_de_passe) VALUES (?, ?)")
+    .run("demo@tilleuls.example", bcrypt.hashSync(process.env.DEMO_MOT_DE_PASSE, 12));
+}
 
 console.log("Base initialisée.");
````

## SEC-003 : Le secret JWT d’exemple est accepté comme secret de signature

**Correctif** : Refuse au démarrage un secret JWT d'exemple ou trop court · commit `2e0445f` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/.env.example b/.env.example
index 9b23728..12f0064 100644
--- a/.env.example
+++ b/.env.example
@@ -1,5 +1,6 @@
 # Copier en .env et renseigner les valeurs (ne jamais commiter .env)
 PORT=3000
 DB_PATH=./data/piscine.db
+# Générer : node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"
 JWT_SECRET=remplacer-par-une-valeur-aleatoire-de-32-octets
 ORIGINES_AUTORISEES=https://piscine.tilleuls.example
diff --git a/src/server.js b/src/server.js
index d5c3b75..bf1a91c 100644
--- a/src/server.js
+++ b/src/server.js
@@ -6,8 +6,9 @@ const path = require("path");
 const auth = require("./routes/auth");
 const creneaux = require("./routes/creneaux");
 
-if (!process.env.JWT_SECRET) {
-  console.error("JWT_SECRET manquant : voir .env.example");
+const secret = process.env.JWT_SECRET;
+if (!secret || secret.length < 32 || secret === "remplacer-par-une-valeur-aleatoire-de-32-octets") {
+  console.error("JWT_SECRET manquant, trop court ou laissé à la valeur d'exemple : voir .env.example");
   process.exit(1);
 }
 
```

## A11Y-001 : La confirmation de réservation est annoncée dans la région de l’affluence

**Correctif** : Annonce le résultat de la réservation dans une région de statut dédiée · commit `1219511` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/public/index.html b/public/index.html
index ea884fe..41c0640 100644
--- a/public/index.html
+++ b/public/index.html
@@ -58,6 +58,7 @@
           <option value="bassin">bassin</option>
           <option value="places">places restantes</option>
         </select>
+        <p id="statut-reservation" role="status"></p>
         <ul id="liste-creneaux"></ul>
       </form>
     </section>
diff --git a/public/js/app.js b/public/js/app.js
index addecc3..845fced 100644
--- a/public/js/app.js
+++ b/public/js/app.js
@@ -47,7 +47,7 @@ async function reserver(id) {
     method: "POST",
     headers: { Authorization: "Bearer " + jeton },
   });
-  document.getElementById("texte-affluence").textContent =
+  document.getElementById("statut-reservation").textContent =
     reponse.ok ? "Créneau réservé." : "Ce créneau n'est plus disponible.";
   chargerCreneaux();
 }
```

## A11Y-002 : Le rechargement de la liste détruit le bouton qui détenait le focus

**Correctif** : Replace le focus sur le bouton du créneau après le rechargement de la liste · commit `b00f9b7` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/public/index.html b/public/index.html
index 41c0640..4813f22 100644
--- a/public/index.html
+++ b/public/index.html
@@ -58,7 +58,7 @@
           <option value="bassin">bassin</option>
           <option value="places">places restantes</option>
         </select>
-        <p id="statut-reservation" role="status"></p>
+        <p id="statut-reservation" role="status" tabindex="-1"></p>
         <ul id="liste-creneaux"></ul>
       </form>
     </section>
diff --git a/public/js/app.js b/public/js/app.js
index 845fced..fd91192 100644
--- a/public/js/app.js
+++ b/public/js/app.js
@@ -28,6 +28,7 @@ async function chargerCreneaux() {
     texte.textContent = formaterHeure(c.debut) + " · " + c.bassin + " · " + c.places_restantes + " places ";
     const bouton = document.createElement("button");
     bouton.type = "button";
+    bouton.dataset.creneau = c.id;
     bouton.textContent = "Réserver";
     bouton.setAttribute("aria-label", "Réserver le créneau du " + formaterHeure(c.debut) + ", " + c.bassin);
     bouton.addEventListener("click", function () { reserver(c.id); });
@@ -49,7 +50,10 @@ async function reserver(id) {
   });
   document.getElementById("statut-reservation").textContent =
     reponse.ok ? "Créneau réservé." : "Ce créneau n'est plus disponible.";
-  chargerCreneaux();
+  await chargerCreneaux();
+  const cible = document.querySelector('button[data-creneau="' + id + '"]') ||
+    document.getElementById("statut-reservation");
+  cible.focus();
 }
 
 document.getElementById("tri").addEventListener("change", chargerCreneaux);
```

## GREEN-002 : Les réponses de créneaux restent en cache après une réservation

**Correctif** : Revalide la liste des créneaux au lieu de la mettre en cache 60 secondes · commit `c8919ce` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/src/routes/creneaux.js b/src/routes/creneaux.js
index 4ecfa99..b33f145 100644
--- a/src/routes/creneaux.js
+++ b/src/routes/creneaux.js
@@ -13,7 +13,7 @@ router.get("/", function (req, res) {
     .prepare(`SELECT id, bassin, debut, fin, places_restantes FROM creneaux
               WHERE debut >= datetime('now') ORDER BY ${colonne} LIMIT ? OFFSET ?`)
     .all(PAR_PAGE, page * PAR_PAGE);
-  res.set("Cache-Control", "public, max-age=60");
+  res.set("Cache-Control", "no-cache");
   res.json(creneaux);
 });
 
```
