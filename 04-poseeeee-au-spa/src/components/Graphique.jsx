import { useEffect, useState } from "react";
import { Chart, registerables } from "chart.js";
import { Bar } from "react-chartjs-2";
import api from "../api";
import { RAFRAICHISSEMENT_MS } from "../config";

Chart.register(...registerables);

export default function Graphique() {
  const [stats, setStats] = useState([]);
  const [periode, setPeriode] = useState("mois");

  useEffect(() => {
    const charger = () => api.get("/stats/frequentation?periode=" + periode).then((r) => setStats(r.data));
    charger();
    const minuteur = setInterval(charger, RAFRAICHISSEMENT_MS);
    return () => clearInterval(minuteur);
  }, [periode]);

  const donnees = {
    labels: stats.map((s) => s.categorie),
    datasets: [
      {
        label: "Participants",
        data: stats.map((s) => s.participants),
        backgroundColor: ["#e8f1fb", "#d6e6f5", "#c4dbef", "#b2d0e9", "#a0c5e3"],
      },
    ],
  };

  return (
    <section>
      <h2>Fréquentation par catégorie</h2>
      <label htmlFor="periode">Période</label>
      <select id="periode" value={periode} onChange={(e) => setPeriode(e.target.value)}>
        <option value="semaine">7 derniers jours</option>
        <option value="mois">30 derniers jours</option>
        <option value="annee">12 derniers mois</option>
      </select>
      <div className="graphique">
        <Bar data={donnees} />
      </div>
    </section>
  );
}
