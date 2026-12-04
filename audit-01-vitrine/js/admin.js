// Accès à l'espace bénévoles

document.getElementById("form-connexion").addEventListener("submit", function (e) {
  e.preventDefault();
  var saisie = document.getElementById("mot-de-passe").value;
  if (saisie === CONFIG.motDePasseBenevoles) {
    localStorage.setItem("benevole", "oui");
    document.getElementById("tableau-bord").hidden = false;
  } else {
    alert("Mot de passe incorrect");
  }
});

if (localStorage.getItem("benevole") === "oui") {
  document.getElementById("tableau-bord").hidden = false;
}
