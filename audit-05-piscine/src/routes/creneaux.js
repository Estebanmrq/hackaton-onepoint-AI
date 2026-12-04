const express = require("express");
const db = require("../db");
const { authentifier } = require("../middleware/authentification");

const router = express.Router();
const TRI = { date: "debut", bassin: "bassin", places: "places_restantes" };
const PAR_PAGE = 20;

router.get("/", function (req, res) {
  const colonne = TRI[req.query.tri] || "debut";
  const page = Math.max(0, parseInt(req.query.page, 10) || 0);
  const creneaux = db
    .prepare(`SELECT id, bassin, debut, fin, places_restantes FROM creneaux
              WHERE debut >= datetime('now') ORDER BY ${colonne} LIMIT ? OFFSET ?`)
    .all(PAR_PAGE, page * PAR_PAGE);
  res.set("Cache-Control", "public, max-age=60");
  res.json(creneaux);
});

router.get("/affluence", function (req, res) {
  const { presents, capacite } = db.prepare("SELECT presents, capacite FROM affluence WHERE id = 1").get();
  res.set("Cache-Control", "public, max-age=30");
  res.json({ presents, capacite });
});

const reserver = db.transaction(function (creneauId, nageurId) {
  const maj = db.prepare("UPDATE creneaux SET places_restantes = places_restantes - 1 WHERE id = ? AND places_restantes > 0")
    .run(creneauId);
  if (maj.changes === 0) return false;
  db.prepare("INSERT INTO reservations (creneau_id, nageur_id) VALUES (?, ?)").run(creneauId, nageurId);
  return true;
});

router.post("/:id/reservation", authentifier, function (req, res) {
  const id = Number(req.params.id);
  if (!Number.isInteger(id)) return res.status(400).json({ erreur: "Créneau invalide" });
  if (!reserver(id, req.utilisateur.id)) return res.status(409).json({ erreur: "Créneau complet" });
  res.status(201).json({ ok: true });
});

module.exports = router;
