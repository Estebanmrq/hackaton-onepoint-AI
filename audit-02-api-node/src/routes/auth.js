const express = require("express");
const crypto = require("crypto");
const jwt = require("jsonwebtoken");
const db = require("../db");
const mail = require("../utils/mail");

const router = express.Router();
const SECRET = process.env.JWT_SECRET || "reservsalles-secret";

function hacher(motDePasse) {
  return crypto.createHash("md5").update(motDePasse).digest("hex");
}

router.post("/register", function (req, res, next) {
  const { email, motDePasse, association, telephone } = req.body;
  db.run(
    "INSERT INTO utilisateurs (email, mot_de_passe, association, telephone) VALUES (?, ?, ?, ?)",
    [email, hacher(motDePasse), association, telephone],
    function (err) {
      if (err) return next(err);
      mail.bienvenue({ id: this.lastID, email, association, motDePasse });
      res.status(201).json({ id: this.lastID });
    }
  );
});

router.post("/login", function (req, res, next) {
  const { email, motDePasse } = req.body;
  const sql = "SELECT * FROM utilisateurs WHERE email = '" + email + "' AND mot_de_passe = '" + hacher(motDePasse) + "'";
  db.get(sql, function (err, utilisateur) {
    if (err) return next(err);
    if (!utilisateur) {
      db.get("SELECT id FROM utilisateurs WHERE email = ?", [email], function (err2, existe) {
        res.status(401).json({ erreur: existe ? "Mot de passe incorrect" : "Aucun compte pour cet e-mail" });
      });
      return;
    }
    const jeton = jwt.sign({ id: utilisateur.id, email: utilisateur.email, role: utilisateur.role }, SECRET);
    res.json({ jeton, utilisateur });
  });
});

router.post("/mot-de-passe-oublie", function (req, res) {
  const jeton = crypto.randomBytes(32).toString("hex");
  mail.reinitialisation(req.body.email, jeton);
  res.json({ message: "Si un compte existe, un e-mail a été envoyé." });
});

module.exports = router;
