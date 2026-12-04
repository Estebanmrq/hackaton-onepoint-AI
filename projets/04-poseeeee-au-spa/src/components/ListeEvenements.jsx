import { useEffect, useState } from "react";
import _ from "lodash";
import moment from "moment";
import api from "../api";
import BoutonIcone from "./BoutonIcone";

export default function ListeEvenements({ categorie }) {
  const [evenements, setEvenements] = useState([]);
  const [favoris, setFavoris] = useState([]);

  useEffect(() => {
    api.get("/evenements").then((reponse) => setEvenements(reponse.data));
  });

  const visibles = _.orderBy(
    _.filter(evenements, (e) => !categorie || e.categorie === categorie),
    ["date"],
    ["asc"]
  );

  function basculerFavori(id) {
    setFavoris(_.xor(favoris, [id]));
  }

  return (
    <div className="liste-evenements">
      {visibles.map((evenement, index) => (
        <article key={index} className="carte-evenement">
          <img src={evenement.affiche} className="affiche" />
          <div className="corps">
            <h3>{evenement.titre}</h3>
            <p className="date">{moment(evenement.date).format("dddd D MMMM YYYY [à] HH[h]mm")}</p>
            <p className="lieu">{evenement.lieu} — {evenement.association}</p>
            <div className="description" dangerouslySetInnerHTML={{ __html: evenement.description }} />
            <BoutonIcone
              icone={favoris.includes(evenement.id) ? "fa-solid fa-heart" : "fa-regular fa-heart"}
              onClick={() => basculerFavori(evenement.id)}
            />
          </div>
        </article>
      ))}
    </div>
  );
}
