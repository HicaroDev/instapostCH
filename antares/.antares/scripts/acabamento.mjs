#!/usr/bin/env node
// Acabamento do render (música, efeitos, loudness e parecer de políticas, feitos fora pelo EDITEX).
//   acabamento.mjs <id> estado
//   acabamento.mjs <id> registrar --formato <vertical|horizontal> --arquivo <mp4> --agente antares-acabamento [--musica <trilha>] [--licenca-musica <txt>]
//   acabamento.mjs <id> politicas --formato <vertical|horizontal> --arquivo <x.politicas.json>
//   acabamento.mjs loudness --entrada <mp4> --saida <mp4> [--lufs -14]
import { join } from 'node:path';
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { lerCanal, caminhos } from '../lib/canal.mjs';
import { carregarBacklog, acharItem } from '../lib/backlog.mjs';
import { formatosPendentes, lerRegistro, registrar, registrarPoliticas, politicaDoItem, normalizarLoudness } from '../lib/acabamento.mjs';
import { falhar } from '../lib/erros.mjs';

const USO = 'Uso: acabamento.mjs <id> estado|registrar|politicas ... ou acabamento.mjs loudness --entrada <mp4> --saida <mp4>';

executar(({ pos, flags }) => {
  if (pos[0] === 'loudness') {
    if (!flags.entrada || !flags.saida) falhar('uso', USO);
    return { ok: true, ...normalizarLoudness(flags.entrada, flags.saida, { lufs: flags.lufs !== undefined ? Number(flags.lufs) : -14 }) };
  }
  const raiz = raizDoCanal(flags);
  const [id, cmd] = pos;
  if (!id || !cmd) falhar('uso', USO);
  const canal = lerCanal(raiz);
  const item = acharItem(carregarBacklog(raiz), id);
  const pasta = caminhos(raiz).item(id);
  if (cmd === 'estado') {
    return { ok: true, id, status: item.status, acabamento: canal.producao.acabamento, pendentes: formatosPendentes(raiz, id, canal),
      registro: lerRegistro(pasta), politicas: politicaDoItem(raiz, id, canal),
      renders: Object.fromEntries(canal.producao.formatos.map(f => [f, { video: join(pasta, 'render', `${f}.mp4`), secoes: join(pasta, 'render', `${f}.secoes.json`) }])) };
  }
  if (item.status !== 'produzido') falhar('status_incompativel', `Item ${id} está em ${item.status}; o acabamento exige produzido.`);
  if (cmd === 'registrar') {
    const r = registrar(raiz, id, canal, { formato: flags.formato, arquivo: flags.arquivo, musica: flags.musica || null, licencaMusica: flags['licenca-musica'] || null, agente: flags.agente });
    return { ok: true, id, formato: flags.formato, registro: r, pendentes: formatosPendentes(raiz, id, canal) };
  }
  if (cmd === 'politicas') {
    const p = registrarPoliticas(raiz, id, canal, { formato: flags.formato, arquivo: flags.arquivo });
    return { ok: true, id, formato: flags.formato, aprovado: p.aprovado, bloqueantes: p.achados.filter(a => a.bloqueante) };
  }
  falhar('uso', USO);
});
