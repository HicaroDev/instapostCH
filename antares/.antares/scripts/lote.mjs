#!/usr/bin/env node
// Planejamento do modo lote (/antares lote N).
//   lote.mjs planejar <N>                 escolhe os N itens em andamento mais antigos
//   lote.mjs planejar --itens id1,id2     mantém o mesmo conjunto nas chamadas seguintes
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { lerCanal } from '../lib/canal.mjs';
import { carregarBacklog } from '../lib/backlog.mjs';
import { planejarLote } from '../lib/lote.mjs';
import { formatosPendentes } from '../lib/acabamento.mjs';
import { falhar } from '../lib/erros.mjs';

executar(({ pos, flags }) => {
  if (pos[0] !== 'planejar') falhar('uso', 'Uso: lote.mjs planejar <N> | --itens id1,id2');
  const itens = flags.itens ? String(flags.itens).split(',').filter(Boolean) : null;
  const n = Number(pos[1] || 0);
  if (!itens && !(n > 0)) falhar('uso', 'Informe N (número de itens) ou --itens.');
  const raiz = raizDoCanal(flags);
  const canal = lerCanal(raiz);
  const acabamentoPendente = item => formatosPendentes(raiz, item.id, canal).length > 0;
  return { ok: true, ...planejarLote(carregarBacklog(raiz), canal, { n, itens, acabamentoPendente }) };
});
