# Rapport d'audit : `projets/audit-05-piscine`

| | |
|---|---|
| Cible | `projets/audit-05-piscine` (git@github.com:Estebanmrq/hackaton-onepoint-AI.git @ b24e4b4) |
| Scan | 2026-12-04T10:02:01+01:00 |
| Agent / modèle | Codex |
| Rapport généré | 2026-12-04T15:50:46Z |
| Findings retenus | **8** |

## Résumé exécutif

# Synthèse exécutive — audit Codex : `projets/audit-05-piscine`

Audit indépendant de la version `b24e4b4`, réalisé le 4 décembre 2026. La revue a exploité les artefacts `raw/audit-05-piscine/` et lu le code cible sans le lancer.

**Risque global : modéré à élevé**, surtout à cause de la dépendance `compression` connue vulnérable et de la configuration de démarrage qui accepte le secret JWT d’exemple. 8 constats sont retenus : 3 sécurité, 3 accessibilité et 2 écoconception. Aucun finding critique.

## Actions prioritaires

1. Mettre `compression` à jour vers 1.8.2 ou ultérieur et figer les dépendances dans un lockfile.
2. Refuser le placeholder `JWT_SECRET` et retirer le compte démo fixe du démarrage standard.
3. Corriger l’annonce des confirmations et le maintien du focus après réservation.
4. Ajouter la pagination côté client et empêcher le cache de servir des places disponibles périmées après réservation.

## Limites et observations hors des trois axes

- Analyse statique uniquement; aucun serveur, test ou code de la cible n’a été exécuté.
- Le README recommande `npm ci`, mais aucun `package-lock.json` n’est présent : cette commande ne peut pas satisfaire son contrat sans lockfile.
- `src/db.js` ouvre `./data/piscine.db` sans créer le dossier `data/`; le dépôt ne contient pas ce dossier. Le démarrage documenté peut donc échouer sur une copie vierge.
- Le README indique que le projet ne doit pas être déployé. Les remarques de configuration de production restent donc conditionnelles.
- Le plan d’accès est accompagné de l’adresse et des lignes de bus en texte; son alt manquant n’est pas repris comme finding distinct.

## Compteurs par axe et par gravité

| Axe | 🔴 critical | 🟠 high | 🟡 medium | 🔵 low | ⚪ info | Total |
|---|---:|---:|---:|---:|---:|---:|
| Sécurité | 0 | 1 | 2 | 0 | 0 | **3** |
| Accessibilité | 0 | 0 | 2 | 1 | 0 | **3** |
| Green IT | 0 | 0 | 0 | 2 | 0 | **2** |
| **Total** | **0** | **1** | **4** | **3** | **0** | **8** |

Échelle du sujet : 🔴 critical = **critique** · 🟠 high et 🟡 medium = **majeure** · 🔵 low et ⚪ info = **mineure**.

## Top 10 (tous axes confondus)

| # | Gravité | Axe | ID | Problème | Emplacement | Source | Confiance |
|---:|---|---|---|---|---|---|---|
| 1 | 🟠 high | Sécurité | [SEC-001](#sec-001) | compression 1.7.5 est vulnérable à un déni de service distant | `package.json:18` | osv-api | confirmed |
| 2 | 🟡 medium | Sécurité | [SEC-002](#sec-002) | Le compte de démonstration expose un identifiant et un mot de passe connus | `scripts/initialiser.js:1` | semgrep | likely |
| 3 | 🟡 medium | Accessibilité | [A11Y-001](#a11y-001) | La confirmation de réservation est annoncée dans la région de l’affluence | `public/js/app.js:50` | llm | likely |
| 4 | 🟡 medium | Accessibilité | [A11Y-002](#a11y-002) | Le rechargement de la liste détruit le bouton qui détenait le focus | `public/js/app.js:23` | llm | likely |
| 5 | 🟡 medium | Sécurité | [SEC-003](#sec-003) | Le secret JWT d’exemple est accepté comme secret de signature | `src/server.js:9` | llm | possible |
| 6 | 🔵 low | Accessibilité | [A11Y-003](#a11y-003) | Le plan fixe à 480 px peut provoquer un défilement horizontal sur petit écran | `public/index.html:68` | llm | likely |
| 7 | 🔵 low | Green IT | [GREEN-001](#green-001) | L’interface ne demande jamais les pages au-delà des 20 premiers créneaux | `public/js/app.js:21` | llm | likely |
| 8 | 🔵 low | Green IT | [GREEN-002](#green-002) | Les réponses de créneaux restent en cache après une réservation | `src/routes/creneaux.js:16` | llm | likely |

## Correctifs proposés

**6 correctifs proposés** : 1 vérifiés par un outil, 0 toujours signalés, 5 non vérifiés automatiquement.
Ils ont été écrits par l'agent `fixer` sur une **copie** du projet (`.fixes/audit-05-piscine`, branche `fix/audit-05-piscine`, un commit par finding). **Le code de `projets/audit-05-piscine` n'est pas modifié.**
Pour appliquer un correctif : `git apply --directory=projets/audit-05-piscine results/audit-05-piscine/fixes/<ID>.diff` (ou `all.patch` pour tous).

| Finding | Gravité | Correctif | Vérification | Fichiers | Diff |
|---|---|---|---|---|---|
| SEC-001 | high | Met à jour compression vers 1.8.2 (`5c6642a`) | ✅ vérifié : API OSV : compression@1.8.2 : 0 vulnérabilité(s) connue(s) | `package.json` (+1/−1) | [SEC-001.diff](fixes/SEC-001.diff) |
| SEC-002 | medium | Rend le compte de démonstration opt-in avec un mot de passe fourni hors du dépôt (`18d35d1`) | ⚪ non vérifié (à relire) : règle Semgrep d'origine introuvable à scripts/initialiser.js:1 | `README.md` (+2/−0), `scripts/initialiser.js` (+6/−3) | [SEC-002.diff](fixes/SEC-002.diff) |
| SEC-003 | medium | Refuse au démarrage un secret JWT d'exemple ou trop court (`2e0445f`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `.env.example` (+1/−0), `src/server.js` (+3/−2) | [SEC-003.diff](fixes/SEC-003.diff) |
| A11Y-001 | medium | Annonce le résultat de la réservation dans une région de statut dédiée (`1219511`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `public/index.html` (+1/−0), `public/js/app.js` (+1/−1) | [A11Y-001.diff](fixes/A11Y-001.diff) |
| A11Y-002 | medium | Replace le focus sur le bouton du créneau après le rechargement de la liste (`b00f9b7`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `public/index.html` (+1/−1), `public/js/app.js` (+5/−1) | [A11Y-002.diff](fixes/A11Y-002.diff) |
| GREEN-002 | low | Revalide la liste des créneaux au lieu de la mettre en cache 60 secondes (`c8919ce`) | ⚪ non vérifié (à relire) : pas de vérification automatique (source llm, code non exécuté) : correctif à relire | `src/routes/creneaux.js` (+1/−1) | [GREEN-002.diff](fixes/GREEN-002.diff) |

Détail et diffs : [`fixes/FIXES.md`](fixes/FIXES.md).

## Détail par axe

### Sécurité (3 findings)

> Revue indépendante Codex de la cible au commit b24e4b4, avec lecture de raw/audit-05-piscine (scan du 2026-12-04T14:28:07Z), des routes, du démarrage, du schéma et de l’interface. Trivy 0.76.2 et Semgrep 1.186.0 sont disponibles dans les données brutes; OSV-API remonte compression 1.7.5 vulnérable (GHSA-vc2v-76pw-4v95, corrigé en 1.8.2). OSV-Scanner signale no-manifest en l’absence de lockfile. Aucun code cible exécuté. Les constats de dépendance et de compte par défaut recoupent le rapport précédent; ceux-ci sont conservés ici car les preuves restent présentes.

<a id="sec-001"></a>

#### 🟠 SEC-001 : compression 1.7.5 est vulnérable à un déni de service distant

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| high (majeure) | confirmed | osv-api | `package.json:18` |

**Preuve**

```text
"compression": "1.7.5"; raw/audit-05-piscine/osv_manifest.json associe cette version à GHSA-vc2v-76pw-4v95 / CVE-2026-87776, sévérité HIGH, corrigé en 1.8.2. src/server.js:18 applique compression() aux réponses.
```

**Remédiation** : Mettre compression à 1.8.2 ou ultérieur, ajouter un lockfile et vérifier les versions résolues avant publication.

**Références** : GHSA-vc2v-76pw-4v95, CVE-2026-87776, CWE-401

**Correctif proposé** : Met à jour compression vers 1.8.2 · [diff](fixes/SEC-001.diff) · ✅ vérifié

<a id="sec-002"></a>

#### 🟡 SEC-002 : Le compte de démonstration expose un identifiant et un mot de passe connus

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | semgrep | `scripts/initialiser.js:1` |

**Preuve**

```text
// Crée le schéma et un compte de démonstration (mot de passe : demo-piscine, à changer) ; le script insère ensuite un compte fixe (lignes 12-13). README.md:12 recommande d’exécuter ce script sans distinguer environnement local et production. La validité du hash pour ce mot de passe n’a pas été vérifiée.
```

**Remédiation** : Supprimer le compte fixe du chemin d’initialisation normal; rendre le compte de démonstration explicitement opt-in et exiger un secret fourni hors du dépôt.

**Références** : CWE-798, OWASP A07:2021

**Correctif proposé** : Rend le compte de démonstration opt-in avec un mot de passe fourni hors du dépôt · [diff](fixes/SEC-002.diff) · ⚪ non vérifié (à relire)

<a id="sec-003"></a>

#### 🟡 SEC-003 : Le secret JWT d’exemple est accepté comme secret de signature

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | possible | llm | `src/server.js:9` |

**Preuve**

```text
if (!process.env.JWT_SECRET) { ... } ne vérifie que la présence de la variable. .env.example:4 propose JWT_SECRET=remplacer-par-une-valeur-aleatoire-de-32-octets et README.md:10 demande de copier ce fichier puis de renseigner la valeur.
```

**Remédiation** : Au démarrage, refuser le placeholder et les secrets trop courts; documenter la génération d’un secret aléatoire et ne jamais utiliser la valeur d’exemple.

**Références** : CWE-1391, CWE-798, OWASP A02:2021

**Correctif proposé** : Refuse au démarrage un secret JWT d'exemple ou trop court · [diff](fixes/SEC-003.diff) · ⚪ non vérifié (à relire)


### Accessibilité (3 findings)

> Revue statique des pages HTML, de public/js/app.js, de public/css/style.css et des SVG; aucun navigateur ni lecteur d’écran utilisé. Le plan d’accès possède déjà adresse et lignes de bus sous forme textuelle, ce qui réduit l’impact de l’absence de texte alternatif descriptif. L’audit ne porte pas sur connexion.html, absente de la cible.

<a id="a11y-001"></a>

#### 🟡 A11Y-001 : La confirmation de réservation est annoncée dans la région de l’affluence

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `public/js/app.js:50` |

**Preuve**

```text
document.getElementById("texte-affluence").textContent = reponse.ok ? "Créneau réservé." : "Ce créneau n'est plus disponible."; public/index.html:47 donne à ce même paragraphe aria-live="polite" et il est mis à jour à chaque rafraîchissement de l’affluence (app.js:58).
```

**Remédiation** : Créer une région role="status" dédiée aux réservations et laisser le texte d’affluence décrire uniquement la fréquentation.

**Références** : WCAG 2.2 — 4.1.3 Messages de statut, RGAA 4.1 — 7.5

**Correctif proposé** : Annonce le résultat de la réservation dans une région de statut dédiée · [diff](fixes/A11Y-001.diff) · ⚪ non vérifié (à relire)

<a id="a11y-002"></a>

#### 🟡 A11Y-002 : Le rechargement de la liste détruit le bouton qui détenait le focus

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| medium (majeure) | likely | llm | `public/js/app.js:23` |

**Preuve**

```text
liste.innerHTML = ""; reconstruit toute la liste; reserver() appelle chargerCreneaux() après la réponse (ligne 52), ce qui retire du DOM le bouton activé et laisse le focus sans cible de continuation définie.
```

**Remédiation** : Après le rechargement, replacer le focus sur le bouton correspondant s’il existe, ou sur le message de statut de réservation.

**Références** : WCAG 2.2 — 2.4.3 Parcours du focus, RGAA 4.1 — 7.3

**Correctif proposé** : Replace le focus sur le bouton du créneau après le rechargement de la liste · [diff](fixes/A11Y-002.diff) · ⚪ non vérifié (à relire)

<a id="a11y-003"></a>

#### 🔵 A11Y-003 : Le plan fixe à 480 px peut provoquer un défilement horizontal sur petit écran

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `public/index.html:68` |

**Preuve**

```text
<img src="img/plan.svg" width="480" height="300">; le document réserve des marges horizontales dans main et aucun style max-width pour cette image n’est défini dans la feuille de style.
```

**Remédiation** : Ajouter max-width: 100% et height: auto aux images de contenu, puis vérifier le reflow à 320 pixels.

**Références** : WCAG 2.2 — 1.4.10 Redimensionnement (AA), RGAA 4.1 — 10.11


### Green IT (2 findings)

> Inventaire raw: 16 fichiers, 3 SVG totalisant environ 1 Ko, aucun JS/CSS au-dessus de 100 Ko. Revue statique uniquement; pas de mesure réseau, CPU ou volumétrie de base. La pagination côté serveur est implémentée, mais l’interface n’en expose pas le paramètre page.

<a id="green-001"></a>

#### 🔵 GREEN-001 : L’interface ne demande jamais les pages au-delà des 20 premiers créneaux

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `public/js/app.js:21` |

**Preuve**

```text
const reponse = await fetch(API + "?tri=" + encodeURIComponent(tri));; src/routes/creneaux.js:7 fixe PAR_PAGE = 20 et les lignes 11-15 calculent un OFFSET avec req.query.page. Le client ne transmet pas page et n’offre pas de contrôle de pagination.
```

**Remédiation** : Ajouter une navigation paginée côté client, ou faire évoluer l’API pour charger progressivement les créneaux nécessaires.

**Références** : RGESN — limiter les données transférées et afficher les collections par pages, creedengo GCI13

<a id="green-002"></a>

#### 🔵 GREEN-002 : Les réponses de créneaux restent en cache après une réservation

| Gravité | Confiance | Source | Emplacement |
|---|---|---|---|
| low (mineure) | likely | llm | `src/routes/creneaux.js:16` |

**Preuve**

```text
res.set("Cache-Control", "public, max-age=60");; une réservation modifie places_restantes dans la transaction aux lignes 26-30, puis le client recharge immédiatement la même URL (public/js/app.js:52). Un cache partagé ou navigateur peut donc resservir une capacité périmée jusqu’à 60 secondes.
```

**Remédiation** : Pour une ressource mutable de réservation, utiliser un cache privé sans stockage ou revalidation adaptée (par exemple no-store), puis vérifier le comportement après mutation.

**Références** : RGESN — éviter les transferts inutiles et garder les données cohérentes

**Correctif proposé** : Revalide la liste des créneaux au lieu de la mettre en cache 60 secondes · [diff](fixes/GREEN-002.diff) · ⚪ non vérifié (à relire)


## Couverture et méthode

| Outil | Statut | Version |
|---|---|---|
| trivy | ✅ ok | 0.76.2 |
| semgrep | ✅ ok | 1.186.0 |
| osv-scanner | ⚠️ no-manifest | 2.7.1 |
| osv-api | ✅ ok |  |
| a11y-inventory | ✅ ok |  |
| green-inventory | ✅ ok |  |

1. **Scanners déterministes** (`scripts/scan.sh`) : Trivy, Semgrep, OSV-Scanner, API OSV (package.json sans lockfile), inventaires a11y et green → [`raw/audit-05-piscine/`](../../raw/audit-05-piscine/).
2. **Sous-agents LLM** (`.claude/agents/`) : trient les sorties d'outils, éliminent les faux positifs, vérifient l'exploitabilité dans le code et complètent par une lecture ciblée → `results/audit-05-piscine/<axe>.json`.
3. **Validation et fusion** (`scripts/report.py`) : schéma (jsonschema), fichier et ligne cités vérifiés dans la cible, findings invalides écartés → ce rapport.

**Confiance** : `confirmed` = signalé par un outil et vérifié ; `likely` = très probable ; `possible` = à vérifier. Un finding issu uniquement de la lecture du code (`source: llm`) ne dépasse jamais `likely`.
Périmètre exclu : .git, node_modules, vendor, bower_components, test, tests, __tests__, spec, e2e, cypress, coverage, .venv, venv, __pycache__, devDependencies (sauf justification).
