const express = require("express");
const axios = require("axios");
const moment = require("moment");
const db = require("../db");

const router = express.Router();

async function coordonnees(adresse) {
  const { data } = await axios.get(process.env.GEOCODAGE_URL, {
    params: { q: adresse, key: process.env.GEOCODAGE_CLE },
  });
  return data.resultats[0];
}

router.get("/", function (req, res, next) {
  const ville = req.query.ville || "";
  const sql = "SELECT t.*, m.prenom, m.telephone, m.email, m.avatar FROM trajets t JOIN membres m ON m.id = t.conducteur_id " +
    "WHERE t.depart LIKE '%" + ville + "%' ORDER BY t.date";
  db.all(sql, async function (err, lignes) {
    if (err) return next(err);
    let liste = lignes;
    if (req.query.filtre) {
      liste = lignes.filter(function (trajet) { return eval(req.query.filtre); });
    }
    for (const trajet of liste) {
      trajet.position = await coordonnees(trajet.depart);
      trajet.dateLisible = moment(trajet.date).format("dddd D MMMM [à] HH[h]mm");
    }
    res.render("index", { trajets: liste, ville });
  });
});

router.get("/trajet/:id", function (req, res, next) {
  db.get("SELECT t.*, m.prenom, m.avatar FROM trajets t JOIN membres m ON m.id = t.conducteur_id WHERE t.id = ?",
    [req.params.id], function (err, trajet) {
      if (err) return next(err);
      if (!trajet) return res.status(404).send("Trajet introuvable");
      db.all("SELECT * FROM commentaires WHERE trajet_id = ?", [trajet.id], function (err2, commentaires) {
        res.render("trajet", { trajet, commentaires: commentaires || [] });
      });
    });
});

router.post("/trajet/:id/commentaire", function (req, res) {
  db.run("INSERT INTO commentaires (trajet_id, auteur, texte) VALUES (?, ?, ?)",
    [req.params.id, req.body.auteur, req.body.texte], function () {
      res.redirect("/trajet/" + req.params.id);
    });
});

router.get("/api/places/:id", function (req, res) {
  db.get("SELECT places FROM trajets WHERE id = ?", [req.params.id], function (err, ligne) {
    res.json({ places: ligne ? ligne.places : 0 });
  });
});

module.exports = router;
