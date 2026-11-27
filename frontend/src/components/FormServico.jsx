import { useState } from "react";
import Campo from "./Campo";
import { Alerta } from "./Estado";

/** Cria ou edita um serviço. `inicial` = serviço existente; `onSalvar(dados)` faz a chamada à API. */
export default function FormServico({ inicial, onSalvar, onCancelar }) {
  const [f, setF] = useState(inicial || { nome: "", preco: "", duracao_min: "", ativo: true });
  const [erros, setErros] = useState({});
  const [erroApi, setErroApi] = useState(null);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.type === "checkbox" ? e.target.checked : e.target.value });

  async function enviar(e) {
    e.preventDefault();
    const er = {};
    if (f.nome.trim().length < 2) er.nome = "Informe o nome (mín. 2 letras)";
    if (!(Number(f.preco) > 0)) er.preco = "O preço deve ser maior que zero";
    if (!(Number.isInteger(Number(f.duracao_min)) && Number(f.duracao_min) > 0)) er.duracao_min = "Informe a duração em minutos";
    setErros(er);
    if (Object.keys(er).length) return;
    try {
      setErroApi(null);
      await onSalvar({ nome: f.nome.trim(), preco: Number(f.preco).toFixed(2), duracao_min: Number(f.duracao_min), ativo: f.ativo });
      if (!inicial) setF({ nome: "", preco: "", duracao_min: "", ativo: true });
    } catch (x) { setErroApi(x); }
  }

  return (
    <form className="form" onSubmit={enviar} noValidate>
      <h3>{inicial ? "Editar serviço" : "Novo serviço"}</h3>
      <Campo rotulo="Nome" value={f.nome} onChange={set("nome")} erro={erros.nome} />
      <Campo rotulo="Preço (R$)" type="number" step="0.01" value={f.preco} onChange={set("preco")} erro={erros.preco} />
      <Campo rotulo="Duração (min)" type="number" value={f.duracao_min} onChange={set("duracao_min")} erro={erros.duracao_min} />
      <label className="check"><input type="checkbox" checked={f.ativo} onChange={set("ativo")} /> Ativo</label>
      <Alerta erro={erroApi} />
      <div className="linha"><button className="btn">Salvar</button>{onCancelar && <button type="button" className="btn sec" onClick={onCancelar}>Cancelar</button>}</div>
    </form>
  );
}
