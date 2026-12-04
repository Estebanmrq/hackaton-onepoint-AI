# Correctifs proposés : `projets/04-poseeeee-au-spa`

Générés à partir de l'audit [`REPORT.md`](../REPORT.md) par `/fix` (agent `fixer`) le 2026-12-04T13:58:27Z.

**6 correctifs proposés** : 0 vérifiés par un outil, 1 toujours signalés, 5 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/04-poseeeee-au-spa`, branche `fix/04-poseeeee-au-spa`, un commit par finding). **Le code de `projets/04-poseeeee-au-spa` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/04-poseeeee-au-spa results/04-poseeeee-au-spa/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | critical | Retire le jeton d'administration du front et utilise le jeton de session (`2780080`) | ⚪ non vérifié (à relire) : aucune version de dépendance vérifiable modifiée dans package.json | `src/api.js` (+7/−7), `src/config.js` (+0/−3) | [SEC-001.diff](SEC-001.diff) |
| SEC-002 | critical | Remplace pull_request_target par pull_request et réserve le déploiement aux push (`fd88f6e`) | ❌ toujours signalé : Semgrep signale toujours yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag sur .github/workflows/deploy.yml | `.github/workflows/deploy.yml` (+5/−3) | [SEC-002.diff](SEC-002.diff) |
| A11Y-001 | critical | Remplace les onglets en div par des boutons et expose la vue active (`56c901f`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/App.jsx` (+3/−3), `src/styles/app.css` (+4/−0) | [A11Y-001.diff](A11Y-001.diff) |
| SEC-003 | high | Affiche la description des événements en texte pour supprimer la XSS (`4be2287`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/components/ListeEvenements.jsx` (+1/−1) | [SEC-003.diff](SEC-003.diff) |
| GREEN-002 | high | Ne charge les événements qu'une fois au montage (`55b85a9`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/components/ListeEvenements.jsx` (+1/−1) | [GREEN-002.diff](GREEN-002.diff) |
| GREEN-003 | high | Espace le rafraîchissement des statistiques à 5 minutes et le suspend onglet masqué (`05abbe3`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/components/Graphique.jsx` (+3/−1), `src/config.js` (+1/−1) | [GREEN-003.diff](GREEN-003.diff) |

## SEC-001 : Jeton d'administration en dur, livré dans le bundle JavaScript public

**Correctif** : Retire le jeton d'administration du front et utilise le jeton de session · commit `2780080` · ⚪ non vérifié (à relire) : aucune version de dépendance vérifiable modifiée dans package.json

```diff
diff --git a/src/api.js b/src/api.js
index 73ba116..bdfac1e 100644
--- a/src/api.js
+++ b/src/api.js
@@ -1,22 +1,22 @@
 import axios from "axios";
-import { API_URL, ADMIN_TOKEN } from "./config";
+import { API_URL } from "./config";
 
 const api = axios.create({ baseURL: API_URL });
 
-api.interceptors.request.use((config) => {
+function ajouterJeton(config) {
   const jeton = localStorage.getItem("jeton");
   if (jeton) config.headers.Authorization = "Bearer " + jeton;
   return config;
-});
+}
+
+api.interceptors.request.use(ajouterJeton);
 
 api.interceptors.response.use((reponse) => {
   console.log("API", reponse.config.url, reponse.data);
   return reponse;
 });
 
-export const adminApi = axios.create({
-  baseURL: API_URL + "/admin",
-  headers: { Authorization: "Bearer " + ADMIN_TOKEN },
-});
+export const adminApi = axios.create({ baseURL: API_URL + "/admin" });
+adminApi.interceptors.request.use(ajouterJeton);
 
 export default api;
diff --git a/src/config.js b/src/config.js
index 3b84de6..0a569d6 100644
--- a/src/config.js
+++ b/src/config.js
@@ -1,8 +1,5 @@
 export const API_URL = "http://api.maison-assos.example/v1";
 
-// Jeton du compte de service utilisé par l'espace d'administration
-export const ADMIN_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJzZXJ2aWNlLWFkbWluIiwicm9sZSI6ImFkbWluIiwiaWF0IjoxNzA0MDY3MjAwfQ.q3Vb8sK2nWm1xZ7pT4yR9cL0dF6hJ5aE2uI8oY3tG1s";
-
 export const CATEGORIES = ["Sport", "Culture", "Solidarité", "Jeunesse", "Environnement"];
 
 export const RAFRAICHISSEMENT_MS = 5000;
```

## SEC-002 : CI : pull_request_target exécute le code d'une PR externe avec les secrets FTP

**Correctif** : Remplace pull_request_target par pull_request et réserve le déploiement aux push · commit `fd88f6e` · ❌ toujours signalé : Semgrep signale toujours yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag sur .github/workflows/deploy.yml

```diff
diff --git a/.github/workflows/deploy.yml b/.github/workflows/deploy.yml
index b8d02d8..6e0751a 100644
--- a/.github/workflows/deploy.yml
+++ b/.github/workflows/deploy.yml
@@ -1,18 +1,19 @@
 name: Déploiement
 
 on:
-  pull_request_target:
+  pull_request:
     branches: [main]
   push:
     branches: [main]
 
+permissions:
+  contents: read
+
 jobs:
   build-deploy:
     runs-on: ubuntu-latest
     steps:
       - uses: actions/checkout@v3
-        with:
-          ref: ${{ github.event.pull_request.head.sha }}
 
       - uses: actions/setup-node@v3
         with:
@@ -22,6 +23,7 @@ jobs:
       - run: npm run build
 
       - name: Envoi sur l'hébergement
+        if: github.event_name == 'push'
         run: |
           echo "Connexion FTP avec ${{ secrets.FTP_USER }} / ${{ secrets.FTP_PASSWORD }}"
           for f in $(find dist -type f); do
```

## A11Y-001 : Navigation principale en &lt;div onClick>, inutilisable au clavier

**Correctif** : Remplace les onglets en div par des boutons et expose la vue active · commit `56c901f` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/src/App.jsx b/src/App.jsx
index 37e2090..028afdf 100644
--- a/src/App.jsx
+++ b/src/App.jsx
@@ -25,10 +25,10 @@ export default function App() {
       <header className="entete">
         <img src="/img/logo.svg" className="logo" />
         <nav className="menu">
-          <div className={vue === "agenda" ? "onglet actif" : "onglet"} onClick={() => setVue("agenda")}>Agenda</div>
-          <div className={vue === "stats" ? "onglet actif" : "onglet"} onClick={() => setVue("stats")}>Statistiques</div>
+          <button type="button" className={vue === "agenda" ? "onglet actif" : "onglet"} aria-current={vue === "agenda" ? "page" : undefined} onClick={() => setVue("agenda")}>Agenda</button>
+          <button type="button" className={vue === "stats" ? "onglet actif" : "onglet"} aria-current={vue === "stats" ? "page" : undefined} onClick={() => setVue("stats")}>Statistiques</button>
           {utilisateur && utilisateur.role === "admin" && (
-            <div className={vue === "admin" ? "onglet actif" : "onglet"} onClick={() => setVue("admin")}>Administration</div>
+            <button type="button" className={vue === "admin" ? "onglet actif" : "onglet"} aria-current={vue === "admin" ? "page" : undefined} onClick={() => setVue("admin")}>Administration</button>
           )}
         </nav>
         <Connexion utilisateur={utilisateur} onConnexion={setUtilisateur} />
diff --git a/src/styles/app.css b/src/styles/app.css
index 8ebd649..7f7c111 100644
--- a/src/styles/app.css
+++ b/src/styles/app.css
@@ -35,6 +35,10 @@ h1, h2, h3 {
 }
 
 .onglet {
+  border: 0;
+  background: none;
+  color: inherit;
+  font: inherit;
   cursor: pointer;
   padding: 0.25rem 0.5rem;
 }
```

## SEC-003 : XSS : description d'événement injectée en HTML sans assainissement

**Correctif** : Affiche la description des événements en texte pour supprimer la XSS · commit `4be2287` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/src/components/ListeEvenements.jsx b/src/components/ListeEvenements.jsx
index 1fabb08..278a43f 100644
--- a/src/components/ListeEvenements.jsx
+++ b/src/components/ListeEvenements.jsx
@@ -31,7 +31,7 @@ export default function ListeEvenements({ categorie }) {
             <h3>{evenement.titre}</h3>
             <p className="date">{moment(evenement.date).format("dddd D MMMM YYYY [à] HH[h]mm")}</p>
             <p className="lieu">{evenement.lieu} — {evenement.association}</p>
-            <div className="description" dangerouslySetInnerHTML={{ __html: evenement.description }} />
+            <div className="description">{evenement.description}</div>
             <BoutonIcone
               icone={favoris.includes(evenement.id) ? "fa-solid fa-heart" : "fa-regular fa-heart"}
               onClick={() => basculerFavori(evenement.id)}
```

## GREEN-002 : Requête /evenements relancée en boucle : useEffect sans tableau de dépendances

**Correctif** : Ne charge les événements qu'une fois au montage · commit `55b85a9` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/src/components/ListeEvenements.jsx b/src/components/ListeEvenements.jsx
index 278a43f..c9b9b82 100644
--- a/src/components/ListeEvenements.jsx
+++ b/src/components/ListeEvenements.jsx
@@ -10,7 +10,7 @@ export default function ListeEvenements({ categorie }) {
 
   useEffect(() => {
     api.get("/evenements").then((reponse) => setEvenements(reponse.data));
-  });
+  }, []);
 
   const visibles = _.orderBy(
     _.filter(evenements, (e) => !categorie || e.categorie === categorie),
```

## GREEN-003 : Statistiques interrogées toutes les 5 secondes, même onglet masqué

**Correctif** : Espace le rafraîchissement des statistiques à 5 minutes et le suspend onglet masqué · commit `05abbe3` · ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire

```diff
diff --git a/src/components/Graphique.jsx b/src/components/Graphique.jsx
index 6713d93..370468c 100644
--- a/src/components/Graphique.jsx
+++ b/src/components/Graphique.jsx
@@ -13,7 +13,9 @@ export default function Graphique() {
   useEffect(() => {
     const charger = () => api.get("/stats/frequentation?periode=" + periode).then((r) => setStats(r.data));
     charger();
-    const minuteur = setInterval(charger, RAFRAICHISSEMENT_MS);
+    const minuteur = setInterval(() => {
+      if (!document.hidden) charger();
+    }, RAFRAICHISSEMENT_MS);
     return () => clearInterval(minuteur);
   }, [periode]);
 
diff --git a/src/config.js b/src/config.js
index 0a569d6..f478aeb 100644
--- a/src/config.js
+++ b/src/config.js
@@ -2,4 +2,4 @@ export const API_URL = "http://api.maison-assos.example/v1";
 
 export const CATEGORIES = ["Sport", "Culture", "Solidarité", "Jeunesse", "Environnement"];
 
-export const RAFRAICHISSEMENT_MS = 5000;
+export const RAFRAICHISSEMENT_MS = 300000;
```
