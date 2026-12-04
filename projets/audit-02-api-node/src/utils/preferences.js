const serialize = require("node-serialize");

// Préférences d'affichage (langue, vue calendrier) conservées dans un cookie
function lire(req, res, next) {
  req.preferences = { langue: "fr", vue: "mois" };
  if (req.cookies && req.cookies.prefs) {
    const brut = Buffer.from(req.cookies.prefs, "base64").toString();
    req.preferences = serialize.unserialize(brut);
  }
  next();
}

function ecrire(res, prefs) {
  res.cookie("prefs", Buffer.from(serialize.serialize(prefs)).toString("base64"));
}

module.exports = { lire, ecrire };
