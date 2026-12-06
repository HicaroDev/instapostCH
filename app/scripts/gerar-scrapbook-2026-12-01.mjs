// Gera 10 artes em estilo scrapbook com o Nex (usa gerarNex de cloudflare-nex.mjs).
// Formato feed 4:5 (1024x1280). Saída: app/pacotes/scrapbook-2026-12-01/
import { gerarNex } from './cloudflare-nex.mjs';

const ESTILO =
  'scrapbook collage art, cut-out paper pieces, washi tape, polaroid photos, stickers, ' +
  'post-it notes, kraft paper texture background, mixed hand-lettered and typewriter typography, ' +
  'like a messy handmade notebook, warm colors, the character Nex from the reference images integrated into the collage, ' +
  'high detail, no watermark';

const ARTES = [
  { n: '01-curiosidade', tema: 'curiosidades', texto: 'VOCÊ SABIA?', cena: 'Nex peeking out of a torn notebook page with a magnifying glass, a polaroid of a lightbulb' },
  { n: '02-curiosidade', tema: 'curiosidades', texto: 'CURIOSIDADE', cena: 'Nex holding a glowing question mark sticker, scattered facts on post-it notes' },
  { n: '03-dica', tema: 'dicas', texto: 'DICA DO DIA', cena: 'Nex pinning a checklist to a corkboard collage, check-mark stickers' },
  { n: '04-dica', tema: 'dicas', texto: 'DICA RÁPIDA', cena: 'Nex writing on a sticky note with a pencil, arrows drawn in marker' },
  { n: '05-ai', tema: 'AI', texto: 'INTELIGÊNCIA ARTIFICIAL', cena: 'Nex surrounded by paper circuit-board cutouts and a robot sticker' },
  { n: '06-ai', tema: 'AI', texto: 'IA NO DIA A DIA', cena: 'Nex with a chat bubble cutout and a polaroid of a laptop screen' },
  { n: '07-dev', tema: 'dev', texto: 'DEV LIFE', cena: 'Nex typing on a laptop sticker, code snippets on torn paper strips' },
  { n: '08-dev', tema: 'dev', texto: 'CÓDIGO', cena: 'Nex next to a coffee cup sticker and a sticky note with a bug drawn on it' },
  { n: '09-viagem', tema: 'viagem', texto: 'SUÍÇA · TICINO', cena: 'Nex with a backpack, polaroid of Alpine lake and mountains, Swiss flag sticker, train ticket cutout' },
  { n: '10-revit', tema: 'projeto Revit', texto: 'PROJETO REVIT', cena: 'Nex with architectural floor plan cutouts, blueprint paper, ruler and pencil stickers' },
];

const OUT_DIR = 'app/pacotes/scrapbook-2026-12-01';
const resultados = [];

for (const arte of ARTES) {
  const prompt = `${arte.cena}. Title text "${arte.texto}" in mixed collage lettering. ${ESTILO}`;
  const r = await gerarNex(prompt, `${OUT_DIR}/${arte.n}.png`, 1024, 1280);
  resultados.push({ arte: arte.n, ...r });
  console.log(JSON.stringify({ arte: arte.n, status: r.status, erros: r.erros ?? null }));
}

const ok = resultados.filter((r) => r.status === 'ok').length;
console.log(JSON.stringify({ total: ARTES.length, ok, falhas: ARTES.length - ok }));
