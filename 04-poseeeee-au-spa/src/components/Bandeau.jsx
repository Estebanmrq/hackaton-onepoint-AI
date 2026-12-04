import { useEffect, useState } from "react";

const IMAGES = [
  { src: "/img/bandeau-1.png", texte: "Forum des associations — samedi 6 septembre" },
  { src: "/img/bandeau-2.png", texte: "Fête de quartier — dimanche 21 septembre" },
  { src: "/img/bandeau-3.png", texte: "Collecte solidaire — tout le mois d'octobre" },
];

export default function Bandeau() {
  const [courant, setCourant] = useState(0);

  useEffect(() => {
    const minuteur = setInterval(() => setCourant((c) => (c + 1) % IMAGES.length), 3000);
    return () => clearInterval(minuteur);
  }, []);

  return (
    <div className="bandeau">
      {IMAGES.map((image, i) => (
        <img key={image.src} src={image.src} className={i === courant ? "visible" : "cachee"} />
      ))}
      <p className="bandeau-texte">{IMAGES[courant].texte}</p>
    </div>
  );
}
