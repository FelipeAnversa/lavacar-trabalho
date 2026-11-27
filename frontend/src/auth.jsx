import { createContext, useContext, useState } from "react";
import { api } from "./api";

const Ctx = createContext(null);
export const useAuth = () => useContext(Ctx);

export function AuthProvider({ children }) {
  const [usuario, setUsuario] = useState(() => {
    try { return JSON.parse(localStorage.getItem("usuario")); } catch { return null; }
  });
  const entrar = async (email, senha) => {
    const r = await api("/auth/login", { metodo: "POST", corpo: { email, senha } });
    localStorage.setItem("token", r.access_token);
    localStorage.setItem("usuario", JSON.stringify(r.usuario));
    setUsuario(r.usuario);
    return r.usuario;
  };
  const sair = () => { localStorage.clear(); setUsuario(null); };
  return <Ctx.Provider value={{ usuario, entrar, sair }}>{children}</Ctx.Provider>;
}
