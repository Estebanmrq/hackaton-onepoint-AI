# Rapport d'audit : `projets/audit-00-echauffement`

| | |
|---|---|
| Cible | `projets/audit-00-echauffement` (git@github.com:Estebanmrq/hackaton-onepoint-AI.git @ ac490eb) |
| Scan | 2026-12-04T10:03:11Z |
| Agent / modèle | Antigravity (Gemini 4 Neon) |
| Rapport généré | 2026-12-04T13:42:42Z |
| Findings retenus | **17** |

## Résumé exécutif

**Risque global élevé sur un site vitrine statique** : 17 points retenus, aucun critique, 16 majeurs (7 high, 9 medium) et 1 mineur (1 low).

**Trois actions prioritaires :**
1. Corriger la faille d'injection de script côté navigateur sur le message d'accueil et révoquer ou sécuriser la clé Google Maps exposée dans le code public (SEC-001, SEC-002).
2. Réduire drastiquement le poids de la page et la consommation réseau en compressant et redimensionnant les images (4,7 Mo au total) et en supprimant le rechargement automatique des horaires chaque seconde (GREEN-001, GREEN-002, GREEN-003).
3. Rendre utilisables au clavier et au lecteur d'écran le bouton « Commander » et le formulaire d'inscription à la gazette (A11Y-001, A11Y-002).

- **Sécurité** : 4 points (2 high, 1 medium, 1 low), dominés par une faille XSS DOM via l'URL et une clé Google Maps en dur, complétés par l'absence d'intégrité SRI sur jQuery et de politique CSP.
- **Accessibilité** : 7 points (2 high, 5 medium), bloquant des actions clés au clavier et au lecteur d'écran (bouton en `<div>`, champ sans étiquette, contrastes très insuffisants, focus masqué, langue et `alt` manquants).
- **Green IT** : 6 points (3 high, 3 medium), marqués par deux images PNG très lourdes, un polling HTTP continu toutes les secondes, et des ressources externes (jQuery non minifié, 3 polices Google Fonts, carte Google Maps) chargées inutilement.
- **Limites** : analyse statique uniquement (site non lancé, pas de mesure réseau réelle ni de test au lecteur d'écran). Les scanners Trivy, Semgrep et OSV-Scanner étaient absents sur le poste d'exécution et ont été compensés par une revue de code complète (`osv-api` non requis faute de `package.json`). Aucun point n'a été rejeté à la validation.

## Compteurs par axe et par gravité

| Axe | 🔴 critical | 🟠 high | 🟡 medium | 🔵 low | ⚪ info | Total |
|---|---:|---:|---:|---:|---:|---:|
| Sécurité | 0 | 2 | 1 | 1 | 0 | **4** |
| Accessibilité | 0 | 2 | 5 | 0 | 0 | **7** |
| Green IT | 0 | 3 | 3 | 0 | 0 | **6** |
| **Total** | **0** | **7** | **9** | **1** | **0** | **17** |

Échelle du sujet : 🔴 critical = **critique** · 🟠 high et 🟡 medium = **majeure** · 🔵 low et ⚪ info = **mineure**.

## Top 10 (tous axes confondus)

| # | Gravité | Axe | ID | Problème | Emplacement | Source | Confiance |
|---:|---|---|---|---|---|---|---|
| 1 | 🟠 high | Green IT | [GREEN-001](#green-001) | Image photo PNG très lourde (3 920 Ko) et surdimensionnée pour la section hero | `img/devanture.png` | scan.sh | confirmed |
| 2 | 🟠 high | Green IT | [GREEN-002](#green-002) | Logo PNG très lourd (775 Ko, 600×600 px) dans l'en-tête pour un affichage en 120 px | `img/logo.png` | scan.sh | confirmed |
| 3 | 🟠 high | Sécurité | [SEC-001](#sec-001) | XSS DOM-based via innerHTML avec le paramètre d'URL prenom | `script.js:13` | llm | likely |
| 4 | 🟠 high | Sécurité | [SEC-002](#sec-002) | Clé API Google Maps codée en dur dans le code client | `script.js:1` | llm | likely |
| 5 | 🟠 high | Accessibilité | [A11Y-001](#a11y-001) | Action « Commander » portée par un &lt;div> cliquable non focusable au clavier | `index.html:40` | llm | likely |
| 6 | 🟠 high | Accessibilité | [A11Y-002](#a11y-002) | Champ e-mail du formulaire d'inscription sans étiquette accessible | `index.html:49` | llm | likely |
| 7 | 🟠 high | Green IT | [GREEN-003](#green-003) | Polling HTTP toutes les secondes sur horaires.json sans arrêt sur onglet masqué | `script.js:59` | llm | likely |
| 8 | 🟡 medium | Sécurité | [SEC-003](#sec-003) | Script jQuery externe chargé sans intégrité de sous-ressource (SRI) | `index.html:9` | llm | likely |
| 9 | 🟡 medium | Accessibilité | [A11Y-003](#a11y-003) | Attribut lang absent sur la balise racine &lt;html> | `index.html:2` | llm | likely |
| 10 | 🟡 medium | Accessibilité | [A11Y-004](#a11y-004) | Image du logo sans attribut alt dans l'en-tête | `index.html:13` | llm | likely |

## Correctifs proposés

**6 correctifs proposés** : 0 vérifiés par un outil, 0 toujours signalés, 6 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-00-echauffement`, branche `fix/audit-00-echauffement`, un commit par finding). **Le code de `projets/audit-00-echauffement` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-00-echauffement results/audit-00-echauffement/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | high | insère le prénom comme texte brut pour bloquer la XSS (`733db49`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `script.js` (+1/−1) | [SEC-001.diff](fixes/SEC-001.diff) |
| SEC-002 | high | retire la clé Google Maps du code et la lit depuis la configuration du déploiement (`5bba1c4`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `script.js` (+3/−1) | [SEC-002.diff](fixes/SEC-002.diff) |
| A11Y-001 | high | remplace le div Commander par un bouton accessible au clavier (`c18f100`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `index.html` (+1/−1), `script.js` (+2/−1), `style.css` (+1/−0) | [A11Y-001.diff](fixes/A11Y-001.diff) |
| A11Y-002 | high | ajoute une étiquette au champ e-mail de la gazette (`348fb74`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `index.html` (+2/−1) | [A11Y-002.diff](fixes/A11Y-002.diff) |
| GREEN-003 | high | espace le polling à 5 minutes et le suspend sur onglet masqué (`56d4902`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `script.js` (+7/−1) | [GREEN-003.diff](fixes/GREEN-003.diff) |
| A11Y-006 | medium | rétablit un indicateur de focus visible sur les champs et boutons (`376a257`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `style.css` (+3/−2) | [A11Y-006.diff](fixes/A11Y-006.diff) |

Détail et diffs : [`fixes/FIXES.md`](fixes/FIXES.md).

## Détail par axe

### Sécurité (4 findings)

> Outils absents (missing) sur ce poste Windows : trivy, semgrep, osv-scanner. Outil osv-api : not-needed (aucun package.json ni lockfile dans le dépôt, uniquement jQuery 3.7.1 chargé via CDN). Compensé par une revue de code complète de tous les fichiers textuels de audit-00-echauffement/ (index.html, script.js, style.css, horaires.json, img/separateur.svg, README.md). Limites : absence de scanners SAST/secrets automatisés (tous les findings ont source="llm" et une confiance plafonnée à "likely"), statut actif et restrictions de la clé Google Maps invérifiables statiquement, et configuration des en-têtes HTTP du serveur de déploiement non visible. Les liens http://localhost:8080 de README.md (usage local pédagogique) ont été écartés.

<a id="sec-001"></a>

#### 🟠 SEC-001 : XSS DOM-based via innerHTML avec le paramètre d'URL prenom

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `script.js:13` |

**Preuve**

```text
const params = new URLSearchParams(window.location.search);
const prenom = params.get("prenom");
if (prenom) {
  document.getElementById("message-accueil").innerHTML =
    "Bonjour " + prenom + ", ravi de vous revoir !";
}
```

**Remédiation** : Remplacer .innerHTML par .textContent afin d'insérer la valeur du paramètre d'URL comme texte brut sans interprétation HTML : document.getElementById("message-accueil").textContent = "Bonjour " + prenom + ", ravi de vous revoir !";

**Références** : CWE-79, OWASP A03:2021

**Correctif proposé** : insère le prénom comme texte brut pour bloquer la XSS · [diff](fixes/SEC-001.diff) · ⚪ non vérifié (à relire)

<a id="sec-002"></a>

#### 🟠 SEC-002 : Clé API Google Maps codée en dur dans le code client

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `script.js:1` |

**Preuve**

```text
script.js:1 : const MAPS_API_KEY = "AIza***";
script.js:41 : s.src = "https://maps.googleapis.com/maps/api/js?key=" + MAPS_API_KEY + "&callback=initCarte";
Clé de 39 caractères au format Google API (masquée). Impossible de vérifier statiquement si la clé est active ou restreinte par référent HTTP et par API dans Google Cloud.
```

**Remédiation** : Révoquer et régénérer la clé dans Google Cloud Console si elle est active, puis la retirer du dépôt et de son historique Git. Configurer des restrictions strictes (référents HTTP autorisés, API limitée à Maps JavaScript API, quotas journaliers) ou remplacer Google Maps par une carte libre sans clé API (ex. Leaflet + OpenStreetMap).

**Références** : CWE-798, OWASP A05:2021

**Correctif proposé** : retire la clé Google Maps du code et la lit depuis la configuration du déploiement · [diff](fixes/SEC-002.diff) · ⚪ non vérifié (à relire)

<a id="sec-003"></a>

#### 🟡 SEC-003 : Script jQuery externe chargé sans intégrité de sous-ressource (SRI)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:9` |

**Preuve**

```text
<script src="https://code.jquery.com/jquery-3.7.1.js"></script>
Chargement de JavaScript depuis un CDN tiers (code.jquery.com) sans attribut integrity ni crossorigin="anonymous". En cas de compromission du CDN, un script arbitraire s'exécuterait dans l'origine du site.
```

**Remédiation** : Ajouter les attributs integrity (empreinte SHA-384 officielle de jQuery 3.7.1) et crossorigin="anonymous" sur la balise <script>, héberger le fichier localement, ou supprimer jQuery (seuls .text(), .removeAttr() et .on() sont utilisés et facilement remplaçables par l'API DOM native).

**Références** : CWE-353, CWE-829, OWASP A08:2021

<a id="sec-004"></a>

#### 🔵 SEC-004 : Gestionnaire inline onclick et absence de politique CSP déclarée

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | possible | llm | `index.html:40` |

**Preuve**

```text
index.html:40 : <div class="bouton" onclick="ouvrirCommande()">Commander</div>
index.html:3-10 : aucune balise <meta http-equiv="Content-Security-Policy"> dans <head>. Le gestionnaire inline onclick empêche l'application d'une CSP stricte sans 'unsafe-inline', et les en-têtes HTTP de sécurité dépendent du serveur de déploiement.
```

**Remédiation** : Remplacer l'attribut inline onclick par un écouteur addEventListener dans script.js (sur un élément <button type="button">) et déployer une politique Content-Security-Policy stricte sans 'unsafe-inline' ainsi que les en-têtes de sécurité (X-Content-Type-Options: nosniff, Referrer-Policy, frame-ancestors) au niveau du serveur HTTP.

**Références** : CWE-693, OWASP A05:2021


### Accessibilité (7 findings)

> Analyse statique de 1/1 fichier d'interface listé dans raw/audit-00-echauffement/a11y_files.txt (index.html), complétée par la lecture de style.css, script.js et img/separateur.svg. Les ratios de contraste ont été calculés avec scripts/contrast.py. Limites : pas de rendu navigateur ni de test au lecteur d'écran ; l'accessibilité du widget Google Maps injecté dynamiquement dans #carte, le rendu au zoom 200 % et les comportements dynamiques à l'exécution ne sont pas vérifiables statiquement.

<a id="a11y-001"></a>

#### 🟠 A11Y-001 : Action « Commander » portée par un &lt;div> cliquable non focusable au clavier

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `index.html:40` |

**Preuve**

```text
index.html:40-43 :
      <div class="bouton" onclick="ouvrirCommande()">Commander</div>
      <div id="panneau-commande" hidden>
        <p>Appelez-nous au 01 43 00 00 00 ou passez en boutique.</p>
      </div>

script.js:35-37 :
function ouvrirCommande() {
  $("#panneau-commande").removeAttr("hidden");
}
```

**Remédiation** : Remplacer le <div> par un élément natif <button type="button"> qui gère automatiquement le focus clavier, l'activation via Entrée/Espace et le rôle de bouton, et exposer l'état du panneau avec aria-expanded / aria-controls :
<button type="button" class="bouton" aria-expanded="false" aria-controls="panneau-commande" onclick="ouvrirCommande(this)">Commander</button>
Mettre à jour aria-expanded="true" dans ouvrirCommande() et ajouter border: 0; sur .bouton dans style.css.

**Références** : WCAG 2.2 — 2.1.1 Clavier (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 7.1, RGAA 4.1 — 7.3

**Correctif proposé** : remplace le div Commander par un bouton accessible au clavier · [diff](fixes/A11Y-001.diff) · ⚪ non vérifié (à relire)

<a id="a11y-002"></a>

#### 🟠 A11Y-002 : Champ e-mail du formulaire d'inscription sans étiquette accessible

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `index.html:49` |

**Preuve**

```text
index.html:48-51 :
      <form id="form-newsletter">
        <input type="email" name="email" placeholder="Votre e-mail">
        <button type="submit">S'inscrire</button>
      </form>
```

**Remédiation** : Associer un élément <label> explicite au champ via les attributs for/id (un placeholder seul disparaît à la saisie et ne suffit pas comme étiquette) :
<label for="newsletter-email">Adresse e-mail</label>
<input id="newsletter-email" type="email" name="email" autocomplete="email" placeholder="nom@exemple.fr">

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 3.3.2 Étiquettes ou instructions (A), WCAG 2.2 — 4.1.2 Nom, rôle et valeur (A), RGAA 4.1 — 11.1

**Correctif proposé** : ajoute une étiquette au champ e-mail de la gazette · [diff](fixes/A11Y-002.diff) · ⚪ non vérifié (à relire)

<a id="a11y-003"></a>

#### 🟡 A11Y-003 : Attribut lang absent sur la balise racine &lt;html>

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:2` |

**Preuve**

```text
index.html:1-2 :
<!DOCTYPE html>
<html>
```

**Remédiation** : Déclarer la langue principale du document sur la balise racine afin que les synthèses vocales appliquent la prononciation française :
<html lang="fr">

**Références** : WCAG 2.2 — 3.1.1 Langue de la page (A), RGAA 4.1 — 8.3

<a id="a11y-004"></a>

#### 🟡 A11Y-004 : Image du logo sans attribut alt dans l'en-tête

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:13` |

**Preuve**

```text
index.html:12-15 :
  <header>
    <img src="img/logo.png" class="logo">
    <h1>Au Fournil des Lilas</h1>
    <p class="slogan">Pains au levain et viennoiseries depuis 1987</p>
```

**Remédiation** : Ajouter un attribut alt à l'image. Comme le nom de la boulangerie est immédiatement annoncé par le <h1> juste en dessous, utiliser alt="" si le logo est purement décoratif, ou un texte concis s'il porte une information :
<img src="img/logo.png" alt="" class="logo">

**Références** : WCAG 2.2 — 1.1.1 Contenu non textuel (A), RGAA 4.1 — 1.1

<a id="a11y-005"></a>

#### 🟡 A11Y-005 : Contraste insuffisant sur le slogan et les mentions légales

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `style.css:28` |

**Preuve**

```text
style.css:1-6 :
body {
  margin: 0;
  font-family: "Roboto", sans-serif;
  color: #3a2a1a;
  background: #fffaf2;
}

style.css:27-30 (utilisé par index.html:15 <p class="slogan">) :
.slogan {
  color: #c9bfb3;
  font-style: italic;
}

style.css:77-80 (utilisé par index.html:61 <p class="mentions">) :
.mentions {
  color: #d8d0c6;
  font-size: 0.8rem;
}

Calcul scripts/contrast.py :
#c9bfb3 sur #fffaf2 : ratio 1.74:1 | AA texte normal (4.5) ÉCHEC | AA grand texte (3.0) ÉCHEC
#d8d0c6 sur #fffaf2 : ratio 1.47:1 | AA texte normal (4.5) ÉCHEC | AA grand texte (3.0) ÉCHEC
```

**Remédiation** : Foncer la couleur du texte pour .slogan et .mentions afin d'atteindre un ratio d'au moins 4.5:1 sur le fond #fffaf2, par exemple color: #6b5b4b; (ratio mesuré de 6.27:1 sur #fffaf2).

**Références** : WCAG 2.2 — 1.4.3 Contraste (minimum) (AA), RGAA 4.1 — 3.2

<a id="a11y-006"></a>

#### 🟡 A11Y-006 : Suppression de l'indicateur de focus clavier sur les champs et boutons

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `style.css:63` |

**Preuve**

```text
style.css:63-65 :
input:focus, button:focus {
  outline: none;
}
```

**Remédiation** : Supprimer outline: none; ou le remplacer par un indicateur de focus visible et contrasté avec :focus-visible :
input:focus-visible, button:focus-visible {
  outline: 2px solid #8b4513;
  outline-offset: 2px;
}
(Le contour #8b4513 sur #fffaf2 offre un contraste de 6.83:1.)

**Références** : WCAG 2.2 — 2.4.7 Visibilité du focus (AA), RGAA 4.1 — 10.7

**Correctif proposé** : rétablit un indicateur de focus visible sur les champs et boutons · [diff](fixes/A11Y-006.diff) · ⚪ non vérifié (à relire)

<a id="a11y-007"></a>

#### 🟡 A11Y-007 : Rupture de la hiérarchie des titres (saut de &lt;h1> directement à &lt;h4>)

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:24` |

**Preuve**

```text
index.html:14 :
    <h1>Au Fournil des Lilas</h1>
index.html:23-24 :
    <section id="bienvenue">
      <h4>Bienvenue</h4>
index.html:32, 38, 47, 55 :
      <h2>Nos horaires</h2>
      <h2>Commander pour le lendemain</h2>
      <h2>La gazette du fournil</h2>
      <h2>Nous trouver</h2>
```

**Remédiation** : Remplacer <h4>Bienvenue</h4> par <h2>Bienvenue</h2> dans index.html (et ajuster le sélecteur h2, h4 en h2 dans style.css:19) afin de respecter une progression continue h1 → h2.

**Références** : WCAG 2.2 — 1.3.1 Information et relations (A), WCAG 2.2 — 2.4.6 En-têtes et étiquettes (AA), RGAA 4.1 — 9.1


### Green IT (6 findings)

> Inventaire déterministe (raw/audit-00-echauffement/green_inventory.json) et lecture complète des fichiers du dépôt cible (index.html, style.css, script.js, horaires.json, img/separateur.svg, README.md, dimensions PNG). Aucun package.json ni dépendance locale. Limites : analyse statique uniquement (aucune mesure réseau/CPU à l'exécution ni calcul de poids réel des ressources CDN chargées) et absence de configuration serveur HTTP dans le dépôt (impossible de vérifier la compression gzip/brotli et les en-têtes Cache-Control).

<a id="green-001"></a>

#### 🟠 GREEN-001 : Image photo PNG très lourde (3 920 Ko) et surdimensionnée pour la section hero

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | scan.sh | `img/devanture.png` |

**Preuve**

```text
green_inventory.json : {"file": "img/devanture.png", "size_bytes": 4014138, "size_kb": 3920, "format": "png"} (1600×1100 px). Référencée dans index.html:20 (<img src="img/devanture.png" alt="La devanture de la boulangerie, rue des Lilas">) et affichée dans style.css:32-41 (.hero img { width: 100%; } dans section { max-width: 48rem; }, soit ~768 px max).
```

**Remédiation** : Convertir la photographie en WebP ou AVIF (avec repli JPEG optimisé), la redimensionner aux largeurs utiles (ex. 768 px et 1536 px pour écrans haute densité) via srcset/sizes dans <picture>, et déclarer les attributs width et height pour ramener le poids sous ~100 Ko.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Contenus : compression, redimensionnement et formats d'images modernes, https://web.dev/articles/choose-the-right-image-format

<a id="green-002"></a>

#### 🟠 GREEN-002 : Logo PNG très lourd (775 Ko, 600×600 px) dans l'en-tête pour un affichage en 120 px

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | scan.sh | `img/logo.png` |

**Preuve**

```text
green_inventory.json : {"file": "img/logo.png", "size_bytes": 793827, "size_kb": 775, "format": "png"} (600×600 px). Référencée dans l'en-tête (<header>) à index.html:13 (<img src="img/logo.png" class="logo">) et redimensionnée en CSS à 120 px dans style.css:23-25 (.logo { width: 120px; }).
```

**Remédiation** : Remplacer le logo par un fichier SVG optimisé si le graphisme est vectoriel, ou le redimensionner à 240×240 px (2x pour un affichage 120 px) en WebP/PNG compressé (< 15 Ko), avec les attributs width="120" height="120".

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Contenus : compression, redimensionnement et formats d'images modernes, https://web.dev/articles/choose-the-right-image-format

<a id="green-003"></a>

#### 🟠 GREEN-003 : Polling HTTP toutes les secondes sur horaires.json sans arrêt sur onglet masqué

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | likely | llm | `script.js:59` |

**Preuve**

```text
script.js:27-33 et script.js:58-59 :
function rafraichirStatut() {
  fetch("horaires.json")
    .then(function (r) { return r.json(); })
    .then(function (data) {
      $("#statut-ouverture").text(data.ouvert ? "Ouvert en ce moment" : "Fermé en ce moment");
    });
}
...
rafraichirStatut();
setInterval(rafraichirStatut, 1000);
Aucun écouteur visibilitychange ne suspend le polling lorsque l'onglet est en arrière-plan.
```

**Remédiation** : Supprimer setInterval(rafraichirStatut, 1000) : calculer le statut d'ouverture localement à partir de la constante HORAIRES et de l'heure courante, ou ne charger horaires.json qu'une seule fois au chargement (et si un rafraîchissement périodique reste nécessaire, espacer l'intervalle à plusieurs minutes et le suspendre via document.visibilityState / visibilitychange).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend : limiter les appels réseau et éviter le polling fréquent, https://developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API

**Correctif proposé** : espace le polling à 5 minutes et le suspend sur onglet masqué · [diff](fixes/GREEN-003.diff) · ⚪ non vérifié (à relire)

<a id="green-004"></a>

#### 🟡 GREEN-004 : Chargement bloquant de jQuery 3.7.1 non minifié pour trois opérations DOM triviales

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:9` |

**Preuve**

```text
index.html:9 : <script src="https://code.jquery.com/jquery-3.7.1.js"></script> (version non minifiée chargée de façon synchrone dans <head>, bloquant le rendu). Seuls 3 appels jQuery existent dans tout le projet :
- script.js:31 : $("#statut-ouverture").text(data.ouvert ? "Ouvert en ce moment" : "Fermé en ce moment");
- script.js:36 : $("#panneau-commande").removeAttr("hidden");
- script.js:52 : $("#form-newsletter").on("submit", function (e) {
```

**Remédiation** : Supprimer la balise <script> jQuery dans index.html:9 et remplacer les 3 appels dans script.js par les API DOM natives déjà utilisées ailleurs dans le fichier (document.getElementById(...).textContent, .removeAttribute("hidden") et .addEventListener("submit", ...)).

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend : supprimer les bibliothèques tierces superflues, minifier et éviter les scripts bloquants, https://web.dev/articles/efficiently-load-third-party-javascript

<a id="green-005"></a>

#### 🟡 GREEN-005 : Chargement de trois polices Google Fonts avec de nombreuses graisses inutilisées

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `index.html:7` |

**Preuve**

```text
index.html:7 : <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@100..900&family=Lobster&family=Roboto:wght@100;300;400;500;700;900&display=swap">
Usages réels dans style.css : body utilise Roboto sans font-weight personnalisé (style.css:3), h1 seul utilise Lobster (style.css:14), h2/h4 utilisent Playfair Display (style.css:20). Les 6 graisses de Roboto et toute la plage variable 100..900 de Playfair Display sont demandées sans sous-ensemble.
```

**Remédiation** : Privilégier des polices système pour le corps de texte (ex. system-ui, sans-serif) et limiter les polices web à 1 ou 2 familles maximum en ne chargeant que les graisses réellement utilisées (ex. 400 et 700), idéalement auto-hébergées en WOFF2 sous-ensemblé (latin) ou avec le paramètre &text= pour un titre unique.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend : limiter le nombre de polices web, de graisses et sous-ensembler les glyphes, https://web.dev/articles/font-best-practices

<a id="green-006"></a>

#### 🟡 GREEN-006 : Chargement immédiat de l'API Google Maps JS pour un plan situé en bas de page

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `script.js:60` |

**Preuve**

```text
script.js:39-43 et script.js:60 :
function chargerCarte() {
  const s = document.createElement("script");
  s.src = "https://maps.googleapis.com/maps/api/js?key=" + MAPS_API_KEY + "&callback=initCarte";
  document.head.appendChild(s);
}
...
chargerCarte();
La carte cible <div id="carte"></div> est placée dans la dernière section de la page (index.html:54-57), hors du premier écran.
```

**Remédiation** : Remplacer le chargement automatique de Google Maps par une image statique légère ou un lien vers une carte externe, ou appliquer un motif façade (chargement au clic utilisateur) / chargement différé via IntersectionObserver lorsque #plan approche du viewport.

**Références** : RGESN (référentiel général d'écoconception de services numériques) — Frontend : chargement différé des composants tiers et cartes interactives, https://web.dev/articles/third-party-facades


## Couverture et méthode

| Outil | Statut | Version |
|---|---|---|
| trivy | ❌ missing |  |
| semgrep | ❌ missing |  |
| osv-scanner | ❌ missing |  |
| osv-api | ❌ not-needed |  |
| a11y-inventory | ✅ ok |  |
| green-inventory | ✅ ok |  |

1. **Scanners déterministes** (`scripts/scan.sh`) : Trivy, Semgrep, OSV-Scanner, API OSV (package.json sans lockfile), inventaires a11y et green → [`raw/audit-00-echauffement/`](../../raw/audit-00-echauffement/).
2. **Sous-agents LLM** (`.claude/agents/`) : trient les sorties d'outils, éliminent les faux positifs, vérifient l'exploitabilité dans le code et complètent par une lecture ciblée → `results/audit-00-echauffement/<axe>.json`.
3. **Validation et fusion** (`scripts/report.py`) : schéma (contrôle minimal (jsonschema absent)), fichier et ligne cités vérifiés dans la cible, findings invalides écartés → ce rapport.

**Confiance** : `confirmed` = signalé par un outil et vérifié ; `likely` = très probable ; `possible` = à vérifier. Un finding issu uniquement de la lecture du code (`source: llm`) ne dépasse jamais `likely`.
Périmètre exclu : .git, node_modules, vendor, bower_components, test, tests, __tests__, spec, e2e, cypress, coverage, .venv, venv, __pycache__, devDependencies (sauf justification).
