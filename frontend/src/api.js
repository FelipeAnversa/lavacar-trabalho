import { useCallback, useEffect, useRef, useState } from "react";

const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

export class ErroApi extends Error {
  constructor(msg, status, detalhes = []) { super(msg); this.status = status; this.detalhes = detalhes; }
}

/** Chamada à API. params aceita arrays (?servicos=1&servicos=2). */
export async function api(caminho, { metodo = "GET", corpo, params } = {}) {
  const url = new URL(BASE + caminho);
  Object.entries(params || {}).forEach(([k, v]) =>
    [].concat(v).forEach((x) => x !== "" && x != null && url.searchParams.append(k, x)));
  const token = localStorage.getItem("token");
  let r;
  try {
    r = await fetch(url, {
      method: metodo,
      headers: { ...(corpo && { "Content-Type": "application/json" }), ...(token && { Authorization: `Bearer ${token}` }) },
      body: corpo && JSON.stringify(corpo),
    });
  } catch {
    throw new ErroApi("Não foi possível conectar ao servidor.", 0);
  }
  if (r.status === 204) return null;
  const dados = await r.json().catch(() => null);
  if (!r.ok) {
    if (r.status === 401 && token && !caminho.startsWith("/auth/")) { localStorage.clear(); location.assign("/entrar"); }
    throw new ErroApi(dados?.erro?.mensagem || "Erro inesperado", r.status, dados?.erro?.detalhes);
  }
  return dados;
}

/** Carrega dados e expõe {dados, carregando, erro, recarregar}; descarta respostas antigas. */
export function useDados(fn, deps) {
  const [s, setS] = useState({ dados: null, carregando: true, erro: null });
  const n = useRef(0);
  const carregar = useCallback(() => {
    const id = ++n.current;
    setS((x) => ({ ...x, carregando: true, erro: null }));
    fn().then((d) => id === n.current && setS({ dados: d, carregando: false, erro: null }))
      .catch((e) => id === n.current && setS({ dados: null, carregando: false, erro: e.message }));
  }, deps); // eslint-disable-line
  useEffect(() => { carregar(); }, [carregar]);
  return { ...s, recarregar: carregar };
}
