// Page d'accueil : menu, recherche, carrousel, actualités, scores en direct

moment.locale("fr");

var actualites = [];
var indexCarrousel = 0;

function basculerMenu() {
  document.getElementById("menu").classList.toggle("ouvert");
}

function formaterDate(dateIso) {
  var d = new Date(dateIso);
  var jours = ["dim.", "lun.", "mar.", "mer.", "jeu.", "ven.", "sam."];
  var mois = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."];
  return jours[d.getDay()] + " " + d.getDate() + " " + mois[d.getMonth()] + " " + d.getFullYear();
}

// Recherche : index.html?q=tournoi
function afficherRecherche() {
  var q = new URLSearchParams(location.search).get("q");
  if (!q) return;
  document.getElementById("champ-recherche").value = q;
  var trouvees = _.filter(actualites, function (a) {
    return a.titre.toLowerCase().indexOf(q.toLowerCase()) !== -1;
  });
  document.getElementById("resultat-recherche").innerHTML =
    trouvees.length + " résultat(s) pour <strong>" + q + "</strong>";
}

// Actualités : une requête par catégorie
function chargerActualites() {
  var promesses = CONFIG.categories.map(function (categorie) {
    return fetch(CONFIG.apiUrl + "/actualites")
      .then(function (r) { return r.json(); })
      .then(function (toutes) {
        return toutes.filter(function (a) { return a.categorie === categorie; });
      });
  });
  return Promise.all(promesses).then(function (parCategorie) {
    actualites = _.flatten(parCategorie);
    afficherActualites();
    afficherCarrousel();
    afficherRecherche();
  });
}

function afficherActualites() {
  var conteneur = document.getElementById("actualites");
  conteneur.textContent = "";
  _.sortBy(actualites, "date").reverse().forEach(function (a) {
    var article = document.createElement("article");
    var titre = document.createElement("h4");
    titre.textContent = a.titre;
    var date = document.createElement("p");
    date.textContent = moment(a.date).format("dddd D MMMM YYYY");
    var resume = document.createElement("p");
    resume.textContent = a.resume;
    article.append(titre, date, resume);
    conteneur.appendChild(article);
  });
}

function afficherCarrousel() {
  var a = actualites[indexCarrousel];
  if (!a) return;
  $("#carrousel-contenu").html(
    '<img src="' + a.image + '" alt="">' +
    "<p>" + a.titre + " — " + formaterDate(a.date) + "</p>"
  );
}

function carrouselPrecedent() {
  indexCarrousel = (indexCarrousel - 1 + actualites.length) % actualites.length;
  afficherCarrousel();
}

function carrouselSuivant() {
  indexCarrousel = (indexCarrousel + 1) % actualites.length;
  afficherCarrousel();
}

// Scores en direct
function rafraichirScores() {
  fetch(CONFIG.apiUrl + "/scores/direct")
    .then(function (r) { return r.json(); })
    .then(function (scores) {
      document.getElementById("scores-direct").textContent = scores
        .map(function (s) { return s.equipe + " " + s.score; })
        .join(" · ");
    })
    .catch(function () {});
}

// Animation des cartes au défilement
window.addEventListener("scroll", function () {
  document.querySelectorAll(".section-carte").forEach(function (carte) {
    var rect = carte.getBoundingClientRect();
    carte.style.opacity = rect.top < window.innerHeight ? 1 : 0.3;
  });
});

chargerActualites();
rafraichirScores();
setInterval(rafraichirScores, CONFIG.rafraichissementScores);
