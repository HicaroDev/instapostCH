#!/usr/bin/env node
// Produção de um item: voz, visuais e render de cada formato configurado.
//   producao.mjs <id> --so-narracao           fase 1: gera as vozes e lista os clipes que faltam
//   producao.mjs <id> [--agente antares-producao] [--sem-transicao]
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { lerCanal } from '../lib/canal.mjs';
import { comBacklog, carregarBacklog, acharItem, transicionar } from '../lib/backlog.mjs';
import { produzir, produzirNarracao } from '../lib/producao.mjs';
import { falhar } from '../lib/erros.mjs';

executar(async ({ pos, flags }) => {
  const raiz = raizDoCanal(flags);
  const id = pos[0];
  if (!id) falhar('uso', 'Uso: producao.mjs <id> [--so-narracao] [--agente nome] [--sem-transicao]');
  const canal = lerCanal(raiz);
  const item = acharItem(carregarBacklog(raiz), id);
  if (!['roteirizado', 'produzido'].includes(item.status)) falhar('status_incompativel', `Item ${id} está em ${item.status}; a produção exige roteirizado.`);
  if (item.status === 'roteirizado' && canal.revisao_humana.roteiro && !(item.aprovacoes || {}).roteiro) {
    falhar('aprovacao_pendente', `O roteiro de ${id} precisa de aprovação antes da produção (backlog.mjs aprovar ${id} roteiro).`, { etapa: 'roteiro' });
  }
  if (flags['so-narracao']) return { ok: true, id, status: item.status, ...(await produzirNarracao(raiz, id, canal)) };
  const r = await produzir(raiz, id, canal);
  let status = item.status;
  if (!flags['sem-transicao'] && item.status === 'roteirizado') {
    status = comBacklog(raiz, b => transicionar(b, id, 'produzido', { agente: flags.agente || 'antares-producao', canal })).status;
  }
  return { ok: true, id, status, formatos: r.formatos, avisos: r.avisos, acabamento_pendente: r.acabamento_pendente };
});
