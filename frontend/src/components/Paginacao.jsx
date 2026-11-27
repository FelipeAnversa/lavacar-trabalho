export default function Paginacao({ pagina, total, tamanho, onMudar }) {
  const ultima = Math.max(1, Math.ceil(total / tamanho));
  if (ultima === 1) return null;
  return (
    <nav className="paginacao" aria-label="Paginação">
      <button disabled={pagina <= 1} onClick={() => onMudar(pagina - 1)}>‹ Anterior</button>
      <span>Página {pagina} de {ultima}</span>
      <button disabled={pagina >= ultima} onClick={() => onMudar(pagina + 1)}>Próxima ›</button>
    </nav>
  );
}
