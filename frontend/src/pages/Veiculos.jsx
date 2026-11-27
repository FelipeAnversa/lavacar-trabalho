import { useState } from "react";
import { api, useDados } from "../api";
import Campo from "../components/Campo";
import Estado, { Alerta } from "../components/Estado";

/** CRUD dos veículos do próprio cliente. */
export default function Veiculos() {
  const vazio = { placa: "", modelo: "" };
  const [f, setF] = useState(vazio);
  const [edit, setEdit] = useState(null);
  const [erro, setErro] = useState(null);
  const { dados, carregando, erro: e, recarregar } = useDados(() => api("/veiculos"), []);

  async function salvar(ev) {
    ev.preventDefault();
    try {
      setErro(null);
      await api(edit ? `/veiculos/${edit}` : "/veiculos", { metodo: edit ? "PUT" : "POST", corpo: f });
      setF(vazio); setEdit(null); recarregar();
    } catch (x) { setErro(x); }
  }
  async function remover(id) {
    if (!window.confirm("Remover este veículo?")) return;
    try { setErro(null); await api(`/veiculos/${id}`, { metodo: "DELETE" }); recarregar(); } catch (x) { setErro(x); }
  }

  return (
    <section>
      <h1>Meus veículos</h1>
      <form className="form" onSubmit={salvar}>
        <Campo rotulo="Placa" value={f.placa} onChange={(ev) => setF({ ...f, placa: ev.target.value })} placeholder="ABC1D23" required minLength={7} maxLength={8} />
        <Campo rotulo="Modelo e cor" value={f.modelo} onChange={(ev) => setF({ ...f, modelo: ev.target.value })} required minLength={2} />
        <Alerta erro={erro} />
        <div className="linha">
          <button className="btn">{edit ? "Salvar alterações" : "Adicionar"}</button>
          {edit && <button type="button" className="btn sec" onClick={() => { setEdit(null); setF(vazio); }}>Cancelar</button>}
        </div>
      </form>
      <Estado carregando={carregando} erro={e} vazio={dados?.length === 0} msgVazio="Nenhum veículo cadastrado.">
        <ul className="lista">
          {dados?.map((v) => (
            <li key={v.id}>
              <span>🚗 {v.modelo} — <strong>{v.placa}</strong></span>
              <span className="linha">
                <button className="btn sec" onClick={() => { setEdit(v.id); setF({ placa: v.placa, modelo: v.modelo }); }}>Editar</button>
                <button className="btn perigo" onClick={() => remover(v.id)}>Remover</button>
              </span>
            </li>
          ))}
        </ul>
      </Estado>
    </section>
  );
}
