# Rapport d'audit : `projets/04-poseeeee-au-spa`

| | |
|---|---|
| Cible | `projets/04-poseeeee-au-spa` (git@github.com:Estebanmrq/hackaton-onepoint-AI.git @ f8e792a) |
| Scan | 2026-12-04T12:57:06Z |
| Rapport généré | 2026-12-04T12:58:29Z |
| Findings retenus | **44** |

## Résumé exécutif

**Risque global critique** : tel que le dépôt le décrit, un tiers pourrait prendre la main sur le déploiement ou utiliser un accès administrateur livré à tous les visiteurs (44 findings : 3 critical, 11 high, 21 medium, 9 low).

- **Priorité 1** : révoquer le jeton administrateur et le retirer du site publié (`SEC-002`), car il donne accès aux données personnelles des inscrits.
- **Priorité 2** : empêcher qu'une contribution externe s'exécute avec les secrets du dépôt (`SEC-001`), puis changer le mot de passe FTP et chiffrer les échanges (`SEC-005`, `SEC-004`).
- **Priorité 3** : rendre la navigation utilisable au clavier (`A11Y-001`), ce qui est aujourd'hui impossible.
- **Sécurité** : 15 findings (2 critical, 3 high, 7 medium, 3 low).
- **Accessibilité** : 14 findings (1 critical, 5 high, 7 medium, 1 low), notamment sur les formulaires, les boutons et les images.
- **Green IT** : 15 findings (3 high, 7 medium, 5 low), dont environ 11 Mo d'images en tête de page (`GREEN-002`) et des requêtes relancées en boucle (`GREEN-001`).

**Limites** : analyse statique (site non lancé), serveur d'API et hébergement absents du dépôt, OSV-Scanner sans objet faute de manifeste verrouillé (dépendances indirectes non auditées) ; aucun finding rejeté.

## Compteurs par axe et par gravité

| Axe | 🔴 critical | 🟠 high | 🟡 medium | 🔵 low | ⚪ info | Total |
|---|---:|---:|---:|---:|---:|---:|
| Sécurité | 2 | 3 | 7 | 3 | 0 | **15** |
| Accessibilité | 1 | 5 | 7 | 1 | 0 | **14** |
| Green IT | 0 | 3 | 7 | 5 | 0 | **15** |
| **Total** | **3** | **11** | **21** | **9** | **0** | **44** |

Échelle du sujet : 🔴 critical = **critique** · 🟠 high et 🟡 medium = **majeure** · 🔵 low et ⚪ info = **mineure**.

## Top 10 (tous axes confondus)

| # | Gravité | Axe | ID | Problème | Emplacement | Source | Confiance |
|---:|---|---|---|---|---|---|---|
| 1 | 🔴 critical | Sécurité | [SEC-001](#sec-001) | pull_request_target exécute le code d'une PR avec les secrets du dépôt | `.github/workflows/deploy.yml:15` | semgrep | confirmed |
| 2 | 🔴 critical | Sécurité | [SEC-002](#sec-002) | Jeton JWT d'administration en dur, livré à tous les visiteurs | `src/config.js:4` | trivy | confirmed |
| 3 | 🔴 critical | Accessibilité | [A11Y-001](#a11y-001) | Navigation principale inutilisable au clavier : onglets en div cliquables | `src/App.jsx:28` | llm | likely |
| 4 | 🟠 high | Green IT | [GREEN-002](#green-002) | Bandeau : environ 11 Mo d'images PNG chargées en tête de page | `public/img/bandeau-2.png` | scan.sh | confirmed |
| 5 | 🟠 high | Sécurité | [SEC-003](#sec-003) | XSS : description d'événement injectée en HTML brut | `src/components/ListeEvenements.jsx:34` | llm | likely |
| 6 | 🟠 high | Sécurité | [SEC-004](#sec-004) | API appelée en HTTP : identifiants et jetons transmis en clair | `src/config.js:1` | llm | likely |
| 7 | 🟠 high | Sécurité | [SEC-005](#sec-005) | Déploiement en FTP non chiffré | `.github/workflows/deploy.yml:28` | llm | likely |
| 8 | 🟠 high | Accessibilité | [A11Y-002](#a11y-002) | Filtre par catégorie inutilisable au clavier et sans rôle ni état | `src/components/FiltreCategorie.jsx:14` | llm | likely |
| 9 | 🟠 high | Accessibilité | [A11Y-003](#a11y-003) | Champs du formulaire de connexion sans étiquette (placeholder seul) | `src/components/Connexion.jsx:37` | llm | likely |
| 10 | 🟠 high | Accessibilité | [A11Y-004](#a11y-004) | Échec de connexion signalé uniquement par la couleur de bordure | `src/components/Connexion.jsx:42` | llm | likely |

## Détail par axe

### Sécurité (15 findings)

> Outils : Trivy (secrets ; aucune vulnérabilité de dépendance faute de lockfile), Semgrep (ok, analyse partielle des lignes 25 et 27 de deploy.yml, relues à la main), API OSV sur les versions exactes du package.json (axios, lodash, moment). OSV-Scanner sans objet (pas de lockfile) : les dépendances transitives ne sont pas auditées. Les devDependencies (vite, @vitejs/plugin-react) n'ont pas été interrogées, alors que le Dockerfile lance le serveur Vite. Code lu : src/ (hors CSS), workflow, Dockerfile, package.json, index.html, vite.config.js, README.md. dist/ est commité et publié : la présence du jeton y a été vérifiée, les doublons Trivy sur dist/ sont regroupés avec src/config.js. Le serveur d'API n'est pas dans le dépôt : les contrôles d'accès, CSRF, limitation du login et assainissement côté serveur ne sont pas vérifiables. En-têtes de sécurité (CSP) et configuration de l'hébergement non visibles. Le README indique « Projet pédagogique : ne pas déployer » ; les gravités supposent le déploiement décrit par la CI.

<a id="sec-001"></a>

#### 🔴 SEC-001 : pull_request_target exécute le code d'une PR avec les secrets du dépôt

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | confirmed | semgrep | `.github/workflows/deploy.yml:15` |

**Preuve**

```text
`pull_request_target:` (ligne 4) puis `ref: ${{ github.event.pull_request.head.sha }}` (ligne 15), suivi de `- run: npm install` et `- run: npm run build` (lignes 21-22) et de l'étape d'envoi FTP avec les secrets (lignes 24-29). Une PR externe peut exécuter du code via un script npm ou vite.config.js, puis voler les secrets ou publier son contenu sur l'hébergement (l'envoi n'est pas conditionné à push). Aucun bloc `permissions`. Le dépôt cible étant un sous-dossier du dépôt Git scanné, le workflow ne s'exécute que s'il est à la racine d'un dépôt.
```

**Remédiation** : Remplacer pull_request_target par pull_request pour la validation, sans secrets. Réserver l'étape d'envoi aux push sur main (`if: github.event_name == 'push'`), supprimer le `ref` vers la tête de la PR et déclarer `permissions: contents: read`.

**Références** : CWE-829, OWASP A08:2021

<a id="sec-002"></a>

#### 🔴 SEC-002 : Jeton JWT d'administration en dur, livré à tous les visiteurs

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | confirmed | trivy | `src/config.js:4` |

**Preuve**

```text
`export const ADMIN_TOKEN = "eyJh***";` utilisé par `headers: { Authorization: "Bearer " + ADMIN_TOKEN }` (src/api.js:19). Le contenu du jeton désigne un compte de service de rôle admin, sans expiration (pas de champ exp). Il est présent dans dist/assets/index-B_TXm7Th.js et son .map, commités et publiés. Il permet de lire et supprimer les inscriptions (noms, e-mails, téléphones ; src/components/Administration.jsx:8 et 12). Le seul contrôle visible est côté client : `utilisateur.role === "admin"` (src/App.jsx:30), valeur lue dans localStorage.
```

**Remédiation** : Révoquer le jeton et changer la clé de signature. Supprimer ADMIN_TOKEN du front et de dist/ : l'API doit autoriser les routes /admin à partir du jeton de session de l'utilisateur connecté, avec contrôle du rôle côté serveur et jetons à durée limitée. Purger l'historique Git.

**Références** : CWE-798, CWE-321, CWE-602, OWASP A07:2021, OWASP A01:2021

<a id="sec-003"></a>

#### 🟠 SEC-003 : XSS : description d'événement injectée en HTML brut

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/ListeEvenements.jsx:34` |

**Preuve**

```text
`<div className="description" dangerouslySetInnerHTML={{ __html: evenement.description }} />` avec `evenement` issu de `api.get("/evenements")`. Aucun assainissement côté client. Un script injecté pourrait lire le jeton de session dans localStorage. L'assainissement côté serveur n'est pas visible.
```

**Remédiation** : Afficher la description comme texte (`{evenement.description}`). Si du HTML est indispensable, l'assainir côté serveur avec une liste blanche de balises.

**Références** : CWE-79, OWASP A03:2021

<a id="sec-004"></a>

#### 🟠 SEC-004 : API appelée en HTTP : identifiants et jetons transmis en clair

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/config.js:1` |

**Preuve**

```text
`export const API_URL = "http://api.maison-assos.example/v1";` utilisée pour `api.post("/auth/connexion", { email, motDePasse })` (src/components/Connexion.jsx:12), l'en-tête Authorization et les routes /admin (src/api.js:8 et 18-19).
```

**Remédiation** : Servir l'API en HTTPS uniquement, utiliser `https://` dans API_URL, activer HSTS puis reconstruire dist/.

**Références** : CWE-319, OWASP A02:2021

<a id="sec-005"></a>

#### 🟠 SEC-005 : Déploiement en FTP non chiffré

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `.github/workflows/deploy.yml:28` |

**Preuve**

```text
`curl -T "$f" "ftp://ftp.maison-assos.example/www/${f#dist/}" --user "${{ secrets.FTP_USER }}:${{ secrets.FTP_PASSWORD }}" --ftp-create-dirs` : identifiants et fichiers circulent en clair.
```

**Remédiation** : Passer à SFTP ou FTPS avec TLS obligatoire (`--ssl-reqd`), passer les identifiants par des variables d'environnement et changer le mot de passe FTP.

**Références** : CWE-319, OWASP A02:2021

<a id="sec-008"></a>

#### 🟡 SEC-008 : Scripts tiers chargés sans contrôle d'intégrité ni CSP

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | semgrep | `index.html:9` |

**Preuve**

```text
`<script src="https://static.hotjar.example/c/hotjar-3812044.js?sv=6"></script>` ; de même gtag (ligne 8) et fbevents.js (ligne 10). Semgrep missing-integrity sur les lignes 9 et 10. Ces scripts ont accès à la page, aux formulaires de connexion et à localStorage. Aucune CSP en balise meta.
```

**Remédiation** : Retirer les traceurs non indispensables et ne charger les autres qu'après consentement. Définir une Content-Security-Policy restrictive et ajouter `integrity` et `crossorigin` aux ressources dont le contenu est figé.

**Références** : CWE-353, CWE-829, OWASP A08:2021

<a id="sec-009"></a>

#### 🟡 SEC-009 : axios 0.21.1 vulnérable (24 avis OSV)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:13` |

**Preuve**

```text
`"axios": "0.21.1"`, dépendance directe, version exacte, importée dans src/api.js:1 et incluse dans le front. 24 avis, sévérité maximale HIGH (dont CVE-2021-3749 ReDoS, CVE-2023-45857 fuite de jeton XSRF, CVE-2025-27152 fuite via URL absolue). Abaissé à medium : exécution dans le navigateur, les failles proxy et adaptateur Node ne s'appliquent pas, et aucune URL absolue contrôlée par l'utilisateur n'a été vue.
```

**Remédiation** : Mettre à jour vers axios 1.18.0 ou plus (ou 0.33.0 pour rester en 0.x), commiter un lockfile et reconstruire dist/.

**Références** : CVE-2021-3749, CVE-2023-45857, CVE-2025-27152, CVE-2026-44495, CVE-2026-42033, OWASP A06:2021

<a id="sec-010"></a>

#### 🟡 SEC-010 : moment 2.29.1 vulnérable (ReDoS, traversée de chemin)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:18` |

**Preuve**

```text
`"moment": "2.29.1"`, 2 avis HIGH. `moment(evenement.date)` (src/components/ListeEvenements.jsx:32) analyse une chaîne venant de l'API (CVE-2022-31129). Abaissé à medium : le ReDoS touche le navigateur du visiteur, et la locale est fixe (`moment.locale("fr")`), donc CVE-2022-24785 n'est pas atteignable.
```

**Remédiation** : Mettre à jour vers moment 2.29.4 ou plus.

**Références** : CVE-2022-31129, CVE-2022-24785, OWASP A06:2021

<a id="sec-012"></a>

#### 🟡 SEC-012 : lodash 4.17.20 vulnérable (4 avis OSV)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:17` |

**Preuve**

```text
`"lodash": "4.17.20"`, importé en entier dans src/components/ListeEvenements.jsx:2. Sévérité maximale HIGH. Abaissé à medium : seules `_.orderBy`, `_.filter` et `_.xor` sont appelées dans le code lu ; `_.template`, `_.unset`, `_.omit` ne le sont pas.
```

**Remédiation** : Mettre à jour vers lodash 4.18.0 ou plus.

**Références** : CVE-2021-23337, CVE-2026-4800, CVE-2025-13465, CVE-2020-28500, OWASP A06:2021

<a id="sec-006"></a>

#### 🟡 SEC-006 : Identifiants FTP écrits dans les journaux de la CI

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `.github/workflows/deploy.yml:26` |

**Preuve**

```text
`echo "Connexion FTP avec ${{ secrets.FTP_USER }} / ${{ secrets.FTP_PASSWORD }}"`. GitHub masque en principe la valeur exacte des secrets, mais ce masquage ne couvre pas les formes transformées ; combiné à SEC-001, l'exposition est aggravée.
```

**Remédiation** : Supprimer cette ligne `echo` et ne jamais afficher de secrets.

**Références** : CWE-532, OWASP A09:2021

<a id="sec-007"></a>

#### 🟡 SEC-007 : Réponses de l'API journalisées dans la console (jeton, données personnelles)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/api.js:13` |

**Preuve**

```text
`console.log("API", reponse.config.url, reponse.data);` dans l'intercepteur de `api` : la réponse de /auth/connexion contient `data.jeton` et `data.utilisateur` (src/components/Connexion.jsx:12-14).
```

**Remédiation** : Supprimer l'intercepteur de réponse qui journalise, ou le limiter au développement sans le corps des réponses.

**Références** : CWE-532, OWASP A09:2021

<a id="sec-011"></a>

#### 🟡 SEC-011 : Image Docker exécutant le serveur de développement Vite en root, exposé au réseau

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | semgrep | `Dockerfile:8` |

**Preuve**

```text
`CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]`, sans instruction `USER` (Semgrep missing-user). Aussi : `FROM node:latest` (ligne 1), `COPY . .` sans .dockerignore dans les fichiers suivis, `RUN npm install` sans lockfile ; `host: true` (vite.config.js:7). L'usage de cette image en production n'est pas établi.
```

**Remédiation** : Construire en plusieurs étapes (`npm ci` et `npm run build`), servir dist/ avec un serveur statique non root, épingler la version de l'image et ajouter un .dockerignore.

**Références** : CWE-250, CWE-489, OWASP A05:2021

<a id="sec-015"></a>

#### 🔵 SEC-015 : Actions GitHub référencées par des tags mutables

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | confirmed | semgrep | `.github/workflows/deploy.yml:13` |

**Preuve**

```text
`- uses: actions/checkout@v3` (ligne 13) et `- uses: actions/setup-node@v3` (ligne 17).
```

**Remédiation** : Épingler chaque action par le SHA complet du commit.

**Références** : CWE-1357, OWASP A08:2021

<a id="sec-013"></a>

#### 🔵 SEC-013 : Jeton de session conservé dans localStorage

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `src/components/Connexion.jsx:13` |

**Preuve**

```text
`localStorage.setItem("jeton", data.jeton);` : lisible par tout script de la page (voir SEC-003 et SEC-008).
```

**Remédiation** : Utiliser un cookie de session `HttpOnly; Secure; SameSite` posé par l'API, avec protection CSRF.

**Références** : CWE-922, OWASP A07:2021

<a id="sec-014"></a>

#### 🔵 SEC-014 : Source maps générées et publiées en production

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `vite.config.js:11` |

**Preuve**

```text
`sourcemap: true,` ; dist/assets/index-B_TXm7Th.js.map est commité et la CI envoie tous les fichiers de dist/ sur l'hébergement.
```

**Remédiation** : Passer `sourcemap: false` pour la production et retirer le fichier .map de l'hébergement.

**Références** : CWE-540, OWASP A05:2021


### Accessibilité (14 findings)

> 10/10 fichiers d'interface lus (index.html, src/main.jsx, src/App.jsx et les 7 composants de src/components/), plus src/styles/app.css. dist/ (build généré) exclu. Analyse statique : le site n'a pas été lancé ; le rendu de Bootstrap, du graphique canvas, des images et du HTML injecté dans les descriptions d'événements (dangerouslySetInnerHTML) n'est pas vérifié.

<a id="a11y-001"></a>

#### 🔴 A11Y-001 : Navigation principale inutilisable au clavier : onglets en div cliquables

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `src/App.jsx:28` |

**Preuve**

```text
<div className={vue === "agenda" ? "onglet actif" : "onglet"} onClick={() => setVue("agenda")}>Agenda</div>
Autres occurrences : src/App.jsx:29 (Statistiques), src/App.jsx:31 (Administration). Ni role, ni tabIndex, ni gestionnaire clavier ; l'onglet actif n'est signalé que par la classe CSS.
```

**Remédiation** : Utiliser des boutons et exposer la vue courante : <button type="button" className={vue === "agenda" ? "onglet actif" : "onglet"} aria-current={vue === "agenda" ? "page" : undefined} onClick={() => setVue("agenda")}>Agenda</button> (neutraliser en CSS le fond et la bordure natifs).

**Références** : WCAG 2.2 — 2.1.1 Clavier (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 7.1, RGAA 4.1 — 7.3

<a id="a11y-002"></a>

#### 🟠 A11Y-002 : Filtre par catégorie inutilisable au clavier et sans rôle ni état

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/FiltreCategorie.jsx:14` |

**Preuve**

```text
<div className="filtre-bouton" onClick={() => setOuvert(!ouvert)}>
Autres occurrences : src/components/FiltreCategorie.jsx:19 et :21 (<div className="filtre-option" onClick=...>). Ni tabIndex, ni role, ni aria-expanded.
```

**Remédiation** : Remplacer par un champ natif étiqueté : <label htmlFor="categorie">Catégorie</label><select id="categorie" value={valeur || ""} onChange={(e) => onChange(e.target.value || null)}><option value="">Toutes les catégories</option>{CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}</select>.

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
Autre occurrence : src/components/Connexion.jsx:44 (type="password", placeholder="Mot de passe"). Aucun label, aria-label ni aria-labelledby.
```

**Remédiation** : Ajouter des étiquettes (visuellement masquées si besoin) et l'autocomplétion : <label htmlFor="email" className="visually-hidden">E-mail</label><input id="email" type="email" autoComplete="username" ... /> puis <label htmlFor="motDePasse" className="visually-hidden">Mot de passe</label><input id="motDePasse" type="password" autoComplete="current-password" ... />.

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 3.3.2 Étiquettes ou instructions (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 11.1

<a id="a11y-004"></a>

#### 🟠 A11Y-004 : Échec de connexion signalé uniquement par la couleur de bordure

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/Connexion.jsx:42` |

**Preuve**

```text
className={erreur ? "champ invalide" : "champ"}
src/styles/app.css:123-124 : .champ.invalide { border-color: #e63946; }
Autre occurrence : src/components/Connexion.jsx:49. Aucun message d'erreur textuel n'est rendu.
```

**Remédiation** : Afficher un message annoncé : {erreur && <p id="erreur-connexion" role="alert">E-mail ou mot de passe incorrect.</p>} et ajouter sur les deux champs aria-invalid={erreur} aria-describedby={erreur ? "erreur-connexion" : undefined}.

**Références** : WCAG 2.2 — 3.3.1 Identification des erreurs (A), WCAG 2.2 — 1.4.1 Utilisation de la couleur (A), RGAA 4.1 — 11.10, RGAA 4.1 — 3.1

<a id="a11y-005"></a>

#### 🟠 A11Y-005 : Boutons à icône seule sans nom accessible (favori, retour en haut)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/BoutonIcone.jsx:3` |

**Preuve**

```text
<button type="button" className="bouton-icone" onClick={onClick}>
      <i className={"fa " + icone}></i>
Utilisations : src/components/ListeEvenements.jsx:35 (favori, état indiqué seulement par l'icône pleine ou vide), src/App.jsx:58 (retour en haut).
```

**Remédiation** : Faire passer un libellé au composant : <button type="button" className="bouton-icone" aria-label={libelle} aria-pressed={actif} onClick={onClick}><i className={"fa " + icone} aria-hidden="true"></i></button>. Favori : libelle={"Favori : " + evenement.titre} actif={favoris.includes(evenement.id)} ; pied de page : libelle="Retour en haut de page" (sans actif).

**Références** : WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 11.9, RGAA 4.1 — 7.1

<a id="a11y-006"></a>

#### 🟠 A11Y-006 : Images sans attribut alt (affiches d'événements, logo, bandeau)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/ListeEvenements.jsx:29` |

**Preuve**

```text
<img src={evenement.affiche} className="affiche" />
Autres occurrences : src/App.jsx:26 (<img src="/img/logo.svg" className="logo" />), src/components/Bandeau.jsx:20 (3 images, dont les masquées par opacity: 0 qui restent exposées au lecteur d'écran).
```

**Remédiation** : Affiche : alt={"Affiche : " + evenement.titre} (ou alt="" si elle n'apporte rien de plus que le texte de la carte). Logo : alt avec le nom affiché sur le logo, par exemple alt="Agenda des assos". Bandeau : <img ... alt={i === courant ? image.texte : ""} aria-hidden={i !== courant} />, ou alt="" partout puisque le texte est déjà dans .bandeau-texte.

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 1.1

<a id="a11y-007"></a>

#### 🟡 A11Y-007 : Indicateur de focus supprimé sur tous les éléments

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/styles/app.css:14` |

**Preuve**

```text
*:focus {
  outline: none !important;
  box-shadow: none !important;
}
```

**Remédiation** : Supprimer cette règle et définir un focus visible : :focus-visible { outline: 3px solid var(--bleu); outline-offset: 2px; } .entete :focus-visible { outline-color: var(--jaune); }

**Références** : WCAG 2.2 — 2.4.7 Visibilité du focus (AA), RGAA 4.1 — 10.7

<a id="a11y-008"></a>

#### 🟡 A11Y-008 : Bandeau défilant et animation en boucle sans moyen de les arrêter

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/components/Bandeau.jsx:13` |

**Preuve**

```text
const minuteur = setInterval(() => setCourant((c) => (c + 1) % IMAGES.length), 3000);
Autre occurrence : src/styles/app.css:115 (animation: pulsation 1.5s infinite; sur .bouton-icone). Aucun bouton pause, aucune règle prefers-reduced-motion dans app.css.
```

**Remédiation** : Ajouter un bouton "Mettre en pause le défilement" qui coupe l'intervalle (ou supprimer le défilement automatique), retirer l'animation pulsation, et à défaut : @media (prefers-reduced-motion: reduce) { .bouton-icone { animation: none; } .bandeau img { transition: none; } } sans démarrer le minuteur dans ce cas.

**Références** : WCAG 2.2 — 2.2.2 Mettre en pause, arrêter, masquer (A), RGAA 4.1 — 13.8

<a id="a11y-009"></a>

#### 🟡 A11Y-009 : Langue de la page non déclarée sur la balise html

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:2` |

**Preuve**

```text
<html>
```

**Remédiation** : <html lang="fr">

**Références** : WCAG 2.2 — 3.1.1 Langue de la page (A), RGAA 4.1 — 8.3

<a id="a11y-010"></a>

#### 🟡 A11Y-010 : Contraste insuffisant : dates et lieux des événements, texte du pied de page

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/styles/app.css:90` |

**Preuve**

```text
.date,
.lieu {
  color: #9aa5b1;
} sur .carte-evenement { background: #fff; } : contrast.py = 2.50:1 (seuil 4.5:1).
Autre occurrence : src/styles/app.css:129-130 (.pied, #b0b8c1 sur #f4f6f8 : 1.85:1).
```

**Remédiation** : Assombrir les textes, par exemple color: #55606d pour .date, .lieu et .pied, puis revérifier avec scripts/contrast.py. Vérifier aussi la couleur du lien du pied de page (style Bootstrap) sur #f4f6f8.

**Références** : WCAG 2.2 — 1.4.3 Contraste minimum (AA), RGAA 4.1 — 3.2

<a id="a11y-011"></a>

#### 🟡 A11Y-011 : Graphique de fréquentation sans alternative textuelle

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/components/Graphique.jsx:41` |

**Preuve**

```text
<Bar data={donnees} />
Aucun aria-label, contenu de repli ni tableau de données : les valeurs ne sont disponibles que dans le canvas.
```

**Remédiation** : Nommer le graphique (<Bar data={donnees} aria-label="Participants par catégorie, détail dans le tableau suivant" />) et ajouter un tableau : <table><caption>Participants par catégorie</caption><thead><tr><th scope="col">Catégorie</th><th scope="col">Participants</th></tr></thead><tbody>{stats.map((s) => <tr key={s.categorie}><th scope="row">{s.categorie}</th><td>{s.participants}</td></tr>)}</tbody></table>.

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 1.1, RGAA 4.1 — 1.6

<a id="a11y-013"></a>

#### 🟡 A11Y-013 : Hiérarchie des titres incohérente : niveau sauté et vues sans h1

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/App.jsx:42` |

**Preuve**

```text
<h1>Agenda des associations</h1> puis src/components/ListeEvenements.jsx:31 <h3>{evenement.titre}</h3> (h2 sauté).
Vues sans h1 : src/components/Graphique.jsx:33 (<h2>Fréquentation par catégorie</h2>), src/components/Administration.jsx:17 (<h2>Inscriptions aux événements</h2>).
```

**Remédiation** : Passer les titres d'événements en <h2>, et les titres des vues Statistiques et Administration en <h1>.

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 2.4.6 En-têtes et étiquettes (AA), RGAA 4.1 — 9.1

<a id="a11y-012"></a>

#### 🟡 A11Y-012 : Barres du graphique en bleus très pâles, peu distinguables du fond

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | possible | llm | `src/components/Graphique.jsx:26` |

**Preuve**

```text
backgroundColor: ["#e8f1fb", "#d6e6f5", "#c4dbef", "#b2d0e9", "#a0c5e3"],
contrast.py sur fond blanc (fond par défaut supposé) : #e8f1fb = 1.14:1, #a0c5e3 = 1.81:1 (seuil non textuel 3:1).
```

**Remédiation** : Utiliser une couleur d'au moins 3:1 sur le fond, par exemple backgroundColor: "#1d4e89" (les catégories sont déjà identifiées par les libellés de l'axe).

**Références** : WCAG 2.2 — 1.4.11 Contraste du contenu non textuel (AA), RGAA 4.1 — 3.3

<a id="a11y-014"></a>

#### 🔵 A11Y-014 : Texte blanc posé sur les images du bandeau sans fond de garantie

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | possible | llm | `src/styles/app.css:68` |

**Preuve**

```text
.bandeau-texte {
  position: absolute;
  bottom: 1rem;
  left: 2rem;
  color: #fff;
Aucun fond ni voile défini ; le contraste dépend des images /img/bandeau-*.png.
```

**Remédiation** : Ajouter un fond opaque ou semi-opaque : .bandeau-texte { background: rgba(0, 0, 0, 0.7); padding: 0.25rem 0.75rem; }

**Références** : WCAG 2.2 — 1.4.3 Contraste minimum (AA), RGAA 4.1 — 3.2


### Green IT (15 findings)

> Lecture des sources (src/, index.html, configuration) et inventaire scan.sh. Aucune mesure à l'exécution. Tailles de paquets issues du registre npm (taille installée, pas le poids dans le bundle) ; la contribution de chaque lib au bundle n'est pas mesurée. API et configuration d'hébergement (cache, compression) absentes du dépôt, donc non évaluées. dist/ contient des copies des images de public/.

<a id="green-002"></a>

#### 🟠 GREEN-002 : Bandeau : environ 11 Mo d'images PNG chargées en tête de page

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | scan.sh | `public/img/bandeau-2.png` |

**Preuve**

```text
scan.sh : bandeau-1.png 3191 Ko, bandeau-2.png 3929 Ko, bandeau-3.png 3897 Ko (mêmes tailles dans dist/img/).
src/components/Bandeau.jsx:20 : <img key={image.src} src={image.src} className={i === courant ? "visible" : "cachee"} />
Les trois images sont dans le DOM (masquées par opacity) et le bandeau est affiché quel que soit l'onglet.
```

**Remédiation** : Convertir en WebP/AVIF à des dimensions adaptées à l'affichage (hauteur 360 px), viser moins de 200 Ko par image, fournir srcset, et ne charger les images 2 et 3 qu'au moment de leur affichage (ou garder une seule image fixe).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — images, https://web.dev/articles/serve-images-webp

<a id="green-001"></a>

#### 🟠 GREEN-001 : Requête /evenements relancée en boucle : useEffect sans tableau de dépendances

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/ListeEvenements.jsx:11` |

**Preuve**

```text
useEffect(() => {
    api.get("/evenements").then((reponse) => setEvenements(reponse.data));
  });
Chaque réponse remplace le state par un nouveau tableau, ce qui provoque un rendu puis une nouvelle requête.
```

**Remédiation** : Ajouter un tableau de dépendances vide : useEffect(() => { ... }, []); le filtre par catégorie est déjà appliqué côté client.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — requêtes

<a id="green-003"></a>

#### 🟠 GREEN-003 : Statistiques rafraîchies toutes les 5 s, même onglet masqué

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/Graphique.jsx:16` |

**Preuve**

```text
const minuteur = setInterval(charger, RAFRAICHISSEMENT_MS);
src/config.js:8 : export const RAFRAICHISSEMENT_MS = 5000;
Aucune gestion de visibilitychange ; les périodes affichées vont de 7 jours à 12 mois.
```

**Remédiation** : Charger à l'ouverture et au changement de période, avec un bouton d'actualisation. À défaut, passer à plusieurs minutes et suspendre quand document.hidden est vrai.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — requêtes et rafraîchissement

<a id="green-004"></a>

#### 🟡 GREEN-004 : Trois scripts tiers de suivi, bloquants, chargés dans le &lt;head>

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:8` |

**Preuve**

```text
<script src="https://www.googletagmanager.com/gtag/js?id=G-4KD82LQZ1M"></script>
<script src="https://static.hotjar.example/c/hotjar-3812044.js?sv=6"></script>
<script src="https://connect.facebook.net/fr_FR/fbevents.js"></script>
Mêmes balises dans dist/index.html. Aucun appel à gtag, hj ou fbq dans src/.
```

**Remédiation** : Supprimer les traqueurs inutiles. Pour une mesure d'audience nécessaire, n'en garder qu'une, chargée avec async/defer après consentement.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — services tiers, https://web.dev/articles/efficiently-load-third-party-javascript

<a id="green-005"></a>

#### 🟡 GREEN-005 : Font Awesome complet importé pour quelques icônes

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | scan.sh | `src/main.jsx:5` |

**Preuve**

```text
import "@fortawesome/fontawesome-free/css/all.css";
Icônes relevées dans src/ : fa-chevron-down, fa-trash, fa-heart (solid et regular), fa-arrow-up.
Build : dist/assets/fa-solid-900-*.woff2 (156496 o), fa-brands-400-*.woff2 (117372 o), fa-regular-400-*.woff2 (25452 o), plus les TTF. Aucune icône de marque utilisée. Paquet npm : 17665 Ko.
```

**Remédiation** : Remplacer ces icônes par des SVG en ligne, ou à défaut n'importer que fontawesome.css, solid.css et regular.css.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — polices et icônes

<a id="green-006"></a>

#### 🟡 GREEN-006 : Bootstrap complet (CSS et JS) importé pour quelques classes

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | scan.sh | `src/main.jsx:3` |

**Preuve**

```text
import "bootstrap/dist/css/bootstrap.css";
import "bootstrap";
Classes Bootstrap relevées dans src/ : container, table, btn, btn-sm, btn-danger. Aucun attribut data-bs-* ni composant JS Bootstrap.
CSS du build (Bootstrap, Font Awesome et app.css) : dist/assets/index-DgmLivYl.css = 335 Ko. Paquet npm : 9433 Ko.
```

**Remédiation** : Supprimer import "bootstrap" et n'importer que les partiels CSS nécessaires (ou purger le CSS inutilisé, ou écrire ces quelques styles dans app.css).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — CSS et JavaScript inutilisés, creedengo GCI9 — No import all from library

<a id="green-007"></a>

#### 🟡 GREEN-007 : moment et toutes ses locales embarqués pour formater une date en français

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | scan.sh | `src/main.jsx:6` |

**Preuve**

```text
import "moment/min/locales";
src/components/ListeEvenements.jsx:32 : moment(evenement.date).format("dddd D MMMM YYYY [à] HH[h]mm")
src/App.jsx:12 : moment.locale("fr");
Paquet npm : 4111 Ko.
```

**Remédiation** : Utiliser Intl.DateTimeFormat('fr-FR', ...) et retirer moment.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — dépendances, creedengo GCI9 — No import all from library

<a id="green-008"></a>

#### 🟡 GREEN-008 : lodash et jQuery entiers embarqués pour des fonctions natives

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | scan.sh | `src/components/ListeEvenements.jsx:2` |

**Preuve**

```text
import _ from "lodash";  (seuls _.orderBy, _.filter, _.xor sont utilisés)
src/App.jsx:2 : import $ from "jquery";
src/App.jsx:20 : $("html, body").animate({ scrollTop: 0 }, 600);
Paquets npm : lodash 1373 Ko, jquery 1287 Ko. Bundle : dist/assets/index-B_TXm7Th.js = 949 Ko.
```

**Remédiation** : Utiliser filter, sort, includes natifs et window.scrollTo({ top: 0, behavior: 'smooth' }), puis retirer lodash et jquery.

**Références** : creedengo GCI9 — No import all from library, RGESN (référentiel général d'écoconception de services numériques) — dépendances

<a id="green-009"></a>

#### 🟡 GREEN-009 : Bundle unique : graphiques et administration chargés pour tous les visiteurs

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | scan.sh | `src/App.jsx:7` |

**Preuve**

```text
import Graphique from "./components/Graphique";
import Connexion from "./components/Connexion";
import Administration from "./components/Administration";
src/components/Graphique.jsx:7 : Chart.register(...registerables);
dist/assets/index-B_TXm7Th.js = 949 Ko (seul fichier JS du build) ; vite.config.js : chunkSizeWarningLimit: 5000.
```

**Remédiation** : Charger Graphique et Administration avec React.lazy et Suspense, et n'enregistrer que les composants Chart.js nécessaires au graphique en barres.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — découpage du code, creedengo GCI9 — No import all from library, https://web.dev/learn/performance/code-split-javascript

<a id="green-010"></a>

#### 🟡 GREEN-010 : Listes d'événements et d'inscriptions chargées sans pagination

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | possible | llm | `src/components/ListeEvenements.jsx:12` |

**Preuve**

```text
api.get("/evenements").then((reponse) => setEvenements(reponse.data));
src/components/Administration.jsx:8 : adminApi.get("/inscriptions").then((r) => setInscrits(r.data));
Tout le résultat est rendu ; le code de l'API n'est pas dans le dépôt.
```

**Remédiation** : Paginer les deux routes (page/limit) et filtrer par catégorie et date côté serveur.

**Références** : creedengo GCI13 — Prefer API collections with pagination

<a id="green-011"></a>

#### 🔵 GREEN-011 : Trois familles Google Fonts avec de nombreuses graisses

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `index.html:7` |

**Preuve**

```text
family=Poppins:wght@100;200;300;400;500;600;700;800;900&family=Merriweather:wght@300;400;700;900&family=Caveat
```

**Remédiation** : Ne demander que les graisses utilisées, ou utiliser une pile de polices système ; héberger localement les fichiers sous-ensemblés conservés.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — polices, https://web.dev/learn/performance/optimize-web-fonts

<a id="green-012"></a>

#### 🔵 GREEN-012 : Affiches des événements sans lazy loading

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `src/components/ListeEvenements.jsx:29` |

**Preuve**

```text
<img src={evenement.affiche} className="affiche" />
```

**Remédiation** : Ajouter loading="lazy", decoding="async", width et height, et servir des vignettes adaptées à la largeur de 160 px.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — images, https://web.dev/articles/browser-level-image-lazy-loading

<a id="green-013"></a>

#### 🔵 GREEN-013 : Animations permanentes : carrousel toutes les 3 s et boutons qui pulsent sans fin

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `src/styles/app.css:115` |

**Preuve**

```text
animation: pulsation 1.5s infinite;
src/components/Bandeau.jsx:13 : const minuteur = setInterval(() => setCourant((c) => (c + 1) % IMAGES.length), 3000);
Aucune règle prefers-reduced-motion dans app.css.
```

**Remédiation** : Supprimer la pulsation (ou la limiter au survol) et rendre le carrousel manuel, au minimum arrêté avec prefers-reduced-motion.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — animations

<a id="green-014"></a>

#### 🔵 GREEN-014 : Source map de 3,8 Mo générée et publiée avec le site

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `vite.config.js:10` |

**Preuve**

```text
sourcemap: true,
dist/assets/index-B_TXm7Th.js.map = 3961009 octets ; .github/workflows/deploy.yml envoie tous les fichiers de dist/. Elle n'est pas téléchargée par les visiteurs ordinaires : l'impact porte sur le transfert au déploiement et le stockage.
```

**Remédiation** : Passer build.sourcemap à false pour la production.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — poids des fichiers déployés

<a id="green-015"></a>

#### 🔵 GREEN-015 : Image Docker node:latest exécutant le serveur de développement

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | possible | llm | `Dockerfile:1` |

**Preuve**

```text
FROM node:latest
RUN npm install
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
```

**Remédiation** : Si l'image sert à l'hébergement : build multi-étapes (image node alpine à version fixe, npm ci, vite build) puis service statique de dist/ avec compression et cache.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — hébergement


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
