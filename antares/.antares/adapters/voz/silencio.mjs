// Voz "silencio": áudio mudo com a duração estimada da fala (2,5 palavras/s).
// Para rascunhos, testes e canais sem narração.
import { join } from 'node:path';
import { mkdirSync } from 'node:fs';
import { ffmpeg, duracao } from '../../lib/midia.mjs';

export async function gerar(texto, _voz, _idioma, { dir, nome = 'voz' }) {
  mkdirSync(dir, { recursive: true });
  const palavras = String(texto || '').trim().split(/\s+/).filter(Boolean).length;
  const seg = Math.max(1.5, Math.round((palavras / 2.5) * 100) / 100);
  const arquivo = join(dir, `${nome}.m4a`);
  ffmpeg(['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', String(seg), '-c:a', 'aac', '-b:a', '96k', arquivo]);
  return { arquivo, duracaoSeg: duracao(arquivo) };
}
