const API = "/api/creneaux";

function formaterHeure(iso) {
  return new Intl.DateTimeFormat("fr-FR", { weekday: "long", hour: "2-digit", minute: "2-digit" }).format(new Date(iso));
}

async function chargerAffluence() {
  try {
    const reponse = await fetch(API + "/affluence");
    const { presents, capacite } = await reponse.json();
    document.getElementById("texte-affluence").textContent = presents + " nageurs sur " + capacite + " places";
    document.getElementById("jauge-affluence").value = presents;
  } catch (err) {
    document.getElementById("texte-affluence").textContent = "Affluence indisponible pour le moment.";
  }
}

async function chargerCreneaux() {
  const tri = document.getElementById("tri").value;
  const liste = document.getElementById("liste-creneaux");
  const reponse = await fetch(API + "?tri=" + encodeURIComponent(tri));
  const creneaux = await reponse.json();
  liste.innerHTML = "";
  for (const c of creneaux) {
    const li = document.createElement("li");
    li.className = "creneau";
    const texte = document.createElement("span");
    texte.textContent = formaterHeure(c.debut) + " · " + c.bassin + " · " + c.places_restantes + " places ";
    const bouton = document.createElement("button");
    bouton.type = "button";
    bouton.textContent = "Réserver";
    bouton.setAttribute("aria-label", "Réserver le créneau du " + formaterHeure(c.debut) + ", " + c.bassin);
    bouton.addEventListener("click", function () { reserver(c.id); });
    li.append(texte, bouton);
    liste.appendChild(li);
  }
}

async function reserver(id) {
  const jeton = sessionStorage.getItem("jeton");
  if (!jeton) {
    window.location.href = "connexion.html?retour=" + encodeURIComponent("#creneaux");
    return;
  }
  document.getElementById("creneau-choisi").value = id;
  const reponse = await fetch(API + "/" + id + "/reservation", {
    method: "POST",
    headers: { Authorization: "Bearer " + jeton },
  });
  document.getElementById("texte-affluence").textContent =
    reponse.ok ? "Créneau réservé." : "Ce créneau n'est plus disponible.";
  chargerCreneaux();
}

document.getElementById("tri").addEventListener("change", chargerCreneaux);
chargerAffluence();
chargerCreneaux();
setInterval(chargerAffluence, 60 * 1000);
