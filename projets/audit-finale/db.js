const sqlite3 = require("sqlite3");

const db = new sqlite3.Database("./covoit.db");

db.serialize(function () {
  db.run(`CREATE TABLE IF NOT EXISTS membres (id INTEGER PRIMARY KEY, prenom TEXT, email TEXT UNIQUE,
          telephone TEXT, mot_de_passe TEXT, jeton_reinit TEXT, avatar TEXT)`);
  db.run(`CREATE TABLE IF NOT EXISTS trajets (id INTEGER PRIMARY KEY, conducteur_id INTEGER, depart TEXT,
          arrivee TEXT, date TEXT, places INTEGER, prix REAL)`);
  db.run(`CREATE TABLE IF NOT EXISTS reservations (id INTEGER PRIMARY KEY, trajet_id INTEGER, passager_id INTEGER)`);
  db.run(`CREATE TABLE IF NOT EXISTS commentaires (id INTEGER PRIMARY KEY, trajet_id INTEGER, auteur TEXT, texte TEXT)`);
});

module.exports = db;
