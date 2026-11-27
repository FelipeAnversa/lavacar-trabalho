/** Trata carregando / erro / lista vazia; senão renderiza os filhos. */
export default function Estado({ carregando, erro, vazio, msgVazio = "Nada por aqui.", children }) {
  if (carregando) return <p className="estado" role="status">Carregando…</p>;
  if (erro) return <p className="estado erro" role="alert">{erro}</p>;
  if (vazio) return <p className="estado">{msgVazio}</p>;
  return children;
}

/** Mostra erro de ação (inclui detalhes de validação devolvidos pela API). */
export function Alerta({ erro }) {
  if (!erro) return null;
  return (
    <div className="estado erro" role="alert">
      {erro.message}
      {erro.detalhes?.length > 0 && <ul>{erro.detalhes.map((d, i) => <li key={i}>{d.campo}: {d.mensagem}</li>)}</ul>}
    </div>
  );
}
