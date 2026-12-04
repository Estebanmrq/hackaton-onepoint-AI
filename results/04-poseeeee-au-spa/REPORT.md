# Rapport d'audit : `projets/04-poseeeee-au-spa`

| | |
|---|---|
| Cible | `projets/04-poseeeee-au-spa` (git@github.com:Estebanmrq/hackaton-onepoint-AI.git @ f8e792a) |
| Scan | 2026-12-04T13:04:46Z |
| Rapport généré | 2026-12-04T13:58:27Z |
| Findings retenus | **41** |

## Résumé exécutif

**Risque global : critique.** Le site ne devrait pas être mis en ligne en l'état (41 findings : 3 critical, 12 high, 19 medium, 7 low).

1. **Fermer l'accès administrateur exposé** : un jeton d'administration est lisible par tout visiteur ; le révoquer et le retirer du site (SEC-001).
2. **Sécuriser la publication** : une contribution externe pourrait exécuter du code avec les identifiants d'hébergement ; corriger la chaîne de déploiement et changer ces identifiants (SEC-002, SEC-004).
3. **Rendre la navigation utilisable au clavier** : les onglets principaux ne le sont pas (A11Y-001).

- **Sécurité** : 15 findings (2 critical, 3 high, 6 medium, 4 low), dont une injection de code possible et des échanges non chiffrés (SEC-003, SEC-005).
- **Accessibilité** : 14 findings (1 critical, 6 high, 6 medium, 1 low) : clavier, formulaire de connexion, images et contrastes à corriger.
- **Green IT** : 12 findings (3 high, 7 medium, 2 low) : environ 11 Mo d'images de bandeau et des requêtes répétées sans nécessité (GREEN-001, GREEN-002, GREEN-003).

**Limites** : analyse statique, site non lancé, API serveur absente du dépôt ; sans fichier de verrouillage des dépendances, OSV-Scanner n'a pas tourné et les dépendances indirectes ne sont pas auditées. Aucun finding rejeté.

## Compteurs par axe et par gravité

| Axe | 🔴 critical | 🟠 high | 🟡 medium | 🔵 low | ⚪ info | Total |
|---|---:|---:|---:|---:|---:|---:|
| Sécurité | 2 | 3 | 6 | 4 | 0 | **15** |
| Accessibilité | 1 | 6 | 6 | 1 | 0 | **14** |
| Green IT | 0 | 3 | 7 | 2 | 0 | **12** |
| **Total** | **3** | **12** | **19** | **7** | **0** | **41** |

Échelle du sujet : 🔴 critical = **critique** · 🟠 high et 🟡 medium = **majeure** · 🔵 low et ⚪ info = **mineure**.

## Top 10 (tous axes confondus)

| # | Gravité | Axe | ID | Problème | Emplacement | Source | Confiance |
|---:|---|---|---|---|---|---|---|
| 1 | 🔴 critical | Sécurité | [SEC-001](#sec-001) | Jeton d'administration en dur, livré dans le bundle JavaScript public | `src/config.js:4` | trivy | confirmed |
| 2 | 🔴 critical | Sécurité | [SEC-002](#sec-002) | CI : pull_request_target exécute le code d'une PR externe avec les secrets FTP | `.github/workflows/deploy.yml:15` | semgrep | confirmed |
| 3 | 🔴 critical | Accessibilité | [A11Y-001](#a11y-001) | Navigation principale en &lt;div onClick>, inutilisable au clavier | `src/App.jsx:28` | llm | likely |
| 4 | 🟠 high | Green IT | [GREEN-001](#green-001) | Trois bandeaux PNG de 3,1 à 3,9 Mo chargés sur toutes les vues (environ 11 Mo) | `public/img/bandeau-2.png` | scan.sh | confirmed |
| 5 | 🟠 high | Sécurité | [SEC-003](#sec-003) | XSS : description d'événement injectée en HTML sans assainissement | `src/components/ListeEvenements.jsx:34` | llm | likely |
| 6 | 🟠 high | Sécurité | [SEC-004](#sec-004) | Déploiement en FTP non chiffré : identifiants et fichiers transmis en clair | `.github/workflows/deploy.yml:28` | llm | likely |
| 7 | 🟠 high | Sécurité | [SEC-005](#sec-005) | API appelée en HTTP : mots de passe, jetons et données personnelles en clair | `src/config.js:1` | llm | likely |
| 8 | 🟠 high | Accessibilité | [A11Y-002](#a11y-002) | Filtre par catégorie en &lt;div> cliquables, inaccessible au clavier | `src/components/FiltreCategorie.jsx:14` | llm | likely |
| 9 | 🟠 high | Accessibilité | [A11Y-003](#a11y-003) | Champs du formulaire de connexion sans étiquette (placeholder seul) | `src/components/Connexion.jsx:37` | llm | likely |
| 10 | 🟠 high | Accessibilité | [A11Y-004](#a11y-004) | Échec de connexion signalé uniquement par une bordure rouge | `src/components/Connexion.jsx:42` | llm | likely |

## Correctifs proposés

**6 correctifs proposés** : 0 vérifiés par un outil, 1 toujours signalés, 5 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/04-poseeeee-au-spa`, branche `fix/04-poseeeee-au-spa`, un commit par finding). **Le code de `projets/04-poseeeee-au-spa` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/04-poseeeee-au-spa results/04-poseeeee-au-spa/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | critical | Retire le jeton d'administration du front et utilise le jeton de session (`2780080`) | ⚪ non vérifié (à relire) : aucune version de dépendance vérifiable modifiée dans package.json | `src/api.js` (+7/−7), `src/config.js` (+0/−3) | [SEC-001.diff](fixes/SEC-001.diff) |
| SEC-002 | critical | Remplace pull_request_target par pull_request et réserve le déploiement aux push (`fd88f6e`) | ❌ toujours signalé : Semgrep signale toujours yaml.github-actions.security.github-actions-mutable-action-tag.github-actions-mutable-action-tag sur .github/workflows/deploy.yml | `.github/workflows/deploy.yml` (+5/−3) | [SEC-002.diff](fixes/SEC-002.diff) |
| A11Y-001 | critical | Remplace les onglets en div par des boutons et expose la vue active (`56c901f`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/App.jsx` (+3/−3), `src/styles/app.css` (+4/−0) | [A11Y-001.diff](fixes/A11Y-001.diff) |
| SEC-003 | high | Affiche la description des événements en texte pour supprimer la XSS (`4be2287`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/components/ListeEvenements.jsx` (+1/−1) | [SEC-003.diff](fixes/SEC-003.diff) |
| GREEN-002 | high | Ne charge les événements qu'une fois au montage (`55b85a9`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/components/ListeEvenements.jsx` (+1/−1) | [GREEN-002.diff](fixes/GREEN-002.diff) |
| GREEN-003 | high | Espace le rafraîchissement des statistiques à 5 minutes et le suspend onglet masqué (`05abbe3`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/components/Graphique.jsx` (+3/−1), `src/config.js` (+1/−1) | [GREEN-003.diff](fixes/GREEN-003.diff) |

Détail et diffs : [`fixes/FIXES.md`](fixes/FIXES.md).

## Détail par axe

### Sécurité (15 findings)

> Outils : Trivy 0.76.2 (secrets seulement, aucune vulnérabilité remontée faute de lockfile), Semgrep 1.186.0 (7 résultats), API OSV sur package.json. OSV-Scanner non exécuté (no-manifest). Périmètre lu : package.json, Dockerfile, workflow, vite.config.js, index.html, dist/index.html, config.js, api.js, App, Administration, Connexion, ListeEvenements, Graphique, Bandeau, README. FiltreCategorie, BoutonIcone, main.jsx et le CSS non relus ; bundle minifié non relu (signal Trivy). Limites : pas de lockfile, donc dépendances transitives non auditées ; devDependencies non interrogées par l'API OSV (la remarque sur vite vient des connaissances du modèle) ; API serveur absente du dépôt (autorisation, assainissement, CORS, limitation du login non vérifiables). Le contrôle de rôle côté client (src/App.jsx:30, lu dans localStorage) est contournable ; non compté à part, le jeton admin embarqué (SEC-001) est le problème principal. Les occurrences du JWT dans dist/ sont regroupées dans SEC-001. Le README indique « Projet pédagogique : ne pas déployer » ; les gravités supposent un déploiement via la CI.

<a id="sec-001"></a>

#### 🔴 SEC-001 : Jeton d'administration en dur, livré dans le bundle JavaScript public

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | confirmed | trivy | `src/config.js:4` |

**Preuve**

```text
export const ADMIN_TOKEN = "eyJh***";
Utilisé dans src/api.js:19 : headers: { Authorization: "Bearer " + ADMIN_TOKEN }. Trivy (jwt-token) le détecte aussi dans dist/assets/index-B_TXm7Th.js:234 et dans dist/assets/index-B_TXm7Th.js.map ; Semgrep (detected-jwt-token) sur src/config.js:4. dist/ est commité et publié par la CI. Le commentaire du code le désigne comme jeton du compte de service de l'espace d'administration. Tout visiteur peut le lire et appeler API_URL + "/admin" (inscriptions : noms, e-mails, téléphones). La validité du jeton côté serveur n'est pas vérifiable.
```

**Remédiation** : Révoquer le jeton et changer la clé de signature (il reste dans l'historique git). Supprimer ADMIN_TOKEN du front : les appels /admin doivent utiliser le jeton de session de l'utilisateur connecté, avec contrôle du rôle côté serveur et expiration. Reconstruire et republier dist/.

**Références** : CWE-798, CWE-522, OWASP A07:2021, OWASP A01:2021

**Correctif proposé** : Retire le jeton d'administration du front et utilise le jeton de session · [diff](fixes/SEC-001.diff) · ⚪ non vérifié (à relire)

<a id="sec-002"></a>

#### 🔴 SEC-002 : CI : pull_request_target exécute le code d'une PR externe avec les secrets FTP

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | confirmed | semgrep | `.github/workflows/deploy.yml:15` |

**Preuve**

```text
on:
  pull_request_target:
...
      - uses: actions/checkout@v3
        with:
          ref: ${{ github.event.pull_request.head.sha }}
...
      - run: npm install
      - run: npm run build
L'étape « Envoi sur l'hébergement » (lignes 24-29) n'a aucune condition : elle publie aussi le build d'une PR non fusionnée. Aucun bloc permissions. Semgrep : pull-request-target-code-checkout. Le workflow n'est actif que s'il se trouve à la racine d'un dépôt GitHub (celle de la cible).
```

**Remédiation** : Remplacer pull_request_target par pull_request (sans secrets), ne déployer que sur push vers main (job séparé avec if: github.event_name == 'push'), déclarer permissions: contents: read. Changer les identifiants FTP.

**Références** : CWE-829, CWE-94, OWASP A08:2021

**Correctif proposé** : Remplace pull_request_target par pull_request et réserve le déploiement aux push · [diff](fixes/SEC-002.diff) · ❌ toujours signalé

<a id="sec-003"></a>

#### 🟠 SEC-003 : XSS : description d'événement injectée en HTML sans assainissement

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/ListeEvenements.jsx:34` |

**Preuve**

```text
<div className="description" dangerouslySetInnerHTML={{ __html: evenement.description }} />
La valeur vient de api.get("/evenements") (ligne 12). Un script injecté lirait le jeton de session : src/components/Connexion.jsx:13 localStorage.setItem("jeton", data.jeton). L'assainissement côté API n'est pas visible.
```

**Remédiation** : Afficher en texte ({evenement.description}). Si du HTML est nécessaire, l'assainir côté serveur avant de le renvoyer. Préférer un cookie HttpOnly à localStorage pour la session.

**Références** : CWE-79, OWASP A03:2021

**Correctif proposé** : Affiche la description des événements en texte pour supprimer la XSS · [diff](fixes/SEC-003.diff) · ⚪ non vérifié (à relire)

<a id="sec-004"></a>

#### 🟠 SEC-004 : Déploiement en FTP non chiffré : identifiants et fichiers transmis en clair

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `.github/workflows/deploy.yml:28` |

**Preuve**

```text
curl -T "$f" "ftp://ftp.maison-assos.example/www/${f#dist/}" --user "${{ secrets.FTP_USER }}:${{ secrets.FTP_PASSWORD }}" --ftp-create-dirs
```

**Remédiation** : Passer en SFTP ou FTPS (curl --ssl-reqd), avec un compte dédié limité au dossier www, puis changer le mot de passe.

**Références** : CWE-319, CWE-523, OWASP A02:2021

<a id="sec-005"></a>

#### 🟠 SEC-005 : API appelée en HTTP : mots de passe, jetons et données personnelles en clair

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/config.js:1` |

**Preuve**

```text
export const API_URL = "http://api.maison-assos.example/v1";
Utilisée pour api.post("/auth/connexion", { email, motDePasse }) (src/components/Connexion.jsx:12) et pour les en-têtes Authorization, dont le jeton admin (src/api.js:8 et 19). Une éventuelle redirection HTTPS côté serveur n'est pas visible et ne protégerait pas la première requête.
```

**Remédiation** : Utiliser https:// pour API_URL, activer HSTS côté serveur et refuser le HTTP.

**Références** : CWE-319, OWASP A02:2021

<a id="sec-008"></a>

#### 🟡 SEC-008 : axios 0.21.1 vulnérable (24 avis OSV)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:13` |

**Preuve**

```text
"axios": "0.21.1" : 24 avis, sévérité GHSA maximale HIGH. Dépendance directe, version exacte, utilisée dans src/api.js. Abaissé d'un cran : usage navigateur (les failles de proxy et de l'adaptateur Node ne s'appliquent pas), baseURL fixe, authentification par en-tête Bearer. CVE-2021-3749 (ReDoS) et les gadgets de pollution de prototype restent possibles sous conditions.
```

**Remédiation** : Mettre à jour axios en 1.18.0 ou plus (ou 0.33.0 pour rester en 0.x), commiter un lockfile et reconstruire dist/.

**Références** : CVE-2021-3749, CVE-2025-27152, CVE-2023-45857, CVE-2026-25639, CVE-2026-42033

<a id="sec-009"></a>

#### 🟡 SEC-009 : moment 2.29.1 vulnérable (ReDoS, traversée de chemin)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:18` |

**Preuve**

```text
"moment": "2.29.1" : 2 avis HIGH. src/App.jsx:12 moment.locale("fr") (constante : CVE-2022-24785 non exploitable) ; src/components/ListeEvenements.jsx:32 moment(evenement.date), chaîne issue de l'API (CVE-2022-31129). Abaissé d'un cran : exécution dans le navigateur, donnée fournie par l'API.
```

**Remédiation** : Mettre à jour en 2.29.4 ou plus, et reconstruire dist/.

**Références** : CVE-2022-31129, CVE-2022-24785

<a id="sec-010"></a>

#### 🟡 SEC-010 : lodash 4.17.20 vulnérable (4 avis)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:17` |

**Preuve**

```text
"lodash": "4.17.20" : 4 avis, sévérité maximale HIGH. Import dans src/components/ListeEvenements.jsx:2, où sont appelées _.orderBy, _.filter et _.xor ; aucun appel à _.template, _.unset, _.omit ou trim trouvé dans le code lu. Abaissé d'un cran.
```

**Remédiation** : Mettre à jour en 4.18.0 ou plus.

**Références** : CVE-2021-23337, CVE-2026-4800, CVE-2025-13465, CVE-2020-28500

<a id="sec-006"></a>

#### 🟡 SEC-006 : Réponses de l'API journalisées en console, jeton de connexion compris

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/api.js:13` |

**Preuve**

```text
console.log("API", reponse.config.url, reponse.data);
L'intercepteur s'applique à l'instance api, utilisée pour /auth/connexion : data.jeton et data.utilisateur sont écrits dans la console.
```

**Remédiation** : Supprimer le console.log (ou le limiter au développement, sans le corps des réponses).

**Références** : CWE-532, OWASP A09:2021

<a id="sec-007"></a>

#### 🟡 SEC-007 : Scripts tiers de suivi sans contrôle d'intégrité, sur une page qui détient le jeton

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | semgrep | `index.html:9` |

**Preuve**

```text
<script src="https://static.hotjar.example/c/hotjar-3812044.js?sv=6"></script>
Autres : ligne 8 (googletagmanager), ligne 10 (connect.facebook.net) ; repris dans dist/index.html:8-10. Semgrep missing-integrity (lignes 9 et 10). Ces scripts ont accès à localStorage et à la page d'administration ; aucune CSP dans index.html (des en-têtes serveur ne sont pas visibles) ; aucun recueil de consentement vu dans les fichiers lus.
```

**Remédiation** : Retirer les traceurs non indispensables, charger les autres seulement après consentement, ajouter une Content-Security-Policy restrictive. Pour les scripts à version figée, ajouter integrity et crossorigin.

**Références** : CWE-353, CWE-829, OWASP A08:2021

<a id="sec-011"></a>

#### 🟡 SEC-011 : Image Docker servant le serveur de développement Vite, exposé sur le réseau

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | possible | llm | `Dockerfile:8` |

**Preuve**

```text
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
vite.config.js:7 : host: true. vite "5.4.11" est une devDependency (package.json:25), retenue ici car exécutée par l'image. D'après les connaissances du modèle (non vérifié par un outil), cette version permet de contourner server.fs et de lire des fichiers. L'usage de cette image en production n'est pas établi (la CI publie dist/).
```

**Remédiation** : Construire avec npm run build et servir dist/ par un serveur statique (build multi-étapes). Mettre vite à jour vers une version corrigée.

**Références** : CWE-489, CVE-2025-30208, OWASP A05:2021

<a id="sec-013"></a>

#### 🔵 SEC-013 : Conteneur exécuté en root, image de base non figée

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | confirmed | semgrep | `Dockerfile:8` |

**Preuve**

```text
FROM node:latest (ligne 1) ; COPY . . ; RUN npm install ; aucune instruction USER avant CMD. Semgrep : dockerfile.security.missing-user.
```

**Remédiation** : Ajouter USER node, figer l'image (version et digest), ajouter un .dockerignore et utiliser npm ci.

**Références** : CWE-250, CWE-269, OWASP A05:2021

<a id="sec-015"></a>

#### 🔵 SEC-015 : Chaîne de build non figée : pas de lockfile, actions référencées par tag

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | confirmed | semgrep | `.github/workflows/deploy.yml:13` |

**Preuve**

```text
- uses: actions/checkout@v3
Aussi ligne 17 : actions/setup-node@v3. Ligne 21 : npm install, sans package-lock.json dans le dépôt (dépendances transitives ni figées ni auditables). Semgrep : github-actions-mutable-action-tag.
```

**Remédiation** : Commiter package-lock.json, utiliser npm ci et épingler les actions par SHA de commit.

**Références** : CWE-1357, CWE-829, OWASP A08:2021

<a id="sec-012"></a>

#### 🔵 SEC-012 : Sourcemaps de production publiées avec le code source complet

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `vite.config.js:11` |

**Preuve**

```text
sourcemap: true,
dist/assets/index-B_TXm7Th.js.map est commité, référencé par le bundle et envoyé par la CI (find dist -type f). Trivy y retrouve le source de config.js, dont ADMIN_TOKEN.
```

**Remédiation** : Mettre build.sourcemap à false (ou 'hidden' sans publier les .map), puis supprimer le .map de l'hébergement.

**Références** : CWE-540, OWASP A05:2021

<a id="sec-014"></a>

#### 🔵 SEC-014 : Identifiants FTP interpolés dans une commande echo du workflow

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `.github/workflows/deploy.yml:26` |

**Preuve**

```text
echo "Connexion FTP avec ${{ secrets.FTP_USER }} / ${{ secrets.FTP_PASSWORD }}"
GitHub masque en principe les valeurs des secrets dans les logs, mais ce masquage n'est pas garanti (valeurs transformées ou structurées).
```

**Remédiation** : Supprimer cette ligne et passer les secrets par env: plutôt que par interpolation dans le script.

**Références** : CWE-532, OWASP A09:2021


### Accessibilité (14 findings)

> 10/10 fichiers d'interface lus (index.html, App.jsx, main.jsx, 7 composants) et src/styles/app.css. dist/ (fichiers générés) exclu. Analyse statique uniquement : rendu, styles Bootstrap, contenu de l'API (dont la description HTML des événements injectée par dangerouslySetInnerHTML) et contraste du texte du bandeau sur image non vérifiés.

<a id="a11y-001"></a>

#### 🔴 A11Y-001 : Navigation principale en &lt;div onClick>, inutilisable au clavier

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `src/App.jsx:28` |

**Preuve**

```text
<div className={vue === "agenda" ? "onglet actif" : "onglet"} onClick={() => setVue("agenda")}>Agenda</div>
Autres : src/App.jsx:29 (Statistiques), src/App.jsx:31 (Administration). Ni tabIndex, ni role, ni gestionnaire clavier.
```

**Remédiation** : Utiliser des boutons natifs et exposer la vue active : <button type="button" className="onglet" aria-current={vue === "agenda" ? "page" : undefined} onClick={() => setVue("agenda")}>Agenda</button> (neutraliser le fond et la bordure par défaut en CSS).

**Références** : WCAG 2.2 — 2.1.1 Clavier (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 7.1, RGAA 4.1 — 7.3

**Correctif proposé** : Remplace les onglets en div par des boutons et expose la vue active · [diff](fixes/A11Y-001.diff) · ⚪ non vérifié (à relire)

<a id="a11y-002"></a>

#### 🟠 A11Y-002 : Filtre par catégorie en &lt;div> cliquables, inaccessible au clavier

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/FiltreCategorie.jsx:14` |

**Preuve**

```text
<div className="filtre-bouton" onClick={() => setOuvert(!ouvert)}>
Autres : src/components/FiltreCategorie.jsx:19 et :21 (<div className="filtre-option" onClick=...>). L'état ouvert/fermé n'est pas exposé.
```

**Remédiation** : Le plus simple : <label htmlFor="categorie">Catégorie</label> suivi d'un <select id="categorie">. Sinon, des <button type="button"> pour le déclencheur (avec aria-expanded={ouvert}) et pour chaque option.

**Références** : WCAG 2.2 — 2.1.1 Clavier (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 7.1, RGAA 4.1 — 7.3

<a id="a11y-003"></a>

#### 🟠 A11Y-003 : Champs du formulaire de connexion sans étiquette (placeholder seul)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/Connexion.jsx:37` |

**Preuve**

```text
<input
        type="email"
        placeholder="E-mail"
Autre : src/components/Connexion.jsx:44 (type="password", placeholder="Mot de passe"). Aucun <label>, aria-label ni aria-labelledby.
```

**Remédiation** : Ajouter <label htmlFor="email">E-mail</label><input id="email" autoComplete="email" ... /> et <label htmlFor="mdp">Mot de passe</label><input id="mdp" autoComplete="current-password" ... /> (le label peut être masqué visuellement avec la classe visually-hidden).

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 3.3.2 Étiquettes ou instructions (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 11.1

<a id="a11y-004"></a>

#### 🟠 A11Y-004 : Échec de connexion signalé uniquement par une bordure rouge

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/Connexion.jsx:42` |

**Preuve**

```text
className={erreur ? "champ invalide" : "champ"}
src/styles/app.css:123-124 : .champ.invalide { border-color: #e63946; }
Aucun message texte, aria-invalid ni role="alert" ; autre occurrence : src/components/Connexion.jsx:49.
```

**Remédiation** : Afficher {erreur && <p id="erreur-connexion" role="alert">E-mail ou mot de passe incorrect.</p>}, ajouter aria-invalid={erreur} et aria-describedby={erreur ? "erreur-connexion" : undefined} aux champs, et remettre erreur à false à chaque envoi.

**Références** : WCAG 2.2 — 3.3.1 Identification des erreurs (A), WCAG 2.2 — 1.4.1 Utilisation de la couleur (A), WCAG 2.2 — 4.1.3 Messages d'état (AA), RGAA 4.1 — 11.10, RGAA 4.1 — 3.1, RGAA 4.1 — 7.5

<a id="a11y-005"></a>

#### 🟠 A11Y-005 : Boutons à icône seule sans nom accessible (favoris, retour en haut)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/BoutonIcone.jsx:3` |

**Preuve**

```text
<button type="button" className="bouton-icone" onClick={onClick}>
      <i className={"fa " + icone}></i>
Utilisé dans src/components/ListeEvenements.jsx:35 (favori) et src/App.jsx:58 (remonter). L'état favori n'est rendu que par l'icône.
```

**Remédiation** : Accepter des props libelle et presse : <button type="button" aria-label={libelle} aria-pressed={presse}><i className={"fa " + icone} aria-hidden="true"></i></button>, avec libelle={"Favori : " + evenement.titre} et presse={favoris.includes(evenement.id)} pour le favori, libelle="Retour en haut de page" pour l'autre.

**Références** : WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 11.9, RGAA 4.1 — 7.1

<a id="a11y-006"></a>

#### 🟠 A11Y-006 : Images sans attribut alt (affiches d'événements, logo, bandeau)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/ListeEvenements.jsx:29` |

**Preuve**

```text
<img src={evenement.affiche} className="affiche" />
Autres : src/App.jsx:26 (<img src="/img/logo.svg" className="logo" />), src/components/Bandeau.jsx:20.
```

**Remédiation** : Affiche : alt={"Affiche : " + evenement.titre}, ou alt="" si elle n'apporte rien de plus que le texte (si elle contient des informations, les reprendre en texte). Logo : alt avec le nom affiché sur le logo. Bandeau : alt="" (le texte est déjà dans .bandeau-texte).

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 1.1, RGAA 4.1 — 1.2

<a id="a11y-007"></a>

#### 🟠 A11Y-007 : Indicateur de focus supprimé sur tous les éléments

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/styles/app.css:14` |

**Preuve**

```text
*:focus {
  outline: none !important;
  box-shadow: none !important;
}
```

**Remédiation** : Supprimer cette règle et définir un focus visible : :focus-visible { outline: 3px solid var(--bleu); outline-offset: 2px; } et .entete :focus-visible { outline-color: var(--jaune); }.

**Références** : WCAG 2.2 — 2.4.7 Visibilité du focus (AA), RGAA 4.1 — 10.7

<a id="a11y-008"></a>

#### 🟡 A11Y-008 : Contraste insuffisant : date, lieu et texte du pied de page

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/styles/app.css:90` |

**Preuve**

```text
color: #9aa5b1; (.date, .lieu, 0.85rem, sur .carte-evenement background #fff) : contrast.py 2.50:1
src/styles/app.css:130 : color: #b0b8c1; sur background: #f4f6f8 (.pied) : contrast.py 1.85:1
Seuil requis : 4.5:1.
```

**Remédiation** : Foncer les textes, par exemple color: #5a6572 pour .date, .lieu et .pied, puis revérifier avec scripts/contrast.py.

**Références** : WCAG 2.2 — 1.4.3 Contraste minimum (AA), RGAA 4.1 — 3.2

<a id="a11y-009"></a>

#### 🟡 A11Y-009 : Bandeau défilant et boutons animés en boucle sans moyen de pause

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/components/Bandeau.jsx:13` |

**Preuve**

```text
const minuteur = setInterval(() => setCourant((c) => (c + 1) % IMAGES.length), 3000);
Autre : src/styles/app.css:115 (animation: pulsation 1.5s infinite;). Aucun bouton pause ni prefers-reduced-motion.
```

**Remédiation** : Ajouter un bouton Pause/Lecture au bandeau et ne pas démarrer le défilement si window.matchMedia("(prefers-reduced-motion: reduce)").matches. Supprimer l'animation pulsation ou la limiter à moins de 5 s.

**Références** : WCAG 2.2 — 2.2.2 Mettre en pause, arrêter, masquer (A), RGAA 4.1 — 13.8

<a id="a11y-010"></a>

#### 🟡 A11Y-010 : Graphique de fréquentation sans alternative textuelle

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/components/Graphique.jsx:41` |

**Preuve**

```text
<Bar data={donnees} />
Rendu dans un canvas, sans aria-label, contenu de repli ni tableau des valeurs.
```

**Remédiation** : Ajouter aria-label="Participants par catégorie" au composant Bar (role="img") et un tableau (<table> avec <caption> et <th scope="col">) reprenant la catégorie et le nombre de participants de chaque entrée de stats.

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 1.1, RGAA 4.1 — 1.6

<a id="a11y-012"></a>

#### 🟡 A11Y-012 : Élément &lt;html> sans attribut lang

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:2` |

**Preuve**

```text
<html>
```

**Remédiation** : <html lang="fr">

**Références** : WCAG 2.2 — 3.1.1 Langue de la page (A), RGAA 4.1 — 8.3

<a id="a11y-013"></a>

#### 🟡 A11Y-013 : Hiérarchie des titres incorrecte : saut de h1 à h3, vues sans h1

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/components/ListeEvenements.jsx:31` |

**Preuve**

```text
<h3>{evenement.titre}</h3> suit <h1>Agenda des associations</h1> (src/App.jsx:42) sans h2.
Vues sans h1 : src/components/Graphique.jsx:33 et src/components/Administration.jsx:17 commencent par <h2>.
```

**Remédiation** : Passer les titres d'événements en <h2>, et les titres des vues Statistiques et Administration en <h1>.

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 2.4.6 En-têtes et étiquettes (AA), RGAA 4.1 — 9.1

<a id="a11y-011"></a>

#### 🟡 A11Y-011 : Barres du graphique très peu contrastées sur le fond

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | possible | llm | `src/components/Graphique.jsx:26` |

**Preuve**

```text
backgroundColor: ["#e8f1fb", "#d6e6f5", "#c4dbef", "#b2d0e9", "#a0c5e3"],
contrast.py sur #ffffff (fond supposé) : #e8f1fb 1.14:1, #a0c5e3 1.81:1. Seuil requis : 3:1.
```

**Remédiation** : Utiliser des couleurs à au moins 3:1 sur le fond (par exemple #1d4e89) ou ajouter un borderColor foncé avec borderWidth: 1.

**Références** : WCAG 2.2 — 1.4.11 Contraste du contenu non textuel (AA), RGAA 4.1 — 3.3

<a id="a11y-014"></a>

#### 🔵 A11Y-014 : Boutons « Supprimer » identiques sans indication de l'inscription visée

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | possible | llm | `src/components/Administration.jsx:36` |

**Preuve**

```text
<button type="button" className="btn btn-sm btn-danger" onClick={() => supprimer(i.id)}>
                  <i className="fa-solid fa-trash" aria-hidden="true"></i> Supprimer
```

**Remédiation** : Ajouter aria-label={"Supprimer l'inscription de " + i.nom + " à " + i.evenement}. Le contexte de ligne du tableau peut suffire : amélioration à confirmer avec un lecteur d'écran.

**Références** : WCAG 2.2 — 2.4.6 En-têtes et étiquettes (AA), RGAA 4.1 — 11.9


### Green IT (12 findings)

> Mesuré : tailles de fichiers (green_inventory.json). Lu : src/, index.html, dist/index.html, vite.config.js, Dockerfile, package.json, workflow de déploiement. Limites : aucune mesure à l'exécution ; tailles npm du registre (paquet installé, pas le poids dans le bundle) ; API et en-têtes de l'hébergement (cache, compression) non visibles, donc non évalués. La source map de dist/ n'est pas comptée comme finding : elle n'est en principe téléchargée qu'avec les outils de développement.

<a id="green-001"></a>

#### 🟠 GREEN-001 : Trois bandeaux PNG de 3,1 à 3,9 Mo chargés sur toutes les vues (environ 11 Mo)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | scan.sh | `public/img/bandeau-2.png` |

**Preuve**

```text
scan.sh : public/img/bandeau-2.png 3929 Ko, bandeau-3.png 3897 Ko, bandeau-1.png 3191 Ko (copies de même taille dans dist/img/). src/components/Bandeau.jsx : <img key={image.src} src={image.src} className={i === courant ? "visible" : "cachee"} /> : les trois images sont dans le DOM, les non visibles seulement en opacity: 0. <Bandeau /> est rendu hors condition de vue dans src/App.jsx:37.
```

**Remédiation** : Convertir en WebP ou AVIF, redimensionner à la taille affichée (hauteur 360 px) avec srcset, viser moins de 200 Ko par image. Ne charger que l'image courante, puis la suivante.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — images, https://web.dev/articles/serve-images-webp

<a id="green-002"></a>

#### 🟠 GREEN-002 : Requête /evenements relancée en boucle : useEffect sans tableau de dépendances

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/ListeEvenements.jsx:11` |

**Preuve**

```text
useEffect(() => {
    api.get("/evenements").then((reponse) => setEvenements(reponse.data));
  });
Sans dépendances, l'effet s'exécute après chaque rendu ; setEvenements reçoit un nouveau tableau, ce qui provoque un nouveau rendu puis une nouvelle requête.
```

**Remédiation** : Ajouter un tableau de dépendances vide : useEffect(() => { ... }, []);

**Références** : RGESN (référentiel général d'écoconception de services numériques) — requêtes et cache, https://react.dev/reference/react/useEffect

**Correctif proposé** : Ne charge les événements qu'une fois au montage · [diff](fixes/GREEN-002.diff) · ⚪ non vérifié (à relire)

<a id="green-003"></a>

#### 🟠 GREEN-003 : Statistiques interrogées toutes les 5 secondes, même onglet masqué

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/Graphique.jsx:16` |

**Preuve**

```text
const minuteur = setInterval(charger, RAFRAICHISSEMENT_MS);
src/config.js:8 : export const RAFRAICHISSEMENT_MS = 5000;
Aucun test de visibilité de l'onglet. Le minuteur n'est arrêté qu'au démontage ou au changement de période.
```

**Remédiation** : Charger à l'ouverture et au changement de période, avec un bouton d'actualisation. Si un rafraîchissement est nécessaire, l'espacer de plusieurs minutes et le suspendre via visibilitychange.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — requêtes, https://developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API

**Correctif proposé** : Espace le rafraîchissement des statistiques à 5 minutes et le suspend onglet masqué · [diff](fixes/GREEN-003.diff) · ⚪ non vérifié (à relire)

<a id="green-004"></a>

#### 🟡 GREEN-004 : Trois scripts tiers de suivi chargés en bloquant dans &lt;head> sur chaque page

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:8` |

**Preuve**

```text
<script src="https://www.googletagmanager.com/gtag/js?id=G-4KD82LQZ1M"></script>
<script src="https://static.hotjar.example/c/hotjar-3812044.js?sv=6"></script>
<script src="https://connect.facebook.net/fr_FR/fbevents.js"></script>
Mêmes lignes dans dist/index.html. Ni async ni defer ; aucun appel à ces outils vu dans les fichiers de src/. Poids non mesuré.
```

**Remédiation** : Supprimer les traceurs non utilisés. Garder au plus une mesure d'audience, chargée en async après consentement.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — services tiers, https://web.dev/articles/efficiently-load-third-party-javascript

<a id="green-005"></a>

#### 🟡 GREEN-005 : Dépendances lourdes importées en entier pour un petit usage (jQuery, Moment et ses locales, lodash)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | scan.sh | `src/App.jsx:2` |

**Preuve**

```text
import $ from "jquery"; : seul usage, $("html, body").animate({ scrollTop: 0 }, 600);
src/main.jsx:6 : import "moment/min/locales"; (toutes les locales) ; seul formatage de date : src/components/ListeEvenements.jsx:32.
src/components/ListeEvenements.jsx:2 : import _ from "lodash"; pour 3 fonctions (orderBy, filter, xor).
scan.sh, tailles npm du registre (paquet installé, pas le bundle) : moment 4111 Ko, lodash 1373 Ko, jquery 1287 Ko. Bundle JS unique dist/assets/index-B_TXm7Th.js : 949 Ko.
```

**Remédiation** : Remplacer $.animate par window.scrollTo({ top: 0, behavior: "smooth" }), Moment par Intl.DateTimeFormat("fr-FR"), lodash par filter/sort natifs. Retirer ensuite ces paquets.

**Références** : creedengo GCI9 — No import all from library

<a id="green-006"></a>

#### 🟡 GREEN-006 : Bootstrap (CSS complet et JS) et Font Awesome complet embarqués pour quelques classes et icônes

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | scan.sh | `src/main.jsx:3` |

**Preuve**

```text
import "bootstrap/dist/css/bootstrap.css";
import "bootstrap";
import "@fortawesome/fontawesome-free/css/all.css";
Classes Bootstrap vues dans src/ : container, table, btn, btn-sm, btn-danger ; aucun composant JS Bootstrap utilisé. Icônes vues : chevron-down, trash, heart (solid et regular), arrow-up. scan.sh : dist/assets/index-DgmLivYl.css 335 Ko ; dist/assets/ contient aussi les polices brands et v4compatibility.
```

**Remédiation** : Retirer import "bootstrap", n'importer que les feuilles Sass utiles (ou purger le CSS), remplacer all.css par quelques icônes SVG en ligne.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — ressources CSS et polices

<a id="green-007"></a>

#### 🟡 GREEN-007 : Chart.js enregistré en entier et chargé dès l'accueil alors qu'il ne sert qu'à l'onglet Statistiques

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/components/Graphique.jsx:7` |

**Preuve**

```text
Chart.register(...registerables);
Seul un graphique <Bar> est utilisé. src/App.jsx:7 : import Graphique from "./components/Graphique"; (import statique, un seul bundle JS de 949 Ko). Taille npm de chart.js : 4807 Ko (paquet installé, pas le bundle).
```

**Remédiation** : Enregistrer seulement BarController, BarElement, CategoryScale, LinearScale, Tooltip et Legend, et charger Graphique (ainsi qu'Administration) avec React.lazy.

**Références** : creedengo GCI9 — No import all from library, RGESN (référentiel général d'écoconception de services numériques) — chargement à la demande

<a id="green-009"></a>

#### 🟡 GREEN-009 : Affiches des événements chargées sans lazy loading

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/components/ListeEvenements.jsx:29` |

**Preuve**

```text
<img src={evenement.affiche} className="affiche" />
Affichées à 160 px de large sous un bandeau de 360 px ; ni loading="lazy" ni dimensions. Le poids des fichiers servis par l'API est inconnu.
```

**Remédiation** : Ajouter loading="lazy", decoding="async", width et height, et demander à l'API des vignettes adaptées.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — images, https://web.dev/articles/browser-level-image-lazy-loading

<a id="green-008"></a>

#### 🟡 GREEN-008 : Listes des événements et des inscriptions chargées sans pagination

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | possible | llm | `src/components/ListeEvenements.jsx:12` |

**Preuve**

```text
api.get("/evenements").then((reponse) => setEvenements(reponse.data));
Le filtre par catégorie est fait côté client. Même motif dans src/components/Administration.jsx:8 : adminApi.get("/inscriptions"). L'API n'est pas dans le dépôt : volume et pagination serveur inconnus.
```

**Remédiation** : Ajouter des paramètres de pagination (page, limite) et le filtre categorie côté API.

**Références** : creedengo GCI13 — Prefer API collections with pagination

<a id="green-010"></a>

#### 🟡 GREEN-010 : Image Docker qui lance le serveur de développement Vite (ni build ni minification)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | possible | llm | `Dockerfile:8` |

**Preuve**

```text
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
Aussi : FROM node:latest et RUN npm install (devDependencies incluses). L'usage de cette image en production n'est pas établi : le workflow de déploiement envoie dist/ par FTP.
```

**Remédiation** : Construction multi-étapes : npm run build, puis servir dist/ avec un serveur statique léger (nginx alpine) avec compression et Cache-Control.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — hébergement

<a id="green-011"></a>

#### 🔵 GREEN-011 : Animation CSS infinie sur tous les boutons icônes

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `src/styles/app.css:115` |

**Preuve**

```text
animation: pulsation 1.5s infinite;
S'applique à .bouton-icone : un cœur par événement et le bouton de retour en haut. Pas de prefers-reduced-motion dans cette feuille.
```

**Remédiation** : Supprimer l'animation ou la limiter au survol, et respecter prefers-reduced-motion.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — animations

<a id="green-012"></a>

#### 🔵 GREEN-012 : Trois familles Google Fonts avec de nombreuses graisses demandées

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `index.html:7` |

**Preuve**

```text
family=Poppins:wght@100;200;300;400;500;600;700;800;900&family=Merriweather:wght@300;400;700;900&family=Caveat
Caveat ne sert qu'à .bandeau-texte (src/styles/app.css:69). Le navigateur ne télécharge en principe que les graisses utilisées : le gain porte surtout sur la feuille CSS bloquante et le nombre de familles.
```

**Remédiation** : Ne demander que les graisses utiles, supprimer Caveat, ou utiliser une pile de polices système.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — polices


## Couverture et méthode

| Outil | Statut | Version |
|---|---|---|
| trivy | ✅ ok | 0.76.2 |
| semgrep | ✅ ok | 1.186.0 |
| osv-scanner | ⚠️ no-manifest | 2.7.1 |
| osv-api | ✅ ok |  |
| a11y-inventory | ✅ ok |  |
| green-inventory | ✅ ok |  |

1. **Scanners déterministes** (`scripts/scan.sh`) : Trivy, Semgrep, OSV-Scanner, API OSV (package.json sans lockfile), inventaires a11y et green → [`raw/04-poseeeee-au-spa/`](../../raw/04-poseeeee-au-spa/).
2. **Sous-agents LLM** (`.claude/agents/`) : trient les sorties d'outils, éliminent les faux positifs, vérifient l'exploitabilité dans le code et complètent par une lecture ciblée → `results/04-poseeeee-au-spa/<axe>.json`.
3. **Validation et fusion** (`scripts/report.py`) : schéma (jsonschema), fichier et ligne cités vérifiés dans la cible, findings invalides écartés → ce rapport.

**Confiance** : `confirmed` = signalé par un outil et vérifié ; `likely` = très probable ; `possible` = à vérifier. Un finding issu uniquement de la lecture du code (`source: llm`) ne dépasse jamais `likely`.
Périmètre exclu : .git, node_modules, vendor, bower_components, test, tests, __tests__, spec, e2e, cypress, coverage, .venv, venv, __pycache__, devDependencies (sauf justification).
