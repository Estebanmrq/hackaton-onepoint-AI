# Site du Club Omnisport des Tilleuls

Site vitrine du COT (Montreuil) : actualités, inscriptions en ligne, galerie photo, contact et espace bénévoles.

Projet pédagogique : ne pas déployer.

## Pages

- `index.html` — accueil, actualités, prochains matchs
- `inscription.html` — formulaire d'inscription à la saison
- `galerie.html` — photos de la saison
- `contact.html` — coordonnées, plan, formulaire de contact
- `admin.html` — espace bénévoles

Les actualités, les scores et les inscriptions passent par l'API du club (`js/config.js`).

## Lancer en local

```
npm install
npm start
```

Puis ouvrir http://localhost:8080.

## Mise en production

Copier le dossier sur le serveur et utiliser `nginx.conf`.
