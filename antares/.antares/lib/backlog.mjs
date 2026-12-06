// Biblioteca do backlog: única porta de entrada para mudar o status de um item.
// Regras: grafo de transições, aprovações de revisão humana, gate de risco,
// reabertura de etapa e histórico com agente e data.
import { mkdirSync } from 'node:fs';
import { caminhos } from './canal.mjs';
import { lerYaml, gravarYaml } from './yaml-io.mjs';
import { validarComo, formatarErros } from './schema.mjs';
import { ErroAntares, falhar } from './erros.mjs';

export const STATUS = ['ideia', 'com_fontes', 'roteirizado', 'produzido', 'empacotado', 'agendado', 'publicado', 'descartado'];
export const FINAIS = ['publicado', 'descartado'];

const GRAFO = {
  ideia: ['com_fontes', 'roteirizado'],
  com_fontes: ['roteirizado'],
  roteirizado: ['produzido'],
  produzido: ['empacotado'],
  empacotado: ['agendado'],
  agendado: ['publicado'],
  publicado: [],
  descartado: [],
};

// Etapa cuja aprovação é exigida para SAIR do status (quando revisao_humana.<etapa> é true).
export const APROVACAO_NA_SAIDA = { roteirizado: 'roteiro', produzido: 'producao', empacotado: 'pacote' };
const STATUS_DA_APROVACAO = { roteiro: 'roteirizado', producao: 'produzido', pacote: 'empacotado' };
const ORDEM = { ideia: 0, com_fontes: 1, roteirizado: 2, produzido: 3, empacotado: 4, agendado: 5, publicado: 6 };
const SAIDA_DA_ETAPA = { fontes: 'com_fontes', roteiro: 'roteirizado', producao: 'produzido', pacote: 'empacotado', fila: 'empacotado' };

export function agoraIso(agora = new Date()) {
  return agora.toISOString();
}

export function acharItem(backlog, id) {
  const item = (backlog.itens || []).find(i => i.id === id);
  if (!item) falhar('item_inexistente', `Item ${id} não existe no backlog.`);
  return item;
}

function registrar(item, de, para, agente, agora, motivo) {
  const h = { de, para, agente, em: agoraIso(agora) };
  if (motivo) h.motivo = motivo;
  item.historico.push(h);
}

// gate(item) -> { bloqueado: bool, motivos: [] }. Injetado pela camada de risco.
export function transicionar(backlog, id, para, { agente, canal, agora, motivo, gate } = {}) {
  if (!agente) falhar('agente_obrigatorio', 'Toda transição precisa do nome do agente responsável.');
  const item = acharItem(backlog, id);
  const de = item.status;
  if (!STATUS.includes(para)) falhar('status_desconhecido', `Status desconhecido: ${para}.`);
  if (para === 'descartado') {
    if (FINAIS.includes(de)) falhar('transicao_invalida', `Transição inválida: ${de} → ${para}.`);
  } else {
    if (!GRAFO[de].includes(para)) falhar('transicao_invalida', `Transição inválida: ${de} → ${para}. Permitidas a partir de ${de}: ${[...GRAFO[de], ...(FINAIS.includes(de) ? [] : ['descartado'])].join(', ') || 'nenhuma'}.`);
    const materialReal = !!(canal && canal.fontes && canal.fontes.usa_material_real);
    if (de === 'ideia' && para === 'com_fontes' && !materialReal) falhar('transicao_invalida', 'Transição ideia → com_fontes só vale para canal com fontes.usa_material_real: true.');
    if (de === 'ideia' && para === 'roteirizado' && materialReal) falhar('transicao_invalida', 'Canal com material real: o item precisa passar por /antares-fontes (ideia → com_fontes) antes do roteiro.');
    const etapa = APROVACAO_NA_SAIDA[de];
    const aprovacoes = item.aprovacoes || {};
    if (etapa && canal && canal.revisao_humana && canal.revisao_humana[etapa] && !aprovacoes[etapa]) {
      falhar('aprovacao_pendente', `Revisão humana ativada para "${etapa}": aprove com "backlog.mjs aprovar ${id} ${etapa}" antes de avançar.`, { etapa });
    }
    if (de === 'empacotado' && para === 'agendado') {
      const h = item.horarios || {};
      if (!h.horizontal && !h.vertical) falhar('sem_horario', `Item ${id} não tem horário definido. Rode /antares-fila.`);
      if (gate) {
        const g = gate(item);
        if (g.bloqueado) falhar('risco_bloqueado', `Item ${id} tem fonte acima do risco permitido para publicação automática e não tem aprovação registrada.`, g.motivos);
      }
    }
  }
  item.status = para;
  registrar(item, de, para, agente, agora, motivo);
  return item;
}

export function aprovar(backlog, id, etapa, { agora } = {}) {
  const item = acharItem(backlog, id);
  if (etapa === 'risco_fontes') {
    if (ORDEM[item.status] === undefined || ORDEM[item.status] > ORDEM.empacotado) falhar('aprovacao_fora_de_etapa', `Aprovação de risco só vale antes do agendamento (status atual: ${item.status}).`);
  } else if (STATUS_DA_APROVACAO[etapa]) {
    if (item.status !== STATUS_DA_APROVACAO[etapa]) falhar('aprovacao_fora_de_etapa', `Aprovação de "${etapa}" exige item em ${STATUS_DA_APROVACAO[etapa]} (status atual: ${item.status}).`);
  } else {
    falhar('etapa_desconhecida', `Etapa desconhecida: ${etapa}. Use roteiro, producao, pacote ou risco_fontes.`);
  }
  item.aprovacoes = { roteiro: null, producao: null, pacote: null, risco_fontes: null, ...(item.aprovacoes || {}) };
  item.aprovacoes[etapa] = agoraIso(agora);
  return item;
}

// Volta o item ao status de entrada da etapa para reexecutá-la (não funcional de recuperação).
export function reabrir(backlog, id, etapa, { canal, agente, agora, motivo } = {}) {
  if (!agente) falhar('agente_obrigatorio', 'Reabertura precisa do nome do agente responsável.');
  const item = acharItem(backlog, id);
  if (!SAIDA_DA_ETAPA[etapa]) falhar('etapa_desconhecida', `Etapa desconhecida: ${etapa}. Use fontes, roteiro, producao, pacote ou fila.`);
  if (['agendado', 'publicado', 'descartado'].includes(item.status)) falhar('reabertura_proibida', `Item em ${item.status} não pode ser reaberto: os vídeos já existem no YouTube ou o item foi descartado.`);
  if (ORDEM[item.status] < ORDEM[SAIDA_DA_ETAPA[etapa]]) falhar('etapa_nao_alcancada', `Item em ${item.status} ainda não passou pela etapa ${etapa}.`);
  const materialReal = !!(canal && canal.fontes && canal.fontes.usa_material_real);
  const entrada = { fontes: 'ideia', roteiro: materialReal ? 'com_fontes' : 'ideia', producao: 'roteirizado', pacote: 'produzido', fila: 'empacotado' }[etapa];
  const limpar = { fontes: ['risco_fontes', 'roteiro', 'producao', 'pacote'], roteiro: ['roteiro', 'producao', 'pacote'], producao: ['producao', 'pacote'], pacote: ['pacote'], fila: [] }[etapa];
  item.aprovacoes = { roteiro: null, producao: null, pacote: null, risco_fontes: null, ...(item.aprovacoes || {}) };
  for (const k of limpar) item.aprovacoes[k] = null;
  item.horarios = null;
  const de = item.status;
  item.status = entrada;
  registrar(item, de, entrada, agente, agora, `reabrir:${etapa}${motivo ? `: ${motivo}` : ''}`);
  return item;
}

const DIACRITICOS = /[\u0300-\u036f]/g;

export function slug(texto) {
  return String(texto).normalize('NFD').replace(DIACRITICOS, '').toLowerCase()
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 50).replace(/-+$/, '') || 'item';
}

export function dataLocal(agora = new Date()) {
  const p = n => String(n).padStart(2, '0');
  return `${agora.getFullYear()}-${p(agora.getMonth() + 1)}-${p(agora.getDate())}`;
}

export function normalizarKeyword(k) {
  return String(k || '').normalize('NFD').replace(DIACRITICOS, '').toLowerCase().replace(/\s+/g, ' ').trim();
}

export function novoItem(backlog, { tema, keyword = null, agente, agora = new Date(), extra = {} }) {
  if (!tema) falhar('tema_obrigatorio', 'Informe o tema do item.');
  if (!agente) falhar('agente_obrigatorio', 'Informe o agente que criou o item.');
  backlog.itens = backlog.itens || [];
  if (keyword) {
    const k = normalizarKeyword(keyword);
    const dup = backlog.itens.find(i => i.keyword && normalizarKeyword(i.keyword) === k);
    if (dup) falhar('duplicado', `Keyword "${keyword}" já está no backlog (item ${dup.id}, status ${dup.status}).`, { item: dup.id });
  }
  const base = `${dataLocal(agora)}-${slug(tema)}`;
  let id = base;
  for (let n = 2; backlog.itens.some(i => i.id === id); n++) id = `${base}-${n}`;
  const item = {
    id, tema, keyword, status: 'ideia',
    aprovacoes: { roteiro: null, producao: null, pacote: null, risco_fontes: null },
    horarios: null,
    ...extra,
    historico: [{ de: null, para: 'ideia', agente, em: agoraIso(agora) }],
  };
  backlog.itens.push(item);
  return item;
}

export function contarPorStatus(backlog) {
  const r = Object.fromEntries(STATUS.map(s => [s, 0]));
  for (const i of backlog.itens || []) r[i.status] = (r[i.status] || 0) + 1;
  return r;
}

// ---------- camada de arquivo ----------

export function carregarBacklog(raiz) {
  const b = lerYaml(caminhos(raiz).backlog, { itens: [] });
  if (!b.itens) b.itens = [];
  return b;
}

export function salvarBacklog(raiz, backlog) {
  const erros = validarComo('backlog', backlog);
  if (erros.length) throw new ErroAntares('backlog_invalido', 'O backlog ficaria inválido; nada foi gravado.', formatarErros(erros));
  gravarYaml(caminhos(raiz).backlog, backlog);
}

// Carrega, aplica a função e grava só se ela terminar sem erro.
export function comBacklog(raiz, fn) {
  const b = carregarBacklog(raiz);
  const r = fn(b);
  salvarBacklog(raiz, b);
  return r;
}

export function criarPastaItem(raiz, id) {
  const dir = caminhos(raiz).item(id);
  mkdirSync(dir, { recursive: true });
  return dir;
}
