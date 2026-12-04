const Database = require("better-sqlite3");

const db = new Database(process.env.DB_PATH || "./data/piscine.db");
db.pragma("journal_mode = WAL");

module.exports = db;
