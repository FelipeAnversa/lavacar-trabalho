import { useState } from "react";
import { api, useDados } from "../api";
import CardServico from "../components/CardServico";
import Estado from "../components/Estado";
import Paginacao from "../components/Paginacao";

export default function Servicos() {
  const [busca, setBusca] = useState("");
  const [termo, setTermo] = useState("");
  const [pagina, setPagina] = useState(1);
  const { dados, carregando, erro } = useDados(
    () => api("/servicos", { params: { busca: termo, pagina, tamanho: 9 } }), [termo, pagina]);
  return (
    <section>
      <h1>Nossos serviços</h1>
      <form className="busca" role="search" onSubmit={(e) => { e.preventDefault(); setPagina(1); setTermo(busca); }}>
        <label htmlFor="busca">Buscar serviço</label>
        <input id="busca" value={busca} onChange={(e) => setBusca(e.target.value)} placeholder="Ex.: polimento" />
        <button className="btn">Buscar</button>
      </form>
      <Estado carregando={carregando} erro={erro} vazio={dados?.itens.length === 0} msgVazio="Nenhum serviço encontrado.">
        <div className="grade">{dados?.itens.map((s) => <CardServico key={s.id} s={s} />)}</div>
        {dados && <Paginacao pagina={pagina} total={dados.total} tamanho={dados.tamanho} onMudar={setPagina} />}
      </Estado>
    </section>
  );
}
