export default function BoutonIcone({ icone, onClick }) {
  return (
    <button type="button" className="bouton-icone" onClick={onClick}>
      <i className={"fa " + icone}></i>
    </button>
  );
}
