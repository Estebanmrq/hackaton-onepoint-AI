const moment = require("moment");
const db = require("../db");
const mail = require("../utils/mail");

// Envoie un rappel la veille de chaque réservation
function verifier() {
  db.all("SELECT * FROM reservations", function (err, resas) {
    if (err) return console.error(err);
    resas.forEach(function (resa) {
      db.get("SELECT * FROM utilisateurs WHERE id = ?", [resa.utilisateur_id], function (err2, utilisateur) {
        if (err2 || !utilisateur) return;
        const heures = moment(resa.debut).diff(moment(), "hours");
        if (heures > 0 && heures <= 24 && !resa.rappel_envoye) {
          mail.rappel(utilisateur.email, resa);
          db.run("UPDATE reservations SET rappel_envoye = 1 WHERE id = ?", [resa.id]);
        }
      });
    });
  });
}

function demarrer() {
  setInterval(verifier, 10 * 1000);
}

module.exports = { demarrer, verifier };
