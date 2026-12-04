import { useState } from "react";
import { CATEGORIES } from "../config";

export default function FiltreCategorie({ valeur, onChange }) {
  const [ouvert, setOuvert] = useState(false);

  function choisir(categorie) {
    onChange(categorie);
    setOuvert(false);
  }

  return (
    <div className="filtre">
      <div className="filtre-bouton" onClick={() => setOuvert(!ouvert)}>
        {valeur || "Toutes les catégories"} <i className="fa-solid fa-chevron-down"></i>
      </div>
      {ouvert && (
        <div className="filtre-liste">
          <div className="filtre-option" onClick={() => choisir(null)}>Toutes les catégories</div>
          {CATEGORIES.map((c) => (
            <div key={c} className="filtre-option" onClick={() => choisir(c)}>{c}</div>
          ))}
        </div>
      )}
    </div>
  );
}
