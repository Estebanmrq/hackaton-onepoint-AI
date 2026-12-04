# Piscine des Tilleuls

Site et API de la piscine municipale des Tilleuls : horaires, affluence en temps réel, réservation de créneaux de nage.

Projet pédagogique : ne pas déployer.

## Démarrage

```
cp .env.example .env    # puis renseigner JWT_SECRET
npm ci
node scripts/initialiser.js
npm start
```

Puis ouvrir http://localhost:3000.

## Tests

```
npm test
```
