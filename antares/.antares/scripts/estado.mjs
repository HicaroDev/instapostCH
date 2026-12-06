#!/usr/bin/env node
// Diagnóstico do canal e próximo passo sugerido para o /antares.
//   node .antares/scripts/estado.mjs
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { diagnosticar } from '../lib/estado.mjs';

executar(({ flags }) => {
  const agora = flags.agora ? new Date(flags.agora) : new Date();
  return { ok: true, ...diagnosticar(raizDoCanal(flags), agora) };
});
