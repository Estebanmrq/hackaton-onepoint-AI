# Critique : `projets/04-poseeeee-au-spa`

> Contre-expertise produite par l'agent `critic`. Elle ne remplace pas REPORT.md : elle conteste ses choix et ceux du projet.

## Verdict

L'équipe a traité le navigateur comme une zone de confiance : droits d'administration, secret de service et contrôle du rôle y sont tous les trois. La livraison est artisanale (artefacts commités, boucle FTP, aucun test, aucune version figée) et la stack empile des bibliothèques pour des besoins que la plateforme couvre déjà. À changer en premier : sortir toute autorisation du front et révoquer le jeton, puis remplacer le workflow de déploiement.

## Partie 1 : choix techniques

### C1 : l'administration est une page publique avec un passe-partout

- **Le choix** : les appels `/admin` utilisent un compte de service unique, embarqué dans le front, au lieu de la session de la personne connectée.
- **Preuve** : `src/api.js:19`, `headers: { Authorization: "Bearer " + ADMIN_TOKEN },` ; `src/config.js:3`, `// Jeton du compte de service utilisé par l'espace d'administration`
- **Pourquoi c'est un mauvais choix** : SEC-001 n'est qu'un symptôme. Même avec un jeton caché, aucune suppression d'inscription ne serait attribuable à une personne ni révocable individuellement ; la charge utile du jeton actuel (`eyJh***`) ne contient en outre aucun champ `exp`.
- **À la place** : `adminApi` réutilise le jeton de session ; rôle, expiration et journal des actions côté serveur.
- **Lien avec l'audit** : SEC-001

### C2 : un déploiement écrit à la main, qui ne sait qu'ajouter

- **Le choix** : une boucle `curl` sur FTP, dans le même job que le build, sans test, sans environnement protégé, sans suppression ni bascule atomique.
- **Preuve** : `.github/workflows/deploy.yml:27-28`, `for f in $(find dist -type f); do` puis `curl -T "$f" "ftp://ftp.maison-assos.example/www/${f#dist/}"`
- **Pourquoi c'est un mauvais choix** : un envoi interrompu laisse un site à moitié publié, et les anciens bundles (noms hachés) restent sur l'hébergement. Il n'y a aucun retour arrière.
- **À la place** : job `deploy` séparé, réservé à `push` sur `main`, synchronisation par SFTP/rsync avec suppression des fichiers orphelins, ou hébergement statique à déploiement atomique.
- **Lien avec l'audit** : SEC-002, SEC-004, SEC-014 sont des symptômes ; l'absence de nettoyage et de retour arrière n'est pas couverte.

### C3 : `dist/` commité alors que la CI le reconstruit

- **Le choix** : les artefacts générés (bundle, source map, polices, copies des bandeaux) sont versionnés.
- **Preuve** : `README.md:21`, ``Le dossier `dist/` est publié sur l'hébergement par la CI (`.github/workflows/deploy.yml`).`` ; `.github/workflows/deploy.yml:22`, `- run: npm run build`
- **Pourquoi c'est un mauvais choix** : deux sources de vérité, dont une que personne ne relit. Le secret est dupliqué dans l'historique git (bundle et `.map`) et les images lourdes y sont stockées deux fois.
- **À la place** : retirer `dist/` du suivi, l'ajouter à `.gitignore`, purger l'historique après révocation du jeton.
- **Lien avec l'audit** : SEC-001 et SEC-012 le mentionnent comme circonstance, aucun finding ne vise la décision.

### C4 : trois environnements différents, aucun reproductible

- **Le choix** : Node 18 en CI, `node:latest` dans Docker, `npm install` partout, pas de lockfile ; l'image lance en plus le serveur de développement.
- **Preuve** : `.github/workflows/deploy.yml:19`, `node-version: 18` ; `Dockerfile:1`, `FROM node:latest` ; `Dockerfile:8`, `CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]`
- **Pourquoi c'est un mauvais choix** : ce qui est testé en local, dans le conteneur et publié par la CI n'est pas la même chose. Node 18 n'est plus maintenu depuis 2025.
- **À la place** : une seule version LTS maintenue (`engines`, `.nvmrc`, image figée), `npm ci`, image multi-étapes servant `dist/`.
- **Lien avec l'audit** : SEC-011, SEC-013, SEC-015, GREEN-010 ; l'écart de versions et la fin de support de Node 18 ne sont pas couverts.

### C5 : une collection de bibliothèques à la place d'une stack

- **Le choix** : jQuery à côté de React, Moment, lodash, Bootstrap complet, Font Awesome complet, axios, à des versions exactes et pour partie vulnérables.
- **Preuve** : `package.json:16`, `"jquery": "3.6.0",` ; `src/App.jsx:20`, `$("html, body").animate({ scrollTop: 0 }, 600);`
- **Pourquoi c'est un mauvais choix** : chaque paquet superflu est une surface à corriger et du poids à livrer. Les trois dépendances signalées vulnérables (axios, Moment, lodash) ont toutes un équivalent natif.
- **À la place** : `window.scrollTo`, `Intl.DateTimeFormat`, méthodes de tableau, `fetch` dans un petit module.
- **Lien avec l'audit** : SEC-008, SEC-009, SEC-010, GREEN-005, GREEN-006

### C6 : les composants parlent au réseau et ignorent les échecs

- **Le choix** : pas de couche de données ; l'agenda, les statistiques et l'administration appellent l'API dans un effet, sans `catch`, sans état de chargement ni d'erreur.
- **Preuve** : `src/components/Administration.jsx:8`, `adminApi.get("/inscriptions").then((r) => setInscrits(r.data));` ; mêmes motifs dans `src/components/ListeEvenements.jsx:12` et `src/components/Graphique.jsx:14`
- **Pourquoi c'est un mauvais choix** : API en panne ou session expirée donnent un écran vide, et une suppression refusée ne dit rien. Aucun point central ne limite ni ne déduplique les requêtes, d'où l'ampleur de GREEN-002.
- **À la place** : un module de services ou un hook de requête unique (annulation, erreurs, cache), et un traitement du 401 dans l'intercepteur.
- **Lien avec l'audit** : GREEN-002, GREEN-003 ; la gestion d'erreur n'est pas couverte.

### C7 : aucun filet

- **Le choix** : ni test, ni lint, ni étape de vérification avant publication.
- **Preuve** : `package.json:6`, `"scripts": {` (le bloc ne déclare que `dev`, `build` et `preview`)
- **Pourquoi c'est un mauvais choix** : un `useEffect` sans tableau de dépendances, qui boucle sur l'API, part en production dès que le build passe.
- **À la place** : ESLint, quelques tests des parcours (connexion, agenda, suppression) comptant les appels réseau, exécutés en CI avant le déploiement.
- **Lien avec l'audit** : aucun : non couvert par les trois axes

## Partie 2 : contre-expertise de l'audit

### Faux positifs probables
| ID | Pourquoi | Preuve |
|---|---|---|
| GREEN-008 | Spéculatif : ni le volume ni la pagination serveur ne sont connus. Pour l'agenda d'une maison d'associations, rien n'établit un problème. | Le finding le dit : « L'API n'est pas dans le dépôt : volume et pagination serveur inconnus. » |
| A11Y-013 (en partie) | Un saut de h1 à h3 ou une vue commençant par h2 relève de la bonne pratique ; ce n'est pas à lui seul un échec WCAG net. Les titres restent balisés comme titres. | `src/components/ListeEvenements.jsx:31`, `<h3>{evenement.titre}</h3>` |

Aucun faux positif franc sur les findings critical et high : le code relu confirme les motifs.

### Gravités contestées
| ID | Gravité de l'audit | Gravité proposée | Argument |
|---|---|---|---|
| GREEN-002 | high | critical | Boucle sans fin tant que l'agenda, vue par défaut, est affiché et que l'API répond : chaque réponse fournit un nouveau tableau, donc un nouveau rendu et une nouvelle requête. Chaque visiteur martèle l'API ; c'est un problème de disponibilité avant d'être un problème d'écoconception. |
| SEC-006 | medium | low | La console n'est lisible que depuis le poste de l'utilisateur, et le jeton est déjà dans `localStorage`. |
| SEC-009 | medium | low | ReDoS dans l'onglet du visiteur, sur une date fournie par l'API ; l'autre CVE est déclarée non exploitable par le finding lui-même. |
| SEC-010 | medium | low | Le finding constate qu'aucune des fonctions vulnérables recherchées n'est appelée (seuls `orderBy`, `filter`, `xor`). |
| A11Y-013 | medium | low | Voir faux positifs probables. |

SEC-001, SEC-002 et A11Y-001 tiennent à leur niveau.

### Angles morts
- **Le rôle administrateur se fabrique dans la console** : `src/App.jsx:30`, `{utilisateur && utilisateur.role === "admin" && (`. Le rôle vient de `localStorage` (`src/App.jsx:16`). Écrire un faux `utilisateur` ouvre l'onglet, qui appelle l'API avec le jeton de service : liste et suppression des inscriptions sans même extraire le jeton (sous réserve que le serveur accepte ce jeton). L'audit le relègue dans les notes de l'axe au motif que SEC-001 domine ; retirer le jeton ne corrige pas ce contrôle. Sécurité, high.
- **Suppression d'une inscription sans confirmation ni annulation** : `src/components/Administration.jsx:36`, `onClick={() => supprimer(i.id)}`. Un clic ou une touche Entrée détruit une donnée d'une personne, sans retour possible dans l'interface (WCAG 3.3.4). A11Y-014 ne regarde que le libellé du bouton. Accessibilité, medium.
- **Les fichiers compromettants survivent à la correction** : `.github/workflows/deploy.yml:28`, `curl -T "$f" "ftp://ftp.maison-assos.example/www/${f#dist/}"`. Le workflow ne supprime rien : après reconstruction, l'ancien bundle contenant le jeton reste accessible s'il a été publié. SEC-012 demande de supprimer le `.map`, SEC-001 ne dit rien de l'ancien bundle. Sécurité, medium.
- **Lien du pied de page sous le seuil de contraste** : `src/App.jsx:54`, `<a href="https://www.villebrune.example/associations" target="_blank" rel="noopener noreferrer">`. Aucune règle de `app.css` ne change sa couleur ; avec le bleu de lien Bootstrap par défaut (`#0d6efd`, valeur non lue dans la cible) sur `#f4f6f8`, `contrast.py` donne 4.15:1 pour 4.5 requis. A11Y-008 n'a traité que le texte. Accessibilité, low, à confirmer au rendu.

### Doublons entre axes
- SEC-011, SEC-013, GREEN-010 : un seul Dockerfile de développement pris pour un livrable.
- SEC-007, GREEN-004 : les trois mêmes balises de suivi dans `index.html`.
- A11Y-009, GREEN-011 : la même ligne `animation: pulsation 1.5s infinite;`.
- SEC-008, SEC-009, SEC-010, GREEN-005 : mêmes dépendances superflues ou remplaçables.

Le total de 41 findings surestime donc le nombre de corrections distinctes.

## Note de fiabilité de l'audit : 7/10

Les findings majeurs sont prouvés, vérifiables et honnêtes sur leurs limites. L'audit perd des points pour le contrôle de rôle côté client laissé hors compte, la boucle de requêtes sous-classée, quelques gravités de dépendances gonflées et des doublons entre axes.
