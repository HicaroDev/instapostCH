// B-roll "cartela": fundo em degradê com texto, gerado localmente pelo ffmpeg.
// Serve para cenas de texto, rascunhos e canais sem banco de vídeo.
import { join } from 'node:path';
import { mkdirSync, writeFileSync } from 'node:fs';
import { ffmpeg, FORMATOS, ARGS_VIDEO, prepararFonte, quebrarTexto } from '../../lib/midia.mjs';

const PALETA = ['0x1d3557', '0x2a9d8f', '0x6d597a', '0x264653', '0x9c6644', '0x3a0ca3'];

export async function buscar(descricao, duracaoSeg, formato, { dir, nome = 'cartela', fonteLegenda, texto } = {}) {
  mkdirSync(dir, { recursive: true });
  const { w, h } = FORMATOS[formato];
  const cor = PALETA[[...String(descricao)].reduce((s, c) => s + c.charCodeAt(0), 0) % PALETA.length];
  const fonte = prepararFonte(dir, fonteLegenda);
  const txt = `${nome}.txt`;
  writeFileSync(join(dir, txt), quebrarTexto(texto || descricao, formato === 'vertical' ? 22 : 40), 'utf8');
  const arquivo = `${nome}.mp4`;
  const tamanho = formato === 'vertical' ? 72 : 64;
  ffmpeg([
    '-f', 'lavfi', '-i', `color=c=${cor}:s=${w}x${h}:d=${duracaoSeg}:r=30`,
    '-vf', `vignette=PI/4,drawtext=fontfile=${fonte}:textfile=${txt}:fontsize=${tamanho}:fontcolor=white:line_spacing=18:x=(w-text_w)/2:y=(h-text_h)/2`,
    '-t', String(duracaoSeg), ...ARGS_VIDEO, '-an', arquivo,
  ], { cwd: dir });
  return { arquivo: join(dir, arquivo), licenca: 'gerado-localmente', fonte: 'Antares (cartela gerada localmente)', titular: null };
}
