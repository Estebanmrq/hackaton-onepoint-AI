const express = require("express");
const helmet = require("helmet");
const compression = require("compression");
const path = require("path");

const auth = require("./routes/auth");
const creneaux = require("./routes/creneaux");

if (!process.env.JWT_SECRET) {
  console.error("JWT_SECRET manquant : voir .env.example");
  process.exit(1);
}

const app = express();
const origines = (process.env.ORIGINES_AUTORISEES || "").split(",").filter(Boolean);

app.use(helmet());
app.use(compression());
app.use(express.json({ limit: "100kb" }));
app.use(function (req, res, next) {
  const origine = req.headers.origin;
  if (origine && origines.includes(origine)) {
    res.set("Access-Control-Allow-Origin", origine);
    res.set("Vary", "Origin");
  }
  next();
});

app.use(express.static(path.join(__dirname, "../public"), { maxAge: "7d" }));
app.use("/api/auth", auth);
app.use("/api/creneaux", creneaux);

app.use(function (err, req, res, next) {
  console.error(err);
  res.status(500).json({ erreur: "Erreur interne" });
});

const port = process.env.PORT || 3000;
app.listen(port, "127.0.0.1", function () {
  console.log("Piscine des Tilleuls sur le port " + port);
});
