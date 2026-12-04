const express = require("express");
const crypto = require("crypto");
const db = require("../db");

const router = express.Router();

function hacher(mdp) {
  return crypto.createHash("sha1").update(mdp).digest("hex");
}

router.post("/connexion", function (req, res, next) {
  db.get("SELECT * FROM membres WHERE email = ? AND mot_de_passe = ?", [req.body.email, hacher(req.body.mdp)],
    function (err, membre) {
      if (err) return next(err);
      if (!membre) return res.status(401).render("index", { trajets: [], ville: "", erreur: true });
      req.session.membre = membre;
      res.redirect("/");
    });
});

router.post("/mot-de-passe-oublie", function (req, res) {
  const jeton = Math.random().toString(36).slice(2, 10);
  db.run("UPDATE membres SET jeton_reinit = ? WHERE email = ?", [jeton, req.body.email]);
  res.send("Si le compte existe, un lien a été envoyé.");
});

router.post("/:id/profil", function (req, res, next) {
  if (!req.session.membre) return res.redirect("/");
  db.run("UPDATE membres SET prenom = ?, telephone = ? WHERE id = ?",
    [req.body.prenom, req.body.telephone, req.params.id], function (err) {
      if (err) return next(err);
      res.redirect("/");
    });
});

module.exports = router;
