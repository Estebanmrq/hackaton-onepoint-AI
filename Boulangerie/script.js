const MAPS_API_KEY = "AIzaSyD4f8Kq2Lr7Xw0bN3mJt9Vh1cPzE6uYsQo";

const HORAIRES = [
  { jour: "Mardi au samedi", heures: "7h00 – 20h00" },
  { jour: "Dimanche", heures: "7h00 – 13h30" },
  { jour: "Lundi", heures: "Fermé" },
];

// Message personnalisé : index.html?prenom=Camille
const params = new URLSearchParams(window.location.search);
const prenom = params.get("prenom");
if (prenom) {
  document.getElementById("message-accueil").innerHTML =
    "Bonjour " + prenom + ", ravi de vous revoir !";
}

function afficherHoraires() {
  const liste = document.getElementById("liste-horaires");
  liste.textContent = "";
  HORAIRES.forEach(function (h) {
    const li = document.createElement("li");
    li.textContent = h.jour + " : " + h.heures;
    liste.appendChild(li);
  });
}

function rafraichirStatut() {
  fetch("horaires.json")
    .then(function (r) { return r.json(); })
    .then(function (data) {
      $("#statut-ouverture").text(data.ouvert ? "Ouvert en ce moment" : "Fermé en ce moment");
    });
}

function ouvrirCommande() {
  $("#panneau-commande").removeAttr("hidden");
}

function chargerCarte() {
  const s = document.createElement("script");
  s.src = "https://maps.googleapis.com/maps/api/js?key=" + MAPS_API_KEY + "&callback=initCarte";
  document.head.appendChild(s);
}

function initCarte() {
  new google.maps.Map(document.getElementById("carte"), {
    center: { lat: 48.8771, lng: 2.3925 },
    zoom: 16,
  });
}

$("#form-newsletter").on("submit", function (e) {
  e.preventDefault();
  alert("Merci, à bientôt dans la gazette !");
});

afficherHoraires();
rafraichirStatut();
setInterval(rafraichirStatut, 1000);
chargerCarte();
