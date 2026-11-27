import { useState } from "react";
import { api, useDados } from "../api";
import Campo from "../components/Campo";
import Estado, { Alerta } from "../components/Estado";
import FormServico from "../components/FormServico";
import Paginacao from "../components/Paginacao";
import { DIAS, moeda } from "../fmt";

/** Admin: CRUD de serviços (desativar = soft delete). */
export function AdminServicos() {
  const [pagina, setPagina] = useState(1);
  const [edit, setEdit] = useState(null);
  const [erro, setErro] = useState(null);
  const { dados, carregando, erro: e, recarregar } = useDados(() => api("/servicos/todos", { params: { pagina, tamanho: 8 } }), [pagina]);

  const salvar = async (d) => {
    await api(edit ? `/servicos/${edit.id}` : "/servicos", { metodo: edit ? "PUT" : "POST", corpo: d });
    setEdit(null); recarregar();
  };
  async function desativar(id) {
    if (!window.confirm("Desativar este serviço?")) return;
    try { setErro(null); await api(`/servicos/${id}`, { metodo: "DELETE" }); recarregar(); } catch (x) { setErro(x); }
  }

  return (
    <section>
      <h1>Serviços</h1>
      <FormServico key={edit?.id ?? "novo"} inicial={edit} onSalvar={salvar} onCancelar={edit && (() => setEdit(null))} />
      <Alerta erro={erro} />
      <Estado carregando={carregando} erro={e} vazio={dados?.itens.length === 0} msgVazio="Nenhum serviço cadastrado.">
        <div className="tabela"><table>
          <thead><tr><th>Nome</th><th>Preço</th><th>Duração</th><th>Status</th><th>Ações</th></tr></thead>
          <tbody>{dados?.itens.map((s) => (
            <tr key={s.id}>
              <td>{s.nome}</td><td>{moeda(s.preco)}</td><td>{s.duracao_min} min</td><td>{s.ativo ? "Ativo" : "Inativo"}</td>
              <td className="linha">
                <button className="btn sec" onClick={() => { setEdit(s); window.scrollTo(0, 0); }}>Editar</button>
                {s.ativo && <button className="btn perigo" onClick={() => desativar(s.id)}>Desativar</button>}
              </td>
            </tr>))}
          </tbody>
        </table></div>
        {dados && <Paginacao pagina={pagina} total={dados.total} tamanho={dados.tamanho} onMudar={setPagina} />}
      </Estado>
    </section>
  );
}

/** Admin: horários de funcionamento por dia da semana (dia desmarcado = fechado). */
export function AdminHorarios() {
  const [g, setG] = useState(null);
  const [erro, setErro] = useState(null);
  const [ok, setOk] = useState(false);
  const { carregando, erro: e } = useDados(async () => {
    const lista = await api("/horarios");
    setG(DIAS.map((_, d) => {
      const h = lista.find((x) => x.dia_semana === d);
      return { aberto: !!h, abertura: h ? h.abertura.slice(0, 5) : "08:00", fechamento: h ? h.fechamento.slice(0, 5) : "18:00" };
    }));
  }, []);
  const set = (i, k, v) => { setOk(false); setG(g.map((x, j) => (j === i ? { ...x, [k]: v } : x))); };

  async function salvar(ev) {
    ev.preventDefault();
    try {
      setErro(null);
      const corpo = g.map((x, d) => ({ ...x, dia_semana: d })).filter((x) => x.aberto)
        .map(({ dia_semana, abertura, fechamento }) => ({ dia_semana, abertura, fechamento }));
      await api("/horarios", { metodo: "PUT", corpo });
      setOk(true);
    } catch (x) { setErro(x); }
  }

  return (
    <section>
      <h1>Horários de funcionamento</h1>
      <Estado carregando={carregando} erro={e}>
        {g && <form className="form" onSubmit={salvar}>
          {DIAS.map((nome, i) => (
            <div className="linha dia" key={nome}>
              <label className="check"><input type="checkbox" checked={g[i].aberto} onChange={(ev) => set(i, "aberto", ev.target.checked)} /> {nome}</label>
              <input aria-label={`Abertura ${nome}`} type="time" disabled={!g[i].aberto} value={g[i].abertura} onChange={(ev) => set(i, "abertura", ev.target.value)} />
              <input aria-label={`Fechamento ${nome}`} type="time" disabled={!g[i].aberto} value={g[i].fechamento} onChange={(ev) => set(i, "fechamento", ev.target.value)} />
            </div>
          ))}
          <Alerta erro={erro} />
          {ok && <p role="status">Horários salvos ✅</p>}
          <button className="btn">Salvar horários</button>
        </form>}
      </Estado>
    </section>
  );
}

/** Admin: lista e cadastra funcionários. */
export function AdminFuncionarios() {
  const vazio = { nome: "", email: "", senha: "" };
  const [f, setF] = useState(vazio);
  const [erro, setErro] = useState(null);
  const { dados, carregando, erro: e, recarregar } = useDados(() => api("/usuarios", { params: { papel: "funcionario" } }), []);

  async function salvar(ev) {
    ev.preventDefault();
    try { setErro(null); await api("/usuarios", { metodo: "POST", corpo: f }); setF(vazio); recarregar(); } catch (x) { setErro(x); }
  }
  const set = (k) => (ev) => setF({ ...f, [k]: ev.target.value });

  return (
    <section>
      <h1>Funcionários</h1>
      <form className="form" onSubmit={salvar}>
        <Campo rotulo="Nome" value={f.nome} onChange={set("nome")} required minLength={2} />
        <Campo rotulo="E-mail" type="email" value={f.email} onChange={set("email")} required />
        <Campo rotulo="Senha (mín. 6)" type="password" value={f.senha} onChange={set("senha")} required minLength={6} autoComplete="new-password" />
        <Alerta erro={erro} />
        <button className="btn">Cadastrar funcionário</button>
      </form>
      <Estado carregando={carregando} erro={e} vazio={dados?.length === 0} msgVazio="Nenhum funcionário cadastrado.">
        <ul className="lista">{dados?.map((u) => <li key={u.id}><span>{u.nome}</span><span>{u.email}</span></li>)}</ul>
      </Estado>
    </section>
  );
}
