# Rapport d'audit : `projets/audit-01-vitrine`

| | |
|---|---|
| Cible | `projets/audit-01-vitrine` (git@github.com:Estebanmrq/hackaton-onepoint-AI.git @ cf97c2e) |
| Scan | 2026-12-04T10:32:56Z |
| Agent / modèle | Codex |
| Rapport généré | 2026-12-04T13:52:49Z |
| Findings retenus | **44** |

## Résumé exécutif

**Risque global critique** : 44 points retenus, dont 3 critiques, 37 majeurs (14 high, 23 medium) et 4 mineurs (4 low).

**Trois actions prioritaires :**
1. Sécuriser l'espace bénévoles et les données personnelles/médicales : déplacer l'authentification côté serveur, révoquer les secrets exposés dans le code client et imposer HTTPS (SEC-001, SEC-002, SEC-005).
2. Rendre les parcours essentiels utilisables au clavier et au lecteur d'écran : remplacer les boutons en `<div>` par de vrais `<button>` et associer des `<label>` aux champs du formulaire d'inscription (A11Y-001, A11Y-002).
3. Réduire massivement le poids et les requêtes réseau : compresser et convertir les images (plus de 11 Mo au total), supprimer le polling permanent et remplacer les dépendances lourdes (GREEN-001, GREEN-002, GREEN-007).

- **Sécurité** : 14 points (2 critical, 3 high, 7 medium, 2 low), marqués par une authentification contournable côté client, une clé API et un mot de passe en dur, deux failles XSS DOM, des échanges en HTTP clair, une configuration Nginx permissive et 4 dépendances npm vulnérables.
- **Accessibilité** : 15 points (1 critical, 4 high, 9 medium, 1 low), bloquant la navigation et les formulaires au clavier et au lecteur d'écran, avec de multiples échecs de contraste vérifiés.
- **Green IT** : 15 points (7 high, 7 medium, 1 low), pénalisés par des images PNG surdimensionnées, une vidéo 4K en lecture automatique, du polling continu, l'absence de cache/compression Nginx et des librairies lourdes chargées sur chaque page.
- **Limites** : analyse statique sans lancer le site ni accéder au code serveur de l'API externe (`api.club-tilleuls.example`). Les scanners Trivy, Semgrep et OSV-Scanner étaient absents sur ce poste et ont été compensés par l'API OSV (`package.json` sans lockfile) et une revue manuelle exhaustive. Aucun point n'a été rejeté à la validation.

## Compteurs par axe et par gravité

| Axe | 🔴 critical | 🟠 high | 🟡 medium | 🔵 low | ⚪ info | Total |
|---|---:|---:|---:|---:|---:|---:|
| Sécurité | 2 | 3 | 7 | 2 | 0 | **14** |
| Accessibilité | 1 | 4 | 9 | 1 | 0 | **15** |
| Green IT | 0 | 7 | 7 | 1 | 0 | **15** |
| **Total** | **3** | **14** | **23** | **4** | **0** | **44** |

Échelle du sujet : 🔴 critical = **critique** · 🟠 high et 🟡 medium = **majeure** · 🔵 low et ⚪ info = **mineure**.

## Top 10 (tous axes confondus)

| # | Gravité | Axe | ID | Problème | Emplacement | Source | Confiance |
|---:|---|---|---|---|---|---|---|
| 1 | 🔴 critical | Sécurité | [SEC-001](#sec-001) | Authentification espace bénévoles côté client contournable et liens d'export sensibles dans le DOM | `js/admin.js:6` | llm | likely |
| 2 | 🔴 critical | Sécurité | [SEC-002](#sec-002) | Secrets sensibles (clé API Brevo et mot de passe bénévoles) exposés en dur côté client | `js/config.js:5` | llm | likely |
| 3 | 🔴 critical | Accessibilité | [A11Y-001](#a11y-001) | Contrôles interactifs en &lt;div> (onclick) inaccessibles au clavier et sans rôle de bouton | `index.html:19` | llm | likely |
| 4 | 🟠 high | Green IT | [GREEN-001](#green-001) | Images de la galerie en PNG non compressé totalisant 10,3 Mo | `img/galerie-2.png` | scan.sh | confirmed |
| 5 | 🟠 high | Green IT | [GREEN-002](#green-002) | Logo PNG de 857 Ko chargé sur toutes les pages publiques pour un affichage à 56 px | `img/logo.png` | scan.sh | confirmed |
| 6 | 🟠 high | Green IT | [GREEN-007](#green-007) | Dépendance lourde moment (4 111 Ko) chargée avec toutes les locales pour deux formatages de date | `package.json:12` | scan.sh | confirmed |
| 7 | 🟠 high | Sécurité | [SEC-003](#sec-003) | XSS DOM réfléchi via le paramètre d'URL q injecté dans innerHTML | `js/main.js:27` | llm | likely |
| 8 | 🟠 high | Sécurité | [SEC-004](#sec-004) | XSS DOM via l'injection non échappée de données API dans jQuery.html() | `js/main.js:67` | llm | likely |
| 9 | 🟠 high | Sécurité | [SEC-005](#sec-005) | Transmission en clair (HTTP) des données personnelles et médicales et serveur Nginx sans TLS | `js/config.js:3` | llm | likely |
| 10 | 🟠 high | Accessibilité | [A11Y-002](#a11y-002) | Six champs du formulaire d'inscription dépourvus d'étiquette &lt;label> | `inscription.html:33` | llm | likely |

## Correctifs proposés

**3 correctifs proposés** : 0 vérifiés par un outil, 0 toujours signalés, 3 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/codex-audit-01-vitrine`, branche `fix/codex-audit-01-vitrine`, un commit par finding). **Le code de `projets/audit-01-vitrine` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-01-vitrine results/codex-audit-01-vitrine/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-003 | high | Construire le résultat de recherche sans HTML non fiable (`1b7e8d2`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `js/main.js` (+6/−2) | [SEC-003.diff](fixes/SEC-003.diff) |
| A11Y-002 | high | Associer des étiquettes aux champs du formulaire (`fdb72a6`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `inscription.html` (+12/−6) | [A11Y-002.diff](fixes/A11Y-002.diff) |
| GREEN-004 | high | Espacer et suspendre le rafraîchissement des scores (`2dac4db`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `js/main.js` (+12/−1) | [GREEN-004.diff](fixes/GREEN-004.diff) |

Détail et diffs : [`fixes/FIXES.md`](fixes/FIXES.md).

## Détail par axe

### Sécurité (14 findings)

> Outils exécutés : osv-api (ok, 4 dépendances directes dans package.json sans lockfile via raw/audit-01-vitrine/osv_manifest.json). Outils absents sur ce poste Windows : trivy, semgrep et osv-scanner (missing) ; compensés par une revue manuelle complète de tous les fichiers sources et de configuration de projets/audit-01-vitrine/ (nginx.conf, package.json, README.md, 5 pages .html, 5 scripts js/*.js, css/style.css, img/vague.svg). Écartés : devDependencies (http-server@^14.1.1, utilisé uniquement en local) et js/ancien-carrousel.js (code mort non appelé sans sink injectable, relève de l'axe Green IT). Limites : le code serveur de l'API (api.club-tilleuls.example : /actualites, /scores/direct, /inscriptions, /contact, /export/*) n'est pas présent dans le dépôt ; le contrôle d'accès serveur sur les exports, la validation des PDF uploadés et la protection CSRF n'ont pas pu être vérifiés.

<a id="sec-001"></a>

#### 🔴 SEC-001 : Authentification espace bénévoles côté client contournable et liens d'export sensibles dans le DOM

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `js/admin.js:6` |

**Preuve**

```text
js/admin.js:5-8 et 14-16 :
  var saisie = document.getElementById("mot-de-passe").value;
  if (saisie === CONFIG.motDePasseBenevoles) {
    localStorage.setItem("benevole", "oui");
    document.getElementById("tableau-bord").hidden = false;
...
if (localStorage.getItem("benevole") === "oui") {
  document.getElementById("tableau-bord").hidden = false;
}

Autres emplacements :
- admin.html:19-22 : les liens vers les exports de données personnelles et de santé (https://api.club-tilleuls.example/export/inscriptions.csv et /export/certificats.zip) sont déjà présents en clair dans le HTML (<section id="tableau-bord" hidden>).
- js/config.js:9 : motDePasseBenevoles: "Till***" exposé côté client.
```

**Remédiation** : Déplacer intégralement l'authentification et le contrôle d'accès côté serveur (session sécurisée avec cookie HttpOnly, Secure et SameSite=Strict, hachage bcrypt/Argon2 côté serveur). Supprimer motDePasseBenevoles de js/config.js, ne plus s'appuyer sur localStorage ou l'attribut HTML hidden, et exiger une authentification serveur vérifiée avant de servir /export/inscriptions.csv et /export/certificats.zip.

**Références** : CWE-602, CWE-287, CWE-306, OWASP A01:2021, OWASP A07:2021

<a id="sec-002"></a>

#### 🔴 SEC-002 : Secrets sensibles (clé API Brevo et mot de passe bénévoles) exposés en dur côté client

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `js/config.js:5` |

**Preuve**

```text
js/config.js:4-5 et 9 (servi publiquement à tous les visiteurs dans index.html:96, inscription.html:70 et admin.html:26) :
  googleMapsKey: "AIza***",
  brevoApiKey: "xkey***",
  ...
  motDePasseBenevoles: "Till***",

Autre emplacement : contact.html:33 embarque la même clé Google Maps (key=AIza***). La clé privée Brevo (xkey***) permet d'envoyer des e-mails et d'accéder aux contacts du club sans authentification.
```

**Remédiation** : Révoquer et régénérer immédiatement la clé API Brevo ainsi que le mot de passe bénévoles. Retirer brevoApiKey et motDePasseBenevoles du dépôt et du JavaScript client : stocker les secrets dans des variables d'environnement côté serveur et faire transiter les appels Brevo par le backend. Restreindre googleMapsKey dans Google Cloud Console au domaine du site (HTTP Referrer) et à la seule Maps Embed API.

**Références** : CWE-798, CWE-312, OWASP A02:2021, OWASP A07:2021

<a id="sec-003"></a>

#### 🟠 SEC-003 : XSS DOM réfléchi via le paramètre d'URL q injecté dans innerHTML

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `js/main.js:27` |

**Preuve**

```text
js/main.js:21-28 :
  var q = new URLSearchParams(location.search).get("q");
  if (!q) return;
  document.getElementById("champ-recherche").value = q;
  ...
  document.getElementById("resultat-recherche").innerHTML =
    trouvees.length + " résultat(s) pour <strong>" + q + "</strong>";
```

**Remédiation** : Remplacer innerHTML par une construction DOM sûre avec textContent : vider #resultat-recherche, ajouter un nœud texte pour le compteur puis un élément <strong> dont la propriété textContent reçoit q. Compléter par une politique Content-Security-Policy restrictive côté Nginx.

**Références** : CWE-79, OWASP A03:2021

**Correctif proposé** : Construire le résultat de recherche sans HTML non fiable · [diff](fixes/SEC-003.diff) · ⚪ non vérifié (à relire)

<a id="sec-004"></a>

#### 🟠 SEC-004 : XSS DOM via l'injection non échappée de données API dans jQuery.html()

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `js/main.js:67` |

**Preuve**

```text
js/main.js:64-71 :
function afficherCarrousel() {
  var a = actualites[indexCarrousel];
  if (!a) return;
  $("#carrousel-contenu").html(
    '<img src="' + a.image + '" alt="">' +
    "<p>" + a.titre + " — " + formaterDate(a.date) + "</p>"
  );
}
Les champs a.image et a.titre proviennent de fetch(CONFIG.apiUrl + "/actualites") (js/main.js:34, en HTTP non chiffré), exposant tous les visiteurs de la page d'accueil à un XSS stocké ou injecté en MitM, alors qu'afficherActualites() (lignes 54-58) utilise textContent.
```

**Remédiation** : Remplacer $("#carrousel-contenu").html(...) par createElement("img") et createElement("p") avec textContent pour a.titre et la date. Valider le schéma d'URL de a.image (autoriser uniquement https:// ou chemin relatif sûr) avant de l'affecter à img.src.

**Références** : CWE-79, OWASP A03:2021

<a id="sec-005"></a>

#### 🟠 SEC-005 : Transmission en clair (HTTP) des données personnelles et médicales et serveur Nginx sans TLS

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `js/config.js:3` |

**Preuve**

```text
js/config.js:3 :
  apiUrl: "http://api.club-tilleuls.example",

Autres emplacements :
- js/inscription.js:25 : fetch(CONFIG.apiUrl + "/inscriptions", { method: "POST", body: donnees }) transmet en clair nom, prénom, naissance, e-mail, téléphone, adresse, certificat médical PDF et allergies/traitements (inscription.html:33-57).
- contact.html:37 : <form id="form-contact" action="http://api.club-tilleuls.example/contact" method="post">
- nginx.conf:2 : listen 80; (aucun bloc listen 443 ssl, aucune redirection HTTPS ni en-tête Strict-Transport-Security).
```

**Remédiation** : Passer CONFIG.apiUrl et l'attribut action de contact.html en https://api.club-tilleuls.example. Configurer TLS (listen 443 ssl http2, TLS 1.2/1.3) dans nginx.conf, rediriger le port 80 vers HTTPS (return 301 https://$host$request_uri;) et ajouter l'en-tête Strict-Transport-Security.

**Références** : CWE-319, CWE-523, OWASP A02:2021

<a id="sec-006"></a>

#### 🟡 SEC-006 : Dépendance vulnérable jquery@3.4.1 (2 CVE XSS sur les méthodes DOM HTML)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:10` |

**Preuve**

```text
package.json:10 : "jquery": "3.4.1" (version exacte, pinned=true ; sans lockfile).
Signal osv-api : 2 vulnérabilités MODERATE (CVE-2020-11022, CVE-2020-11023), corrigées en 3.5.0.
Usage confirmé dans le code : chargé via CDN en version 3.4.1 dans index.html:11 et inscription.html:10, et méthode vulnérable .html() appelée directement dans js/main.js:67.
```

**Remédiation** : Mettre à jour jquery vers >= 3.5.0 (recommandé : 3.7.1) dans package.json et dans les balises <script> CDN de index.html:11 et inscription.html:10, ou remplacer les appels jQuery restants par les API DOM natives.

**Références** : CVE-2020-11022, CVE-2020-11023, GHSA-gxr4-xjj5-5px2, GHSA-jpcq-cgw6-v4j6, CWE-79, OWASP A06:2021

<a id="sec-007"></a>

#### 🟡 SEC-007 : Dépendance vulnérable lodash@4.17.15 (5 CVE : injection de code, pollution de prototype, ReDoS)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:11` |

**Preuve**

```text
package.json:11 : "lodash": "4.17.15" (version exacte, pinned=true ; sans lockfile).
Signal osv-api : 5 vulnérabilités dont 3 HIGH (CVE-2021-23337, CVE-2020-8203, CVE-2026-4800) et 2 MODERATE (CVE-2020-28500, CVE-2025-13465), corrigées jusqu'en 4.18.0.
Usage confirmé : chargé via CDN dans index.html:13 ; js/main.js utilise _.filter (ligne 24), _.flatten (ligne 41) et _.sortBy (ligne 51). Gravité abaissée d'un cran (HIGH → medium) car les fonctions spécifiquement vulnérables (_.template, _.zipObjectDeep, _.trim, _.unset/_.omit/_.pullAt) ne sont pas appelées dans le code actuel.
```

**Remédiation** : Mettre à jour lodash vers >= 4.18.0 dans package.json et index.html:13, ou supprimer totalement la dépendance en remplaçant _.filter, _.flatten et _.sortBy par les méthodes natives Array.prototype.filter, flat et sort.

**Références** : CVE-2026-4800, CVE-2021-23337, CVE-2020-8203, CVE-2025-13465, CVE-2020-28500, GHSA-r5fr-rjxr-66jc, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw, CWE-94, CWE-1321, OWASP A06:2021

<a id="sec-008"></a>

#### 🟡 SEC-008 : Dépendance vulnérable moment@2.29.1 (2 CVE : ReDoS au parsing de dates et path traversal)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | osv-api | `package.json:12` |

**Preuve**

```text
package.json:12 : "moment": "2.29.1" (version exacte, pinned=true ; sans lockfile).
Signal osv-api : 2 vulnérabilités HIGH (CVE-2022-24785 path traversal dans moment.locale, corrigée en 2.29.2 ; CVE-2022-31129 ReDoS au parsing RFC2822, corrigée en 2.29.4).
Usage confirmé : chargé via CDN dans index.html:14 et inscription.html:11 ; js/main.js:56 appelle moment(a.date) sans format sur des données API HTTP (ReDoS client atteignable), js/inscription.js:31 appelle moment(donnees.get("naissance"), "DD/MM/YYYY") et js/main.js:3 utilise moment.locale("fr") codé en dur. Gravité abaissée d'un cran (HIGH → medium) car CVE-2022-24785 n'est pas atteignable et le ReDoS n'affecte que l'onglet navigateur.
```

**Remédiation** : Mettre à jour moment vers >= 2.29.4 (recommandé : 2.30.1) dans package.json, index.html:14 et inscription.html:11, ou supprimer moment (en fin de vie fonctionnelle) au profit de l'API native Intl.DateTimeFormat.

**Références** : CVE-2022-31129, CVE-2022-24785, GHSA-wc69-rhjr-hc9g, GHSA-8hfj-j24r-96c4, CWE-1333, CWE-22, OWASP A06:2021

<a id="sec-009"></a>

#### 🟡 SEC-009 : Listage de répertoires activé (autoindex on) dans Nginx

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `nginx.conf:9` |

**Preuve**

```text
nginx.conf:8-9 :
    server_tokens on;
    autoindex on;
Exposition publique de l'arborescence complète de /var/www/club-tilleuls (dont /js/ révélant config.js, admin.js, ancien-carrousel.js, ainsi que package.json ou nginx.conf si le dossier entier est copié conformément à README.md:28).
```

**Remédiation** : Remplacer autoindex on; par autoindex off; dans nginx.conf et bloquer l'accès aux fichiers de configuration et métadonnées (package.json, nginx.conf, README.md, fichiers cachés) via des règles location dédiées retournant 404.

**Références** : CWE-548, OWASP A05:2021

<a id="sec-010"></a>

#### 🟡 SEC-010 : CORS wildcard (Access-Control-Allow-Origin *), absence d'en-têtes de sécurité et divulgation de version Nginx

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `nginx.conf:12` |

**Preuve**

```text
nginx.conf:8 et 11-14 :
    server_tokens on;
...
    location / {
        add_header Access-Control-Allow-Origin *;
        try_files $uri $uri/ =404;
    }
Aucun en-tête de durcissement n'est défini (Content-Security-Policy, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy), exposant les pages au clickjacking et aggravant l'impact des XSS.
```

**Remédiation** : Supprimer add_header Access-Control-Allow-Origin *; (ou le restreindre explicitement aux origines autorisées si nécessaire), passer server_tokens off; et ajouter les en-têtes Content-Security-Policy, X-Frame-Options: DENY (ou frame-ancestors 'none'), X-Content-Type-Options: nosniff et Referrer-Policy: strict-origin-when-cross-origin.

**Références** : CWE-942, CWE-693, CWE-200, OWASP A05:2021

<a id="sec-011"></a>

#### 🟡 SEC-011 : Scripts et feuilles de style CDN tiers chargés sans intégrité des sous-ressources (SRI)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:11` |

**Preuve**

```text
index.html:9 et 11-14 :
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/twitter-bootstrap/3.3.7/css/bootstrap.css">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.4.1/jquery.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/twitter-bootstrap/3.3.7/js/bootstrap.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/lodash.js/4.17.15/lodash.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/moment.js/2.29.1/moment-with-locales.js"></script>

Autres emplacements sans attribut integrity ni crossorigin : inscription.html:8, 10 et 11.
```

**Remédiation** : Ajouter les attributs integrity="sha384-..." et crossorigin="anonymous" sur toutes les ressources chargées depuis cdnjs.cloudflare.com (après mise à jour vers des versions corrigées), ou auto-héberger les bibliothèques localement.

**Références** : CWE-353, CWE-829, OWASP A08:2021

<a id="sec-012"></a>

#### 🟡 SEC-012 : Journalisation de données personnelles et de santé dans la console navigateur

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `js/inscription.js:23` |

**Preuve**

```text
js/inscription.js:23 :
  console.log("Inscription :", Object.fromEntries(donnees));
L'objet donnees (FormData de #form-inscription) contient nom, prénom, date de naissance, e-mail, téléphone, adresse, le fichier de certificat médical et le champ allergies/traitement en cours (inscription.html:33-57).
```

**Remédiation** : Supprimer l'instruction console.log de js/inscription.js:23 afin de ne jamais journaliser de données personnelles ou de santé dans la console du navigateur (en particulier sur des postes partagés).

**Références** : CWE-532, OWASP A09:2021

<a id="sec-013"></a>

#### 🔵 SEC-013 : Dépendance obsolète et vulnérable bootstrap@3.3.7 (7 CVE XSS sur les attributs data-*)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | confirmed | osv-api | `package.json:9` |

**Preuve**

```text
package.json:9 : "bootstrap": "3.3.7" (version exacte, pinned=true ; sans lockfile).
Signal osv-api : 7 vulnérabilités MODERATE XSS (CVE-2016-10735, CVE-2018-14040, CVE-2018-14042, CVE-2018-20676, CVE-2018-20677, CVE-2019-8331 corrigées en 3.4.1 ; CVE-2024-6485 sans correctif en branche 3.x).
Usage confirmé : bootstrap.css et bootstrap.js 3.3.7 sont chargés via CDN dans index.html:9, 12 et inscription.html:8. Gravité abaissée d'un cran (MODERATE → low) car aucun attribut data-* déclenchant les plugins vulnérables (tooltip, popover, collapse, button) n'est utilisé dans les pages HTML actuelles.
```

**Remédiation** : Migrer vers Bootstrap 5.3.x maintenu (ou supprimer Bootstrap, le site n'utilisant quasiment que la classe .container et possédant déjà css/style.css) dans package.json, index.html:9,12 et inscription.html:8.

**Références** : CVE-2024-6485, CVE-2019-8331, CVE-2018-20676, CVE-2018-20677, CVE-2018-14040, CVE-2018-14042, CVE-2016-10735, GHSA-vxmc-5x29-h64v, GHSA-9v3m-8fp8-mj99, CWE-79, OWASP A06:2021

<a id="sec-014"></a>

#### 🔵 SEC-014 : Lien externe target="_blank" sans attribut rel="noopener noreferrer"

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `galerie.html:38` |

**Preuve**

```text
galerie.html:38 :
    <a href="https://www.facebook.com/" target="_blank">Toutes les photos sur notre page Facebook</a>
```

**Remédiation** : Ajouter rel="noopener noreferrer" sur le lien externe dans galerie.html:38 afin d'empêcher tout accès à window.opener sur les navigateurs anciens et d'éviter la fuite de l'en-tête Referer.

**Références** : CWE-1022, OWASP A05:2021


### Accessibilité (15 findings)

> Analyse statique de 5/5 fichiers HTML listés dans raw/audit-01-vitrine/a11y_files.txt (index.html, inscription.html, galerie.html, contact.html, admin.html), complétée par css/style.css et les scripts DOM js/main.js, js/inscription.js, js/admin.js, js/ancien-carrousel.js et js/config.js. Contrastes calculés avec scripts/contrast.py. Points mineurs supplémentaires notés hors des 15 findings : ouverture de nouvelle fenêtre sans avertissement (galerie.html:38, target="_blank"), information d'accessibilité PMR masquée visuellement par .sr-only (contact.html:27), absence de lien d'évitement et de aria-current="page" sur index.html. Limites : analyse statique sans rendu navigateur (contraste du texte blanc .hero-texte sur la vidéo d'arrière-plan, contenu des images et réponses API non vérifiables dynamiquement).

<a id="a11y-001"></a>

#### 🔴 A11Y-001 : Contrôles interactifs en &lt;div> (onclick) inaccessibles au clavier et sans rôle de bouton

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| critical (critique) | likely | llm | `index.html:19` |

**Preuve**

```text
index.html:19 : <div class="burger" onclick="basculerMenu()">☰</div> (contrôle la navigation principale #menu sur mobile, sans tabindex, role="button", gestionnaire clavier, nom accessible ni aria-expanded). Autres occurrences : index.html:50 (<div class="fleche gauche" onclick="carrouselPrecedent()">‹</div>), index.html:52 (<div class="fleche droite" onclick="carrouselSuivant()">›</div>). Les gestionnaires dans js/main.js:8-10 et js/main.js:73-81 ne gèrent ni le clavier ni les états ARIA.
```

**Remédiation** : Remplacer les <div> cliquables par des éléments natifs <button type="button"> dotés d'un nom accessible et d'attributs ARIA d'état, par exemple : <button type="button" class="burger" aria-label="Ouvrir le menu" aria-controls="menu" aria-expanded="false">☰</button>, et <button type="button" class="fleche gauche" aria-label="Actualité précédente">‹</button> / <button type="button" class="fleche droite" aria-label="Actualité suivante">›</button>, en mettant à jour aria-expanded dans basculerMenu().

**Références** : WCAG 2.2 — 2.1.1 Clavier (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 7.1, RGAA 4.1 — 7.3

<a id="a11y-002"></a>

#### 🟠 A11Y-002 : Six champs du formulaire d'inscription dépourvus d'étiquette &lt;label>

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `inscription.html:33` |

**Preuve**

```text
inscription.html:33 : <input type="text" name="nom" placeholder="Nom" class="obligatoire">. Autres occurrences sans <label>, id, aria-label ni aria-labelledby : inscription.html:34 (name="prenom"), inscription.html:35 (name="naissance"), inscription.html:47 (name="email"), inscription.html:48 (name="telephone"), inscription.html:49 (name="adresse"). Un placeholder seul disparaît à la saisie et ne constitue pas une étiquette accessible.
```

**Remédiation** : Ajouter un attribut id unique à chacun des 6 champs et l'associer à un élément <label for="..."> visible, par exemple : <label for="inscription-nom">Nom</label><input type="text" id="inscription-nom" name="nom" autocomplete="family-name" required>.

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 3.3.2 Étiquettes ou instructions (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 11.1

**Correctif proposé** : Associer des étiquettes aux champs du formulaire · [diff](fixes/A11Y-002.diff) · ⚪ non vérifié (à relire)

<a id="a11y-003"></a>

#### 🟠 A11Y-003 : Champs obligatoires et erreurs de validation signalés uniquement par la couleur

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `inscription.html:28` |

**Preuve**

```text
inscription.html:28 : <p>Les champs en <span class="rouge">rouge</span> sont obligatoires.</p>. Les champs inscription.html:33, 34, 35 et 47 portent uniquement class="obligatoire" (css/style.css:188-190 : border: 2px solid #d0021b;) sans attribut required/aria-required ni mention textuelle. En cas de champ manquant à la soumission, js/inscription.js:15-21 se contente d'appliquer $(".obligatoire").css("border-color", "#d0021b"); return; sans message d'erreur textuel ni aria-invalid.
```

**Remédiation** : Indiquer explicitement le caractère obligatoire dans le texte des étiquettes (ex. « Nom (obligatoire) »), ajouter l'attribut required sur chaque champ obligatoire, et en cas d'erreur de validation dans js/inscription.js, poser aria-invalid="true" sur les champs vides, afficher un message d'erreur explicite lié via aria-describedby et placer le focus sur le premier champ en erreur.

**Références** : WCAG 2.2 — 1.4.1 Utilisation de la couleur (A), WCAG 2.2 — 3.3.1 Identification des erreurs (A), WCAG 2.2 — 3.3.2 Étiquettes ou instructions (A), RGAA 4.1 — 3.1, RGAA 4.1 — 11.10

<a id="a11y-004"></a>

#### 🟠 A11Y-004 : Images porteuses d'information sans attribut alt (logo-lien et galerie)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `index.html:18` |

**Preuve**

```text
index.html:18 : <a href="index.html"><img src="img/logo.png" class="logo"></a> (prive aussi le lien d'accueil de tout nom accessible). Autres occurrences : galerie.html:28 (<img src="img/galerie-1.png">), galerie.html:29 (<img src="img/galerie-2.png">), galerie.html:30 (<img src="img/galerie-3.png">), galerie.html:31 (<img src="img/galerie-4.png">).
```

**Remédiation** : Ajouter alt="Club Omnisport des Tilleuls, accueil" sur le logo de index.html:18 (comme sur les autres pages) et un attribut alt descriptif pertinent sur chacune des quatre photos de galerie.html:28-31 (ex. <img src="img/galerie-1.png" alt="Équipe U15 de basket lors du tournoi de printemps">).

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), WCAG 2.2 — 2.4.4 Fonction du lien (selon le contexte) (A), RGAA 4.1 — 1.1, RGAA 4.1 — 6.2

<a id="a11y-005"></a>

#### 🟠 A11Y-005 : Attribut lang absent sur la page d'accueil et erroné (en) sur l'inscription

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `index.html:2` |

**Preuve**

```text
index.html:2 : <html> (attribut lang absent). Autre occurrence : inscription.html:2 : <html lang="en"> alors que le contenu de la page est entièrement rédigé en français (« Inscription saison 2025-2026 »).
```

**Remédiation** : Déclarer la langue française sur la balise racine de ces deux pages : <html lang="fr"> dans index.html:2 et inscription.html:2.

**Références** : WCAG 2.2 — 3.1.1 Langue de la page (A), RGAA 4.1 — 8.3, RGAA 4.1 — 8.4

<a id="a11y-006"></a>

#### 🟡 A11Y-006 : Suppression globale de l'indicateur de focus clavier (*:focus { outline: none; })

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `css/style.css:14` |

**Preuve**

```text
css/style.css:14-16 : *:focus { outline: none; }. Cette feuille de style est chargée sur les 5 pages (index.html:10, inscription.html:9, galerie.html:8, contact.html:8, admin.html:7) sans aucun style alternatif :focus ou :focus-visible.
```

**Remédiation** : Supprimer la règle *:focus { outline: none; } et définir un indicateur de focus contrasté et bien visible, par exemple : :focus-visible { outline: 3px solid #1f6f43; outline-offset: 2px; } (et un contour clair #fff sur les fonds sombres .entete et .pied).

**Références** : WCAG 2.2 — 2.4.7 Focus visible (AA), RGAA 4.1 — 10.7

<a id="a11y-007"></a>

#### 🟡 A11Y-007 : Contrastes de couleurs insuffisants sur 5 règles CSS (ratios de 1,61:1 à 2,32:1)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `css/style.css:97` |

**Preuve**

```text
Ratios calculés via scripts/contrast.py (seuil AA : 4,5:1 pour texte normal, 3,0:1 pour grand texte) : css/style.css:97-104 (.btn-secondaire, utilisé sur index.html:35) #fff sur #f5a623 (--orange) = 2.03:1 (ÉCHEC) ; css/style.css:141-144 (.scores, index.html:69) #aaa sur #fff (fond body) = 2.32:1 (ÉCHEC) ; css/style.css:180-182 (input::placeholder, inscription.html:33-35,47-49) #ccc sur #fff = 1.61:1 (ÉCHEC) ; css/style.css:237-240 (.mentions dans .pied fond #333, index.html:93) #555 sur #333 = 1.69:1 (ÉCHEC) ; css/style.css:242-244 (.mentions a sur #333, index.html:93) #666 sur #333 = 2.20:1 (ÉCHEC).
```

**Remédiation** : Ajuster les couleurs pour atteindre au moins 4,5:1 : .btn-secondaire { color: #222; background: var(--orange); } (7.85:1), .scores { color: #595959; } (7.00:1 sur #fff), input::placeholder { color: #595959; } (7.00:1 sur #fff), .mentions { color: #ccc; } (7.87:1 sur #333) et .mentions a { color: #f5a623; } (6.23:1 sur #333).

**Références** : WCAG 2.2 — 1.4.3 Contraste (minimum) (AA), RGAA 4.1 — 3.2

<a id="a11y-008"></a>

#### 🟡 A11Y-008 : Zoom utilisateur désactivé dans la balise &lt;meta name="viewport">

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:5` |

**Preuve**

```text
index.html:5 : <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">.
```

**Remédiation** : Retirer maximum-scale=1 et user-scalable=no afin d'autoriser le zoom jusqu'à 200 % et plus : <meta name="viewport" content="width=device-width, initial-scale=1">.

**Références** : WCAG 2.2 — 1.4.4 Redimensionnement du texte (AA), RGAA 4.1 — 10.4

<a id="a11y-009"></a>

#### 🟡 A11Y-009 : Navigation principale #menu masquée sous 700 px sans bouton d'ouverture sur trois pages

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `css/style.css:69` |

**Preuve**

```text
css/style.css:69-73 : @media (max-width: 700px) { .burger { display: block; } #menu { display: none; } #menu.ouvert { display: block; } }. Or inscription.html:14-24, galerie.html:11-21 et contact.html:11-21 utilisent <nav id="menu"> sans aucun bouton .burger ni script basculerMenu() : sur écran étroit ou à 400 % de zoom (320 px), le menu de navigation disparaît complètement.
```

**Remédiation** : Inclure le bouton natif d'ouverture du menu (<button type="button" class="burger" ...>) et le script associé sur toutes les pages partageant l'en-tête (inscription.html, galerie.html, contact.html), ou laisser #menu visible en disposition verticale sous 700 px lorsqu'aucun contrôle de dépliage n'est présent.

**Références** : WCAG 2.2 — 1.4.10 Redistribution (AA), WCAG 2.2 — 3.2.3 Navigation cohérente (AA), RGAA 4.1 — 10.11, RGAA 4.1 — 12.2

<a id="a11y-010"></a>

#### 🟡 A11Y-010 : Hiérarchie des titres incohérente sur la page d'accueil (deux &lt;h1>, niveaux sautés)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:33` |

**Preuve**

```text
index.html:33 (<h1>Bougez avec le COT</h1>) puis index.html:40 (<h1>Actualités du club</h1> — deuxième h1 sur la page), suivis de sauts de niveaux sans aucun <h2> : js/main.js:53 injecte des <h4> dans #actualites (index.html:55), index.html:57 (<h3>Prochains matchs</h3>), index.html:71 (<h3>Nos sections</h3>), et index.html:74, 79, 84 (<h5>Basket</h5>, <h5>Handball</h5>, <h5>Volley-ball</h5>).
```

**Remédiation** : Conserver un seul <h1> (« Bougez avec le COT »), passer « Actualités du club », « Prochains matchs » et « Nos sections » en <h2>, puis utiliser <h3> pour les titres d'articles générés dans js/main.js:53 et pour les cartes de sections (index.html:74, 79, 84) en adaptant le sélecteur CSS (classe dédiée plutôt que h5).

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 2.4.6 En-têtes et étiquettes (AA), RGAA 4.1 — 9.1

<a id="a11y-011"></a>

#### 🟡 A11Y-011 : Tableau de données des matchs sans cellules d'en-tête &lt;th> ni &lt;caption>

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:58` |

**Preuve**

```text
index.html:58-64 : <table class="matchs"><tr><td><b>Date</b></td><td><b>Section</b></td><td><b>Adversaire</b></td><td><b>Lieu</b></td></tr>... (aucun <th>, aucun <thead>, aucun <caption>).
```

**Remédiation** : Ajouter un titre <caption>Prochains matchs du club</caption> et structurer la première ligne dans un <thead> avec des cellules <th scope="col"> : <thead><tr><th scope="col">Date</th><th scope="col">Section</th><th scope="col">Adversaire</th><th scope="col">Lieu</th></tr></thead> et placer les données dans <tbody>.

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), RGAA 4.1 — 5.4, RGAA 4.1 — 5.6, RGAA 4.1 — 5.7

<a id="a11y-012"></a>

#### 🟡 A11Y-012 : Vidéo d'arrière-plan en lecture automatique et boucle sans contrôle de pause

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:31` |

**Preuve**

```text
index.html:31 : <video src="https://media.club-tilleuls.example/video/presentation-saison-4k.mp4" autoplay loop muted playsinline></video>. Aucun contrôle natif ni bouton pause/arrêt n'est fourni, et ni css/style.css ni js/main.js ne tiennent compte de prefers-reduced-motion.
```

**Remédiation** : Ajouter un bouton accessible permettant de mettre en pause et relancer la vidéo (<button type="button" aria-pressed="false">Mettre la vidéo en pause</button>) et désactiver la lecture automatique lorsque window.matchMedia('(prefers-reduced-motion: reduce)').matches est vrai.

**Références** : WCAG 2.2 — 2.2.2 Mettre en pause, arrêter, masquer (A), RGAA 4.1 — 13.8

<a id="a11y-013"></a>

#### 🟡 A11Y-013 : Cadre &lt;iframe> de carte Google Maps sans attribut title

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `contact.html:32` |

**Preuve**

```text
contact.html:32-34 : <iframe class="carte" src="https://www.google.com/maps/embed/v1/place?key=AIza***&q=Montreuil" width="600" height="400"></iframe> (attribut title absent).
```

**Remédiation** : Ajouter un attribut title décrivant le contenu du cadre : <iframe class="carte" title="Plan d'accès au Club Omnisport des Tilleuls à Montreuil" ...></iframe>.

**Références** : WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 2.1

<a id="a11y-014"></a>

#### 🟡 A11Y-014 : Messages d'état dynamiques non annoncés aux lecteurs d'écran (aria-live absent)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `inscription.html:62` |

**Preuve**

```text
inscription.html:62 : <p id="message-formulaire"></p> (mis à jour dynamiquement dans js/inscription.js:32-38 pour la confirmation ou l'erreur d'inscription). Autre occurrence : index.html:47 (<p id="resultat-recherche"></p>, mis à jour dans js/main.js:27-28). Aucun attribut role="status"/role="alert" ni aria-live n'est présent.
```

**Remédiation** : Ajouter role="status" aria-live="polite" sur <p id="message-formulaire" role="status" aria-live="polite"></p> (et role="alert" en cas d'erreur) ainsi que sur <p id="resultat-recherche" role="status" aria-live="polite"></p>.

**Références** : WCAG 2.2 — 4.1.3 Messages d'état (AA), RGAA 4.1 — 7.5

<a id="a11y-015"></a>

#### 🔵 A11Y-015 : Liens « En savoir plus » identiques et non explicites hors contexte

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `index.html:76` |

**Preuve**

```text
index.html:76 : <a href="contact.html">En savoir plus</a> (carte Basket). Autres occurrences identiques : index.html:81 (carte Handball) et index.html:86 (carte Volley-ball). Dans une liste de liens au lecteur d'écran, les trois liens sont indiscernables.
```

**Remédiation** : Rendre chaque intitulé explicite (ex. <a href="contact.html">En savoir plus sur la section Basket</a>) ou compléter le libellé avec un texte masqué visuellement (<a href="contact.html">En savoir plus <span class="sr-only">sur la section Basket</span></a>).

**Références** : WCAG 2.2 — 2.4.4 Fonction du lien (selon le contexte) (A), RGAA 4.1 — 6.1


### Green IT (15 findings)

> Périmètre analysé : inventaire déterministe raw/audit-01-vitrine/green_inventory.json et lecture complète des 20 fichiers de projets/audit-01-vitrine/ (5 pages HTML, css/style.css, 5 scripts JS, nginx.conf, package.json, 5 PNG, 1 SVG, README.md). Limites : analyse statique sans mesure réseau/CPU à l'exécution (Lighthouse/DevTools non lancés), poids de la vidéo externe 4K et des réponses API non mesurés, tailles npm issues du registre (non minifiées/gzippées) et taille npm de bootstrap 3.3.7 absente de l'inventaire.

<a id="green-001"></a>

#### 🟠 GREEN-001 : Images de la galerie en PNG non compressé totalisant 10,3 Mo

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | scan.sh | `img/galerie-2.png` |

**Preuve**

```text
raw/audit-01-vitrine/green_inventory.json (heavy_images) :
- img/galerie-2.png : 2 914 882 octets (2 846 Ko, format png)
- img/galerie-3.png : 2 913 345 octets (2 845 Ko, format png)
- img/galerie-4.png : 2 544 253 octets (2 484 Ko, format png)
- img/galerie-1.png : 2 207 249 octets (2 155 Ko, format png)
Total galerie : 10 579 729 octets (~10,1 Mo / 10 330 Ko).
Toutes référencées dans galerie.html (lignes 28-31) :
<img src="img/galerie-1.png">
<img src="img/galerie-2.png">
<img src="img/galerie-3.png">
<img src="img/galerie-4.png">
```

**Remédiation** : Convertir les quatre photos de la galerie en AVIF ou WebP (avec fallback JPEG), redimensionner à la largeur maximale d'affichage (grille 2 colonnes, ex. 800–1200 px) avec une qualité autour de 75–80 % (cible < 150 Ko par photo), et fournir plusieurs résolutions via srcset/sizes ainsi que les attributs width et height.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Contenus (optimisation des images), https://web.dev/articles/choose-the-right-image-format

<a id="green-002"></a>

#### 🟠 GREEN-002 : Logo PNG de 857 Ko chargé sur toutes les pages publiques pour un affichage à 56 px

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | scan.sh | `img/logo.png` |

**Preuve**

```text
raw/audit-01-vitrine/green_inventory.json (heavy_images) :
{"file": "img/logo.png", "size_bytes": 878462, "size_kb": 857, "format": "png"}
Affiché à 56 px de hauteur dans css/style.css:45-47 (.logo { height: 56px; }) et chargé sur les 4 pages publiques :
- index.html:18 : <a href="index.html"><img src="img/logo.png" class="logo"></a>
- galerie.html:12 : <a href="index.html"><img src="img/logo.png" alt="Club Omnisport des Tilleuls, accueil" class="logo"></a>
- contact.html:12 : <a href="index.html"><img src="img/logo.png" alt="Club Omnisport des Tilleuls, accueil" class="logo"></a>
- inscription.html:15 : <a href="index.html"><img src="img/logo.png" alt="Club Omnisport des Tilleuls, accueil" class="logo"></a>
```

**Remédiation** : Exporter le logo en SVG optimisé (SVGO) ou, à défaut, en WebP/PNG redimensionné à 112 px de hauteur (2x Retina) et compressé (< 15 Ko), puis déclarer les dimensions explicites width et height sur la balise <img>.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Contenus (dimensionnement et format des images), https://web.dev/articles/choose-the-right-image-format

<a id="green-007"></a>

#### 🟠 GREEN-007 : Dépendance lourde moment (4 111 Ko) chargée avec toutes les locales pour deux formatages de date

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | scan.sh | `package.json:12` |

**Preuve**

```text
raw/audit-01-vitrine/green_inventory.json (dependencies.heaviest) :
{"name": "moment", "spec": "2.29.1", "size_kb": 4111, "known_heavy_alternative": "dayjs, date-fns ou Intl natif"}
Chargé en version complète non minifiée avec toutes les locales sur 2 pages :
- index.html:14 : <script src="https://cdnjs.cloudflare.com/ajax/libs/moment.js/2.29.1/moment-with-locales.js"></script>
- inscription.html:11 : <script src="https://cdnjs.cloudflare.com/ajax/libs/moment.js/2.29.1/moment-with-locales.js"></script>
Seuls 2 usages dans le code (alors qu'un formaterDate natif existe déjà dans js/main.js:12-17 et js/inscription.js:3-8) :
- js/main.js:3,56 : moment.locale("fr") et moment(a.date).format("dddd D MMMM YYYY")
- js/inscription.js:31,34 : moment(donnees.get("naissance"), "DD/MM/YYYY").format("D MMMM YYYY")
```

**Remédiation** : Supprimer moment de package.json et des balises <script> dans index.html et inscription.html, et utiliser l'API native Intl.DateTimeFormat("fr-FR", { weekday: "long", day: "numeric", month: "long", year: "numeric" }) avec un parsing simple de JJ/MM/AAAA (ou un champ <input type="date">).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend (sobriété des bibliothèques tierces), https://web.dev/articles/remove-unused-code

<a id="green-003"></a>

#### 🟠 GREEN-003 : Vidéo 4K en lecture automatique et en boucle dans le bandeau d'accueil

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `index.html:31` |

**Preuve**

```text
<section class="hero">
  <video src="https://media.club-tilleuls.example/video/presentation-saison-4k.mp4" autoplay loop muted playsinline></video>
```

**Remédiation** : Remplacer la vidéo décorative 4K en autoplay par une image fixe légère en WebP/AVIF (< 150 Ko), ou à défaut supprimer autoplay/loop, encoder une version courte en 720p/1080p (< 2 Mo) avec preload="none", un attribut poster léger et un contrôle explicite de lecture par l'utilisateur (en respectant prefers-reduced-motion).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Contenus (limitation des vidéos en lecture automatique)

<a id="green-004"></a>

#### 🟠 GREEN-004 : Polling réseau toutes les 2 secondes sans arrêt lorsque l'onglet est masqué

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `js/main.js:105` |

**Preuve**

```text
js/config.js:7 : rafraichissementScores: 2000,
js/main.js:84-93 :
function rafraichirScores() {
  fetch(CONFIG.apiUrl + "/scores/direct")
    .then(function (r) { return r.json(); })
...
js/main.js:104-105 :
rafraichirScores();
setInterval(rafraichirScores, CONFIG.rafraichissementScores);
```

**Remédiation** : Remplacer le polling à 2 s par un flux Server-Sent Events (SSE) ou WebSocket activé uniquement lorsqu'un match est en cours ; sinon espacer l'intervalle (ex. 30–60 s), ajouter un bouton de rafraîchissement manuel, et mettre en pause le minuteur via l'événement document visibilitychange quand document.hidden est vrai.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend (limitation des échanges réseau récurrents)

**Correctif proposé** : Espacer et suspendre le rafraîchissement des scores · [diff](fixes/GREEN-004.diff) · ⚪ non vérifié (à relire)

<a id="green-005"></a>

#### 🟠 GREEN-005 : Cinq requêtes identiques vers /actualites exécutées en boucle au chargement de l'accueil

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `js/main.js:34` |

**Preuve**

```text
js/config.js:8 : categories: ["basket", "handball", "volley", "badminton", "vie-du-club"],
js/main.js:32-40 :
function chargerActualites() {
  var promesses = CONFIG.categories.map(function (categorie) {
    return fetch(CONFIG.apiUrl + "/actualites")
      .then(function (r) { return r.json(); })
      .then(function (toutes) {
        return toutes.filter(function (a) { return a.categorie === categorie; });
      });
  });
  return Promise.all(promesses).then(function (parCategorie) {
```

**Remédiation** : Effectuer un seul appel fetch(CONFIG.apiUrl + "/actualites") puis filtrer une fois côté client sur l'ensemble des catégories (Set sur CONFIG.categories), ou filtrer côté serveur via un paramètre de requête unique (?categories=...) avec pagination.

**Références** : creedengo GCI72 — Avoid SQL request in loop, RGESN (référentiel général d'écoconception de services numériques) — Architecture (limitation du nombre de requêtes réseau)

<a id="green-006"></a>

#### 🟠 GREEN-006 : Mise en cache HTTP interdite (no-store) sur /img/ et absente sur les autres assets statiques

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `nginx.conf:17` |

**Preuve**

```text
location / {
    add_header Access-Control-Allow-Origin *;
    try_files $uri $uri/ =404;
}

location /img/ {
    add_header Cache-Control "no-store";
}
```

**Remédiation** : Supprimer Cache-Control "no-store" sur /img/ et configurer une mise en cache longue durée sur les assets statiques (img, css, js) : par exemple `expires 30d; add_header Cache-Control "public, max-age=2592000";` (ou `immutable` avec versionnement par hash des noms de fichiers).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Hébergement et cache HTTP, https://web.dev/articles/http-cache

<a id="green-008"></a>

#### 🟡 GREEN-008 : Import complet de lodash (1 368 Ko) pour trois fonctions disponibles nativement en JavaScript

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | scan.sh | `package.json:11` |

**Preuve**

```text
raw/audit-01-vitrine/green_inventory.json (dependencies.heaviest) :
{"name": "lodash", "spec": "4.17.15", "size_kb": 1368, "known_heavy_alternative": "fonctions natives ou imports ciblés (lodash-es)"}
Chargé intégralement et non minifié dans index.html:13 :
<script src="https://cdnjs.cloudflare.com/ajax/libs/lodash.js/4.17.15/lodash.js"></script>
Seuls 3 appels dans tout le projet (js/main.js) :
- js/main.js:24 : _.filter(actualites, ...)
- js/main.js:41 : _.flatten(parCategorie)
- js/main.js:51 : _.sortBy(actualites, "date").reverse()
```

**Remédiation** : Supprimer lodash de package.json et de index.html:13, puis remplacer les 3 appels par les méthodes natives ES : actualites.filter(...), parCategorie.flat(), et [...actualites].sort((a, b) => b.date.localeCompare(a.date)).

**Références** : creedengo GCI9 — No import all from library, RGESN (référentiel général d'écoconception de services numériques) — Frontend (sobriété des bibliothèques tierces)

<a id="green-009"></a>

#### 🟡 GREEN-009 : Chargement complet de jQuery (1 264 Ko) et Bootstrap 3.3.7 pour un usage marginal ou nul

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | confirmed | scan.sh | `package.json:10` |

**Preuve**

```text
raw/audit-01-vitrine/green_inventory.json (dependencies.heaviest) :
{"name": "jquery", "spec": "3.4.1", "size_kb": 1264, "known_heavy_alternative": "API DOM natives (querySelector, fetch)"}
{"name": "bootstrap", "spec": "3.3.7", "size_kb": null, "known_heavy_alternative": "CSS ciblé / purge des classes inutilisées"}
Chargements HTML : index.html:9,11-12 (bootstrap.css, jquery.js, bootstrap.js) et inscription.html:8,10 (bootstrap.css, jquery.js).
Usages réels vérifiés dans le code :
- bootstrap.js : 0 usage dans le dépôt.
- bootstrap.css : seule la classe .container est utilisée (alors que galerie.html, contact.html et admin.html ne chargent pas Bootstrap).
- jquery : 1 appel dans js/main.js:67 ($("#carrousel-contenu").html(...)) et 5 appels DOM simples dans js/inscription.js:10,15,19,32,38.
```

**Remédiation** : Supprimer jquery et bootstrap de package.json ainsi que leurs balises <link>/<script> dans index.html et inscription.html ; définir la règle .container (max-width + margin: 0 auto + padding) dans css/style.css et remplacer les 6 appels jQuery par document.querySelector/querySelectorAll, addEventListener et textContent/createElement.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend (suppression des dépendances et styles inutilisés), https://web.dev/articles/remove-unused-code

<a id="green-010"></a>

#### 🟡 GREEN-010 : Compression HTTP gzip explicitement désactivée dans la configuration Nginx

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `nginx.conf:20` |

**Preuve**

```text
nginx.conf:20 :
    gzip off;
```

**Remédiation** : Activer la compression dans nginx.conf (`gzip on; gzip_comp_level 5; gzip_min_length 256; gzip_vary on; gzip_types text/plain text/css application/javascript application/json image/svg+xml;`) et activer Brotli si le module est disponible.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Hébergement (compression des transferts HTTP), https://web.dev/articles/optimizing-content-efficiency-optimize-encoding-and-transfer

<a id="green-011"></a>

#### 🟡 GREEN-011 : Scripts et CSS tiers non minifiés chargés de manière bloquante dans &lt;head>

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:11` |

**Preuve**

```text
index.html:9-14 :
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/twitter-bootstrap/3.3.7/css/bootstrap.css">
  <link rel="stylesheet" href="css/style.css">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.4.1/jquery.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/twitter-bootstrap/3.3.7/js/bootstrap.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/lodash.js/4.17.15/lodash.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/moment.js/2.29.1/moment-with-locales.js"></script>
Également dans inscription.html:8,10-11 (bootstrap.css, jquery.js, moment-with-locales.js sans defer ni minification).
```

**Remédiation** : Supprimer les bibliothèques inutiles (cf. GREEN-007 à GREEN-009) et, pour tout script conservé, utiliser des versions minifiées (.min.js/.min.css) avec l'attribut defer (ou les placer en fin de <body>) afin d'éviter le blocage du rendu et le transfert de commentaires/espaces superflus.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend (minification et chargement non bloquant des ressources), https://web.dev/articles/render-blocking-resources

<a id="green-012"></a>

#### 🟡 GREEN-012 : Quatre familles Google Fonts avec plages complètes de graisses chargées sur toutes les pages

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:8` |

**Preuve**

```text
index.html:8 (identique dans galerie.html:7, contact.html:7 et inscription.html:7) :
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@100..900&family=Open+Sans:wght@300..800&family=Bebas+Neue&family=Pacifico&display=swap">
Usages dans css/style.css : Bebas Neue (ligne 30, h5) et Pacifico (ligne 94, .hero-texte) n'existent que sur index.html ; Open Sans et Montserrat n'utilisent que 2 graisses (400/600 et 700), pas les plages 100..900 et 300..800.
```

**Remédiation** : Limiter le site à 1 ou 2 familles (ou privilégier une pile de polices système), ne charger que les graisses réellement utilisées (ex. wght@400;600 et wght@700), retirer Bebas Neue et Pacifico des pages qui ne les affichent pas, et auto-héberger les fichiers WOFF2 sous-ensemblés (latin).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend (sobriété des polices web), https://web.dev/articles/font-best-practices

<a id="green-013"></a>

#### 🟡 GREEN-013 : Absence de chargement différé (loading="lazy") sur les images de galerie et la carte Google Maps

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `galerie.html:28` |

**Preuve**

```text
galerie.html:27-32 :
    <div class="galerie">
      <img src="img/galerie-1.png">
      <img src="img/galerie-2.png">
      <img src="img/galerie-3.png">
      <img src="img/galerie-4.png">
    </div>
contact.html:32-34 :
    <iframe class="carte"
      src="https://www.google.com/maps/embed/v1/place?key=AIza***&q=Montreuil"
      width="600" height="400"></iframe>
```

**Remédiation** : Ajouter loading="lazy" et decoding="async" sur les images hors premier écran de galerie.html (avec width/height explicites) ainsi que loading="lazy" sur l'iframe Google Maps de contact.html ; idéalement remplacer la carte embarquée par une façade cliquable (image statique légère + lien externe) pour éviter de charger le SDK Maps sans interaction.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend (chargement différé des médias et contenus embarqués), https://web.dev/articles/browser-level-image-lazy-loading

<a id="green-014"></a>

#### 🟡 GREEN-014 : Écouteur scroll non throttlé interrogeant le DOM et forçant un reflow à chaque défilement

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `js/main.js:96` |

**Preuve**

```text
js/main.js:96-101 :
window.addEventListener("scroll", function () {
  document.querySelectorAll(".section-carte").forEach(function (carte) {
    var rect = carte.getBoundingClientRect();
    carte.style.opacity = rect.top < window.innerHeight ? 1 : 0.3;
  });
});
```

**Remédiation** : Remplacer l'écouteur scroll par un IntersectionObserver créé une seule fois sur la liste mise en cache des éléments .section-carte (et basculer une classe CSS plutôt que de réécrire style.opacity à chaque événement de défilement).

**Références** : creedengo GCI11 — Disallow multiple access of same DOM element, RGESN (référentiel général d'écoconception de services numériques) — Frontend (optimisation du DOM et des animations)

<a id="green-015"></a>

#### 🔵 GREEN-015 : Script mort (ancien-carrousel.js) chargé et exécuté inutilement sur la page d'accueil

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `js/ancien-carrousel.js:3` |

**Preuve**

```text
index.html:97 : <script src="js/ancien-carrousel.js"></script>
js/ancien-carrousel.js:1-3 :
// Carrousel de la saison 2022 (photos des équipes)

var CarrouselEquipes = (function () {
Aucune référence à CarrouselEquipes dans aucun autre fichier HTML ou JS du dépôt.
```

**Remédiation** : Supprimer la balise <script src="js/ancien-carrousel.js"></script> dans index.html:97 et retirer le fichier js/ancien-carrousel.js du dépôt.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend (suppression du code mort)


## Couverture et méthode

| Outil | Statut | Version |
|---|---|---|
| trivy | ❌ missing |  |
| semgrep | ❌ missing |  |
| osv-scanner | ❌ missing |  |
| osv-api | ✅ ok |  |
| a11y-inventory | ✅ ok |  |
| green-inventory | ✅ ok |  |

1. **Scanners déterministes** (`scripts/scan.sh`) : Trivy, Semgrep, OSV-Scanner, API OSV (package.json sans lockfile), inventaires a11y et green → [`raw/codex-audit-01-vitrine/`](../../raw/codex-audit-01-vitrine/).
2. **Sous-agents LLM** (`.claude/agents/`) : trient les sorties d'outils, éliminent les faux positifs, vérifient l'exploitabilité dans le code et complètent par une lecture ciblée → `results/codex-audit-01-vitrine/<axe>.json`.
3. **Validation et fusion** (`scripts/report.py`) : schéma (jsonschema), fichier et ligne cités vérifiés dans la cible, findings invalides écartés → ce rapport.

**Confiance** : `confirmed` = signalé par un outil et vérifié ; `likely` = très probable ; `possible` = à vérifier. Un finding issu uniquement de la lecture du code (`source: llm`) ne dépasse jamais `likely`.
Périmètre exclu : .git, node_modules, vendor, bower_components, test, tests, __tests__, spec, e2e, cypress, coverage, .venv, venv, __pycache__, devDependencies (sauf justification).
