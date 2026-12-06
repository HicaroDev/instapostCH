// v2: gera só os fundos/colagens (sem texto) em 4:5. O texto é aplicado depois por compor-scrapbook-v2.py,
// com fontes reais, para ficar legível. Nex ocupa cerca de 25% da folha, num canto.
import { gerarNex } from './cloudflare-nex.mjs';

const BASE =
  'scrapbook collage background, cut-out paper pieces, washi tape, polaroid photos, paper stickers, ' +
  'kraft paper texture, warm colors, the character Nex from the reference images appears SMALL, about one quarter of the page, ' +
  'placed in the bottom-left corner, leaving large empty paper areas at the top and middle for text cards, ' +
  'NO text, NO letters, NO words, NO numbers, NO writing anywhere, high detail, no watermark';

const CENAS = [
  ['01-curiosidade', 'polaroid photos of a glowing lightbulb and a brain doodle sticker, stars and arrows'],
  ['02-curiosidade', 'polaroid of an old vintage computer with a moth sticker, gears and cog stickers'],
  ['03-dica', 'a pinned paper checklist with check-mark stickers, pencil sketches, corkboard feel at top'],
  ['04-dica', 'floppy disk and paper folder stickers, cloud-backup icon stickers, stack of paper files'],
  ['05-ai', 'paper circuit-board cutouts, a chat-bubble sticker shape, a small robot sticker'],
  ['06-ai', 'three numbered paper circles connected by hand-drawn arrows, polaroid of a laptop screen'],
  ['07-dev', 'laptop sticker, coffee cup sticker, paper strips with abstract code-like lines (no readable text)'],
  ['08-dev', 'magnifying glass sticker, a bug sticker, sticky-note shapes, paper clips'],
  ['09-viagem', 'polaroids of an Alpine lake with mountains and a Ticino vineyard, Swiss flag sticker, train ticket cutout, backpack sticker'],
  ['10-revit', 'architectural floor plan paper, blueprint sheets, ruler and pencil stickers, polaroid of a small building model'],
];

const OUT = 'app/pacotes/scrapbook-v2-2026-12-01/bg';
for (const [nome, cena] of CENAS) {
  const r = await gerarNex(`${cena}. ${BASE}`, `${OUT}/${nome}.png`, 1024, 1280);
  console.log(JSON.stringify({ arte: nome, status: r.status, erros: r.erros ?? null }));
}
