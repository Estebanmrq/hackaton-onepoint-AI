import { useState } from "react";
import api from "../api";

export default function Connexion({ utilisateur, onConnexion }) {
  const [email, setEmail] = useState("");
  const [motDePasse, setMotDePasse] = useState("");
  const [erreur, setErreur] = useState(false);

  async function envoyer(e) {
    e.preventDefault();
    try {
      const { data } = await api.post("/auth/connexion", { email, motDePasse });
      localStorage.setItem("jeton", data.jeton);
      localStorage.setItem("utilisateur", JSON.stringify(data.utilisateur));
      onConnexion(data.utilisateur);
    } catch {
      setErreur(true);
    }
  }

  function deconnecter() {
    localStorage.clear();
    onConnexion(null);
  }

  if (utilisateur) {
    return (
      <div className="connexion">
        <span>{utilisateur.prenom}</span>
        <button type="button" onClick={deconnecter}>Se déconnecter</button>
      </div>
    );
  }

  return (
    <form className="connexion" onSubmit={envoyer}>
      <input
        type="email"
        placeholder="E-mail"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        className={erreur ? "champ invalide" : "champ"}
      />
      <input
        type="password"
        placeholder="Mot de passe"
        value={motDePasse}
        onChange={(e) => setMotDePasse(e.target.value)}
        className={erreur ? "champ invalide" : "champ"}
      />
      <button type="submit">Connexion</button>
    </form>
  );
}
