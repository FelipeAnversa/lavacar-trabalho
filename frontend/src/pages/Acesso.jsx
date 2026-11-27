import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import Campo from "../components/Campo";
import { Alerta } from "../components/Estado";

const HOME = { cliente: "/agendar", funcionario: "/agenda", admin: "/agenda" };

/** Login (padrão) ou cadastro de cliente (prop `cadastro`). */
export default function Acesso({ cadastro }) {
  const { entrar } = useAuth();
  const nav = useNavigate();
  const { state } = useLocation();
  const [f, setF] = useState({ nome: "", email: "", senha: "" });
  const [erros, setErros] = useState({});
  const [erroApi, setErroApi] = useState(null);
  const [enviando, setEnviando] = useState(false);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  async function enviar(e) {
    e.preventDefault();
    const er = {};
    if (cadastro && f.nome.trim().length < 2) er.nome = "Informe seu nome";
    if (!/^\S+@\S+\.\S+$/.test(f.email)) er.email = "E-mail inválido";
    if (f.senha.length < (cadastro ? 6 : 1)) er.senha = cadastro ? "Mínimo de 6 caracteres" : "Informe a senha";
    setErros(er);
    if (Object.keys(er).length) return;
    setEnviando(true); setErroApi(null);
    try {
      if (cadastro) await api("/auth/registro", { metodo: "POST", corpo: { nome: f.nome.trim(), email: f.email, senha: f.senha } });
      const u = await entrar(f.email, f.senha);
      nav(state?.de || HOME[u.papel], { replace: true });
    } catch (x) { setErroApi(x); } finally { setEnviando(false); }
  }

  return (
    <section className="form-centro">
      <form className="form" onSubmit={enviar} noValidate>
        <h1>{cadastro ? "Criar conta" : "Entrar"}</h1>
        {cadastro && <Campo rotulo="Nome" value={f.nome} onChange={set("nome")} erro={erros.nome} autoComplete="name" />}
        <Campo rotulo="E-mail" type="email" value={f.email} onChange={set("email")} erro={erros.email} autoComplete="email" />
        <Campo rotulo="Senha" type="password" value={f.senha} onChange={set("senha")} erro={erros.senha} autoComplete={cadastro ? "new-password" : "current-password"} />
        <Alerta erro={erroApi} />
        <button className="btn" disabled={enviando}>{enviando ? "Aguarde…" : cadastro ? "Cadastrar" : "Entrar"}</button>
        <p>{cadastro ? <>Já tem conta? <Link to="/entrar">Entrar</Link></> : <>Novo por aqui? <Link to="/cadastro">Criar conta</Link></>}</p>
      </form>
    </section>
  );
}
