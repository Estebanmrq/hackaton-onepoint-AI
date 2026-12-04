# Correctifs proposés : `projets/audit-01-vitrine`

Générés à partir de l'audit [`REPORT.md`](../REPORT.md) par `/fix` (agent `fixer`) le 2026-12-04T14:10:25Z.

**6 correctifs proposés** : 0 vérifiés par un outil, 0 toujours signalés, 6 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-01-vitrine`, branche `fix/audit-01-vitrine`, un commit par finding). **Le code de `projets/audit-01-vitrine` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-01-vitrine results/audit-01-vitrine/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-002 | critical | retire la clé API Brevo de la configuration publique (`7a412d4`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `js/config.js` (+0/−1) | [SEC-002.diff](SEC-002.diff) |
| A11Y-001 | critical | remplace les div cliquables par des boutons accessibles au clavier (`a44bedf`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `css/style.css` (+4/−0), `index.html` (+3/−3), `js/main.js` (+2/−1) | [A11Y-001.diff](A11Y-001.diff) |
| SEC-003 | high | affiche le terme recherché avec textContent au lieu de innerHTML (`609c8dc`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `js/main.js` (+5/−2) | [SEC-003.diff](SEC-003.diff) |
| SEC-004 | high | construit le carrousel avec le DOM au lieu de jQuery .html() (`9b49914`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `js/main.js` (+6/−4) | [SEC-004.diff](SEC-004.diff) |
| GREEN-005 | high | espace le polling des scores à 30 s et le suspend en arrière-plan (`6082d02`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `js/config.js` (+1/−1), `js/main.js` (+11/−2) | [GREEN-005.diff](GREEN-005.diff) |
| A11Y-002 | high | associe une étiquette à chaque champ du formulaire d'inscription (`341394a`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `inscription.html` (+12/−6) | [A11Y-002.diff](A11Y-002.diff) |

## SEC-002 : Clé API serveur Brevo exposée en clair dans la configuration JavaScript publique

**Correctif** : retire la clé API Brevo de la configuration publique · commit `7a412d4` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/js/config.js b/js/config.js
index 93b3af5..963ef7d 100644
--- a/js/config.js
+++ b/js/config.js
@@ -2,7 +2,6 @@
 var CONFIG = {
   apiUrl: "http://api.club-tilleuls.example",
   googleMapsKey: "AIzaSyB7c2Wq9Kd0Lm4Np8Rt1Xv6Yz3Hj5Fg2Ds",
-  brevoApiKey: "xkeysib-4f1c8e2a9b7d6035e1f2a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e7f-Qm7Tz2Lp9Vx4Rk8N",
   analyticsId: "G-7Q2LMB4KZP",
   rafraichissementScores: 2000,
   categories: ["basket", "handball", "volley", "badminton", "vie-du-club"],
```

## A11Y-001 : Contrôles interactifs (&lt;div> avec onclick) inaccessibles au clavier et aux lecteurs d'écran

**Correctif** : remplace les div cliquables par des boutons accessibles au clavier · commit `a44bedf` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/css/style.css b/css/style.css
index c85ee05..c4b778e 100644
--- a/css/style.css
+++ b/css/style.css
@@ -51,6 +51,8 @@ h5 {
   font-size: 2rem;
   color: #fff;
   cursor: pointer;
+  background: none;
+  border: 0;
 }
 
 #menu ul {
@@ -124,6 +126,8 @@ h5 {
   font-size: 3rem;
   cursor: pointer;
   user-select: none;
+  background: none;
+  border: 0;
 }
 
 /* Résultats et scores */
diff --git a/index.html b/index.html
index 1bc0431..b366e7f 100644
--- a/index.html
+++ b/index.html
@@ -16,7 +16,7 @@
 <body>
   <header class="entete">
     <a href="index.html"><img src="img/logo.png" class="logo"></a>
-    <div class="burger" onclick="basculerMenu()">☰</div>
+    <button type="button" class="burger" aria-label="Menu principal" aria-expanded="false" aria-controls="menu" onclick="basculerMenu()">☰</button>
     <nav id="menu">
       <ul>
         <li><a href="index.html">Accueil</a></li>
@@ -47,9 +47,9 @@
     <p id="resultat-recherche"></p>
 
     <div class="carrousel">
-      <div class="fleche gauche" onclick="carrouselPrecedent()">‹</div>
+      <button type="button" class="fleche gauche" aria-label="Actualité précédente" onclick="carrouselPrecedent()">‹</button>
       <div id="carrousel-contenu"></div>
-      <div class="fleche droite" onclick="carrouselSuivant()">›</div>
+      <button type="button" class="fleche droite" aria-label="Actualité suivante" onclick="carrouselSuivant()">›</button>
     </div>
 
     <div id="actualites"></div>
diff --git a/js/main.js b/js/main.js
index b9e5c1b..69c522f 100644
--- a/js/main.js
+++ b/js/main.js
@@ -6,7 +6,8 @@ var actualites = [];
 var indexCarrousel = 0;
 
 function basculerMenu() {
-  document.getElementById("menu").classList.toggle("ouvert");
+  var ouvert = document.getElementById("menu").classList.toggle("ouvert");
+  document.querySelector(".burger").setAttribute("aria-expanded", ouvert);
 }
 
 function formaterDate(dateIso) {
```

## SEC-003 : XSS DOM-based via innerHTML sur le paramètre d'URL de recherche q

**Correctif** : affiche le terme recherché avec textContent au lieu de innerHTML · commit `609c8dc` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/js/main.js b/js/main.js
index 69c522f..e7771aa 100644
--- a/js/main.js
+++ b/js/main.js
@@ -25,8 +25,11 @@ function afficherRecherche() {
   var trouvees = _.filter(actualites, function (a) {
     return a.titre.toLowerCase().indexOf(q.toLowerCase()) !== -1;
   });
-  document.getElementById("resultat-recherche").innerHTML =
-    trouvees.length + " résultat(s) pour <strong>" + q + "</strong>";
+  var terme = document.createElement("strong");
+  terme.textContent = q;
+  document.getElementById("resultat-recherche").replaceChildren(
+    trouvees.length + " résultat(s) pour ", terme
+  );
 }
 
 // Actualités : une requête par catégorie
```

## SEC-004 : XSS via jQuery .html() dans le carrousel à partir des champs image et titre de l'API

**Correctif** : construit le carrousel avec le DOM au lieu de jQuery .html() · commit `9b49914` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/js/main.js b/js/main.js
index e7771aa..3d201ab 100644
--- a/js/main.js
+++ b/js/main.js
@@ -68,10 +68,12 @@ function afficherActualites() {
 function afficherCarrousel() {
   var a = actualites[indexCarrousel];
   if (!a) return;
-  $("#carrousel-contenu").html(
-    '<img src="' + a.image + '" alt="">' +
-    "<p>" + a.titre + " — " + formaterDate(a.date) + "</p>"
-  );
+  var image = document.createElement("img");
+  image.src = a.image;
+  image.alt = "";
+  var legende = document.createElement("p");
+  legende.textContent = a.titre + " — " + formaterDate(a.date);
+  document.getElementById("carrousel-contenu").replaceChildren(image, legende);
 }
 
 function carrouselPrecedent() {
```

## GREEN-005 : Polling HTTP toutes les 2 secondes sur /scores/direct sans arrêt en arrière-plan

**Correctif** : espace le polling des scores à 30 s et le suspend en arrière-plan · commit `6082d02` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/js/config.js b/js/config.js
index 963ef7d..0119f3c 100644
--- a/js/config.js
+++ b/js/config.js
@@ -3,7 +3,7 @@ var CONFIG = {
   apiUrl: "http://api.club-tilleuls.example",
   googleMapsKey: "AIzaSyB7c2Wq9Kd0Lm4Np8Rt1Xv6Yz3Hj5Fg2Ds",
   analyticsId: "G-7Q2LMB4KZP",
-  rafraichissementScores: 2000,
+  rafraichissementScores: 30000,
   categories: ["basket", "handball", "volley", "badminton", "vie-du-club"],
   motDePasseBenevoles: "Tilleuls93!",
 };
diff --git a/js/main.js b/js/main.js
index 3d201ab..9795ddd 100644
--- a/js/main.js
+++ b/js/main.js
@@ -106,6 +106,15 @@ window.addEventListener("scroll", function () {
   });
 });
 
+// Pas de requêtes tant que l'onglet est masqué
+var minuterieScores;
+function suivreScores() {
+  clearInterval(minuterieScores);
+  if (document.hidden) return;
+  rafraichirScores();
+  minuterieScores = setInterval(rafraichirScores, CONFIG.rafraichissementScores);
+}
+
 chargerActualites();
-rafraichirScores();
-setInterval(rafraichirScores, CONFIG.rafraichissementScores);
+document.addEventListener("visibilitychange", suivreScores);
+suivreScores();
```

## A11Y-002 : Six champs de saisie dépourvus d'étiquette &lt;label> dans le formulaire d'inscription

**Correctif** : associe une étiquette à chaque champ du formulaire d'inscription · commit `341394a` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/inscription.html b/inscription.html
index feb8912..51fcbe4 100644
--- a/inscription.html
+++ b/inscription.html
@@ -30,9 +30,12 @@
     <form id="form-inscription">
       <fieldset>
         <legend>L'adhérent</legend>
-        <input type="text" name="nom" placeholder="Nom" class="obligatoire">
-        <input type="text" name="prenom" placeholder="Prénom" class="obligatoire">
-        <input type="text" name="naissance" placeholder="Date de naissance (JJ/MM/AAAA)" class="obligatoire">
+        <label for="nom">Nom</label>
+        <input type="text" id="nom" name="nom" placeholder="Nom" class="obligatoire" autocomplete="family-name">
+        <label for="prenom">Prénom</label>
+        <input type="text" id="prenom" name="prenom" placeholder="Prénom" class="obligatoire" autocomplete="given-name">
+        <label for="naissance">Date de naissance (JJ/MM/AAAA)</label>
+        <input type="text" id="naissance" name="naissance" placeholder="Date de naissance (JJ/MM/AAAA)" class="obligatoire" autocomplete="bday">
         <label for="section">Section</label>
         <select id="section" name="section">
           <option>Basket</option>
@@ -44,9 +47,12 @@
 
       <fieldset>
         <legend>Contact</legend>
-        <input type="email" name="email" placeholder="E-mail" class="obligatoire">
-        <input type="tel" name="telephone" placeholder="Téléphone">
-        <input type="text" name="adresse" placeholder="Adresse postale">
+        <label for="email">E-mail</label>
+        <input type="email" id="email" name="email" placeholder="E-mail" class="obligatoire" autocomplete="email">
+        <label for="telephone">Téléphone</label>
+        <input type="tel" id="telephone" name="telephone" placeholder="Téléphone" autocomplete="tel">
+        <label for="adresse">Adresse postale</label>
+        <input type="text" id="adresse" name="adresse" placeholder="Adresse postale" autocomplete="street-address">
       </fieldset>
 
       <fieldset>
```
