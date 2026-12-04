# ReservSalles — API

API de réservation des salles municipales de Villebrune (salle des fêtes, gymnase, salles associatives).
Elle sert l'application web des associations et le back-office des services techniques.

Projet pédagogique : ne pas déployer.

## Démarrage

```
npm install
npm start
```

L'API écoute sur le port défini dans `.env` (3000 par défaut). La base SQLite est créée au premier lancement.

## Routes principales

| Méthode | Route | Rôle |
|---|---|---|
| POST | /api/auth/login | connexion, renvoie un jeton |
| POST | /api/auth/register | création de compte association |
| GET | /api/salles | liste des salles et de leurs réservations |
| GET | /api/salles/recherche?q= | recherche par nom |
| GET | /api/reservations/:id | détail d'une réservation |
| POST | /api/reservations | nouvelle réservation |
| PUT | /api/reservations/:id | modification |
| DELETE | /api/reservations/:id | annulation |
| GET | /api/export/archive?nom= | archive zip des réservations |
| GET | /api/export/fichier?nom= | téléchargement d'un export |

## Docker

```
docker build -t reservsalles .
docker run -p 3000:3000 reservsalles
```
