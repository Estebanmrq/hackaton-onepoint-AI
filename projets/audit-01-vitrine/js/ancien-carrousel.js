// Carrousel de la saison 2022 (photos des équipes)

var CarrouselEquipes = (function () {
  var images = [];
  var courant = 0;
  var minuteur = null;

  function precharger(liste) {
    images = liste.map(function (src) {
      var img = new Image();
      img.src = src;
      return img;
    });
  }

  function afficher(conteneur) {
    if (!images.length) return;
    conteneur.innerHTML = "";
    conteneur.appendChild(images[courant]);
  }

  function demarrer(selecteur, liste, delai) {
    var conteneur = document.querySelector(selecteur);
    if (!conteneur) return;
    precharger(liste);
    afficher(conteneur);
    minuteur = setInterval(function () {
      courant = (courant + 1) % images.length;
      afficher(conteneur);
    }, delai || 4000);
  }

  function arreter() {
    clearInterval(minuteur);
  }

  return { demarrer: demarrer, arreter: arreter };
})();
