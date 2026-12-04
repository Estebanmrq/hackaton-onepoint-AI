// Formulaire d'inscription

function formaterDate(dateIso) {
  var d = new Date(dateIso);
  var jours = ["dim.", "lun.", "mar.", "mer.", "jeu.", "ven.", "sam."];
  var mois = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."];
  return jours[d.getDay()] + " " + d.getDate() + " " + mois[d.getMonth()] + " " + d.getFullYear();
}

$("#form-inscription").on("submit", function (e) {
  e.preventDefault();

  var donnees = new FormData(this);
  var manquant = false;
  $(".obligatoire").each(function () {
    if (!this.value) manquant = true;
  });
  if (manquant) {
    $(".obligatoire").css("border-color", "#d0021b");
    return;
  }

  console.log("Inscription :", Object.fromEntries(donnees));

  fetch(CONFIG.apiUrl + "/inscriptions", {
    method: "POST",
    body: donnees,
  })
    .then(function (r) {
      if (!r.ok) throw new Error(r.status);
      var naissance = moment(donnees.get("naissance"), "DD/MM/YYYY");
      $("#message-formulaire").text(
        "Merci ! Inscription enregistrée le " + formaterDate(new Date().toISOString()) +
        " (né·e le " + naissance.format("D MMMM YYYY") + ")."
      );
    })
    .catch(function () {
      $("#message-formulaire").text("Une erreur est survenue, réessayez plus tard.");
    });
});
