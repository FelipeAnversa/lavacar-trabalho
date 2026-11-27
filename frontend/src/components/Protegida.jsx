import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../auth";

/** Bloqueia a rota no front (a segurança real está no back-end: 401/403). */
export default function Protegida({ papeis, children }) {
  const { usuario } = useAuth();
  const loc = useLocation();
  if (!usuario) return <Navigate to="/entrar" state={{ de: loc.pathname }} replace />;
  if (!papeis.includes(usuario.papel)) return <p className="estado erro" role="alert">Acesso negado para o seu perfil.</p>;
  return children;
}
