#!/usr/bin/env node
// Métricas dos vídeos publicados (YouTube Analytics API).
//   analytics.mjs coletar [--inicio AAAA-MM-DD] [--fim AAAA-MM-DD]
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { coletar } from '../lib/analytics.mjs';
import { falhar } from '../lib/erros.mjs';

executar(async ({ pos, flags }) => {
  if ((pos[0] || 'coletar') !== 'coletar') falhar('uso', 'Uso: analytics.mjs coletar [--inicio d] [--fim d]');
  return { ok: true, ...(await coletar(raizDoCanal(flags), { inicio: flags.inicio, fim: flags.fim })) };
});
