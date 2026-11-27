import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";

const LINKS = {
  cliente: [["/agendar", "Novo agendamento"], ["/meus-agendamentos", "Meus agendamentos"], ["/veiculos", "Meus veículos"]],
  funcionario: [["/agenda", "Agenda do dia"]],
  admin: [["/agenda", "Agenda"], ["/admin/servicos", "Serviços"], ["/admin/horarios", "Horários"], ["/admin/funcionarios", "Funcionários"]],
};

export default function Navbar() {
  const { usuario, sair } = useAuth();
  const nav = useNavigate();
  const links = [["/", "Serviços"], ...(usuario ? LINKS[usuario.papel] : [["/entrar", "Entrar"], ["/cadastro", "Criar conta"]])];
  return (
    <header>
      <span className="logo" role="img" aria-label="Lava-Car">💧 Lava-Car</span>
      <nav aria-label="Principal">
        {links.map(([to, txt]) => <NavLink key={to} to={to} end>{txt}</NavLink>)}
        {usuario && <button className="link" onClick={() => { sair(); nav("/"); }}>Sair ({usuario.nome.split(" ")[0]})</button>}
      </nav>
    </header>
  );
}
