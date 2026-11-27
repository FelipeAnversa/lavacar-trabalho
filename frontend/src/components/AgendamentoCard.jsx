import { dataBR, hora, moeda, STATUS } from "../fmt";

/** Cartão de agendamento; `children` = botões de ação. */
export default function AgendamentoCard({ a, children }) {
  return (
    <article className="card ag">
      <header>
        <strong>{dataBR(a.data)} · {hora(a.hora_inicio)}–{hora(a.hora_fim)}</strong>
        <span className={`badge ${a.status}`}>{STATUS[a.status]}</span>
      </header>
      <p>{a.itens.map((i) => i.nome).join(", ")}</p>
      <p>🚗 {a.modelo} ({a.placa}) · 👤 {a.cliente_nome}</p>
      <p className="preco">{moeda(a.valor_total)}</p>
      <details>
        <summary>Histórico</summary>
        <ul>{a.historico.map((h, i) => <li key={i}>{STATUS[h.status]} — {new Date(h.criado_em).toLocaleString("pt-BR")}</li>)}</ul>
      </details>
      {children && <div className="linha">{children}</div>}
    </article>
  );
}
