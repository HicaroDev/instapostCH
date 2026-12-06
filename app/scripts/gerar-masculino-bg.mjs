// Estilo masculino/elegante: fundos sem texto (escuro, couro, dourado). Texto aplicado depois por compor-masculino.py.
// Uso: node gerar-masculino-bg.mjs [quantidade]   (padrão: 3)
import { gerarNex } from './cloudflare-nex.mjs';

const BASE =
  'dark elegant editorial collage background, charcoal and black paper pieces, brushed leather texture, ' +
  'gold foil accents, gold washi tape, moody cinematic lighting, black and white polaroid photos, ' +
  'the character Nex from the reference images appears SMALL and FULL-BODY, with the exact same white helmet head, dark visor and glowing cyan eyes as reference image 1, calm neutral expression, wearing a tailored dark suit, ' +
  'about one quarter of the page, placed in the bottom-left corner, leaving empty dark space at the top and middle for text cards, ' +
  'clean image, NO text, NO letters, NO words, NO numbers, NO writing, NO signature, NO tiny captions anywhere, high detail, no watermark';

const CENAS = [
  ['01-curiosidade', 'black and white polaroid of a glowing lightbulb, gold star stickers, gold arrows'],
  ['02-curiosidade', 'black and white polaroid of a vintage computer, gold gear stickers, a small moth sticker'],
  ['03-dica', 'black leather notebook, gold checklist stickers, a fountain pen, dark corkboard texture'],
  ['04-dica', 'black and white polaroid of a folder and a cloud icon sticker, gold paper clips'],
  ['05-ai', 'dark paper circuit-board cutouts, gold chat-bubble sticker, small gold robot sticker'],
  ['06-ai', 'three gold numbered circles connected by thin arrows, black and white polaroid of a laptop screen'],
  ['07-dev', 'black and white polaroid of a wooden desk with a plant and a notebook, gold geometric stickers'],
  ['08-dev', 'gold magnifying glass sticker, a bug sticker, dark sticky-note shapes, gold paper clips'],
  ['09-viagem', 'black and white polaroids of an Alpine lake and mountains, Swiss flag sticker, train ticket cutout, dark leather backpack sticker'],
  ['10-revit', 'dark architectural blueprint paper, gold ruler and pencil stickers, black and white polaroid of a building model'],
];

const qtd = Number(process.argv[2] ?? 3);
const OUT = 'app/pacotes/scrapbook-masculino-2026-12-01/bg';
for (const [nome, cena] of CENAS.slice(0, qtd)) {
  const r = await gerarNex(`${cena}. ${BASE}`, `${OUT}/${nome}.png`, 1024, 1280);
  console.log(JSON.stringify({ arte: nome, status: r.status, erros: r.erros ?? null }));
}
