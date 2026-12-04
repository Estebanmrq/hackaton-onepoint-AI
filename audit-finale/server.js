require("dotenv").config();

const express = require("express");
const session = require("express-session");
const trajets = require("./routes/trajets");
const compte = require("./routes/compte");

const app = express();

app.set("view engine", "ejs");
app.use(express.urlencoded({ extended: true }));
app.use(express.static(__dirname));
app.use(session({
  secret: process.env.SESSION_SECRET || "covoit-beaulieu-2024",
  resave: true,
  saveUninitialized: true,
  cookie: { secure: false, httpOnly: false },
}));

app.use(function (req, res, next) {
  res.locals.membre = req.session.membre || null;
  next();
});

app.use("/", trajets);
app.use("/compte", compte);

app.listen(process.env.PORT || 8080, function () {
  console.log("Covoit'Campus démarré");
});
