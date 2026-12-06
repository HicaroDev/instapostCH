// Render com ffmpeg: cada cena é normalizada para o formato com os mesmos parâmetros
// de codificação e as cenas são unidas pelo demuxer concat sem recodificar.
// Todos os filtros usam arquivos relativos à pasta de trabalho (evita escape de "C:" no Windows).
import { join, basename, relative, isAbsolute } from 'node:path';
import { writeFileSync, mkdirSync, renameSync, copyFileSync } from 'node:fs';
import { ffmpeg, FORMATOS, ARGS_VIDEO, ARGS_AUDIO, prepararFonte, quebrarTexto, info } from '../../core/midia.mjs';

const rel = (dir, arq) => (isAbsolute(arq) ? relative(dir, arq) : arq).replace(/\\/g, '/');

function cadeiaEnquadramento(w, h, modo) {
  if (modo === 'desfocado') {
    return `split[bg0][fg0];[bg0]scale=${w}:${h}:force_original_aspect_ratio=increase,crop=${w}:${h},boxblur=30:3[bg];` +
      `[fg0]scale=${w}:${h}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2`;
  }
  return `scale=${w}:${h}:force_original_aspect_ratio=increase,crop=${w}:${h}`;
}

// cena: { nome, visual, visualEhImagem, audio (null = usa o áudio do visual ou silêncio), duracao,
//         recorteInicio, enquadramento: 'corte'|'desfocado', legendas: [{texto,inicio,fim}], credito }
export function montarCena(cena, formato, { dir, fonteLegenda }) {
  mkdirSync(dir, { recursive: true });
  const { w, h } = FORMATOS[formato];
  const D = Math.max(0.5, Math.round(cena.duracao * 1000) / 1000);
  const args = [];
  if (cena.visualEhImagem) args.push('-loop', '1', '-t', String(D), '-i', rel(dir, cena.visual));
  else {
    if (cena.recorteInicio) args.push('-ss', String(cena.recorteInicio));
    args.push('-i', rel(dir, cena.visual));
  }
  let audioEntrada;
  if (cena.audio) { args.push('-i', rel(dir, cena.audio)); audioEntrada = '1:a'; }
  else if (!cena.visualEhImagem && info(cena.visual).temAudio) audioEntrada = '0:a';
  else { args.push('-f', 'lavfi', '-t', String(D), '-i', 'anullsrc=r=48000:cl=stereo'); audioEntrada = '1:a'; }

  const filtrosTexto = [];
  const precisaFonte = (cena.legendas && cena.legendas.length) || cena.credito;
  const fonte = precisaFonte ? prepararFonte(dir, fonteLegenda) : null;
  (cena.legendas || []).forEach((l, i) => {
    const arq = `${cena.nome}-leg${i}.txt`;
    writeFileSync(join(dir, arq), quebrarTexto(l.texto, formato === 'vertical' ? 24 : 42), 'utf8');
    filtrosTexto.push(`drawtext=fontfile=${fonte}:textfile=${arq}:fontsize=${formato === 'vertical' ? 62 : 52}:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=18:line_spacing=10:x=(w-text_w)/2:y=h*0.70:enable='between(t,${l.inicio},${l.fim})'`);
  });
  if (cena.credito) {
    const arq = `${cena.nome}-cred.txt`;
    writeFileSync(join(dir, arq), quebrarTexto(cena.credito, formato === 'vertical' ? 40 : 80), 'utf8');
    filtrosTexto.push(`drawtext=fontfile=${fonte}:textfile=${arq}:fontsize=${formato === 'vertical' ? 34 : 30}:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=12:x=40:y=${formato === 'vertical' ? 120 : 40}`);
  }
  const video = `[0:v]${cadeiaEnquadramento(w, h, cena.enquadramento)},fps=30,setsar=1,tpad=stop_mode=clone:stop_duration=${D},trim=duration=${D},setpts=PTS-STARTPTS${filtrosTexto.length ? ',' + filtrosTexto.join(',') : ''}[v]`;
  const audio = `[${audioEntrada}]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=${D},atrim=duration=${D},asetpts=PTS-STARTPTS[a]`;
  const saida = `${cena.nome}-${formato}.mp4`;
  ffmpeg([...args, '-filter_complex', `${video};${audio}`, '-map', '[v]', '-map', '[a]', '-t', String(D), ...ARGS_VIDEO, ...ARGS_AUDIO, saida], { cwd: dir });
  return join(dir, saida);
}

export function concatenar(partes, saida, { dir, musica }) {
  const lista = join(dir, `lista-${basename(saida)}.txt`);
  writeFileSync(lista, partes.map(p => `file '${rel(dir, p).replace(/'/g, "'\\''")}'`).join('\n') + '\n', 'utf8');
  const semMusica = join(dir, `concat-${basename(saida)}`);
  ffmpeg(['-f', 'concat', '-safe', '0', '-i', basename(lista), '-c', 'copy', basename(semMusica)], { cwd: dir });
  const tmp = `${saida}.tmp.mp4`;
  if (musica) {
    ffmpeg(['-i', basename(semMusica), '-stream_loop', '-1', '-i', rel(dir, musica),
      '-filter_complex', '[1:a]volume=0.12[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]',
      '-map', '0:v', '-map', '[a]', '-c:v', 'copy', ...ARGS_AUDIO, '-movflags', '+faststart', rel(dir, tmp)], { cwd: dir });
  } else {
    ffmpeg(['-i', basename(semMusica), '-c', 'copy', '-movflags', '+faststart', rel(dir, tmp)], { cwd: dir });
  }
  renameSync(tmp, saida);
  return saida;
}

// Reenquadra um vídeo pronto (ex.: deck do Mira em 16:9) para outro formato com fundo desfocado.
export function reenquadrar(entrada, formato, saida, { dir }) {
  mkdirSync(dir, { recursive: true });
  const { w, h } = FORMATOS[formato];
  const i = info(entrada);
  if (i.largura === w && i.altura === h) { copyFileSync(entrada, saida); return saida; }
  const tmp = `${saida}.tmp.mp4`;
  ffmpeg(['-i', rel(dir, entrada), '-filter_complex', `[0:v]${cadeiaEnquadramento(w, h, 'desfocado')},fps=30,setsar=1[v]`, '-map', '[v]', '-map', '0:a?',
    ...ARGS_VIDEO, ...ARGS_AUDIO, '-movflags', '+faststart', rel(dir, tmp)], { cwd: dir });
  renameSync(tmp, saida);
  return saida;
}

export async function montar(cenas, formato, { dir, saida, fonteLegenda, musica }) {
  const partes = cenas.map(c => montarCena(c, formato, { dir, fonteLegenda }));
  concatenar(partes, saida, { dir, musica });
  return { arquivo: saida };
}
