#!/usr/bin/env node
// Cota do dia da YouTube Data API.
//   quota.mjs saldo
//   quota.mjs estimar --operacoes videos.insert,videos.insert,thumbnails.set
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { lerCanal } from '../lib/canal.mjs';
import { saldo, estimar, tabela } from '../lib/cota.mjs';
import { falhar } from '../lib/erros.mjs';

executar(({ pos, flags }) => {
  const raiz = raizDoCanal(flags);
  const canal = lerCanal(raiz);
  const cmd = pos[0] || 'saldo';
  if (cmd === 'saldo') return { ok: true, ...saldo(raiz, canal), custos: tabela(canal) };
  if (cmd === 'estimar') return { ok: true, ...estimar(raiz, canal, String(flags.operacoes || '').split(',').filter(Boolean)) };
  falhar('uso', 'Comandos: saldo, estimar --operacoes a,b');
});
