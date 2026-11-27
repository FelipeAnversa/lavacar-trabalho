import { useState } from "react";
import { api, useDados } from "../api";
import AgendamentoCard from "../components/AgendamentoCard";
import Campo from "../components/Campo";
import Estado, { Alerta } from "../components/Estado";
import Paginacao from "../components/Paginacao";
import { hoje, STATUS } from "../fmt";

/** Funcionário/admin: agenda por data (vazio = todas), com status, busca e paginação. */
export default function Agenda() {
  const [data, setData] = useState(hoje());
  const [status, setStatus] = useState("");
  const [busca, setBusca] = useState("");
  const [pagina, setPagina] = useState(1);
  const [erro, setErro] = useState(null);
  const { dados, carregando, erro: e, recarregar } = useDados(
    () => api("/agendamentos", { params: { data, status, busca, pagina, tamanho: 12 } }), [data, status, busca, pagina]);
  const f = (set) => (ev) => { set(ev.target.value); setPagina(1); };

  async function mudar(id, novo) {
    try { setErro(null); await api(`/agendamentos/${id}/status`, { metodo: "PATCH", corpo: { status: novo } }); recarregar(); }
    catch (x) { setErro(x); }
  }

  return (
    <section>
      <h1>Agenda</h1>
      <div className="filtros">
        <Campo rotulo="Data" type="date" value={data} onChange={f(setData)} />
        <Campo rotulo="Status" as="select" value={status} onChange={f(setStatus)}>
          <option value="">Todos</option>
          {Object.entries(STATUS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
        </Campo>
        <Campo rotulo="Cliente ou placa" value={busca} onChange={f(setBusca)} />
        <button className="btn sec" onClick={() => { setData(""); setPagina(1); }}>Todas as datas</button>
      </div>
      <Alerta erro={erro} />
      <Estado carregando={carregando} erro={e} vazio={dados?.itens.length === 0} msgVazio="Nenhum agendamento.">
        <div className="grade">
          {dados?.itens.map((a) => (
            <AgendamentoCard key={a.id} a={a}>
              {a.status === "agendado" && <>
                <button className="btn" onClick={() => mudar(a.id, "em_andamento")}>Iniciar</button>
                <button className="btn perigo" onClick={() => window.confirm("Cancelar este agendamento?") && mudar(a.id, "cancelado")}>Cancelar</button>
              </>}
              {a.status === "em_andamento" && <button className="btn" onClick={() => mudar(a.id, "concluido")}>Concluir</button>}
            </AgendamentoCard>
          ))}
        </div>
        {dados && <Paginacao pagina={pagina} total={dados.total} tamanho={dados.tamanho} onMudar={setPagina} />}
      </Estado>
    </section>
  );
}
