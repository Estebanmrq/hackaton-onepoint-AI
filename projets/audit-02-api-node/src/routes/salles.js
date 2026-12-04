const express = require("express");
const _ = require("lodash");
const db = require("../db");

const router = express.Router();

// Liste des salles, chacune avec ses réservations
router.get("/", function (req, res, next) {
  db.all("SELECT * FROM salles", function (err, salles) {
    if (err) return next(err);
    let restantes = salles.length;
    if (restantes === 0) return res.json([]);
    salles.forEach(function (salle) {
      db.all("SELECT * FROM reservations WHERE salle_id = " + salle.id, function (err2, resas) {
        salle.reservations = resas || [];
        restantes--;
        if (restantes === 0) res.json(_.sortBy(salles, "nom"));
      });
    });
  });
});

router.get("/recherche", function (req, res, next) {
  const q = req.query.q || "";
  db.all("SELECT * FROM salles WHERE nom LIKE '%" + q + "%'", function (err, salles) {
    if (err) return next(err);
    res.json(salles);
  });
});

router.get("/:id", function (req, res, next) {
  db.get("SELECT * FROM salles WHERE id = ?", [req.params.id], function (err, salle) {
    if (err) return next(err);
    if (!salle) return res.status(404).json({ erreur: "Salle introuvable" });
    res.json(salle);
  });
});

module.exports = router;
