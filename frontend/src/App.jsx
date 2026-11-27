import { Route, Routes } from "react-router-dom";
import Navbar from "./components/Navbar";
import Protegida from "./components/Protegida";
import Servicos from "./pages/Servicos";
import Acesso from "./pages/Acesso";
import Agendar from "./pages/Agendar";
import MeusAgendamentos from "./pages/MeusAgendamentos";
import Veiculos from "./pages/Veiculos";
import Agenda from "./pages/Agenda";
import { AdminFuncionarios, AdminHorarios, AdminServicos } from "./pages/Admin";

const P = (papeis, el) => <Protegida papeis={papeis}>{el}</Protegida>;

export default function App() {
  return (
    <>
      <a className="pular" href="#conteudo">Pular para o conteúdo</a>
      <Navbar />
      <main id="conteudo">
        <Routes>
          <Route path="/" element={<Servicos />} />
          <Route path="/entrar" element={<Acesso />} />
          <Route path="/cadastro" element={<Acesso cadastro />} />
          <Route path="/agendar" element={P(["cliente"], <Agendar />)} />
          <Route path="/meus-agendamentos" element={P(["cliente"], <MeusAgendamentos />)} />
          <Route path="/veiculos" element={P(["cliente"], <Veiculos />)} />
          <Route path="/agenda" element={P(["funcionario", "admin"], <Agenda />)} />
          <Route path="/admin/servicos" element={P(["admin"], <AdminServicos />)} />
          <Route path="/admin/horarios" element={P(["admin"], <AdminHorarios />)} />
          <Route path="/admin/funcionarios" element={P(["admin"], <AdminFuncionarios />)} />
          <Route path="*" element={<p className="estado">Página não encontrada.</p>} />
        </Routes>
      </main>
      <footer>Lava-Car · Sistema de agendamentos</footer>
    </>
  );
}
