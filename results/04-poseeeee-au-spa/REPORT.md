# Rapport d'audit : `projets/04-poseeeee-au-spa`

| | |
|---|---|
| Cible | `projets/04-poseeeee-au-spa` (git@github.com:Estebanmrq/hackaton-onepoint-AI.git @ 56d14aa) |
| Scan | 2026-12-04T13:08:02Z |
| Rapport généré | 2026-12-04T13:09:45Z |
| Findings retenus | **40** |

## Résumé exécutif

**Risque global critique** : 40 points retenus, dont 3 critiques, 28 majeurs (12 high, 16 medium) et 9 mineurs (9 low).

**Trois actions prioritaires :**
1. Corriger la faille critique CI/CD (`pull_request_target` exécutant le code de la PR avec les secrets) et révoquer immédiatement le jeton JWT administrateur codé en dur côté client (SEC-001, SEC-002).
2. Remplacer la navigation et les contrôles en `<div>` cliquables par de vrais `<button>` ou `<nav>`/`<a>`, et ajouter l'attribut `lang` ainsi que des `<label>` sur les formulaires (A11Y-001, A11Y-002, A11Y-003).
3. Supprimer la boucle infinie de requêtes sur `/evenements` et compresser/convertir les bandeaux PNG de plus de 3 Mo chargés sur toutes les vues (GREEN-001, GREEN-002).

- **Sécurité** : 14 points (2 critical, 4 high, 4 medium, 4 low), dominés par une compromission possible du workflow GitHub Actions, un jeton admin exposé dans `src/config.js`, des secrets FTP affichés en clair dans les logs, une faille XSS et 3 dépendances npm vulnérables (`axios`, `lodash`, `moment`).
- **Accessibilité** : 13 points (1 critical, 5 high, 5 medium, 2 low), rendant la navigation principale, les filtres et le formulaire de connexion inutilisables au clavier ou au lecteur d'écran.
- **Green IT** : 13 points (3 high, 7 medium, 3 low), marqués par des bandeaux PNG très lourds, une boucle infinie d'appels API, un polling de 5 s et l'accumulation de bibliothèques lourdes (`@fortawesome/fontawesome-free`, `bootstrap`, `moment`, `lodash`, `jquery`, `chart.js`).
- **Limites** : analyse statique sans lancer l'application React/Vite (contrastes sur images de fond et accessibilité réelle du `<canvas>` non mesurables). Les scanners Trivy, Semgrep et OSV-Scanner étaient absents sur ce poste et ont été compensés par l'API OSV (`package.json` sans lockfile) et une revue manuelle complète. Aucun point n'a été rejeté à la validation.

## Compteurs par axe et par gravité

| Axe | 🔴 critical | 🟠 high | 🟡 medium | 🔵 low | ⚪ info | Total |
|---|---:|---:|---:|---:|---:|---:|
| Sécurité | 2 | 4 | 4 | 4 | 0 | **14** |
| Accessibilité | 1 | 5 | 5 | 2 | 0 | **13** |
| Green IT | 0 | 3 | 7 | 3 | 0 | **13** |
| **Total** | **3** | **12** | **16** | **9** | **0** | **40** |

Échelle du sujet : 🔴 critical = **critique** · 🟠 high et 🟡 medium = **majeure** · 🔵 low et ⚪ info = **mineure**.

## Top 10 (tous axes confondus)

| # | Gravité | Axe | ID | Problème | Emplacement | Source | Confiance |
|---:|---|---|---|---|---|---|---|
| 1 | 🔴 critical | Sécurité | [SEC-001](#sec-001) | Exécution de code non fiable avec secrets via pull_request_target et checkout du head de la PR | `.github/workflows/deploy.yml:4` | llm | likely |
| 2 | 🔴 critical | Sécurité | [SEC-002](#sec-002) | Jeton JWT administrateur codé en dur côté client | `src/config.js:4` | llm | likely |
| 3 | 🔴 critical | Accessibilité | [A11Y-001](#a11y-001) | Navigation principale et filtre implémentés avec des &lt;div> cliquables non focusables au clavier | `src/App.jsx:28` | llm | likely |
| 4 | 🟠 high | Sécurité | [SEC-006](#sec-006) | Dépendance vulnérable : axios@0.21.1 (24 vulnérabilités connues dont SSRF, fuite d'identifiants et ReDoS) | `package.json:13` | osv-api | confirmed |
| 5 | 🟠 high | Green IT | [GREEN-001](#green-001) | Images de bandeau PNG très lourdes (> 3 Mo) chargées sur toutes les vues | `public/img/bandeau-2.png` | scan.sh | confirmed |
| 6 | 🟠 high | Sécurité | [SEC-003](#sec-003) | Journalisation des secrets FTP et transfert en FTP non chiffré dans le workflow CI/CD | `.github/workflows/deploy.yml:26` | llm | likely |
| 7 | 🟠 high | Sécurité | [SEC-004](#sec-004) | XSS stocké potentiel via dangerouslySetInnerHTML sur la description d'événement | `src/components/ListeEvenements.jsx:34` | llm | likely |
| 8 | 🟠 high | Sécurité | [SEC-005](#sec-005) | Contrôle d'accès administrateur reposant uniquement sur localStorage côté client | `src/App.jsx:16` | llm | likely |
| 9 | 🟠 high | Accessibilité | [A11Y-002](#a11y-002) | Balise &lt;html> dépourvue d'attribut lang | `index.html:2` | llm | likely |
| 10 | 🟠 high | Accessibilité | [A11Y-003](#a11y-003) | Champs du formulaire de connexion sans étiquette accessible | `src/components/Connexion.jsx:37` | llm | likely |

## Détail par axe

### Sécurité (14 findings)

> Outils absents sur ce poste Windows : trivy, semgrep, osv-scanner (missing). Outil utilisé : osv-api (ok, sur package.json sans lockfile). Compensé par une revue manuelle complète de tous les fichiers hors dist/ et node_modules/ (.github/workflows/deploy.yml, Dockerfile, package.json, vite.config.js, index.html, src/config.js, src/api.js, src/App.jsx, src/main.jsx, src/components/*.jsx). Les devDependencies (@vitejs/plugin-react, vite) ont été écartées conformément au périmètre.

<a id="sec-001"></a>

#### 🔴 SEC-001 : Exécution de code non fiable avec secrets via pull_request_target et checkout du head de la PR

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `.github/workflows/deploy.yml:4` |

**Preuve**

```text
on:
  pull_request_target:
    branches: [main]
...
      - uses: actions/checkout@v3
        with:
          ref: ${{ github.event.pull_request.head.sha }}
...
      - run: npm install
      - run: npm run build
```

**Remédiation** : Remplacer `pull_request_target` par `pull_request` pour les builds de vérification sans secrets, ou ne jamais faire de checkout sur `github.event.pull_request.head.sha` ni exécuter `npm install`/`npm run build` dans un workflow `pull_request_target`.

**Références** : CWE-829, OWASP A08:2021

<a id="sec-002"></a>

#### 🔴 SEC-002 : Jeton JWT administrateur codé en dur côté client

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `src/config.js:4` |

**Preuve**

```text
export const ADMIN_TOKEN = "eyJh***"; (utilisé dans src/api.js:19 : headers: { Authorization: "Bearer " + ADMIN_TOKEN })
```

**Remédiation** : Supprimer `ADMIN_TOKEN` du code frontend, révoquer ce jeton côté serveur et authentifier les requêtes `/admin` uniquement via le jeton de session d'un utilisateur administrateur authentifié.

**Références** : CWE-798, CWE-312, OWASP A07:2021

<a id="sec-006"></a>

#### 🟠 SEC-006 : Dépendance vulnérable : axios@0.21.1 (24 vulnérabilités connues dont SSRF, fuite d'identifiants et ReDoS)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | osv-api | `package.json:13` |

**Preuve**

```text
"axios": "0.21.1" (pinned: true). Utilisé directement dans src/api.js pour toutes les requêtes API et adminApi. 24 vulnérabilités OSV (dont HIGH : CVE-2025-27152, CVE-2021-3749, CVE-2026-44495, CVE-2026-42035, CVE-2026-44486).
```

**Remédiation** : Mettre à jour `axios` vers la version `1.18.0` ou supérieure et générer un `package-lock.json`.

**Références** : CVE-2025-27152, CVE-2021-3749, CVE-2026-44495, CVE-2026-42035, GHSA-jr5f-v2jv-69x6

<a id="sec-003"></a>

#### 🟠 SEC-003 : Journalisation des secrets FTP et transfert en FTP non chiffré dans le workflow CI/CD

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `.github/workflows/deploy.yml:26` |

**Preuve**

```text
echo "Connexion FTP avec ${{ secrets.FTP_USER }} / ${{ secrets.FTP_PASSWORD }}"
          for f in $(find dist -type f); do
            curl -T "$f" "ftp://ftp.maison-assos.example/www/${f#dist/}" --user "${{ secrets.FTP_USER }}:${{ secrets.FTP_PASSWORD }}" --ftp-create-dirs
```

**Remédiation** : Supprimer l'instruction `echo` affichant les secrets et remplacer le transfert `ftp://` en clair par SFTP/SCP ou FTPS (TLS), en passant les identifiants via variables d'environnement ou clé SSH.

**Références** : CWE-532, CWE-319, OWASP A02:2021

<a id="sec-004"></a>

#### 🟠 SEC-004 : XSS stocké potentiel via dangerouslySetInnerHTML sur la description d'événement

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/ListeEvenements.jsx:34` |

**Preuve**

```text
<div className="description" dangerouslySetInnerHTML={{ __html: evenement.description }} />
```

**Remédiation** : Rendre `evenement.description` en texte brut JSX (`{evenement.description}`) ou assainir le HTML avec `DOMPurify.sanitize(evenement.description)` avant injection.

**Références** : CWE-79, OWASP A03:2021

<a id="sec-005"></a>

#### 🟠 SEC-005 : Contrôle d'accès administrateur reposant uniquement sur localStorage côté client

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/App.jsx:16` |

**Preuve**

```text
const [utilisateur, setUtilisateur] = useState(JSON.parse(localStorage.getItem("utilisateur") || "null"));
// lignes 30-32 :
{utilisateur && utilisateur.role === "admin" && (
  <div className={vue === "admin" ? "onglet actif" : "onglet"} onClick={() => setVue("admin")}>Administration</div>
)}
```

**Remédiation** : Ne pas se fier au rôle stocké dans `localStorage` pour autoriser l'accès à la vue d'administration ; vérifier les droits côté serveur via le jeton d'authentification de l'utilisateur et valider la session auprès d'un endpoint `/auth/me`.

**Références** : CWE-602, CWE-284, OWASP A01:2021

<a id="sec-007"></a>

#### 🟡 SEC-007 : Dépendance vulnérable : lodash@4.17.20 (injection de code/commande, prototype pollution, ReDoS)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:17` |

**Preuve**

```text
"lodash": "4.17.20" (pinned: true). Utilisé dans src/components/ListeEvenements.jsx (_.orderBy, _.filter, _.xor). Les fonctions critiques _.template/_.unset/_.omit/_.pullAt ne sont pas appelées dans src/ (gravité ajustée de HIGH à medium).
```

**Remédiation** : Mettre à jour `lodash` vers la version `4.18.0` (ou `4.17.23` minimum) ou remplacer par les méthodes natives Array (`filter`, `sort`).

**Références** : CVE-2021-23337, CVE-2026-4800, CVE-2025-13465, CVE-2020-28500, GHSA-35jh-r3h4-6jhm

<a id="sec-008"></a>

#### 🟡 SEC-008 : Dépendance vulnérable : moment@2.29.1 (ReDoS et path traversal dans moment.locale)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:18` |

**Preuve**

```text
"moment": "2.29.1" (pinned: true). Utilisé dans src/App.jsx:12 (moment.locale("fr") codé en dur) et src/components/ListeEvenements.jsx:32 (moment(evenement.date).format(...)). Gravité ajustée à medium car la locale est fixe.
```

**Remédiation** : Mettre à jour `moment` vers `2.29.4` ou supérieure, ou migrer vers `Intl.DateTimeFormat` / `date-fns`.

**Références** : CVE-2022-31129, CVE-2022-24785, GHSA-wc69-rhjr-hc9g, GHSA-8hfj-j24r-96c4

<a id="sec-009"></a>

#### 🟡 SEC-009 : Communications API configurées en HTTP non chiffré

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/config.js:1` |

**Preuve**

```text
export const API_URL = "http://api.maison-assos.example/v1";
```

**Remédiation** : Utiliser HTTPS (`https://api.maison-assos.example/v1`) afin de protéger les identifiants de connexion, jetons Bearer et données personnelles (e-mails, téléphones).

**Références** : CWE-319, OWASP A02:2021

<a id="sec-010"></a>

#### 🟡 SEC-010 : Stockage du jeton d'authentification dans localStorage et journalisation des réponses API

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/api.js:7` |

**Preuve**

```text
const jeton = localStorage.getItem("jeton");
// ligne 13 :
console.log("API", reponse.config.url, reponse.data);
// aussi src/components/Connexion.jsx:13 : localStorage.setItem("jeton", data.jeton);
```

**Remédiation** : Transmettre le jeton de session via un cookie `HttpOnly`, `Secure` et `SameSite=Strict/Lax` géré par le serveur, et supprimer le `console.log` des réponses API en production.

**Références** : CWE-922, CWE-532, OWASP A04:2021

<a id="sec-011"></a>

#### 🔵 SEC-011 : Sourcemaps activés dans la configuration de build de production

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `vite.config.js:11` |

**Preuve**

```text
build: {
    sourcemap: true,
    chunkSizeWarningLimit: 5000,
  },
```

**Remédiation** : Définir `sourcemap: false` (ou `"hidden"`) pour le build de production afin de ne pas exposer le code source original et les commentaires.

**Références** : CWE-540, OWASP A05:2021

<a id="sec-012"></a>

#### 🔵 SEC-012 : Permissions absentes et actions GitHub épinglées sur des tags mutables dans le workflow

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `.github/workflows/deploy.yml:13` |

**Preuve**

```text
- uses: actions/checkout@v3
...
- uses: actions/setup-node@v3 (aucun bloc `permissions:` défini dans le workflow)
```

**Remédiation** : Ajouter un bloc `permissions: contents: read` explicite au niveau du workflow et épingler les actions sur le SHA complet d'un commit vérifié.

**Références** : CWE-250, CWE-829, OWASP A05:2021

<a id="sec-013"></a>

#### 🔵 SEC-013 : Scripts tiers chargés sans attribut d'intégrité (SRI) ni CSP

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `index.html:8` |

**Preuve**

```text
<script src="https://www.googletagmanager.com/gtag/js?id=G-4KD82LQZ1M"></script>
    <script src="https://static.hotjar.example/c/hotjar-3812044.js?sv=6"></script>
    <script src="https://connect.facebook.net/fr_FR/fbevents.js"></script>
```

**Remédiation** : Supprimer les scripts tiers non essentiels ou mettre en place une Content-Security-Policy (CSP) stricte et des attributs `integrity`/`crossorigin` lorsque possible.

**Références** : CWE-353, OWASP A08:2021

<a id="sec-014"></a>

#### 🔵 SEC-014 : Conteneur Docker exécuté en root avec image node:latest et serveur de développement Vite

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `Dockerfile:1` |

**Preuve**

```text
FROM node:latest
...
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
```

**Remédiation** : Utiliser une image de base épinglée (ex. `node:20-alpine`), exécuter le processus avec un utilisateur non-root (`USER node`) et servir le build statique (`npm run build`) via un serveur web durci.

**Références** : CWE-250, CWE-489, OWASP A05:2021


### Accessibilité (13 findings)

> 11/11 fichiers lus (10 fichiers de raw/04-poseeeee-au-spa/a11y_files.txt + src/styles/app.css). Analyse statique sans exécution du site : les contrastes sur images de fond dynamiques (Bandeau) et le rendu réel de Chart.js ne sont pas évaluables statiquement.

<a id="a11y-001"></a>

#### 🔴 A11Y-001 : Navigation principale et filtre implémentés avec des &lt;div> cliquables non focusables au clavier

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `src/App.jsx:28` |

**Preuve**

```text
src/App.jsx:28-31 : <div className={vue === "agenda" ? "onglet actif" : "onglet"} onClick={() => setVue("agenda")}>Agenda</div> (idem lignes 29 Statistiques et 31 Administration). Autres occurrences : src/components/FiltreCategorie.jsx:14 (<div className="filtre-bouton" onClick={() => setOuvert(!ouvert)}>), src/components/FiltreCategorie.jsx:19 (<div className="filtre-option" onClick={() => choisir(null)}>), src/components/FiltreCategorie.jsx:21 (<div key={c} className="filtre-option" onClick={() => choisir(c)}>{c}</div>).
```

**Remédiation** : Remplacer les <div> interactifs par des éléments natifs <button type="button"> (ou un <select> natif pour FiltreCategorie) afin de garantir la navigation au clavier (Tab, Entrée, Espace) et la restitution par les lecteurs d'écran. Exemple : <button type="button" className={vue === "agenda" ? "onglet actif" : "onglet"} onClick={() => setVue("agenda")}>Agenda</button>.

**Références** : WCAG 2.2 — 2.1.1 Clavier (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 7.1, RGAA 4.1 — 7.3

<a id="a11y-002"></a>

#### 🟠 A11Y-002 : Balise &lt;html> dépourvue d'attribut lang

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `index.html:2` |

**Preuve**

```text
index.html:2 : <html> (aucun attribut lang="fr" n'est présent).
```

**Remédiation** : Ajouter l'attribut lang="fr" sur la balise racine : <html lang="fr">.

**Références** : WCAG 2.2 — 3.1.1 Langue de la page (A), RGAA 4.1 — 8.3

<a id="a11y-003"></a>

#### 🟠 A11Y-003 : Champs du formulaire de connexion sans étiquette accessible

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/Connexion.jsx:37` |

**Preuve**

```text
src/components/Connexion.jsx:37-43 : <input type="email" placeholder="E-mail" value={email} ... /> et lignes 44-50 : <input type="password" placeholder="Mot de passe" value={motDePasse} ... />. Seul l'attribut placeholder est présent, sans <label> ni aria-label.
```

**Remédiation** : Associer un <label htmlFor="..."> (ou aria-label si le design ne permet pas de label visible) à chaque champ : <label htmlFor="connexion-email" className="visually-hidden">E-mail</label><input id="connexion-email" type="email" placeholder="E-mail" ... />.

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 3.3.2 Étiquettes ou instructions (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 11.1

<a id="a11y-004"></a>

#### 🟠 A11Y-004 : Erreur de connexion signalée uniquement par la couleur sans message ni aria-invalid

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/Connexion.jsx:42` |

**Preuve**

```text
src/components/Connexion.jsx:42,49 : className={erreur ? "champ invalide" : "champ"} avec src/styles/app.css:123-125 (.champ.invalide { border-color: #e63946; }). Aucun message textuel d'erreur, ni aria-invalid="true", ni zone role="alert".
```

**Remédiation** : Ajouter aria-invalid={erreur} sur les champs et afficher un message d'erreur explicite dans une zone role="alert" (ex. {erreur && <p role="alert">Identifiants incorrects.</p>}).

**Références** : WCAG 2.2 — 1.4.1 Utilisation de la couleur (A), WCAG 2.2 — 3.3.1 Identification des erreurs (A), WCAG 2.2 — 4.1.3 Messages d'état (AA), RGAA 4.1 — 3.1, RGAA 4.1 — 11.10

<a id="a11y-005"></a>

#### 🟠 A11Y-005 : Boutons icônes sans nom accessible

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/BoutonIcone.jsx:3` |

**Preuve**

```text
src/components/BoutonIcone.jsx:3-5 : <button type="button" className="bouton-icone" onClick={onClick}><i className={"fa " + icone}></i></button>. Utilisé sans libellé à src/App.jsx:58 (remonter en haut de page) et src/components/ListeEvenements.jsx:35-38 (bouton favori).
```

**Remédiation** : Ajouter une prop libelle à BoutonIcone et la passer à aria-label (et marquer l'icône décorative avec aria-hidden="true") : <button type="button" className="bouton-icone" aria-label={libelle} onClick={onClick}><i className={"fa " + icone} aria-hidden="true"></i></button>.

**Références** : WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 7.1, RGAA 4.1 — 11.9

<a id="a11y-006"></a>

#### 🟠 A11Y-006 : Images porteuses d'information sans attribut alt

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/App.jsx:26` |

**Preuve**

```text
src/App.jsx:26 : <img src="/img/logo.svg" className="logo" />. Autres occurrences : src/components/Bandeau.jsx:20 (<img key={image.src} src={image.src} className={i === courant ? "visible" : "cachee"} />), src/components/ListeEvenements.jsx:29 (<img src={evenement.affiche} className="affiche" />).
```

**Remédiation** : Ajouter un attribut alt pertinent sur chaque image informative (ex. alt="Agenda des associations" sur le logo, alt={image.texte} ou alt="" si redondant dans Bandeau, alt={`Affiche : ${evenement.titre}`} dans ListeEvenements).

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 1.1

<a id="a11y-007"></a>

#### 🟡 A11Y-007 : Suppression globale de l'indicateur de focus clavier

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/styles/app.css:14` |

**Preuve**

```text
src/styles/app.css:14-17 : *:focus { outline: none !important; box-shadow: none !important; }
```

**Remédiation** : Supprimer la règle globale *:focus { outline: none !important; } et définir un style :focus-visible contrasté (ex. *:focus-visible { outline: 3px solid var(--jaune); outline-offset: 2px; }).

**Références** : WCAG 2.2 — 2.4.7 Focus visible (AA), RGAA 4.1 — 10.7

<a id="a11y-008"></a>

#### 🟡 A11Y-008 : Contraste de texte insuffisant dans les cartes d'événements et le pied de page

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/styles/app.css:90` |

**Preuve**

```text
src/styles/app.css:88-92 : .date, .lieu { color: #9aa5b1; font-size: 0.85rem; } sur .carte-evenement (background: #fff) -> ratio 2.50:1 (seuil AA 4.5:1). Autre occurrence : src/styles/app.css:127-131 : .pied { background: #f4f6f8; color: #b0b8c1; } -> ratio 1.85:1 (seuil AA 4.5:1).
```

**Remédiation** : Assombrir les couleurs de texte pour atteindre au moins 4.5:1 : par exemple #52606d sur #fff (ratio > 6:1) pour .date, .lieu et #4a5568 sur #f4f6f8 pour .pied.

**Références** : WCAG 2.2 — 1.4.3 Contraste minimum (AA), RGAA 4.1 — 3.2

<a id="a11y-009"></a>

#### 🟡 A11Y-009 : Hiérarchie des titres incohérente (saut h1 vers h3 et vues sans h1)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/components/ListeEvenements.jsx:31` |

**Preuve**

```text
src/App.jsx:42 définit <h1>Agenda des associations</h1> puis src/components/ListeEvenements.jsx:31 utilise <h3>{evenement.titre}</h3> sans <h2> intermédiaire. De plus, les vues Statistiques (src/components/Graphique.jsx:33) et Administration (src/components/Administration.jsx:17) commencent par <h2> sans <h1>.
```

**Remédiation** : Utiliser <h2> pour les titres d'événements dans ListeEvenements.jsx et utiliser <h1> (ou ajouter un <h1> de page) dans Graphique.jsx et Administration.jsx.

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 2.4.6 En-têtes et étiquettes (AA), RGAA 4.1 — 9.1

<a id="a11y-010"></a>

#### 🟡 A11Y-010 : Carrousel automatique sans contrôle de pause ou d'arrêt

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/components/Bandeau.jsx:13` |

**Preuve**

```text
src/components/Bandeau.jsx:12-15 : const minuteur = setInterval(() => setCourant((c) => (c + 1) % IMAGES.length), 3000); sans bouton permettant à l'utilisateur de mettre en pause ou d'arrêter le défilement.
```

**Remédiation** : Ajouter un bouton de contrôle permettant de mettre en pause et de reprendre le défilement automatique du bandeau (ex. <button type="button" onClick={() => setEnPause(!enPause)}>{enPause ? "Reprendre" : "Mettre en pause"}</button>).

**Références** : WCAG 2.2 — 2.2.2 Mettre en pause, arrêter, masquer (A), RGAA 4.1 — 13.8

<a id="a11y-011"></a>

#### 🟡 A11Y-011 : Graphique &lt;canvas> sans alternative textuelle ni tableau de données

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | possible | llm | `src/components/Graphique.jsx:41` |

**Preuve**

```text
src/components/Graphique.jsx:40-42 : <div className="graphique"><Bar data={donnees} /></div> sans aria-label, ni texte alternatif, ni tableau HTML récapitulatif des données.
```

**Remédiation** : Fournir un tableau HTML accessible (ou une liste structurée) présentant les mêmes données (catégories et nombre de participants) en complément du composant <Bar />.

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 1.1

<a id="a11y-012"></a>

#### 🔵 A11Y-012 : Animation CSS infinie sans prise en compte de prefers-reduced-motion

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `src/styles/app.css:115` |

**Preuve**

```text
src/styles/app.css:115-121 : .bouton-icone { ... animation: pulsation 1.5s infinite; } sans media query @media (prefers-reduced-motion: reduce).
```

**Remédiation** : Désactiver l'animation lorsque l'utilisateur préfère les animations réduites : @media (prefers-reduced-motion: reduce) { .bouton-icone { animation: none; } }.

**Références** : WCAG 2.2 — 2.2.2 Mettre en pause, arrêter, masquer (A), WCAG 2.2 — 2.3.3 Animation résultant d'une interaction (AAA), RGAA 4.1 — 13.8

<a id="a11y-013"></a>

#### 🔵 A11Y-013 : Lien externe avec target="_blank" sans avertissement d'ouverture dans un nouvel onglet

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `src/App.jsx:54` |

**Preuve**

```text
src/App.jsx:54-56 : <a href="https://www.villebrune.example/associations" target="_blank" rel="noopener noreferrer">Annuaire des associations</a>
```

**Remédiation** : Informer l'utilisateur dans l'intitulé du lien ou via aria-label : <a href="https://www.villebrune.example/associations" target="_blank" rel="noopener noreferrer">Annuaire des associations (nouvel onglet)</a>.

**Références** : WCAG 2.2 — 3.2.5 Changement à la demande (AAA), RGAA 4.1 — 13.2


### Green IT (13 findings)

> Inventaire déterministe (raw/04-poseeeee-au-spa/green_inventory.json) et lecture complète des fichiers sources (index.html, package.json, vite.config.js, Dockerfile, src/*.js*, src/components/*.jsx, src/styles/app.css). Limites : analyse statique uniquement (aucune mesure de consommation ou de transfert à l'exécution), tailles des dépendances issues du registre npm.

<a id="green-001"></a>

#### 🟠 GREEN-001 : Images de bandeau PNG très lourdes (> 3 Mo) chargées sur toutes les vues

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | scan.sh | `public/img/bandeau-2.png` |

**Preuve**

```text
green_inventory.json heavy_images : public/img/bandeau-2.png (3929 Ko, png), public/img/bandeau-3.png (3897 Ko, png), public/img/bandeau-1.png (3191 Ko, png), dupliquées dans dist/img/. Toutes trois sont rendues simultanément dans src/components/Bandeau.jsx:19-21 (monté dans App.jsx:37).
```

**Remédiation** : Convertir les 3 bandeaux au format WebP ou AVIF, les redimensionner à la hauteur d'affichage réelle (360 px de haut, largeur max ~1920 px) avec compression adaptée (< 150 Ko par image), et supprimer les doublons dist/img/ du dépôt.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Contenus : format et compression des images

<a id="green-002"></a>

#### 🟠 GREEN-002 : Boucle infinie d'appels réseau GET /evenements (useEffect sans dépendances)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/ListeEvenements.jsx:11` |

**Preuve**

```text
useEffect(() => {
  api.get("/evenements").then((reponse) => setEvenements(reponse.data));
});
```

**Remédiation** : Ajouter un tableau de dépendances vide `[]` en second argument de `useEffect` (et gérer l'annulation avec `AbortController`) afin de n'exécuter la requête qu'au montage du composant.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Architecture : éviter les requêtes réseau redondantes ou en boucle

<a id="green-003"></a>

#### 🟠 GREEN-003 : Polling réseau toutes les 5 secondes sans pause lorsque l'onglet est masqué

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `src/components/Graphique.jsx:16` |

**Preuve**

```text
const charger = () => api.get("/stats/frequentation?periode=" + periode).then((r) => setStats(r.data));
charger();
const minuteur = setInterval(charger, RAFRAICHISSEMENT_MS); // src/config.js:8 RAFRAICHISSEMENT_MS = 5000
```

**Remédiation** : Remplacer le polling fixe à 5 s par un rafraîchissement à la demande ou un intervalle plus long suspendu via `document.visibilitychange` lorsque `document.hidden` est vrai (ou utiliser SSE/WebSocket si le temps réel est requis).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Requêtes réseau : limiter le polling et suspendre les mises à jour en arrière-plan

<a id="green-004"></a>

#### 🟡 GREEN-004 : Imports complets de Bootstrap et FontAwesome pour un usage minimal (bundle CSS 335 Ko, JS 949 Ko)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | scan.sh | `src/main.jsx:3` |

**Preuve**

```text
import "bootstrap/dist/css/bootstrap.css";
import "bootstrap";
import "@fortawesome/fontawesome-free/css/all.css";
// green_inventory.json : @fortawesome/fontawesome-free (17665 Ko npm), bootstrap (9433 Ko npm), dist/assets/index-DgmLivYl.css (335 Ko), dist/assets/index-B_TXm7Th.js (949 Ko). Seules 4 icônes FA (fa-arrow-up, fa-trash, fa-chevron-down, fa-heart) et 3 classes Bootstrap (container, table, btn) sont utilisées.
```

**Remédiation** : Supprimer `bootstrap` et `@fortawesome/fontawesome-free` : écrire les quelques styles de conteneur, bouton et tableau dans `src/styles/app.css` et remplacer les 4 icônes par des SVG inline légers.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend : limiter le poids des dépendances CSS et JS

<a id="green-005"></a>

#### 🟡 GREEN-005 : Import global de lodash (1 373 Ko npm) pour trois fonctions disponibles en JS natif

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | scan.sh | `src/components/ListeEvenements.jsx:2` |

**Preuve**

```text
import _ from "lodash";
// Usages : _.orderBy, _.filter (lignes 15-19) et _.xor (ligne 22). green_inventory.json : lodash 4.17.20 (1373 Ko).
```

**Remédiation** : Supprimer `lodash` et utiliser les méthodes natives `Array.prototype.filter`, `Array.prototype.toSorted` (ou `.slice().sort(...)`) et un `Set` ou `.includes`/`.filter` pour basculer les favoris.

**Références** : creedengo GCI9 — No import all from library

<a id="green-006"></a>

#### 🟡 GREEN-006 : Import de moment (4 111 Ko npm) avec toutes ses locales pour un seul formatage de date

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | scan.sh | `src/main.jsx:6` |

**Preuve**

```text
import "moment/min/locales";
// Seuls usages : moment.locale("fr") (src/App.jsx:12) et moment(evenement.date).format("dddd D MMMM YYYY [à] HH[h]mm") (src/components/ListeEvenements.jsx:32). green_inventory.json : moment 2.29.1 (4111 Ko).
```

**Remédiation** : Supprimer `moment` et `moment/min/locales` et utiliser l'API native `Intl.DateTimeFormat("fr-FR", { dateStyle: "full", timeStyle: "short" })`.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Dépendances : privilégier les API natives du navigateur

<a id="green-007"></a>

#### 🟡 GREEN-007 : Dépendances jquery (1 287 Ko npm) et axios (362 Ko npm) remplaçables par des API natives

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | scan.sh | `src/App.jsx:2` |

**Preuve**

```text
import $ from "jquery";
// Unique usage ligne 20 : $("html, body").animate({ scrollTop: 0 }, 600);
// src/api.js:1 : import axios from "axios"; (362 Ko npm dans green_inventory.json)
```

**Remédiation** : Supprimer `jquery` et remplacer `$("html, body").animate({ scrollTop: 0 }, 600)` par `window.scrollTo({ top: 0, behavior: "smooth" })`. Remplacer `axios` dans `src/api.js` par un wrapper léger autour de `fetch` natif.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Dépendances : éviter les bibliothèques redondantes avec les API natives

<a id="green-008"></a>

#### 🟡 GREEN-008 : Enregistrement global de Chart.js (registerables) et absence de lazy loading des vues

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/components/Graphique.jsx:2` |

**Preuve**

```text
import { Chart, registerables } from "chart.js";
Chart.register(...registerables);
// Seul <Bar /> est utilisé (ligne 41). De plus, src/App.jsx:7,9 importe statiquement Graphique et Administration.
```

**Remédiation** : Enregistrer uniquement les modules nécessaires de `chart.js` (`BarController`, `BarElement`, `CategoryScale`, `LinearScale`, `Tooltip`, `Legend`) et charger `Graphique` et `Administration` avec `React.lazy` + `Suspense`.

**Références** : creedengo GCI9 — No import all from library, RGESN (référentiel général d'écoconception de services numériques) — Frontend : code splitting et imports ciblés

<a id="green-009"></a>

#### 🟡 GREEN-009 : Trois scripts tiers de suivi bloquants dans &lt;head> sans async ni defer

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:8` |

**Preuve**

```text
<script src="https://www.googletagmanager.com/gtag/js?id=G-4KD82LQZ1M"></script>
<script src="https://static.hotjar.example/c/hotjar-3812044.js?sv=6"></script>
<script src="https://connect.facebook.net/fr_FR/fbevents.js"></script>
```

**Remédiation** : Évaluer la nécessité réelle de ces trois traceurs (Google Analytics, Hotjar, Facebook Pixel), supprimer ceux qui ne sont pas indispensables et charger les scripts conservés en `async` ou après consentement.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Scripts tiers : limiter les traceurs et éviter le blocage du rendu

<a id="green-010"></a>

#### 🟡 GREEN-010 : Absence de lazy loading sur les affiches d'événements et préchargement des images cachées du bandeau

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `src/components/ListeEvenements.jsx:29` |

**Preuve**

```text
<img src={evenement.affiche} className="affiche" />
// Et dans src/components/Bandeau.jsx:19-21, les 3 balises <img> sont montées simultanément sans loading="lazy" alors que 2 ont className="cachee" (opacity: 0).
```

**Remédiation** : Ajouter `loading="lazy"` et `decoding="async"` (ainsi que `width` et `height`) sur les affiches dans `ListeEvenements.jsx`, et ne monter ou ne charger les images suivantes du carrousel `Bandeau.jsx` qu'à la demande.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Contenus : chargement paresseux (lazy loading) des images

<a id="green-011"></a>

#### 🔵 GREEN-011 : Chargement de 3 familles Google Fonts avec 14 graisses

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `index.html:7` |

**Preuve**

```text
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Poppins:wght@100;200;300;400;500;600;700;800;900&family=Merriweather:wght@300;400;700;900&family=Caveat&display=swap" />
```

**Remédiation** : Ne demander que les graisses réellement utilisées (ex. `Poppins:wght@400;600` et `Merriweather:wght@700`), limiter le nombre de familles (voire utiliser les polices système) ou auto-héberger les fichiers WOFF2 sous-ensemblés.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Typographie : limiter le nombre de polices et de graisses

<a id="green-012"></a>

#### 🔵 GREEN-012 : Dossier dist/ et sourcemaps versionnés, et Dockerfile exécutant le serveur de développement

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `vite.config.js:11` |

**Preuve**

```text
build: { sourcemap: true, chunkSizeWarningLimit: 5000 } // dist/ est commité (repo.total_kb: 28193) et Dockerfile:1,8 utilise FROM node:latest + CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
```

**Remédiation** : Retirer `dist/` du suivi Git (`.gitignore`), désactiver `sourcemap: true` en production (ou utiliser `hidden`), et utiliser un `Dockerfile` multi-étapes (`node:20-alpine` pour `npm ci && npm run build`, puis `nginx:alpine` avec compression gzip/brotli et en-têtes `Cache-Control`).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Hébergement et déploiement : build de production optimisé et mise en cache

<a id="green-013"></a>

#### 🔵 GREEN-013 : Animation CSS infinie sur .bouton-icone sans prise en charge de prefers-reduced-motion

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `src/styles/app.css:115` |

**Preuve**

```text
.bouton-icone {
  border: 0;
  background: none;
  color: var(--bleu);
  font-size: 1.25rem;
  animation: pulsation 1.5s infinite;
}
```

**Remédiation** : Supprimer l'animation infinie `pulsation` (ou la réserver au `:hover`/focus) et respecter `@media (prefers-reduced-motion: reduce)` pour éviter les recalculs graphiques permanents.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Animations : éviter les animations continues coûteuses


## Couverture et méthode

| Outil | Statut | Version |
|---|---|---|
| trivy | ❌ missing |  |
| semgrep | ❌ missing |  |
| osv-scanner | ❌ missing |  |
| osv-api | ✅ ok |  |
| a11y-inventory | ✅ ok |  |
| green-inventory | ✅ ok |  |

1. **Scanners déterministes** (`scripts/scan.sh`) : Trivy, Semgrep, OSV-Scanner, API OSV (package.json sans lockfile), inventaires a11y et green → [`raw/04-poseeeee-au-spa/`](../../raw/04-poseeeee-au-spa/).
2. **Sous-agents LLM** (`.claude/agents/`) : trient les sorties d'outils, éliminent les faux positifs, vérifient l'exploitabilité dans le code et complètent par une lecture ciblée → `results/04-poseeeee-au-spa/<axe>.json`.
3. **Validation et fusion** (`scripts/report.py`) : schéma (contrôle minimal (jsonschema absent)), fichier et ligne cités vérifiés dans la cible, findings invalides écartés → ce rapport.

**Confiance** : `confirmed` = signalé par un outil et vérifié ; `likely` = très probable ; `possible` = à vérifier. Un finding issu uniquement de la lecture du code (`source: llm`) ne dépasse jamais `likely`.
Périmètre exclu : .git, node_modules, vendor, bower_components, test, tests, __tests__, spec, e2e, cypress, coverage, .venv, venv, __pycache__, devDependencies (sauf justification).
