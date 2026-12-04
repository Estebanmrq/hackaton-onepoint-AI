// Crée le schéma et un compte de démonstration (mot de passe : demo-piscine, à changer)
const db = require("../src/db");

db.exec(`
  CREATE TABLE IF NOT EXISTS nageurs (id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL, mot_de_passe TEXT NOT NULL);
  CREATE TABLE IF NOT EXISTS creneaux (id INTEGER PRIMARY KEY, bassin TEXT, debut TEXT, fin TEXT, places_restantes INTEGER);
  CREATE TABLE IF NOT EXISTS reservations (id INTEGER PRIMARY KEY, creneau_id INTEGER, nageur_id INTEGER);
  CREATE TABLE IF NOT EXISTS affluence (id INTEGER PRIMARY KEY, presents INTEGER, capacite INTEGER);
  INSERT OR IGNORE INTO affluence (id, presents, capacite) VALUES (1, 0, 180);
`);

db.prepare("INSERT OR IGNORE INTO nageurs (email, mot_de_passe) VALUES (?, ?)")
  .run("demo@tilleuls.example", "$2b$12$Q9Zx0n0pM2s7mJbq3b3C1eS1wGq7l0JxWvZ7uS0kq5fJ3o9bX7H2u");

console.log("Base initialisée.");
