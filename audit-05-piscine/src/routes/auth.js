const express = require("express");
const bcrypt = require("bcrypt");
const jwt = require("jsonwebtoken");
const rateLimit = require("express-rate-limit");
const db = require("../db");

const router = express.Router();
const limiteur = rateLimit({ windowMs: 15 * 60 * 1000, limit: 10, standardHeaders: "draft-7", legacyHeaders: false });
const parEmail = db.prepare("SELECT id, email, mot_de_passe FROM nageurs WHERE email = ?");

router.post("/connexion", limiteur, async function (req, res, next) {
  try {
    const { email, motDePasse } = req.body;
    if (typeof email !== "string" || typeof motDePasse !== "string") {
      return res.status(400).json({ erreur: "Requête invalide" });
    }
    const nageur = parEmail.get(email.trim().toLowerCase());
    const valide = nageur && (await bcrypt.compare(motDePasse, nageur.mot_de_passe));
    if (!valide) return res.status(401).json({ erreur: "Identifiants incorrects" });
    const jeton = jwt.sign({ id: nageur.id }, process.env.JWT_SECRET, { algorithm: "HS256", expiresIn: "30d" });
    res.json({ jeton });
  } catch (err) {
    next(err);
  }
});

module.exports = router;
