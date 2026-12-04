# Rapport d'audit : `projets/audit-01-vitrine`

| | |
|---|---|
| Cible | `projets/audit-01-vitrine` (git@github.com:Estebanmrq/hackaton-onepoint-AI.git @ 8b5e0f4) |
| Scan | 2026-12-04T13:48:21Z |
| Agent / modèle | Antigravity (Gemini 4 Carbon) |
| Rapport généré | 2026-12-04T14:10:25Z |
| Findings retenus | **42** |

## Résumé exécutif

**Risque global critique** : 42 points retenus, dont 3 critiques, 33 majeurs (14 high, 19 medium) et 6 mineurs (6 low).

**Trois actions prioritaires :**
1. Sécuriser l'espace bénévoles et les données médicales : déplacer l'authentification côté serveur, révoquer la clé Brevo et le mot de passe exposés dans `js/config.js`, et imposer HTTPS (SEC-001, SEC-002, SEC-005).
2. Rendre les parcours utilisables au clavier et au lecteur d'écran : remplacer les contrôles en `<div>` (`onclick`) par des `<button>` natifs et associer des `<label>` aux champs du formulaire d'inscription (A11Y-001, A11Y-002).
3. Réduire la charge réseau et le poids des pages : convertir et redimensionner les images PNG (plus de 11 Mo cumulés), supprimer la vidéo 4K en boucle et le polling à 2 s, et activer le cache/la compression Nginx (GREEN-001, GREEN-002, GREEN-006).

- **Sécurité** : 15 points (2 critical, 4 high, 6 medium, 3 low), marqués par une authentification côté client contournable, des secrets et clés API en clair, deux failles XSS DOM, des échanges HTTP non chiffrés et 4 dépendances npm vulnérables (`jquery`, `lodash`, `moment`, `bootstrap`).
- **Accessibilité** : 15 points (1 critical, 4 high, 9 medium, 1 low), pénalisés par des boutons en `<div>`, des champs de formulaire sans étiquette, de multiples contrastes insuffisants vérifiés par calcul et un focus masqué.
- **Green IT** : 12 points (6 high, 4 medium, 2 low), dus aux photographies PNG très lourdes, à la vidéo 4K en lecture automatique, à 5 requêtes `/actualites` redondantes, au polling permanent et à `Cache-Control: no-store` / `gzip off`.
- **Limites** : analyse statique sans lancer le site ni accéder au code du backend externe (`api.club-tilleuls.example`). Les scanners Trivy, Semgrep et OSV-Scanner étaient absents sur ce poste et ont été compensés par l'API OSV (`package.json` sans lockfile) et une revue manuelle complète. Aucun point n'a été rejeté à la validation.

## Compteurs par axe et par gravité

| Axe | 🔴 critical | 🟠 high | 🟡 medium | 🔵 low | ⚪ info | Total |
|---|---:|---:|---:|---:|---:|---:|
| Sécurité | 2 | 4 | 6 | 3 | 0 | **15** |
| Accessibilité | 1 | 4 | 9 | 1 | 0 | **15** |
| Green IT | 0 | 6 | 4 | 2 | 0 | **12** |
| **Total** | **3** | **14** | **19** | **6** | **0** | **42** |

Échelle du sujet : 🔴 critical = **critique** · 🟠 high et 🟡 medium = **majeure** · 🔵 low et ⚪ info = **mineure**.

## Top 10 (tous axes confondus)

| # | Gravité | Axe | ID | Problème | Emplacement | Source | Confiance |
|---:|---|---|---|---|---|---|---|
| 1 | 🔴 critical | Sécurité | [SEC-001](#sec-001) | Authentification côté client et mot de passe en dur exposant l'espace bénévoles et les exports médicaux | `js/admin.js:6` | llm | likely |
| 2 | 🔴 critical | Sécurité | [SEC-002](#sec-002) | Clé API serveur Brevo exposée en clair dans la configuration JavaScript publique | `js/config.js:5` | llm | likely |
| 3 | 🔴 critical | Accessibilité | [A11Y-001](#a11y-001) | Contrôles interactifs (&lt;div> avec onclick) inaccessibles au clavier et aux lecteurs d'écran | `index.html:19` | llm | likely |
| 4 | 🟠 high | Green IT | [GREEN-001](#green-001) | Quatre photographies PNG très lourdes dans la galerie (10,3 Mo cumulés) | `img/galerie-2.png` | scan.sh | confirmed |
| 5 | 🟠 high | Green IT | [GREEN-002](#green-002) | Logo PNG de 857 Ko (800×800 px) chargé sur toutes les pages publiques pour un rendu de 56 px | `img/logo.png` | scan.sh | confirmed |
| 6 | 🟠 high | Sécurité | [SEC-003](#sec-003) | XSS DOM-based via innerHTML sur le paramètre d'URL de recherche q | `js/main.js:27` | llm | likely |
| 7 | 🟠 high | Sécurité | [SEC-004](#sec-004) | XSS via jQuery .html() dans le carrousel à partir des champs image et titre de l'API | `js/main.js:67` | llm | likely |
| 8 | 🟠 high | Sécurité | [SEC-005](#sec-005) | Transmission en clair (HTTP) des données personnelles et de santé, et absence de HTTPS dans Nginx | `js/config.js:3` | llm | likely |
| 9 | 🟠 high | Sécurité | [SEC-006](#sec-006) | Clé API Google Maps codée en dur en deux endroits du code client | `js/config.js:4` | llm | likely |
| 10 | 🟠 high | Accessibilité | [A11Y-002](#a11y-002) | Six champs de saisie dépourvus d'étiquette &lt;label> dans le formulaire d'inscription | `inscription.html:33` | llm | likely |

## Correctifs proposés

**6 correctifs proposés** : 0 vérifiés par un outil, 0 toujours signalés, 6 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-01-vitrine`, branche `fix/audit-01-vitrine`, un commit par finding). **Le code de `projets/audit-01-vitrine` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-01-vitrine results/audit-01-vitrine/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-002 | critical | retire la clé API Brevo de la configuration publique (`7a412d4`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `js/config.js` (+0/−1) | [SEC-002.diff](fixes/SEC-002.diff) |
| A11Y-001 | critical | remplace les div cliquables par des boutons accessibles au clavier (`a44bedf`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `css/style.css` (+4/−0), `index.html` (+3/−3), `js/main.js` (+2/−1) | [A11Y-001.diff](fixes/A11Y-001.diff) |
| SEC-003 | high | affiche le terme recherché avec textContent au lieu de innerHTML (`609c8dc`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `js/main.js` (+5/−2) | [SEC-003.diff](fixes/SEC-003.diff) |
| SEC-004 | high | construit le carrousel avec le DOM au lieu de jQuery .html() (`9b49914`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `js/main.js` (+6/−4) | [SEC-004.diff](fixes/SEC-004.diff) |
| GREEN-005 | high | espace le polling des scores à 30 s et le suspend en arrière-plan (`6082d02`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `js/config.js` (+1/−1), `js/main.js` (+11/−2) | [GREEN-005.diff](fixes/GREEN-005.diff) |
| A11Y-002 | high | associe une étiquette à chaque champ du formulaire d'inscription (`341394a`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `inscription.html` (+12/−6) | [A11Y-002.diff](fixes/A11Y-002.diff) |

Détail et diffs : [`fixes/FIXES.md`](fixes/FIXES.md).

## Détail par axe

### Sécurité (15 findings)

> Outils absents (missing) sur ce poste Windows : trivy, semgrep, osv-scanner — compensés par une revue manuelle complète des 15 fichiers textuels et vectoriels de projets/audit-01-vitrine/ (nginx.conf, package.json, README.md, index.html, inscription.html, galerie.html, contact.html, admin.html, css/style.css, img/vague.svg, js/config.js, js/main.js, js/inscription.js, js/admin.js, js/ancien-carrousel.js). Outil utilisé : osv-api (ok, osv_manifest.json sur package.json sans lockfile) qui remonte 4 dépendances directes vulnérables à versions figées (jquery@3.4.1, lodash@4.17.15, moment@2.29.1, bootstrap@3.3.7). Écartés : http-server@^14.1.1 (devDependency hors périmètre), http://localhost:8080 dans README.md:24 (documentation locale), analyticsId G-7Q2LMB4KZP dans js/config.js:6 (identifiant public de mesure d'audience, script non chargé), et js/ancien-carrousel.js (code mort jamais appelé). Points de durcissement mineurs notés hors plafond des 15 findings : galerie.html:38 (lien externe target="_blank" sans rel="noopener noreferrer") et inscription.html:55 (<input type="file"> sans attribut accept="application/pdf" ni contrôle de taille avant envoi). Limites : absence de SAST/détection de secrets outillés (confiance plafonnée à likely pour source="llm"), backend api.club-tilleuls.example hors dépôt (contrôles d'accès réels sur /export/*, validation serveur des fichiers PDF et assainissement de /actualites non vérifiables), et validité/restrictions actives des clés Brevo et Google Maps invérifiables statiquement.

<a id="sec-001"></a>

#### 🔴 SEC-001 : Authentification côté client et mot de passe en dur exposant l'espace bénévoles et les exports médicaux

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `js/admin.js:6` |

**Preuve**

```text
js/admin.js:6-8 :
  if (saisie === CONFIG.motDePasseBenevoles) {
    localStorage.setItem("benevole", "oui");
    document.getElementById("tableau-bord").hidden = false;
  }
js/admin.js:14-16 : if (localStorage.getItem("benevole") === "oui") { document.getElementById("tableau-bord").hidden = false; }
js/config.js:9 : motDePasseBenevoles: "Till***" (chargé sur index.html:96, inscription.html:70 et admin.html:26).
admin.html:19-23 : <section id="tableau-bord" hidden> expose directement dans le code source HTML public les URL https://api.club-tilleuls.example/export/inscriptions.csv et https://api.club-tilleuls.example/export/certificats.zip sans jeton d'authentification.
```

**Remédiation** : Supprimer motDePasseBenevoles de js/config.js ainsi que la logique localStorage/hidden de js/admin.js et admin.html. Mettre en place une authentification côté serveur (comptes nominatifs hachés avec bcrypt ou argon2, cookie de session HttpOnly; Secure; SameSite=Strict) et exiger cette session autorisée sur les routes serveur /export/inscriptions.csv et /export/certificats.zip.

**Références** : CWE-602, CWE-798, CWE-287, OWASP A07:2021, OWASP A01:2021

<a id="sec-002"></a>

#### 🔴 SEC-002 : Clé API serveur Brevo exposée en clair dans la configuration JavaScript publique

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `js/config.js:5` |

**Preuve**

```text
js/config.js:5 : brevoApiKey: "xkey***",
Ce fichier est inclus publiquement par index.html:96, inscription.html:70 et admin.html:26 alors que la clé n'est même pas utilisée côté client. Une clé API Brevo v3 est un secret serveur donnant accès en lecture/écriture aux contacts du club et à l'envoi d'e-mails au nom du domaine sans authentification.
```

**Remédiation** : Révoquer immédiatement la clé dans l'interface Brevo, retirer brevoApiKey de js/config.js et purger l'historique Git. Déporter tout envoi d'e-mails ou gestion de contacts sur le backend en stockant la nouvelle clé dans une variable d'environnement serveur.

**Références** : CWE-798, CWE-200, OWASP A05:2021, OWASP A07:2021

**Correctif proposé** : retire la clé API Brevo de la configuration publique · [diff](fixes/SEC-002.diff) · ⚪ non vérifié (à relire)

<a id="sec-003"></a>

#### 🟠 SEC-003 : XSS DOM-based via innerHTML sur le paramètre d'URL de recherche q

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `js/main.js:27` |

**Preuve**

```text
js/main.js:21-28 :
  var q = new URLSearchParams(location.search).get("q");
  if (!q) return;
  ...
  document.getElementById("resultat-recherche").innerHTML =
    trouvees.length + " résultat(s) pour <strong>" + q + "</strong>";
Appelé au chargement des actualités (js/main.js:44), ce code injecte la valeur brute de location.search dans innerHTML et permet l'exécution de JavaScript arbitraire via un lien piégé.
```

**Remédiation** : Remplacer l'affectation innerHTML par des opérations DOM sûres : vider #resultat-recherche avec textContent = "", créer un élément document.createElement("strong") avec strong.textContent = q, puis insérer le texte et l'élément avec append().

**Références** : CWE-79, OWASP A03:2021

**Correctif proposé** : affiche le terme recherché avec textContent au lieu de innerHTML · [diff](fixes/SEC-003.diff) · ⚪ non vérifié (à relire)

<a id="sec-004"></a>

#### 🟠 SEC-004 : XSS via jQuery .html() dans le carrousel à partir des champs image et titre de l'API

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `js/main.js:67` |

**Preuve**

```text
js/main.js:67-70 :
  $("#carrousel-contenu").html(
    '<img src="' + a.image + '" alt="">' +
    "<p>" + a.titre + " — " + formaterDate(a.date) + "</p>"
  );
Contrairement à afficherActualites() (lignes 52-60, qui utilise textContent), afficherCarrousel() concatène a.image et a.titre sans échappement dans .html() sur des données récupérées en HTTP non chiffré depuis CONFIG.apiUrl + "/actualites" (ligne 34).
```

**Remédiation** : Construire les éléments avec document.createElement("img") (en vérifiant que a.image est une URL https: ou un chemin relatif autorisé) et document.createElement("p") alimenté via textContent, puis remplacer le contenu de #carrousel-contenu avec replaceChildren(img, p).

**Références** : CWE-79, OWASP A03:2021

**Correctif proposé** : construit le carrousel avec le DOM au lieu de jQuery .html() · [diff](fixes/SEC-004.diff) · ⚪ non vérifié (à relire)

<a id="sec-005"></a>

#### 🟠 SEC-005 : Transmission en clair (HTTP) des données personnelles et de santé, et absence de HTTPS dans Nginx

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `js/config.js:3` |

**Preuve**

```text
js/config.js:3 : apiUrl: "http://api.club-tilleuls.example",
js/inscription.js:25-28 : fetch(CONFIG.apiUrl + "/inscriptions", { method: "POST", body: donnees }) envoie en clair nom, date de naissance, coordonnées, certificat médical PDF et allergies/traitements (inscription.html:33-57).
Autres occurrences : contact.html:37 (action="http://api.club-tilleuls.example/contact"), js/main.js:34,85 (/actualites, /scores/direct) et nginx.conf:2 (listen 80; sans TLS 443 ni redirection HTTPS).
```

**Remédiation** : Passer CONFIG.apiUrl (js/config.js:3) et l'action du formulaire (contact.html:37) en https://api.club-tilleuls.example. Configurer TLS 1.2/1.3 (listen 443 ssl http2;) dans nginx.conf avec redirection 301 depuis le port 80 et en-tête Strict-Transport-Security.

**Références** : CWE-319, CWE-523, OWASP A02:2021

<a id="sec-006"></a>

#### 🟠 SEC-006 : Clé API Google Maps codée en dur en deux endroits du code client

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `js/config.js:4` |

**Preuve**

```text
js/config.js:4 : googleMapsKey: "AIza***", (copie inutilisée dans les scripts).
contact.html:33 : src="https://www.google.com/maps/embed/v1/place?key=AIza***&q=Montreuil".
Clé Google API de 39 caractères exposée dans le dépôt. Impossible de vérifier statiquement si des restrictions de référent HTTP et d'API protègent le quota de facturation.
```

**Remédiation** : Régénérer la clé dans Google Cloud Console, supprimer la propriété inutilisée googleMapsKey de js/config.js:4, restreindre strictement la clé par référent HTTP (domaine du club), par API (Maps Embed API seule) et par quota, ou remplacer l'iframe par une carte OpenStreetMap sans clé.

**Références** : CWE-798, OWASP A05:2021

<a id="sec-007"></a>

#### 🟡 SEC-007 : Dépendance jquery@3.4.1 vulnérable à des injections XSS via .html() (2 CVE)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:10` |

**Preuve**

```text
package.json:10 : "jquery": "3.4.1" (pinned: true, sans lockfile). osv-api signale 2 vulnérabilités MODERATE corrigées en 3.5.0 : GHSA-gxr4-xjj5-5px2 (CVE-2020-11022) et GHSA-jpcq-cgw6-v4j6 (CVE-2020-11023) liées à jQuery.htmlPrefilter. Cette version exacte est chargée via CDN dans index.html:11 et inscription.html:10, et .html() est utilisé dans js/main.js:67.
```

**Remédiation** : Mettre à jour jquery vers >= 3.7.1 (au minimum >= 3.5.0) simultanément dans package.json:10 et dans les balises <script> de index.html:11 et inscription.html:10, ou supprimer jQuery au profit de l'API DOM native.

**Références** : CVE-2020-11022, GHSA-gxr4-xjj5-5px2, CVE-2020-11023, GHSA-jpcq-cgw6-v4j6, CWE-79, OWASP A06:2021

<a id="sec-008"></a>

#### 🟡 SEC-008 : Dépendance lodash@4.17.15 affectée par 5 vulnérabilités (injection de code, pollution de prototype, ReDoS)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:11` |

**Preuve**

```text
package.json:11 : "lodash": "4.17.15" (pinned: true, sans lockfile), également chargée via CDN dans index.html:13. osv-api signale 5 avis : 3 HIGH (CVE-2021-23337 / GHSA-35jh-r3h4-6jhm, CVE-2026-4800 / GHSA-r5fr-rjxr-66jc sur _.template, CVE-2020-8203 / GHSA-p6mc-m468-83gw sur _.zipObjectDeep) et 2 MODERATE (CVE-2020-28500 / GHSA-29mw-wpgm-hmr9, CVE-2025-13465 / GHSA-xxjr-mmjv-4gpg sur _.unset/_.omit/_.pullAt). Gravité abaissée d'un cran : exécution navigateur et seuls _.filter, _.flatten et _.sortBy sont appelés dans js/main.js:24,41,51.
```

**Remédiation** : Mettre à jour lodash vers >= 4.18.0 dans package.json:11 et index.html:13, ou retirer Lodash en remplaçant _.filter, _.flatten et _.sortBy par Array.prototype.filter, .flat() et .sort().

**Références** : CVE-2021-23337, GHSA-35jh-r3h4-6jhm, CVE-2026-4800, GHSA-r5fr-rjxr-66jc, CVE-2020-8203, GHSA-p6mc-m468-83gw, CVE-2025-13465, GHSA-xxjr-mmjv-4gpg, CVE-2020-28500, GHSA-29mw-wpgm-hmr9

<a id="sec-009"></a>

#### 🟡 SEC-009 : Dépendance moment@2.29.1 affectée par 2 vulnérabilités (ReDoS et traversée de chemin)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:12` |

**Preuve**

```text
package.json:12 : "moment": "2.29.1" (pinned: true, sans lockfile), également chargée via CDN dans index.html:14 et inscription.html:11. osv-api signale 2 avis HIGH : CVE-2022-31129 (GHSA-wc69-rhjr-hc9g, ReDoS au parsing, corrigée en 2.29.4) et CVE-2022-24785 (GHSA-8hfj-j24r-96c4, traversée de chemin dans moment.locale, corrigée en 2.29.2). Gravité abaissée d'un cran : exécution côté client, moment.locale("fr") reçoit une constante (js/main.js:3), moment(a.date) lit l'API (js/main.js:56) et moment(..., "DD/MM/YYYY") (js/inscription.js:31) n'affecte que l'onglet courant.
```

**Remédiation** : Mettre à jour moment vers >= 2.29.4 dans package.json:12, index.html:14 et inscription.html:11, ou remplacer Moment.js par l'API native Intl.DateTimeFormat("fr-FR", { dateStyle: "full" }).

**Références** : CVE-2022-31129, GHSA-wc69-rhjr-hc9g, CVE-2022-24785, GHSA-8hfj-j24r-96c4, OWASP A06:2021

<a id="sec-010"></a>

#### 🟡 SEC-010 : Listage de répertoires (autoindex on), divulgation de version Nginx et exposition des fichiers du dépôt

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `nginx.conf:9` |

**Preuve**

```text
nginx.conf:8-9 :
    server_tokens on;
    autoindex on;
README.md:28 préconise de « Copier le dossier sur le serveur et utiliser nginx.conf » : autoindex on permet de lister tous les sous-dossiers sans index.html (/js/, /css/, /img/), server_tokens on expose la version exacte de Nginx, et aucun bloc ne refuse l'accès aux fichiers internes copiés (package.json, nginx.conf, README.md, éventuel .git).
```

**Remédiation** : Configurer autoindex off; et server_tokens off; dans nginx.conf, ne déployer dans /var/www/club-tilleuls que les assets publics, et bloquer explicitement les fichiers cachés ou internes : location ~ (/\.(?!well-known)|package\.json$|nginx\.conf$|README\.md$) { deny all; }.

**Références** : CWE-548, CWE-200, CWE-538, OWASP A05:2021

<a id="sec-011"></a>

#### 🟡 SEC-011 : CORS joker (*), absence d'en-têtes de sécurité HTTP dans Nginx et attributs onclick inline

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `nginx.conf:12` |

**Preuve**

```text
nginx.conf:11-18 : add_header Access-Control-Allow-Origin *; sur location / et absence totale de Content-Security-Policy, X-Content-Type-Options, X-Frame-Options et Referrer-Policy (de plus, add_header dans location /img/ annule l'héritage des en-têtes parents dans Nginx).
index.html:19,50,52 utilise des gestionnaires inline onclick="basculerMenu()", onclick="carrouselPrecedent()" et onclick="carrouselSuivant()", empêchant une CSP sans 'unsafe-inline'.
```

**Remédiation** : Supprimer Access-Control-Allow-Origin *, définir X-Content-Type-Options "nosniff" always, X-Frame-Options "DENY" always, Referrer-Policy "strict-origin-when-cross-origin" always et une Content-Security-Policy stricte dans nginx.conf (en tenant compte de la redéfinition dans location /img/), et remplacer les onclick de index.html par addEventListener.

**Références** : CWE-942, CWE-693, CWE-1021, OWASP A05:2021

<a id="sec-012"></a>

#### 🟡 SEC-012 : Scripts et feuilles de style CDN chargés sans intégrité de sous-ressource (SRI)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:11` |

**Preuve**

```text
index.html:9,11-14 :
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/twitter-bootstrap/3.3.7/css/bootstrap.css">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.4.1/jquery.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/twitter-bootstrap/3.3.7/js/bootstrap.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/lodash.js/4.17.15/lodash.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/moment.js/2.29.1/moment-with-locales.js"></script>
Autres occurrences : inscription.html:8,10-11 (page saisissant les données personnelles et médicales). Aucun attribut integrity ni crossorigin="anonymous".
```

**Remédiation** : Héberger localement les bibliothèques mises à jour ou ajouter les attributs integrity="sha384-..." et crossorigin="anonymous" sur toutes les balises <script> et <link> chargées depuis cdnjs.cloudflare.com dans index.html et inscription.html.

**Références** : CWE-353, CWE-829, OWASP A08:2021

<a id="sec-013"></a>

#### 🔵 SEC-013 : Dépendance bootstrap@3.3.7 en fin de vie affectée par 7 vulnérabilités XSS dont une sans correctif 3.x

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | confirmed | osv-api | `package.json:9` |

**Preuve**

```text
package.json:9 : "bootstrap": "3.3.7" (pinned: true, sans lockfile), également chargée via CDN dans index.html:9,12 (CSS + JS) et inscription.html:8 (CSS). osv-api signale 7 avis MODERATE : CVE-2016-10735, CVE-2018-14040, CVE-2018-14042, CVE-2018-20676, CVE-2018-20677, CVE-2019-8331 (corrigées en 3.4.1) et CVE-2024-6485 (GHSA-vxmc-5x29-h64v, aucun correctif en branche 3.x). Gravité abaissée à low : seule la classe CSS .container est utilisée dans le code actuel, sans composant JS data-* instancié.
```

**Remédiation** : Retirer bootstrap (remplacer la classe .container dans css/style.css et supprimer les inclusions Bootstrap de package.json, index.html et inscription.html) ou migrer vers Bootstrap >= 5.3.3.

**Références** : CVE-2024-6485, GHSA-vxmc-5x29-h64v, CVE-2019-8331, GHSA-9v3m-8fp8-mj99, CVE-2018-14040, CVE-2018-14042, CVE-2018-20676, CVE-2018-20677, CVE-2016-10735

<a id="sec-014"></a>

#### 🔵 SEC-014 : Absence de fichier package-lock.json : dépendances non verrouillées et désynchronisées des CDN

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | confirmed | osv-api | `package.json` |

**Preuve**

```text
raw/audit-01-vitrine/osv_manifest.json : "manifest": "package.json", "lockfile": false. Aucun package-lock.json dans la cible : npm install résout les dépendances non figées (dont http-server: "^14.1.1" et ses transitifs) sans contrôle d'intégrité reproductible, tandis que les bibliothèques front de package.json:9-12 sont chargées séparément via CDN dans le HTML.
```

**Remédiation** : Générer et commiter un package-lock.json (npm install --package-lock-only), installer via npm ci, et unifier la gestion des dépendances front plutôt que de dupliquer package.json et des URL CDN manuelles.

**Références** : CWE-829, CWE-1357, OWASP A08:2021

<a id="sec-015"></a>

#### 🔵 SEC-015 : Journalisation en clair des données personnelles et de santé dans la console navigateur

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `js/inscription.js:23` |

**Preuve**

```text
js/inscription.js:23 : console.log("Inscription :", Object.fromEntries(donnees));
Expose dans la console du navigateur l'ensemble des champs saisis dans inscription.html:33-57 (nom, prénom, date de naissance, e-mail, téléphone, adresse, fichier certificat médical et champ allergies/traitement en cours), lisibles sur un poste partagé ou par une extension.
```

**Remédiation** : Supprimer l'instruction console.log("Inscription :", Object.fromEntries(donnees)); de js/inscription.js:23.

**Références** : CWE-532, OWASP A09:2021


### Accessibilité (15 findings)

> 5/5 fichiers HTML d'interface lus (index.html, inscription.html, galerie.html, contact.html, admin.html), ainsi que css/style.css et les 5 scripts JavaScript (js/main.js, js/inscription.js, js/admin.js, js/ancien-carrousel.js, js/config.js). Contrastes vérifiés avec scripts/contrast.py. Limites de l'analyse statique : absence d'exécution navigateur (Bootstrap 3.3.7 chargé par CDN non inspecté dynamiquement, contraste de .hero-texte sur la vidéo et présence de sous-titres dans presentation-saison-4k.mp4 non vérifiables sans le média distant).

<a id="a11y-001"></a>

#### 🔴 A11Y-001 : Contrôles interactifs (&lt;div> avec onclick) inaccessibles au clavier et aux lecteurs d'écran

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `index.html:19` |

**Preuve**

```text
index.html:19 : <div class="burger" onclick="basculerMenu()">☰</div> (sous 700px dans css/style.css:70-72, #menu est en display: none, rendant toute la navigation principale inaccessible au clavier ; js/main.js:8-10 bascule la classe sans aria-expanded).
Autres occurrences dans index.html :
- index.html:50 : <div class="fleche gauche" onclick="carrouselPrecedent()">‹</div>
- index.html:52 : <div class="fleche droite" onclick="carrouselSuivant()">›</div>
```

**Remédiation** : Remplacer ces <div> cliquables par de vrais éléments <button type="button"> nativement focusables et activables au clavier (Entrée/Espace), avec un nom accessible explicite et aria-expanded sur le menu :
<button type="button" class="burger" aria-label="Menu principal" aria-expanded="false" aria-controls="menu" onclick="basculerMenu()">☰</button>
<button type="button" class="fleche gauche" aria-label="Actualité précédente" onclick="carrouselPrecedent()">‹</button>
<button type="button" class="fleche droite" aria-label="Actualité suivante" onclick="carrouselSuivant()">›</button>
Mettre à jour aria-expanded="true"/"false" dans basculerMenu().

**Références** : WCAG 2.2 — 2.1.1 Clavier (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 7.1, RGAA 4.1 — 7.3

**Correctif proposé** : remplace les div cliquables par des boutons accessibles au clavier · [diff](fixes/A11Y-001.diff) · ⚪ non vérifié (à relire)

<a id="a11y-002"></a>

#### 🟠 A11Y-002 : Six champs de saisie dépourvus d'étiquette &lt;label> dans le formulaire d'inscription

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `inscription.html:33` |

**Preuve**

```text
inscription.html:33 : <input type="text" name="nom" placeholder="Nom" class="obligatoire">
Autres occurrences dans inscription.html (aucun <label>, id ni aria-label ; seul un placeholder est présent) :
- inscription.html:34 : <input type="text" name="prenom" placeholder="Prénom" class="obligatoire">
- inscription.html:35 : <input type="text" name="naissance" placeholder="Date de naissance (JJ/MM/AAAA)" class="obligatoire">
- inscription.html:47 : <input type="email" name="email" placeholder="E-mail" class="obligatoire">
- inscription.html:48 : <input type="tel" name="telephone" placeholder="Téléphone">
- inscription.html:49 : <input type="text" name="adresse" placeholder="Adresse postale">
```

**Remédiation** : Associer chaque champ à un <label for="..."> explicite via un identifiant unique (et indiquer le format attendu dans le label pour la date de naissance) :
<label for="nom">Nom (obligatoire)</label>
<input type="text" id="nom" name="nom" autocomplete="family-name" required>
Appliquer le même patron aux champs prenom, naissance (« Date de naissance (JJ/MM/AAAA) »), email, telephone et adresse.

**Références** : WCAG 2.2 — 1.3.1 Info et relations (A), WCAG 2.2 — 3.3.2 Étiquettes ou instructions (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 11.1

**Correctif proposé** : associe une étiquette à chaque champ du formulaire d'inscription · [diff](fixes/A11Y-002.diff) · ⚪ non vérifié (à relire)

<a id="a11y-003"></a>

#### 🟠 A11Y-003 : Images porteuses d'information et image-lien d'accueil dépourvues d'attribut alt

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `index.html:18` |

**Preuve**

```text
index.html:18 : <a href="index.html"><img src="img/logo.png" class="logo"></a> (seul contenu du lien vers l'accueil, privant aussi le lien d'intitulé accessible).
Autres occurrences dans galerie.html :
- galerie.html:28 : <img src="img/galerie-1.png">
- galerie.html:29 : <img src="img/galerie-2.png">
- galerie.html:30 : <img src="img/galerie-3.png">
- galerie.html:31 : <img src="img/galerie-4.png">
(À noter également : js/ancien-carrousel.js:10 crée new Image() sans définir img.alt.)
```

**Remédiation** : Ajouter un attribut alt pertinent sur le logo d'accueil dans index.html (comme déjà fait sur les autres pages) :
<a href="index.html"><img src="img/logo.png" alt="Club Omnisport des Tilleuls, accueil" class="logo"></a>
Dans galerie.html, renseigner un attribut alt descriptif pour chacune des quatre photos des temps forts de la saison (ex. alt="Match de basket des jeunes au gymnase des Tilleuls").

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), WCAG 2.2 — 2.4.4 Fonction du lien (dans son contexte) (A), RGAA 4.1 — 1.1, RGAA 4.1 — 6.1

<a id="a11y-004"></a>

#### 🟠 A11Y-004 : Champs obligatoires et erreurs de saisie signalés uniquement par la couleur rouge

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `inscription.html:28` |

**Preuve**

```text
inscription.html:28 : <p>Les champs en <span class="rouge">rouge</span> sont obligatoires.</p>
Autres emplacements liés :
- inscription.html:33, 34, 35, 47 : class="obligatoire" sans attribut required ni aria-required="true"
- css/style.css:188-190 : .obligatoire { border: 2px solid #d0021b; }
- js/inscription.js:18-21 : if (manquant) { $(".obligatoire").css("border-color", "#d0021b"); return; } (aucun message d'erreur textuel ni aria-invalid="true" lors d'un oubli)
```

**Remédiation** : Ne pas reposer uniquement sur la couleur rouge : mentionner « (obligatoire) » ou un astérisque expliqué en tête de formulaire dans chaque <label>, ajouter l'attribut HTML required sur les champs concernés, et afficher dans #message-formulaire un message d'erreur explicite listant les champs manquants tout en posant aria-invalid="true" sur les champs en erreur.

**Références** : WCAG 2.2 — 1.4.1 Utilisation de la couleur (A), WCAG 2.2 — 3.3.1 Identification des erreurs (A), WCAG 2.2 — 3.3.2 Étiquettes ou instructions (A), RGAA 4.1 — 3.1, RGAA 4.1 — 11.10

<a id="a11y-005"></a>

#### 🟠 A11Y-005 : Attribut lang absent ou erroné sur l'élément &lt;html> des pages principales

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `index.html:2` |

**Preuve**

```text
index.html:2 : <html> (absence totale d'attribut lang).
Autre occurrence :
- inscription.html:2 : <html lang="en"> alors que le contenu de la page est intégralement rédigé en français (<title>Inscriptions — COT</title>, <h1>Inscription saison 2025-2026</h1>).
```

**Remédiation** : Déclarer la langue principale réelle du document (français) sur la balise racine de index.html et corriger inscription.html :
<html lang="fr">

**Références** : WCAG 2.2 — 3.1.1 Langue de la page (A), RGAA 4.1 — 8.3, RGAA 4.1 — 8.4

<a id="a11y-006"></a>

#### 🟡 A11Y-006 : Suppression globale de l'indicateur visuel de focus clavier (*:focus { outline: none })

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `css/style.css:14` |

**Preuve**

```text
css/style.css:14-16 :
*:focus {
  outline: none;
}
Aucun style :focus ou :focus-visible de remplacement n'est défini dans css/style.css (chargé par index.html, inscription.html, galerie.html, contact.html et admin.html).
```

**Remédiation** : Supprimer la règle *:focus { outline: none; } et définir un contour de focus net et contrasté via :focus-visible :
:focus-visible {
  outline: 3px solid var(--vert);
  outline-offset: 2px;
}
.entete :focus-visible, .pied :focus-visible {
  outline-color: #fff;
}

**Références** : WCAG 2.2 — 2.4.7 Focus visible (AA), RGAA 4.1 — 10.7

<a id="a11y-007"></a>

#### 🟡 A11Y-007 : Cinq combinaisons de couleurs texte/fond avec un ratio de contraste insuffisant

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `css/style.css:100` |

**Preuve**

```text
css/style.css:100-101 (.btn-secondaire, index.html:35 « Je m'inscris ») : background: var(--orange) (#f5a623) ; color: #fff → ratio 2.03:1 (< 4.5:1 et < 3:1).
Autres occurrences vérifiées avec scripts/contrast.py :
- css/style.css:143 (.scores, index.html:69) : color: #aaa sur fond #fff → ratio 2.32:1 (< 4.5:1)
- css/style.css:181 (input::placeholder, inscription.html:33-49) : color: #ccc sur fond #fff → ratio 1.61:1 (< 4.5:1)
- css/style.css:239 (.mentions, index.html:93) : color: #555 sur fond .pied #333 → ratio 1.69:1 (< 4.5:1)
- css/style.css:243 (.mentions a, index.html:93) : color: #666 sur fond .pied #333 → ratio 2.20:1 (< 4.5:1)
```

**Remédiation** : Ajuster les couleurs pour atteindre au moins 4.5:1 :
- .btn-secondaire : utiliser color: #222 sur #f5a623 (ratio 7.85:1) ou assombrir le fond en #a35c00 avec color: #fff (ratio 5.14:1)
- .scores et input::placeholder : utiliser color: #595959 sur #fff (ratio 7.00:1) ou #757575 (ratio 4.61:1)
- .mentions et .mentions a : utiliser color: #ccc (ratio 7.87:1) et color: #dedede avec soulignement (ratio 9.39:1) sur #333.

**Références** : WCAG 2.2 — 1.4.3 Contraste (minimum) (AA), RGAA 4.1 — 3.2

<a id="a11y-008"></a>

#### 🟡 A11Y-008 : Zoom tactile et mise à l'échelle désactivés via la balise meta viewport

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:5` |

**Preuve**

```text
index.html:5 : <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
```

**Remédiation** : Retirer maximum-scale=1 et user-scalable=no afin d'autoriser le zoom jusqu'à 200 % minimum :
<meta name="viewport" content="width=device-width, initial-scale=1">

**Références** : WCAG 2.2 — 1.4.4 Redimensionnement du texte (AA), RGAA 4.1 — 10.4

<a id="a11y-009"></a>

#### 🟡 A11Y-009 : Hiérarchie des titres incohérente sur l'accueil (double &lt;h1> et niveaux sautés)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:40` |

**Preuve**

```text
index.html:33 : <h1>Bougez avec le COT</h1> suivi d'un second <h1> à index.html:40 : <h1>Actualités du club</h1>.
Sauts de niveaux associés :
- js/main.js:53 : var titre = document.createElement("h4"); (injecté dans #actualites sous <h1>, sautant <h2> et <h3>)
- index.html:57 : <h3>Prochains matchs</h3> et index.html:71 : <h3>Nos sections</h3> (sautent le niveau <h2>)
- index.html:74, 79, 84 : <h5>Basket</h5>, <h5>Handball</h5>, <h5>Volley-ball</h5> (sous <h3>, sautant <h4>)
```

**Remédiation** : Conserver un unique <h1> (« Bougez avec le COT ») et structurer les sections sans saut de niveau : passer « Actualités du club », « Prochains matchs » et « Nos sections » en <h2>, puis les titres d'articles (js/main.js:53) et les cartes de sections (« Basket », « Handball », « Volley-ball ») en <h3> (en adaptant le sélecteur h5 dans css/style.css en .section-carte h3).

**Références** : WCAG 2.2 — 1.3.1 Info et relations (A), WCAG 2.2 — 2.4.6 En-têtes et étiquettes (AA), RGAA 4.1 — 9.1

<a id="a11y-010"></a>

#### 🟡 A11Y-010 : Tableau de données des prochains matchs sans cellules d'en-tête &lt;th> ni &lt;caption>

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:58` |

**Preuve**

```text
index.html:58-64 :
<table class="matchs">
  <tr>
    <td><b>Date</b></td>
    <td><b>Section</b></td>
    <td><b>Adversaire</b></td>
    <td><b>Lieu</b></td>
  </tr>
```

**Remédiation** : Structurer l'en-tête du tableau avec <thead> et <th scope="col"> et associer un titre au tableau via <caption> :
<table class="matchs">
  <caption class="sr-only">Prochains matchs du club</caption>
  <thead>
    <tr>
      <th scope="col">Date</th>
      <th scope="col">Section</th>
      <th scope="col">Adversaire</th>
      <th scope="col">Lieu</th>
    </tr>
  </thead>
  <tbody>...</tbody>
</table>

**Références** : WCAG 2.2 — 1.3.1 Info et relations (A), RGAA 4.1 — 5.4, RGAA 4.1 — 5.6

<a id="a11y-011"></a>

#### 🟡 A11Y-011 : Cadre en ligne &lt;iframe> Google Maps dépourvu d'attribut title

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `contact.html:32` |

**Preuve**

```text
contact.html:32-34 :
<iframe class="carte"
  src="https://www.google.com/maps/embed/v1/place?key=AIza***&q=Montreuil"
  width="600" height="400"></iframe>
```

**Remédiation** : Ajouter un attribut title décrivant clairement le contenu du cadre :
<iframe class="carte" title="Carte de localisation du Club Omnisport des Tilleuls à Montreuil" src="..." width="600" height="400"></iframe>

**Références** : WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), WCAG 2.2 — 2.4.1 Contourner des blocs (A), RGAA 4.1 — 2.1

<a id="a11y-012"></a>

#### 🟡 A11Y-012 : Contenus en mouvement ou rafraîchis automatiquement sans contrôle de pause ou d'arrêt

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:31` |

**Preuve**

```text
index.html:31 : <video src="https://media.club-tilleuls.example/video/presentation-saison-4k.mp4" autoplay loop muted playsinline></video> (lecture automatique en boucle sans bouton pause/arrêt).
Autre occurrence :
- js/main.js:105 : setInterval(rafraichirScores, CONFIG.rafraichissementScores); (rafraîchissement automatique de #scores-direct toutes les 2 secondes sans contrôle utilisateur).
```

**Remédiation** : Ajouter un bouton accessible permettant de mettre en pause/relancer la vidéo d'en-tête ainsi que le rafraîchissement automatique des scores, et désactiver autoplay lorsque window.matchMedia('(prefers-reduced-motion: reduce)').matches est vrai.

**Références** : WCAG 2.2 — 2.2.2 Mettre en pause, arrêter, masquer (A), RGAA 4.1 — 13.8

<a id="a11y-013"></a>

#### 🟡 A11Y-013 : Messages d'état dynamiques injectés sans région aria-live ni rôle ARIA d'état

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `inscription.html:62` |

**Preuve**

```text
inscription.html:62 : <p id="message-formulaire"></p> (mis à jour dynamiquement dans js/inscription.js:32,38 après l'envoi asynchrone du formulaire).
Autre occurrence :
- index.html:47 : <p id="resultat-recherche"></p> (mis à jour dans js/main.js:27-28 avec le nombre de résultats).
```

**Remédiation** : Ajouter role="status" et aria-live="polite" sur les conteneurs de retour dynamique afin que les lecteurs d'écran annoncent le résultat sans déplacer le focus :
<p id="message-formulaire" role="status" aria-live="polite"></p>
<p id="resultat-recherche" role="status" aria-live="polite"></p>

**Références** : WCAG 2.2 — 4.1.3 Messages d'état (AA), RGAA 4.1 — 7.1

<a id="a11y-014"></a>

#### 🟡 A11Y-014 : Intitulés de liens « En savoir plus » répétés sans contexte programmatique

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:76` |

**Preuve**

```text
index.html:76 : <a href="contact.html">En savoir plus</a> (enfant direct de <div class="section-carte">, non rattaché programmatiquement au titre <h5>Basket</h5>).
Autres occurrences identiques :
- index.html:81 : <a href="contact.html">En savoir plus</a> (carte Handball)
- index.html:86 : <a href="contact.html">En savoir plus</a> (carte Volley-ball)
```

**Remédiation** : Rendre chaque intitulé de lien explicite par lui-même ou le compléter avec la section concernée :
<a href="contact.html">En savoir plus<span class="sr-only"> sur la section Basket</span></a>
(Idem pour Handball et Volley-ball.)

**Références** : WCAG 2.2 — 2.4.4 Fonction du lien (dans son contexte) (A), RGAA 4.1 — 6.1

<a id="a11y-015"></a>

#### 🔵 A11Y-015 : Information d'accès PMR masquée visuellement par erreur via la classe .sr-only

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `contact.html:27` |

**Preuve**

```text
contact.html:27 : <p class="sr-only">Le gymnase est accessible aux personnes à mobilité réduite par l'entrée latérale.</p>
css/style.css:217-227 définit .sr-only en masquage visuel (width: 1px; height: 1px; clip: rect(0, 0, 0, 0)), rendant cette consigne invisible aux personnes à mobilité réduite voyantes.
```

**Remédiation** : Réserver .sr-only aux alternatives textuelles d'éléments déjà visibles à l'écran, et retirer class="sr-only" sur cette information afin qu'elle soit lisible par tous les visiteurs :
<p>Le gymnase est accessible aux personnes à mobilité réduite par l'entrée latérale.</p>

**Références** : WCAG 2.2 — 1.3.1 Info et relations (A), RGAA 4.1 — 10.2


### Green IT (12 findings)

> Analyse combinant l'inventaire déterministe (raw/audit-01-vitrine/green_inventory.json : poids/formats d'images et tailles npm du registre) et l'inspection statique complète des fichiers du dépôt cible (index.html, galerie.html, contact.html, inscription.html, admin.html, css/style.css, js/config.js, js/main.js, js/ancien-carrousel.js, js/inscription.js, js/admin.js, nginx.conf, package.json, img/*). Limites : analyse statique sans exécution ni profilage navigateur réel ; le poids exact de la vidéo distante 4K, des tuiles Google Maps, des polices Google Fonts, des bundles CDN et des réponses de l'API (api.club-tilleuls.example) n'est pas mesurable hors ligne ; les tailles npm proviennent des métadonnées du registre.

<a id="green-001"></a>

#### 🟠 GREEN-001 : Quatre photographies PNG très lourdes dans la galerie (10,3 Mo cumulés)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | scan.sh | `img/galerie-2.png` |

**Preuve**

```text
green_inventory.json (heavy_images) :
- img/galerie-2.png : 2 914 882 octets (2 846 Ko, 1200×900 px, format png)
- img/galerie-3.png : 2 913 345 octets (2 845 Ko, 1200×900 px, format png)
- img/galerie-4.png : 2 544 253 octets (2 484 Ko, 1200×900 px, format png)
- img/galerie-1.png : 2 207 249 octets (2 155 Ko, 1200×900 px, format png)
Total : 10 579 729 octets (~10,33 Mo). Toutes référencées sur galerie.html:28-31 (<img src="img/galerie-1.png"> à <img src="img/galerie-4.png">) dans une grille à 2 colonnes (css/style.css:194-202).
```

**Remédiation** : Convertir ces quatre photographies en AVIF et WebP (avec repli JPEG optimisé via <picture>), générer des variantes adaptées à la largeur d'affichage d'une colonne (srcset/sizes, ex. 600w et 1200w) et renseigner width="1200" height="900" pour abaisser le poids total de la galerie sous ~400 Ko.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Contenus : optimiser le format, la compression et le dimensionnement des images, https://web.dev/articles/choose-the-right-image-format

<a id="green-002"></a>

#### 🟠 GREEN-002 : Logo PNG de 857 Ko (800×800 px) chargé sur toutes les pages publiques pour un rendu de 56 px

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | scan.sh | `img/logo.png` |

**Preuve**

```text
green_inventory.json : {"file": "img/logo.png", "size_bytes": 878462, "size_kb": 857, "format": "png"} (800×800 px). Chargé dans l'en-tête commun sur les 4 pages publiques : index.html:18, inscription.html:15, galerie.html:12 et contact.html:12 (<img src="img/logo.png" ... class="logo">), alors qu'il est affiché à 56 px de haut dans css/style.css:45-47 (.logo { height: 56px; }).
```

**Remédiation** : Remplacer le logo par un fichier vectoriel SVG optimisé (< 5 Ko) ou une image WebP/PNG redimensionnée à 112×112 px (densité 2x pour 56 px, < 15 Ko) en précisant width="56" height="56" sur chaque balise <img>.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Contenus : adapter la résolution et le format des images récurrentes du gabarit, https://web.dev/articles/serve-responsive-images

<a id="green-003"></a>

#### 🟠 GREEN-003 : Vidéo promotionnelle 4K en lecture automatique et en boucle sur la page d'accueil

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `index.html:31` |

**Preuve**

```text
index.html:31 : <video src="https://media.club-tilleuls.example/video/presentation-saison-4k.mp4" autoplay loop muted playsinline></video>
Utilisée comme simple fond décoratif du bandeau .hero (height: 70vh dans css/style.css:77-87), lancée automatiquement en boucle y compris sur mobile (playsinline), sans image poster, sans preload="none" et sans prise en compte de prefers-reduced-motion.
```

**Remédiation** : Remplacer cette vidéo décorative par une image fixe WebP/AVIF optimisée ; si la vidéo doit être conservée, retirer autoplay et loop, ajouter preload="none" et un attribut poster léger, encoder le flux en 720p/1080p (AV1 ou WebM/VP9 sans piste audio) et ne pas la charger lorsque prefers-reduced-motion: reduce ou Save-Data est activé.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Contenus : proscrire la lecture automatique de vidéos décoratives et limiter leur résolution, https://web.dev/articles/fast-playback-with-preload

<a id="green-004"></a>

#### 🟠 GREEN-004 : Cinq appels HTTP identiques en boucle vers /actualites avec filtrage côté client

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `js/main.js:33` |

**Preuve**

```text
js/main.js:32-45 :
function chargerActualites() {
  var promesses = CONFIG.categories.map(function (categorie) {
    return fetch(CONFIG.apiUrl + "/actualites")
      .then(function (r) { return r.json(); })
      .then(function (toutes) {
        return toutes.filter(function (a) { return a.categorie === categorie; });
      });
  });
  return Promise.all(promesses).then(...);
}
CONFIG.categories compte 5 entrées (js/config.js:8 : ["basket", "handball", "volley", "badminton", "vie-du-club"]) : la totalité des actualités (sans pagination ni paramètre de filtre) est téléchargée 5 fois à chaque chargement de index.html.
```

**Remédiation** : Remplacer la boucle CONFIG.categories.map(...) par un seul appel fetch(CONFIG.apiUrl + "/actualites?limit=20") paginé côté API, puis filtrer les catégories autorisées localement en une seule passe avec un Set.

**Références** : creedengo GCI72 — Avoid SQL request in loop, creedengo GCI13 — Prefer API collections with pagination, RGESN (référentiel général d'écoconception de services numériques) — Frontend / Backend : éviter les requêtes réseau redondantes en boucle et paginer les listes

<a id="green-005"></a>

#### 🟠 GREEN-005 : Polling HTTP toutes les 2 secondes sur /scores/direct sans arrêt en arrière-plan

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `js/main.js:105` |

**Preuve**

```text
js/config.js:7 : rafraichissementScores: 2000,
js/main.js:84-93 et 104-105 :
function rafraichirScores() {
  fetch(CONFIG.apiUrl + "/scores/direct")
    .then(function (r) { return r.json(); })
    ...
    .catch(function () {});
}
rafraichirScores();
setInterval(rafraichirScores, CONFIG.rafraichissementScores);
Déclenche 30 requêtes/minute (1 800/heure par onglet) en continu, même lorsque l'onglet est masqué (aucun écouteur visibilitychange), hors période de match ou en cas d'échec réseau.
```

**Remédiation** : Remplacer ce polling intensif par un flux Server-Sent Events (EventSource), un bouton d'actualisation manuelle, ou un rafraîchissement espacé (ex. 30 à 60 s uniquement les jours de match) mis en pause dès que document.hidden vaut true (événement visibilitychange) avec backoff exponentiel sur erreur.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend : éviter le polling fréquent et suspendre les traitements en arrière-plan, https://developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API

**Correctif proposé** : espace le polling des scores à 30 s et le suspend en arrière-plan · [diff](fixes/GREEN-005.diff) · ⚪ non vérifié (à relire)

<a id="green-006"></a>

#### 🟠 GREEN-006 : Cache HTTP interdit sur les images (no-store) et compression gzip désactivée dans Nginx

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `nginx.conf:17` |

**Preuve**

```text
nginx.conf:16-20 :
    location /img/ {
        add_header Cache-Control "no-store";
    }

    gzip off;
Cache-Control "no-store" force le retéléchargement systématique des images (dont img/logo.png de 857 Ko à chaque navigation entre pages et les 10,3 Mo de la galerie). Aucun en-tête de cache n'est configuré sur /css/ et /js/, et gzip off désactive la compression HTTP des contenus textuels.
```

**Remédiation** : Configurer un cache navigateur long sur les ressources statiques (/img/, /css/, /js/) avec expires 30d; add_header Cache-Control "public, max-age=2592000"; (avec versionnement des fichiers), et activer gzip on; gzip_comp_level 5; gzip_types text/plain text/css application/javascript application/json image/svg+xml; (ou Brotli).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Hébergement / Backend : activer la mise en cache HTTP et la compression des réponses, https://web.dev/articles/http-cache

<a id="green-007"></a>

#### 🟡 GREEN-007 : Quatre dépendances lourdes (moment, lodash, jquery, bootstrap) pour un usage minimal

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | scan.sh | `package.json:8` |

**Preuve**

```text
green_inventory.json (dependencies.heaviest) et package.json:8-13 :
- moment 2.29.1 (size_kb: 4111) : utilisé uniquement pour 2 formatages de date (js/main.js:3,56 et js/inscription.js:31,34) alors qu'un helper natif formaterDate() est déjà présent ;
- lodash 4.17.15 (size_kb: 1368) : importé globalement (index.html:13) pour 3 appels triviaux _.filter, _.flatten, _.sortBy (js/main.js:24,41,51) ;
- jquery 3.4.1 (size_kb: 1264) : utilisé seulement dans js/main.js:67 et js/inscription.js:10-38 alors que fetch et les sélecteurs DOM natifs sont déjà utilisés ;
- bootstrap 3.3.7 : seule la classe .container est employée dans le HTML et bootstrap.js (index.html:12) n'est jamais utilisé.
```

**Remédiation** : Supprimer moment, lodash, jquery et bootstrap de package.json et des pages HTML : utiliser Intl.DateTimeFormat("fr-FR", { dateStyle: "full" }), les méthodes natives Array.prototype.filter / .flat() / .slice().sort(), les API DOM standard (querySelector, addEventListener, textContent) et définir .container directement dans css/style.css.

**Références** : creedengo GCI9 — No import all from library, RGESN (référentiel général d'écoconception de services numériques) — Architecture / Frontend : limiter les bibliothèques tierces et privilégier les fonctions natives

<a id="green-008"></a>

#### 🟡 GREEN-008 : Scripts et styles CDN non minifiés et bloquants dans &lt;head> (dont moment-with-locales.js)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:11` |

**Preuve**

```text
index.html:9,11-14 :
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/twitter-bootstrap/3.3.7/css/bootstrap.css">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.4.1/jquery.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/twitter-bootstrap/3.3.7/js/bootstrap.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/lodash.js/4.17.15/lodash.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/moment.js/2.29.1/moment-with-locales.js"></script>
Et inscription.html:8,10-11 (bootstrap.css, jquery.js, moment-with-locales.js). Les fichiers servis ne sont pas minifiés, moment-with-locales.js embarque toutes les locales mondiales pour n'utiliser que "fr", et les balises <script> sans defer bloquent l'analyse du document.
```

**Remédiation** : Retirer les bibliothèques inutiles (cf. GREEN-007) ; pour toute ressource conservée, servir uniquement des fichiers minifiés (.min.js / .min.css) auto-hébergés, sans locales superflues, et ajouter l'attribut defer sur les scripts placés dans <head>.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend : minifier les ressources CSS/JS et éviter les scripts bloquants, https://web.dev/articles/efficiently-load-third-party-javascript

<a id="green-009"></a>

#### 🟡 GREEN-009 : Chargement de quatre familles Google Fonts et de plages complètes de graisses sur quatre pages

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:8` |

**Preuve**

```text
index.html:8, galerie.html:7, contact.html:7 et inscription.html:7 :
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@100..900&family=Open+Sans:wght@300..800&family=Bebas+Neue&family=Pacifico&display=swap">
Dans css/style.css, seules Open Sans (400, 600) et Montserrat (700) servent globalement ; Bebas Neue (h5, css/style.css:30) et Pacifico (.hero-texte, css/style.css:94) ne sont utilisées que sur index.html mais sont chargées sur 3 autres pages. De plus, <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin> est absent.
```

**Remédiation** : Limiter le site à 1 ou 2 polices (ou des polices système system-ui, sans-serif), restreindre les graisses demandées aux seules valeurs utilisées (400, 600, 700), retirer Pacifico et Bebas Neue des pages qui ne les utilisent pas, et auto-héberger des fichiers WOFF2 sous-ensemblés (latin).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend : limiter les polices web, les graisses et sous-ensembler les jeux de caractères, https://web.dev/articles/font-best-practices

<a id="green-010"></a>

#### 🟡 GREEN-010 : Absence de chargement différé (loading="lazy") sur l'iframe Google Maps et les images de galerie

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `contact.html:32` |

**Preuve**

```text
- contact.html:32-34 : <iframe class="carte" src="https://www.google.com/maps/embed/v1/place?key=AIza***&q=Montreuil" width="600" height="400"></iframe> (sans loading="lazy", chargeant immédiatement les scripts et tuiles Google Maps) ;
- galerie.html:28-31,37 : <img src="img/galerie-1.png"> à <img src="img/galerie-4.png"> et <img src="img/vague.svg" alt="" class="separateur"> sans attribut loading="lazy" ni decoding="async".
```

**Remédiation** : Ajouter loading="lazy" sur l'<iframe> de contact.html (ou mieux, la remplacer par une image de plan statique / une façade chargée au clic) et ajouter loading="lazy" decoding="async" sur les images hors premier écran de galerie.html.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend : différer le chargement des médias et composants tiers hors écran, https://web.dev/articles/iframe-lazy-loading

<a id="green-011"></a>

#### 🔵 GREEN-011 : Écouteur scroll non bridé interrogeant le DOM et recalculant la mise en page à chaque défilement

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `js/main.js:96` |

**Preuve**

```text
js/main.js:96-101 :
window.addEventListener("scroll", function () {
  document.querySelectorAll(".section-carte").forEach(function (carte) {
    var rect = carte.getBoundingClientRect();
    carte.style.opacity = rect.top < window.innerHeight ? 1 : 0.3;
  });
});
Réexécute document.querySelectorAll(".section-carte") à chaque événement scroll sans { passive: true } et alterne lectures géométriques (getBoundingClientRect) et écritures de style dans la boucle (layout thrashing).
```

**Remédiation** : Remplacer l'écouteur scroll par un IntersectionObserver unique initialisé sur la liste mise en cache des éléments .section-carte et piloter l'opacité via l'ajout d'une classe CSS.

**Références** : creedengo GCI11 — Disallow multiple access of same DOM element, RGESN (référentiel général d'écoconception de services numériques) — Frontend : éviter les accès DOM répétés et privilégier IntersectionObserver

<a id="green-012"></a>

#### 🔵 GREEN-012 : Chargement d'un script mort (js/ancien-carrousel.js) et duplication de code utilitaire

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `index.html:97` |

**Preuve**

```text
index.html:97 : <script src="js/ancien-carrousel.js"></script> charge js/ancien-carrousel.js (38 lignes définissant CarrouselEquipes, commenté "Carrousel de la saison 2022"), qui n'est appelé nulle part dans le projet (le carrousel actif repose sur afficherCarrousel() dans js/main.js:64-81). Par ailleurs, la fonction formaterDate(dateIso) est dupliquée à l'identique dans js/main.js:12-17 et js/inscription.js:3-8.
```

**Remédiation** : Supprimer <script src="js/ancien-carrousel.js"></script> de index.html:97 ainsi que le fichier inutilisé js/ancien-carrousel.js, et factoriser (ou remplacer par Intl.DateTimeFormat) la fonction formaterDate.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Code / Frontend : éliminer le code mort et les requêtes de scripts inutilisés


## Couverture et méthode

| Outil | Statut | Version |
|---|---|---|
| trivy | ❌ missing |  |
| semgrep | ❌ missing |  |
| osv-scanner | ❌ missing |  |
| osv-api | ✅ ok |  |
| a11y-inventory | ✅ ok |  |
| green-inventory | ✅ ok |  |

1. **Scanners déterministes** (`scripts/scan.sh`) : Trivy, Semgrep, OSV-Scanner, API OSV (package.json sans lockfile), inventaires a11y et green → [`raw/audit-01-vitrine/`](../../raw/audit-01-vitrine/).
2. **Sous-agents LLM** (`.claude/agents/`) : trient les sorties d'outils, éliminent les faux positifs, vérifient l'exploitabilité dans le code et complètent par une lecture ciblée → `results/audit-01-vitrine/<axe>.json`.
3. **Validation et fusion** (`scripts/report.py`) : schéma (jsonschema), fichier et ligne cités vérifiés dans la cible, findings invalides écartés → ce rapport.

**Confiance** : `confirmed` = signalé par un outil et vérifié ; `likely` = très probable ; `possible` = à vérifier. Un finding issu uniquement de la lecture du code (`source: llm`) ne dépasse jamais `likely`.
Périmètre exclu : .git, node_modules, vendor, bower_components, test, tests, __tests__, spec, e2e, cypress, coverage, .venv, venv, __pycache__, devDependencies (sauf justification).
