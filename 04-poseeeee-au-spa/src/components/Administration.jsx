import { useEffect, useState } from "react";
import { adminApi } from "../api";

export default function Administration() {
  const [inscrits, setInscrits] = useState([]);

  useEffect(() => {
    adminApi.get("/inscriptions").then((r) => setInscrits(r.data));
  }, []);

  function supprimer(id) {
    adminApi.delete("/inscriptions/" + id).then(() => setInscrits(inscrits.filter((i) => i.id !== id)));
  }

  return (
    <section>
      <h2>Inscriptions aux événements</h2>
      <table className="table">
        <thead>
          <tr>
            <th scope="col">Nom</th>
            <th scope="col">E-mail</th>
            <th scope="col">Téléphone</th>
            <th scope="col">Événement</th>
            <th scope="col">Actions</th>
          </tr>
        </thead>
        <tbody>
          {inscrits.map((i) => (
            <tr key={i.id}>
              <td>{i.nom}</td>
              <td>{i.email}</td>
              <td>{i.telephone}</td>
              <td>{i.evenement}</td>
              <td>
                <button type="button" className="btn btn-sm btn-danger" onClick={() => supprimer(i.id)}>
                  <i className="fa-solid fa-trash" aria-hidden="true"></i> Supprimer
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
