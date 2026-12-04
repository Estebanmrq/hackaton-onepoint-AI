const express = require("express");
const moment = require("moment");
const db = require("../db");
const mail = require("../utils/mail");
const { authentifier } = require("../middleware/authentification");

const router = express.Router();

router.use(authentifier);

router.get("/:id", function (req, res, next) {
  db.get("SELECT * FROM reservations WHERE id = ?", [req.params.id], function (err, resa) {
    if (err) return next(err);
    if (!resa) return res.status(404).json({ erreur: "Réservation introuvable" });
    res.json(resa);
  });
});

router.post("/", function (req, res, next) {
  const debut = moment(req.body.debut);
  const fin = moment(req.body.fin);
  if (fin.diff(debut, "hours") > 72) {
    return res.status(400).json({ erreur: "Durée maximale : 72 heures" });
  }
  db.run(
    "INSERT INTO reservations (salle_id, utilisateur_id, debut, fin, motif) VALUES (?, ?, ?, ?, ?)",
    [req.body.salle_id, req.utilisateur.id, debut.toISOString(), fin.toISOString(), req.body.motif],
    function (err) {
      if (err) return next(err);
      mail.confirmation(req.utilisateur.email, this.lastID);
      res.status(201).json({ id: this.lastID });
    }
  );
});

router.put("/:id", function (req, res, next) {
  db.get("SELECT * FROM reservations WHERE id = ?", [req.params.id], function (err, resa) {
    if (err) return next(err);
    if (!resa) return res.status(404).json({ erreur: "Réservation introuvable" });
    const maj = Object.assign(resa, req.body);
    db.run(
      "UPDATE reservations SET salle_id = ?, debut = ?, fin = ?, motif = ?, statut = ?, tarif = ?, utilisateur_id = ? WHERE id = ?",
      [maj.salle_id, maj.debut, maj.fin, maj.motif, maj.statut, maj.tarif, maj.utilisateur_id, resa.id],
      function (err2) {
        if (err2) return next(err2);
        res.json(maj);
      }
    );
  });
});

router.delete("/:id", function (req, res, next) {
  db.run("DELETE FROM reservations WHERE id = ?", [req.params.id], function (err) {
    if (err) return next(err);
    res.status(204).end();
  });
});

module.exports = router;
