# Correctifs proposés : `projets/audit-00-echauffement`

Générés à partir de l'audit [`REPORT.md`](../REPORT.md) par `/fix` (agent `fixer`) le 2026-12-04T10:57:32Z.

**6 correctifs proposés** : 0 vérifiés par un outil, 0 toujours signalés, 6 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-00-echauffement`, branche `fix/audit-00-echauffement`, un commit par finding). **Le code de `projets/audit-00-echauffement` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-00-echauffement results/audit-00-echauffement/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | high | insère le prénom comme texte brut pour bloquer la XSS (`733db49`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `script.js` (+1/−1) | [SEC-001.diff](SEC-001.diff) |
| SEC-002 | high | retire la clé Google Maps du code et la lit depuis la configuration du déploiement (`5bba1c4`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `script.js` (+3/−1) | [SEC-002.diff](SEC-002.diff) |
| A11Y-001 | high | remplace le div Commander par un bouton accessible au clavier (`c18f100`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `index.html` (+1/−1), `script.js` (+2/−1), `style.css` (+1/−0) | [A11Y-001.diff](A11Y-001.diff) |
| A11Y-002 | high | ajoute une étiquette au champ e-mail de la gazette (`348fb74`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `index.html` (+2/−1) | [A11Y-002.diff](A11Y-002.diff) |
| GREEN-003 | high | espace le polling à 5 minutes et le suspend sur onglet masqué (`56d4902`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `script.js` (+7/−1) | [GREEN-003.diff](GREEN-003.diff) |
| A11Y-006 | medium | rétablit un indicateur de focus visible sur les champs et boutons (`376a257`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `style.css` (+3/−2) | [A11Y-006.diff](A11Y-006.diff) |

## SEC-001 : XSS DOM-based via innerHTML avec le paramètre d'URL prenom

**Correctif** : insère le prénom comme texte brut pour bloquer la XSS · commit `733db49` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/script.js b/script.js
index 5498914..d2c5f89 100644
--- a/script.js
+++ b/script.js
@@ -10,7 +10,7 @@ const HORAIRES = [
 const params = new URLSearchParams(window.location.search);
 const prenom = params.get("prenom");
 if (prenom) {
-  document.getElementById("message-accueil").innerHTML =
+  document.getElementById("message-accueil").textContent =
     "Bonjour " + prenom + ", ravi de vous revoir !";
 }
 
```

## SEC-002 : Clé API Google Maps codée en dur dans le code client

**Correctif** : retire la clé Google Maps du code et la lit depuis la configuration du déploiement · commit `5bba1c4` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/script.js b/script.js
index d2c5f89..c565ef8 100644
--- a/script.js
+++ b/script.js
@@ -1,4 +1,5 @@
-const MAPS_API_KEY = "AIzaSyD4f8Kq2Lr7Xw0bN3mJt9Vh1cPzE6uYsQo";
+// Clé fournie par le déploiement (window.MAPS_API_KEY), jamais commitée.
+const MAPS_API_KEY = window.MAPS_API_KEY || "";
 
 const HORAIRES = [
   { jour: "Mardi au samedi", heures: "7h00 – 20h00" },
@@ -37,6 +38,7 @@ function ouvrirCommande() {
 }
 
 function chargerCarte() {
+  if (!MAPS_API_KEY) return;
   const s = document.createElement("script");
   s.src = "https://maps.googleapis.com/maps/api/js?key=" + MAPS_API_KEY + "&callback=initCarte";
   document.head.appendChild(s);
```

## A11Y-001 : Action « Commander » portée par un &lt;div> cliquable non focusable au clavier

**Correctif** : remplace le div Commander par un bouton accessible au clavier · commit `c18f100` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/index.html b/index.html
index 048888e..1706b89 100644
--- a/index.html
+++ b/index.html
@@ -37,7 +37,7 @@
     <section id="commande">
       <h2>Commander pour le lendemain</h2>
       <p>Réservez votre pain avant 18h, il vous attend dès l'ouverture.</p>
-      <div class="bouton" onclick="ouvrirCommande()">Commander</div>
+      <button type="button" class="bouton" aria-expanded="false" aria-controls="panneau-commande" onclick="ouvrirCommande(this)">Commander</button>
       <div id="panneau-commande" hidden>
         <p>Appelez-nous au 01 43 00 00 00 ou passez en boutique.</p>
       </div>
diff --git a/script.js b/script.js
index c565ef8..aa201c3 100644
--- a/script.js
+++ b/script.js
@@ -33,8 +33,9 @@ function rafraichirStatut() {
     });
 }
 
-function ouvrirCommande() {
+function ouvrirCommande(bouton) {
   $("#panneau-commande").removeAttr("hidden");
+  bouton.setAttribute("aria-expanded", "true");
 }
 
 function chargerCarte() {
diff --git a/style.css b/style.css
index d0997ef..62a14eb 100644
--- a/style.css
+++ b/style.css
@@ -51,6 +51,7 @@ section {
   padding: 0.75rem 1.5rem;
   background: #8b4513;
   color: #fff;
+  border: 0;
   border-radius: 4px;
   cursor: pointer;
 }
```

## A11Y-002 : Champ e-mail du formulaire d'inscription sans étiquette accessible

**Correctif** : ajoute une étiquette au champ e-mail de la gazette · commit `348fb74` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/index.html b/index.html
index 1706b89..911ffbc 100644
--- a/index.html
+++ b/index.html
@@ -46,7 +46,8 @@
     <section id="newsletter">
       <h2>La gazette du fournil</h2>
       <form id="form-newsletter">
-        <input type="email" name="email" placeholder="Votre e-mail">
+        <label for="newsletter-email">Adresse e-mail</label>
+        <input id="newsletter-email" type="email" name="email" autocomplete="email" placeholder="nom@exemple.fr">
         <button type="submit">S'inscrire</button>
       </form>
     </section>
```

## GREEN-003 : Polling HTTP toutes les secondes sur horaires.json sans arrêt sur onglet masqué

**Correctif** : espace le polling à 5 minutes et le suspend sur onglet masqué · commit `56d4902` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/script.js b/script.js
index aa201c3..8134316 100644
--- a/script.js
+++ b/script.js
@@ -59,5 +59,11 @@ $("#form-newsletter").on("submit", function (e) {
 
 afficherHoraires();
 rafraichirStatut();
-setInterval(rafraichirStatut, 1000);
+// Rafraîchissement toutes les 5 minutes, suspendu quand l'onglet est masqué.
+setInterval(function () {
+  if (!document.hidden) rafraichirStatut();
+}, 5 * 60 * 1000);
+document.addEventListener("visibilitychange", function () {
+  if (!document.hidden) rafraichirStatut();
+});
 chargerCarte();
```

## A11Y-006 : Suppression de l'indicateur de focus clavier sur les champs et boutons

**Correctif** : rétablit un indicateur de focus visible sur les champs et boutons · commit `376a257` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/style.css b/style.css
index 62a14eb..a35fa25 100644
--- a/style.css
+++ b/style.css
@@ -61,8 +61,9 @@ input, button {
   padding: 0.5rem;
 }
 
-input:focus, button:focus {
-  outline: none;
+input:focus-visible, button:focus-visible {
+  outline: 2px solid #8b4513;
+  outline-offset: 2px;
 }
 
 #carte {
```
