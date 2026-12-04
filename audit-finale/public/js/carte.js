// Carte de fond du campus et mise à jour des places
var carte = L.map("carte-fond").setView([48.1173, -1.6383], 15);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19 }).addTo(carte);

var zonePlaces = document.getElementById("places");
if (zonePlaces) {
  setInterval(function () {
    fetch("/api/places/" + zonePlaces.dataset.trajet)
      .then(function (r) { return r.json(); })
      .then(function (d) {
        var points = zonePlaces.querySelectorAll(".place");
        points.forEach(function (p, i) { p.className = i < d.places ? "place libre" : "place prise"; });
      });
  }, 2000);
}

function reserver(id) {
  fetch("/api/reserver/" + id, { method: "POST" }).then(function () { location.reload(); });
}
