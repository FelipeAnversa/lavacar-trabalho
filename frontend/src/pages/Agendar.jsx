import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api, useDados } from "../api";
import Campo from "../components/Campo";
import Estado, { Alerta } from "../components/Estado";
import { dataBR, hoje, hora, moeda } from "../fmt";

/** Caso de uso 1: serviços → data → horário livre → veículo → confirmar. */
export default function Agendar() {
  const [qs] = useSearchParams();
  const [sel, setSel] = useState(qs.get("servico") ? [Number(qs.get("servico"))] : []);
  const [data, setData] = useState(hoje());
  const [horaSel, setHoraSel] = useState("");
  const [veic, setVeic] = useState("");
  const [novo, setNovo] = useState({ placa: "", modelo: "" });
  const [erro, setErro] = useState(null);
  const [ok, setOk] = useState(null);

  const srv = useDados(() => api("/servicos", { params: { tamanho: 100 } }), []);
  const vs = useDados(() => api("/veiculos"), []);
  const slots = useDados(
    () => sel.length && data ? api("/agendamentos/disponibilidade", { params: { data, servicos: sel } }) : Promise.resolve(null),
    [data, sel.join()]);

  const escolhidos = (srv.dados?.itens || []).filter((s) => sel.includes(s.id));
  const total = escolhidos.reduce((t, s) => t + Number(s.preco), 0);
  const dur = escolhidos.reduce((t, s) => t + s.duracao_min, 0);
  const usaNovo = veic === "novo" || (vs.dados?.length === 0);
  const alterna = (id) => { setHoraSel(""); setSel(sel.includes(id) ? sel.filter((x) => x !== id) : [...sel, id]); };

  async function confirmar(e) {
    e.preventDefault();
    setErro(null);
    try {
      let vid = Number(veic);
      if (usaNovo) vid = (await api("/veiculos", { metodo: "POST", corpo: novo })).id;
      const a = await api("/agendamentos", { metodo: "POST", corpo: { data, hora_inicio: horaSel, veiculo_id: vid, servicos: sel } });
      setOk(a);
    } catch (x) {
      setErro(x);
      if (x.status === 409) { setHoraSel(""); slots.recarregar(); } // horário ocupado: volta ao passo 5
    }
  }

  if (ok) return (
    <section className="card" role="status">
      <h1>Agendamento confirmado ✅</h1>
      <p>{dataBR(ok.data)} às {hora(ok.hora_inicio)} — {ok.itens.map((i) => i.nome).join(", ")}</p>
      <p>{ok.modelo} ({ok.placa}) · {moeda(ok.valor_total)}</p>
      <Link className="btn" to="/meus-agendamentos">Ver meus agendamentos</Link>
    </section>
  );

  return (
    <section>
      <h1>Novo agendamento</h1>
      <form className="form" onSubmit={confirmar}>
        <Estado carregando={srv.carregando} erro={srv.erro} vazio={srv.dados?.itens.length === 0} msgVazio="Nenhum serviço disponível.">
          <fieldset>
            <legend>1. Serviços</legend>
            {srv.dados?.itens.map((s) => (
              <label key={s.id} className="check">
                <input type="checkbox" checked={sel.includes(s.id)} onChange={() => alterna(s.id)} />
                {s.nome} — {moeda(s.preco)} ({s.duracao_min} min)
              </label>
            ))}
          </fieldset>
        </Estado>
        <Campo rotulo="2. Data" type="date" min={hoje()} value={data} onChange={(e) => { setData(e.target.value); setHoraSel(""); }} required />
        <fieldset>
          <legend>3. Horário</legend>
          {!sel.length ? <p className="estado">Escolha ao menos um serviço.</p> : (
            <Estado carregando={slots.carregando} erro={slots.erro}
              vazio={slots.dados?.horarios.length === 0} msgVazio="Sem horários livres nesta data. Tente outra data.">
              <div className="slots">
                {slots.dados?.horarios.map((h) => (
                  <button type="button" key={h} className={`slot ${h === horaSel ? "on" : ""}`} aria-pressed={h === horaSel} onClick={() => setHoraSel(h)}>{h}</button>
                ))}
              </div>
            </Estado>
          )}
        </fieldset>
        <Estado carregando={vs.carregando} erro={vs.erro}>
          <fieldset>
            <legend>4. Veículo</legend>
            {vs.dados?.length > 0 && (
              <Campo rotulo="Veículo" as="select" value={veic} onChange={(e) => setVeic(e.target.value)} required>
                <option value="">Selecione…</option>
                {vs.dados.map((v) => <option key={v.id} value={v.id}>{v.modelo} ({v.placa})</option>)}
                <option value="novo">+ Novo veículo</option>
              </Campo>
            )}
            {usaNovo && <>
              <Campo rotulo="Placa" value={novo.placa} onChange={(e) => setNovo({ ...novo, placa: e.target.value })} placeholder="ABC1D23" required />
              <Campo rotulo="Modelo e cor" value={novo.modelo} onChange={(e) => setNovo({ ...novo, modelo: e.target.value })} required minLength={2} />
            </>}
          </fieldset>
        </Estado>
        {sel.length > 0 && <p><strong>Total: {moeda(total)}</strong> · duração {dur} min</p>}
        <Alerta erro={erro} />
        <button className="btn" disabled={!sel.length || !horaSel || (!usaNovo && !veic)}>Confirmar agendamento</button>
      </form>
    </section>
  );
}
