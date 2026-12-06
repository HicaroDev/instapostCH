// Cota da YouTube Data API por balde, com registro local do gasto do dia (fuso do Pacífico).
// Custos conferidos na documentação oficial em setembro de 2026; sobrescrevíveis em youtube.custos.
import { caminhos } from './canal.mjs';
import { lerYaml, gravarYaml } from './yaml-io.mjs';
import { diaPacifico, proximoResetCota } from './tempo.mjs';
import { falhar } from './erros.mjs';

export const CUSTOS_PADRAO = {
  'videos.insert': { balde: 'uploads', custo: 1 },
  'thumbnails.set': { balde: 'geral', custo: 50 },
  'videos.update': { balde: 'geral', custo: 50 },
  'channels.list': { balde: 'geral', custo: 1 },
};

export function tabela(canal) {
  return { ...CUSTOS_PADRAO, ...((canal.youtube && canal.youtube.custos) || {}) };
}

export function limites(canal) {
  return { geral: canal.youtube.cota_diaria || 10000, uploads: canal.youtube.cota_uploads_dia || 100 };
}

export function gastoDoDia(raiz, agora = new Date()) {
  const r = lerYaml(caminhos(raiz).cota, null);
  const dia = diaPacifico(agora);
  if (!r || r.dia_pacifico !== dia) return { dia_pacifico: dia, gasto: { geral: 0, uploads: 0 } };
  return { dia_pacifico: dia, gasto: { geral: 0, uploads: 0, ...r.gasto } };
}

export function saldo(raiz, canal, agora = new Date()) {
  const g = gastoDoDia(raiz, agora);
  const l = limites(canal);
  return { dia_pacifico: g.dia_pacifico, gasto: g.gasto, limites: l, restante: { geral: l.geral - g.gasto.geral, uploads: l.uploads - g.gasto.uploads }, proximo_reset: proximoResetCota(agora).toISOString() };
}

// operacoes: ['videos.insert', 'thumbnails.set', ...]
export function estimar(raiz, canal, operacoes, agora = new Date()) {
  const t = tabela(canal);
  const custo = { geral: 0, uploads: 0 };
  for (const op of operacoes) {
    if (!t[op]) falhar('operacao_desconhecida', `Operação sem custo na tabela: ${op}.`);
    custo[t[op].balde] = (custo[t[op].balde] || 0) + t[op].custo;
  }
  const s = saldo(raiz, canal, agora);
  const estouro = Object.keys(custo).filter(b => custo[b] > (s.restante[b] ?? 0));
  return { custo, restante: s.restante, cabe: estouro.length === 0, estouro, proximo_reset: s.proximo_reset };
}

export function registrar(raiz, canal, operacao, agora = new Date()) {
  const t = tabela(canal);
  const g = gastoDoDia(raiz, agora);
  const { balde, custo } = t[operacao];
  g.gasto[balde] = (g.gasto[balde] || 0) + custo;
  gravarYaml(caminhos(raiz).cota, g);
  return g;
}
