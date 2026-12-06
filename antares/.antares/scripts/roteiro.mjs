#!/usr/bin/env node
// Validação do roteiro de um item.
//   roteiro.mjs validar <id> [--transicionar --agente antares-roteiro]
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { lerCanal } from '../lib/canal.mjs';
import { comBacklog, transicionar } from '../lib/backlog.mjs';
import { lerRoteiro, validarRoteiro } from '../lib/roteiro.mjs';
import { lerFontes } from '../lib/risco.mjs';
import { falhar } from '../lib/erros.mjs';

executar(({ pos, flags }) => {
  const raiz = raizDoCanal(flags);
  const [cmd, id] = pos;
  if (cmd !== 'validar' || !id) falhar('uso', 'Uso: roteiro.mjs validar <id> [--transicionar --agente nome]');
  const canal = lerCanal(raiz);
  const roteiro = lerRoteiro(raiz, id);
  const erros = validarRoteiro(roteiro, { canal, fontes: lerFontes(raiz, id) });
  if (erros.length) falhar('roteiro_invalido', `O roteiro de ${id} viola ${erros.length} regra(s).`, erros);
  const duracao = roteiro.cenas.reduce((s, c) => s + c.duracao_estimada_seg, 0);
  let status = null;
  if (flags.transicionar) status = comBacklog(raiz, b => transicionar(b, id, 'roteirizado', { agente: flags.agente, canal })).status;
  return { ok: true, id, cenas: roteiro.cenas.length, duracao_estimada_seg: duracao, status };
});
