const sqlite3 = require("sqlite3");
const fs = require("fs");
const path = require("path");

const chemin = process.env.DB_PATH || "./data/reservsalles.db";
fs.mkdirSync(path.dirname(chemin), { recursive: true });

const db = new sqlite3.Database(chemin);

function initialiser(fini) {
  db.serialize(function () {
    db.run(`CREATE TABLE IF NOT EXISTS utilisateurs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      email TEXT UNIQUE,
      mot_de_passe TEXT,
      association TEXT,
      telephone TEXT,
      role TEXT DEFAULT 'association'
    )`);
    db.run(`CREATE TABLE IF NOT EXISTS salles (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      nom TEXT,
      capacite INTEGER,
      adresse TEXT,
      equipements TEXT
    )`);
    db.run(`CREATE TABLE IF NOT EXISTS reservations (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      salle_id INTEGER,
      utilisateur_id INTEGER,
      debut TEXT,
      fin TEXT,
      motif TEXT,
      statut TEXT DEFAULT 'en_attente',
      tarif REAL DEFAULT 0,
      rappel_envoye INTEGER DEFAULT 0
    )`, fini);
  });
}

module.exports = db;
module.exports.initialiser = initialiser;
