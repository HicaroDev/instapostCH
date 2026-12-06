#!/usr/bin/env node
// Thumbnail local a partir de um quadro do render horizontal, com texto grande.
//   thumb.mjs gerar <id> --tempo <segundos> --texto "2 a 3 palavras" [--nome thumb-1] [--cor ffd60a]
// Recusa quadro de cena de fonte com risco alto (nunca vai para a thumbnail).
import { join } from 'node:path';
import { existsSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { lerCanal, caminhos } from '../lib/canal.mjs';
import { ffmpeg, prepararFonte, quebrarTexto } from '../lib/midia.mjs';
import { falhar } from '../lib/erros.mjs';

executar(({ pos, flags }) => {
  const raiz = raizDoCanal(flags);
  const [cmd, id] = pos;
  if (cmd !== 'gerar' || !id) falhar('uso', 'Uso: thumb.mjs gerar <id> --tempo s --texto "..."');
  const canal = lerCanal(raiz);
  const pasta = caminhos(raiz).item(id);
  const video = join(pasta, 'render', 'horizontal.mp4');
  if (!existsSync(video)) falhar('sem_render', `Item ${id} não tem render/horizontal.mp4. Rode /antares-producao.`);
  const tempo = Number(flags.tempo ?? 1);
  const arqLinha = join(pasta, 'render', 'linha-do-tempo.json');
  if (existsSync(arqLinha)) {
    const linha = JSON.parse(readFileSync(arqLinha, 'utf8')).horizontal || [];
    const cena = linha.find(c => tempo >= c.inicio && tempo < c.fim);
    if (cena && cena.tipo_midia === 'fonte' && cena.risco === 'alto') falhar('quadro_proibido', `O instante ${tempo}s cai na cena ${cena.cena}, trecho de terceiro com risco alto. Escolha outro instante.`, { cena: cena.cena });
  }
  const dir = join(pasta, 'thumbs');
  mkdirSync(dir, { recursive: true });
  const nome = String(flags.nome || `thumb-${Date.now()}`).replace(/[^a-z0-9-]/gi, '');
  const fonte = prepararFonte(dir, canal.producao.fonte_legenda);
  const txt = `${nome}.txt`;
  writeFileSync(join(dir, txt), quebrarTexto(String(flags.texto || '').toUpperCase(), 14), 'utf8');
  const cor = String(flags.cor || 'ffd60a').replace(/[^0-9a-f]/gi, '').slice(0, 6) || 'ffd60a';
  const filtros = ['scale=1280:720:force_original_aspect_ratio=increase', 'crop=1280:720', 'eq=saturation=1.3:contrast=1.08'];
  if (flags.texto) filtros.push(`drawtext=fontfile=${fonte}:textfile=${txt}:fontsize=120:fontcolor=0x${cor}:borderw=8:bordercolor=black:line_spacing=6:x=60:y=h-text_h-60`);
  ffmpeg(['-ss', String(tempo), '-i', '../render/horizontal.mp4', '-frames:v', '1', '-vf', filtros.join(','), `${nome}.png`], { cwd: dir });
  return { ok: true, id, arquivo: `thumbs/${nome}.png`, tempo };
});
