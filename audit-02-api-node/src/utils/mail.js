const fs = require("fs");
const path = require("path");
const nodemailer = require("nodemailer");

const transport = nodemailer.createTransport({
  host: process.env.SMTP_HOST || "smtp.villebrune.example",
  port: 587,
  auth: {
    user: process.env.SMTP_USER || "noreply@villebrune.example",
    pass: process.env.SMTP_PASSWORD || "Mairie-Smtp-2023!",
  },
});

function envoyer(a, sujet, texte, html) {
  return transport.sendMail({ from: "ReservSalles <noreply@villebrune.example>", to: a, subject: sujet, text: texte, html: html })
    .catch(function (err) { console.error("Envoi impossible", err.message); });
}

function bienvenue(utilisateur) {
  console.log("Nouveau compte :", JSON.stringify(utilisateur));
  return envoyer(utilisateur.email, "Bienvenue sur ReservSalles",
    "Bonjour " + utilisateur.association + ", votre compte est créé.");
}

function confirmation(email, idReservation) {
  const modele = fs.readFileSync(path.join(__dirname, "../templates/confirmation.html"), "utf8");
  const html = modele.replace(/{{numero}}/g, idReservation);
  return envoyer(email, "Réservation enregistrée",
    "Votre demande n°" + idReservation + " est en attente de validation par les services techniques.", html);
}

function reinitialisation(email, jeton) {
  return envoyer(email, "Réinitialisation du mot de passe",
    "Lien : https://reservsalles.villebrune.example/reinitialiser?jeton=" + jeton);
}

function rappel(email, resa) {
  return envoyer(email, "Rappel de réservation",
    "Votre réservation commence le " + resa.debut + ".");
}

module.exports = { bienvenue, confirmation, reinitialisation, rappel };
