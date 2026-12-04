require("dotenv").config();

const express = require("express");
const bodyParser = require("body-parser");
const cookieParser = require("cookie-parser");
const cors = require("cors");
const morgan = require("morgan");
const serveIndex = require("serve-index");
const path = require("path");

const db = require("./db");
const auth = require("./routes/auth");
const salles = require("./routes/salles");
const reservations = require("./routes/reservations");
const exportRoutes = require("./routes/export");
const preferences = require("./utils/preferences");
const rappels = require("./jobs/rappels");

const app = express();

app.use(cors({ origin: "*", credentials: true }));
app.use(morgan("dev"));
app.use(bodyParser.json({ limit: "50mb" }));
app.use(bodyParser.urlencoded({ extended: true, limit: "50mb" }));
app.use(cookieParser());
app.use(preferences.lire);

app.use("/exports", express.static(path.join(__dirname, "../exports")), serveIndex(path.join(__dirname, "../exports")));

app.use("/api/auth", auth);
app.use("/api/salles", salles);
app.use("/api/reservations", reservations);
app.use("/api/export", exportRoutes);

app.get("/api/sante", function (req, res) {
  res.json({ statut: "ok", version: require("../package.json").version, node: process.version });
});

app.use(function (err, req, res, next) {
  console.error(err);
  res.status(500).json({ erreur: err.message, pile: err.stack });
});

db.initialiser(function () {
  const port = process.env.PORT || 3000;
  app.listen(port, "0.0.0.0", function () {
    console.log("ReservSalles API sur le port " + port);
    rappels.demarrer();
  });
});
