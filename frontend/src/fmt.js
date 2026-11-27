export const moeda = (v) => Number(v).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
export const dataBR = (d) => d.split("-").reverse().join("/");
export const hora = (h) => h.slice(0, 5);
export const hoje = () => new Date().toLocaleDateString("sv-SE"); // AAAA-MM-DD local
export const STATUS = { agendado: "Agendado", em_andamento: "Em andamento", concluido: "Concluído", cancelado: "Cancelado" };
export const DIAS = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"];
