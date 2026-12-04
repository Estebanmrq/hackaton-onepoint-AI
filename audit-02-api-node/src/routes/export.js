const express = require("express");
const fs = require("fs");
const path = require("path");
const { exec } = require("child_process");
const db = require("../db");
const { authentifier, exigerAdmin } = require("../middleware/authentification");

const router = express.Router();
const DOSSIER = path.join(__dirname, "../../exports");

router.use(authentifier, exigerAdmin);

// Export CSV de toutes les réservations, puis archive zip
router.get("/archive", function (req, res, next) {
  const nom = req.query.nom || "reservations";
  db.all("SELECT * FROM reservations", function (err, lignes) {
    if (err) return next(err);
    let csv = "id;salle;utilisateur;debut;fin;motif;statut;tarif\n";
    for (let i = 0; i < lignes.length; i++) {
      const l = lignes[i];
      csv = csv + [l.id, l.salle_id, l.utilisateur_id, l.debut, l.fin, l.motif, l.statut, l.tarif].join(";") + "\n";
    }
    fs.writeFileSync(path.join(DOSSIER, nom + ".csv"), csv);
    exec("cd " + DOSSIER + " && zip " + nom + ".zip " + nom + ".csv", function (err2) {
      if (err2) return next(err2);
      res.json({ fichier: nom + ".zip" });
    });
  });
});

router.get("/fichier", function (req, res) {
  const fichier = path.join(DOSSIER, req.query.nom);
  const contenu = fs.readFileSync(fichier);
  res.send(contenu);
});

module.exports = router;
