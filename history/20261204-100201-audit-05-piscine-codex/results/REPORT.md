# Rapport d’audit Codex : `projets/audit-05-piscine`

| | |
|---|---|
| Auditeur | **Codex** |
| Cible | `projets/audit-05-piscine` (`b24e4b4`) |
| Date | 2026-12-04 |
| Méthode | Analyse statique du code et revue des sorties `raw/` |
| Résultats | **8 findings** : 3 sécurité, 3 accessibilité, 2 green IT |

# Synthèse exécutive — audit Codex : `projets/audit-05-piscine`

Audit indépendant de la version `b24e4b4`, réalisé le 4 décembre 2026. La revue a exploité les artefacts `raw/audit-05-piscine/` et lu le code cible sans le lancer.

**Risque global : modéré à élevé**, surtout à cause de la dépendance `compression` connue vulnérable et de la configuration de démarrage qui accepte le secret JWT d’exemple. 8 constats sont retenus : 3 sécurité, 3 accessibilité et 2 écoconception. Aucun finding critique.

## Actions prioritaires

1. Mettre `compression` à jour vers 1.8.2 ou ultérieur et figer les dépendances dans un lockfile.
2. Refuser le placeholder `JWT_SECRET` et retirer le compte démo fixe du démarrage standard.
3. Corriger l’annonce des confirmations et le maintien du focus après réservation.
4. Ajouter la pagination côté client et empêcher le cache de servir des places disponibles périmées après réservation.


## Findings

### Sécurité

#### SEC-001 — compression 1.7.5 est vulnérable à un déni de service distant

**Gravité :** high · **Confiance :** confirmed · **Source :** osv-api · **Emplacement :** `package.json:18`

**Preuve :** "compression": "1.7.5"; raw/audit-05-piscine/osv_manifest.json associe cette version à GHSA-vc2v-76pw-4v95 / CVE-2026-87776, sévérité HIGH, corrigé en 1.8.2. src/server.js:18 applique compression() aux réponses.

**Remédiation :** Mettre compression à 1.8.2 ou ultérieur, ajouter un lockfile et vérifier les versions résolues avant publication.

**Références :** GHSA-vc2v-76pw-4v95, CVE-2026-87776, CWE-401

#### SEC-002 — Le compte de démonstration expose un identifiant et un mot de passe connus

**Gravité :** medium · **Confiance :** likely · **Source :** semgrep · **Emplacement :** `scripts/initialiser.js:1`

**Preuve :** // Crée le schéma et un compte de démonstration (mot de passe : demo-piscine, à changer) ; le script insère ensuite un compte fixe (lignes 12-13). README.md:12 recommande d’exécuter ce script sans distinguer environnement local et production. La validité du hash pour ce mot de passe n’a pas été vérifiée.

**Remédiation :** Supprimer le compte fixe du chemin d’initialisation normal; rendre le compte de démonstration explicitement opt-in et exiger un secret fourni hors du dépôt.

**Références :** CWE-798, OWASP A07:2021

#### SEC-003 — Le secret JWT d’exemple est accepté comme secret de signature

**Gravité :** medium · **Confiance :** possible · **Source :** llm · **Emplacement :** `src/server.js:9`

**Preuve :** if (!process.env.JWT_SECRET) { ... } ne vérifie que la présence de la variable. .env.example:4 propose JWT_SECRET=remplacer-par-une-valeur-aleatoire-de-32-octets et README.md:10 demande de copier ce fichier puis de renseigner la valeur.

**Remédiation :** Au démarrage, refuser le placeholder et les secrets trop courts; documenter la génération d’un secret aléatoire et ne jamais utiliser la valeur d’exemple.

**Références :** CWE-1391, CWE-798, OWASP A02:2021


### Accessibilité

#### A11Y-001 — La confirmation de réservation est annoncée dans la région de l’affluence

**Gravité :** medium · **Confiance :** likely · **Source :** llm · **Emplacement :** `public/js/app.js:50`

**Preuve :** document.getElementById("texte-affluence").textContent = reponse.ok ? "Créneau réservé." : "Ce créneau n'est plus disponible."; public/index.html:47 donne à ce même paragraphe aria-live="polite" et il est mis à jour à chaque rafraîchissement de l’affluence (app.js:58).

**Remédiation :** Créer une région role="status" dédiée aux réservations et laisser le texte d’affluence décrire uniquement la fréquentation.

**Références :** WCAG 2.2 — 4.1.3 Messages de statut, RGAA 4.1 — 7.5

#### A11Y-002 — Le rechargement de la liste détruit le bouton qui détenait le focus

**Gravité :** medium · **Confiance :** likely · **Source :** llm · **Emplacement :** `public/js/app.js:23`

**Preuve :** liste.innerHTML = ""; reconstruit toute la liste; reserver() appelle chargerCreneaux() après la réponse (ligne 52), ce qui retire du DOM le bouton activé et laisse le focus sans cible de continuation définie.

**Remédiation :** Après le rechargement, replacer le focus sur le bouton correspondant s’il existe, ou sur le message de statut de réservation.

**Références :** WCAG 2.2 — 2.4.3 Parcours du focus, RGAA 4.1 — 7.3

#### A11Y-003 — Le plan fixe à 480 px peut provoquer un défilement horizontal sur petit écran

**Gravité :** low · **Confiance :** likely · **Source :** llm · **Emplacement :** `public/index.html:68`

**Preuve :** <img src="img/plan.svg" width="480" height="300">; le document réserve des marges horizontales dans main et aucun style max-width pour cette image n’est défini dans la feuille de style.

**Remédiation :** Ajouter max-width: 100% et height: auto aux images de contenu, puis vérifier le reflow à 320 pixels.

**Références :** WCAG 2.2 — 1.4.10 Redimensionnement (AA), RGAA 4.1 — 10.11


### Green IT

#### GREEN-001 — L’interface ne demande jamais les pages au-delà des 20 premiers créneaux

**Gravité :** low · **Confiance :** likely · **Source :** llm · **Emplacement :** `public/js/app.js:21`

**Preuve :** const reponse = await fetch(API + "?tri=" + encodeURIComponent(tri));; src/routes/creneaux.js:7 fixe PAR_PAGE = 20 et les lignes 11-15 calculent un OFFSET avec req.query.page. Le client ne transmet pas page et n’offre pas de contrôle de pagination.

**Remédiation :** Ajouter une navigation paginée côté client, ou faire évoluer l’API pour charger progressivement les créneaux nécessaires.

**Références :** RGESN — limiter les données transférées et afficher les collections par pages, creedengo GCI13

#### GREEN-002 — Les réponses de créneaux restent en cache après une réservation

**Gravité :** low · **Confiance :** likely · **Source :** llm · **Emplacement :** `src/routes/creneaux.js:16`

**Preuve :** res.set("Cache-Control", "public, max-age=60");; une réservation modifie places_restantes dans la transaction aux lignes 26-30, puis le client recharge immédiatement la même URL (public/js/app.js:52). Un cache partagé ou navigateur peut donc resservir une capacité périmée jusqu’à 60 secondes.

**Remédiation :** Pour une ressource mutable de réservation, utiliser un cache privé sans stockage ou revalidation adaptée (par exemple no-store), puis vérifier le comportement après mutation.

**Références :** RGESN — éviter les transferts inutiles et garder les données cohérentes


## Limites et observations hors des trois axes

- Analyse statique uniquement; aucun serveur, test ou code de la cible n’a été exécuté.
- Le README recommande `npm ci`, mais aucun `package-lock.json` n’est présent : cette commande ne peut pas satisfaire son contrat sans lockfile.
- `src/db.js` ouvre `./data/piscine.db` sans créer le dossier `data/`; le dépôt ne contient pas ce dossier. Le démarrage documenté peut donc échouer sur une copie vierge.
- Le README indique que le projet ne doit pas être déployé. Les remarques de configuration de production restent donc conditionnelles.
- Le plan d’accès est accompagné de l’adresse et des lignes de bus en texte; son alt manquant n’est pas repris comme finding distinct.
