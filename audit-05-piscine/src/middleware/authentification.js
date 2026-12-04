const jwt = require("jsonwebtoken");

function authentifier(req, res, next) {
  const entete = req.headers.authorization || "";
  const [type, jeton] = entete.split(" ");
  if (type !== "Bearer" || !jeton) return res.status(401).json({ erreur: "Authentification requise" });
  try {
    req.utilisateur = jwt.verify(jeton, process.env.JWT_SECRET, { algorithms: ["HS256"] });
    next();
  } catch {
    res.status(401).json({ erreur: "Jeton invalide ou expiré" });
  }
}

module.exports = { authentifier };
