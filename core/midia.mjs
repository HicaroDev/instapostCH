// Utilitários de mídia sobre ffmpeg/ffprobe.
import { spawnSync } from 'node:child_process';
import { existsSync, copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { falhar } from './erros.mjs';

export const FORMATOS = { vertical: { w: 1080, h: 1920 }, horizontal: { w: 1920, h: 1080 } };
export const FPS = 30;
export const ARGS_VIDEO = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-r', String(FPS)];
export const ARGS_AUDIO = ['-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2'];

const ffmpegBin = () => process.env.ANTARES_FFMPEG || 'ffmpeg';
const ffprobeBin = () => process.env.ANTARES_FFPROBE || 'ffprobe';

export function ffmpeg(args, { cwd } = {}) {
  const r = spawnSync(ffmpegBin(), ['-hide_banner', '-loglevel', 'error', '-y', ...args], { cwd, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  if (r.error && r.error.code === 'ENOENT') falhar('ffmpeg_ausente', 'ffmpeg não encontrado no PATH. Rode: node .antares/scripts/doctor.mjs');
  if (r.status !== 0) falhar('ffmpeg_falhou', `ffmpeg falhou: ${(r.stderr || '').trim().split('\n').slice(-3).join(' | ')}`);
  return r;
}

function probe(arquivo, args) {
  const r = spawnSync(ffprobeBin(), ['-v', 'error', ...args, '-of', 'json', arquivo], { encoding: 'utf8' });
  if (r.error && r.error.code === 'ENOENT') falhar('ffmpeg_ausente', 'ffprobe não encontrado no PATH. Rode: node .antares/scripts/doctor.mjs');
  if (r.status !== 0) falhar('ffprobe_falhou', `ffprobe não conseguiu ler ${arquivo}.`);
  return JSON.parse(r.stdout);
}

export function duracao(arquivo) {
  return Number(probe(arquivo, ['-show_entries', 'format=duration']).format.duration);
}

export function info(arquivo) {
  const j = probe(arquivo, ['-show_entries', 'format=duration:stream=codec_type,width,height']);
  const v = (j.streams || []).find(s => s.codec_type === 'video');
  return { duracao: Number(j.format.duration), largura: v ? v.width : null, altura: v ? v.height : null, temAudio: (j.streams || []).some(s => s.codec_type === 'audio'), temVideo: !!v };
}

const CANDIDATAS_FONTE = [
  'C:/Windows/Fonts/arialbd.ttf', 'C:/Windows/Fonts/arial.ttf', 'C:/Windows/Fonts/segoeuib.ttf',
  '/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/Library/Fonts/Arial Bold.ttf', '/System/Library/Fonts/Supplemental/Arial.ttf',
  '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf',
  '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf',
];

export function acharFonteTipografica(preferida) {
  const lista = [preferida, process.env.ANTARES_FONTE, ...CANDIDATAS_FONTE].filter(Boolean);
  const achada = lista.find(f => existsSync(f));
  if (!achada) falhar('fonte_tipografica_ausente', 'Nenhuma fonte tipográfica encontrada para legendas. Defina producao.fonte_legenda no canal.yaml (caminho de um .ttf) ou a variável ANTARES_FONTE.');
  return achada;
}

// Copia a fonte para a pasta de trabalho (filtros do ffmpeg usam caminho relativo).
export function prepararFonte(dir, preferida) {
  mkdirSync(dir, { recursive: true });
  const destino = join(dir, 'fonte.ttf');
  if (!existsSync(destino)) copyFileSync(acharFonteTipografica(preferida), destino);
  return 'fonte.ttf';
}

export function quebrarTexto(texto, maxPorLinha) {
  const linhas = [];
  let atual = '';
  for (const p of String(texto).replace(/\s+/g, ' ').trim().split(' ')) {
    if (atual && (atual + ' ' + p).length > maxPorLinha) { linhas.push(atual); atual = p; } else atual = atual ? `${atual} ${p}` : p;
  }
  if (atual) linhas.push(atual);
  return linhas.join('\n');
}

// Divide a narração em blocos de até N palavras com tempo proporcional ao tamanho.
export function blocosDeLegenda(texto, duracaoSeg, palavrasPorBloco = 6) {
  const palavras = String(texto || '').replace(/\s+/g, ' ').trim().split(' ').filter(Boolean);
  if (!palavras.length) return [];
  const blocos = [];
  for (let i = 0; i < palavras.length; i += palavrasPorBloco) blocos.push(palavras.slice(i, i + palavrasPorBloco).join(' '));
  const total = blocos.reduce((s, b) => s + b.length, 0);
  let t = 0;
  return blocos.map(b => {
    const d = (b.length / total) * duracaoSeg;
    const r = { texto: b, inicio: Math.round(t * 1000) / 1000, fim: Math.round((t + d) * 1000) / 1000 };
    t += d;
    return r;
  });
}

// Converte "00:03:12" (ou "03:12", ou segundos) em segundos.
export function paraSegundos(v) {
  if (typeof v === 'number') return v;
  return String(v).split(':').map(Number).reduce((s, n) => s * 60 + n, 0);
}
