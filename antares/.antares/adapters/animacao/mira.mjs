// Animação pelo Mira (skill mira-history). O Mira exporta 16:9 com narração embutida.
import { join, isAbsolute } from 'node:path';
import { existsSync, mkdirSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { falhar } from '../../lib/erros.mjs';

export function scriptVideoMira(raiz) {
  return join(raiz, '.claude', 'skills', 'mira-history', 'scripts', 'video.mjs');
}

export function verificarMira(raiz) {
  if (!existsSync(join(raiz, '.mira', 'state.json')) || !existsSync(scriptVideoMira(raiz))) {
    falhar('mira_ausente', 'O Mira não está instalado nesta pasta (ou falta o skill mira-history). Rode: npx antares-agents doctor');
  }
}

function renderizar(raiz, deck, saida, extras = []) {
  verificarMira(raiz);
  const caminhoDeck = isAbsolute(deck) ? deck : join(raiz, deck);
  if (!existsSync(caminhoDeck)) falhar('mira_deck_inexistente', `Deck do Mira não encontrado: ${deck}`);
  const r = spawnSync(process.execPath, [scriptVideoMira(raiz), caminhoDeck, '--saida', saida, ...extras], { cwd: raiz, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  if (r.status !== 0 || !existsSync(saida)) falhar('mira_render_falhou', `O render do Mira falhou: ${(r.stderr || r.stdout || '').trim().split('\n').slice(-2).join(' | ')}`);
  return saida;
}

// Uma cena do deck (visual; o áudio é descartado no render do Antares).
export async function gerar(_descricaoCena, _duracaoSeg, _formato, { raiz, deck, cenaId, dir, nome = 'mira' }) {
  if (!deck || !cenaId) falhar('mira_sem_deck', 'Cena mira sem deck: o roteiro precisa de mira_deck e de ids de cena iguais aos do deck.');
  mkdirSync(dir, { recursive: true });
  return { arquivo: renderizar(raiz, deck, join(dir, `${nome}.mp4`), ['--cenas', cenaId, '--sem-musica']) };
}

// Deck inteiro com narração e música do Mira (modo fonte_conteudo: mira-history).
// A narração (narrar.mjs, com cache) é pré-requisito do video.mjs: roda antes para garantir.
export async function renderizarDeck(raiz, deck, saida) {
  verificarMira(raiz);
  const narrar = join(raiz, '.claude', 'skills', 'mira-history', 'scripts', 'narrar.mjs');
  if (existsSync(narrar)) {
    const caminhoDeck = isAbsolute(deck) ? deck : join(raiz, deck);
    const r = spawnSync(process.execPath, [narrar, caminhoDeck], { cwd: raiz, encoding: 'utf8', maxBuffer: 16 * 1024 * 1024 });
    if (r.status !== 0) falhar('mira_narracao_falhou', `A narração do Mira (narrar.mjs) falhou: ${(r.stderr || r.stdout || '').trim().split('\n').slice(-2).join(' | ')}`);
  }
  return renderizar(raiz, deck, saida);
}
