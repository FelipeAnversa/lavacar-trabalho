import { useState } from "react";
import { api, useDados } from "../api";
import AgendamentoCard from "../components/AgendamentoCard";
import Campo from "../components/Campo";
import Estado, { Alerta } from "../components/Estado";
import Paginacao from "../components/Paginacao";
import { STATUS } from "../fmt";

/** Casos de uso 2 e histórico do cliente. */
export default function MeusAgendamentos() {
  const [status, setStatus] = useState("");
  const [pagina, setPagina] = useState(1);
  const [erro, setErro] = useState(null);
  const { dados, carregando, erro: e, recarregar } = useDados(
    () => api("/agendamentos/meus", { params: { status, pagina, tamanho: 6 } }), [status, pagina]);

  async function cancelar(id) {
    if (!window.confirm("Deseja realmente cancelar este agendamento?")) return;
    try { setErro(null); await api(`/agendamentos/${id}/cancelar`, { metodo: "PATCH" }); recarregar(); }
    catch (x) { setErro(x); }
  }

  return (
    <section>
      <h1>Meus agendamentos</h1>
      <Campo rotulo="Filtrar por status" as="select" value={status} onChange={(ev) => { setStatus(ev.target.value); setPagina(1); }}>
        <option value="">Todos</option>
        {Object.entries(STATUS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
      </Campo>
      <Alerta erro={erro} />
      <Estado carregando={carregando} erro={e} vazio={dados?.itens.length === 0} msgVazio="Você ainda não tem agendamentos.">
        <div className="grade">
          {dados?.itens.map((a) => (
            <AgendamentoCard key={a.id} a={a}>
              {a.status === "agendado" && <button className="btn perigo" onClick={() => cancelar(a.id)}>Cancelar</button>}
            </AgendamentoCard>
          ))}
        </div>
        {dados && <Paginacao pagina={pagina} total={dados.total} tamanho={dados.tamanho} onMudar={setPagina} />}
      </Estado>
    </section>
  );
}
