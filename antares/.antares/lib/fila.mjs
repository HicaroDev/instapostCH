// Fila de publicação: atribui horários aos itens empacotados e calcula o estoque.
import { instanteLocal, isoNoFuso, dataNoFuso, somarDias } from './tempo.mjs';
import { diasDeEstoque, limiarEstoque } from './estoque.mjs';
import { falhar } from './erros.mjs';

const MARGEM_MIN = 60;

export function horariosDoDia(canal) {
  const p = canal.publicacao;
  const h = [...p.horarios].sort();
  if (h.length < p.videos_por_dia) falhar('horarios_insuficientes', `publicacao.videos_por_dia é ${p.videos_por_dia}, mas só há ${h.length} horário(s) em publicacao.horarios.`);
  return h.slice(0, p.videos_por_dia);
}

function formatoDoSlot(canal) {
  return canal.producao.formatos.includes('horizontal') ? 'horizontal' : 'vertical';
}

// Planeja a agenda. Não grava: devolve as atribuições para quem chamou persistir.
export function planejarAgenda({ backlog, canal, agora = new Date(), gate = () => ({ bloqueado: false }) }) {
  const p = canal.publicacao;
  const fuso = p.fuso;
  const slotFmt = formatoDoSlot(canal);
  const defasagem = (p.defasagem_vertical_h || 0) * 3600000;
  const horas = horariosDoDia(canal);
  const ocupados = new Set();
  for (const i of backlog.itens || []) {
    const t = i.horarios && i.horarios[slotFmt];
    if (t) ocupados.add(new Date(t).getTime());
  }
  const candidatos = [];
  const bloqueados = [];
  for (const i of backlog.itens || []) {
    if (i.status !== 'empacotado' || (i.horarios && (i.horarios.horizontal || i.horarios.vertical))) continue;
    const g = gate(i);
    if (g.bloqueado) { bloqueados.push({ id: i.id, motivo: 'risco_fontes', detalhes: g.motivos }); continue; }
    if (canal.revisao_humana.pacote && !(i.aprovacoes || {}).pacote) { bloqueados.push({ id: i.id, motivo: 'aprovacao_pacote_pendente' }); continue; }
    candidatos.push(i);
  }
  candidatos.sort((a, b) => (a.historico[0]?.em || '').localeCompare(b.historico[0]?.em || '') || a.id.localeCompare(b.id));
  const limite = agora.getTime() + MARGEM_MIN * 60000;
  const agendados = [];
  let dia = dataNoFuso(agora, fuso);
  for (let guarda = 0; candidatos.length && guarda < 3650; guarda++, dia = somarDias(dia, 1)) {
    for (const hora of horas) {
      if (!candidatos.length) break;
      const slot = instanteLocal(dia, hora, fuso);
      if (slot.getTime() < limite || ocupados.has(slot.getTime())) continue;
      const item = candidatos.shift();
      ocupados.add(slot.getTime());
      const horarios = { horizontal: null, vertical: null };
      if (canal.producao.formatos.includes('horizontal')) horarios.horizontal = isoNoFuso(slot, fuso);
      if (canal.producao.formatos.includes('vertical')) horarios.vertical = isoNoFuso(new Date(slot.getTime() + (slotFmt === 'horizontal' ? defasagem : 0)), fuso);
      agendados.push({ id: item.id, horarios });
    }
  }
  return { agendados, bloqueados };
}

export function aplicarAgenda(backlog, agendados) {
  for (const a of agendados) {
    const item = backlog.itens.find(i => i.id === a.id);
    item.horarios = a.horarios;
  }
}

export function resumoEstoque(backlog, canal, agora = new Date()) {
  const dias = diasDeEstoque(backlog, canal, agora);
  const limiar = limiarEstoque(canal);
  return { dias, limiar, alerta: dias < limiar };
}
