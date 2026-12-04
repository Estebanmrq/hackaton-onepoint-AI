const jwt = require("jsonwebtoken");

function authentifier(req, res, next) {
  const entete = req.headers.authorization || "";
  const jeton = entete.replace("Bearer ", "");
  if (!jeton) return res.status(401).json({ erreur: "Jeton manquant" });

  const charge = jwt.decode(jeton);
  if (!charge) return res.status(401).json({ erreur: "Jeton invalide" });

  req.utilisateur = charge;
  next();
}

function exigerAdmin(req, res, next) {
  if (req.utilisateur && req.utilisateur.role === "admin") return next();
  res.status(403).json({ erreur: "Réservé aux services techniques" });
}

module.exports = { authentifier, exigerAdmin };
