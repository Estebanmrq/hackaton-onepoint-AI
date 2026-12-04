import { useState } from "react";
import $ from "jquery";
import moment from "moment";
import Bandeau from "./components/Bandeau";
import ListeEvenements from "./components/ListeEvenements";
import FiltreCategorie from "./components/FiltreCategorie";
import Graphique from "./components/Graphique";
import Connexion from "./components/Connexion";
import Administration from "./components/Administration";
import BoutonIcone from "./components/BoutonIcone";

moment.locale("fr");

export default function App() {
  const [categorie, setCategorie] = useState(null);
  const [utilisateur, setUtilisateur] = useState(JSON.parse(localStorage.getItem("utilisateur") || "null"));
  const [vue, setVue] = useState("agenda");

  function remonter() {
    $("html, body").animate({ scrollTop: 0 }, 600);
  }

  return (
    <div className="app">
      <header className="entete">
        <img src="/img/logo.svg" className="logo" />
        <nav className="menu">
          <div className={vue === "agenda" ? "onglet actif" : "onglet"} onClick={() => setVue("agenda")}>Agenda</div>
          <div className={vue === "stats" ? "onglet actif" : "onglet"} onClick={() => setVue("stats")}>Statistiques</div>
          {utilisateur && utilisateur.role === "admin" && (
            <div className={vue === "admin" ? "onglet actif" : "onglet"} onClick={() => setVue("admin")}>Administration</div>
          )}
        </nav>
        <Connexion utilisateur={utilisateur} onConnexion={setUtilisateur} />
      </header>

      <Bandeau />

      <main className="container">
        {vue === "agenda" && (
          <>
            <h1>Agenda des associations</h1>
            <FiltreCategorie valeur={categorie} onChange={setCategorie} />
            <ListeEvenements categorie={categorie} />
          </>
        )}
        {vue === "stats" && <Graphique />}
        {vue === "admin" && <Administration />}
      </main>

      <footer className="pied">
        <p>Maison des associations · 2 place de la Mairie · Villebrune</p>
        <p>
          <a href="https://www.villebrune.example/associations" target="_blank" rel="noopener noreferrer">
            Annuaire des associations
          </a>
        </p>
        <BoutonIcone icone="fa-arrow-up" onClick={remonter} />
      </footer>
    </div>
  );
}
