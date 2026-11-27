import { Link } from "react-router-dom";
import { moeda } from "../fmt";

export default function CardServico({ s }) {
  return (
    <article className="card">
      <h3>{s.nome}</h3>
      <p className="preco">{moeda(s.preco)}</p>
      <p>⏱ {s.duracao_min} min</p>
      <Link className="btn" to={`/agendar?servico=${s.id}`}>Agendar</Link>
    </article>
  );
}
