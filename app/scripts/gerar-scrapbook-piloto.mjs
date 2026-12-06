// Piloto do scrapbook: usa SOMENTE a referência 1 (Nex original) como entrada de imagem.
// Fundo claro, verde escuro e preto. Texto é aplicado depois por compor-scrapbook-piloto.py.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname } from 'node:path';

const env = Object.fromEntries(
  readFileSync('.env', 'utf8')
    .split(/\r?\n/)
    .filter((l) => l.includes('=') && !l.trim().startsWith('#'))
    .map((l) => {
      const i = l.indexOf('=');
      return [l.slice(0, i).trim(), l.slice(i + 1).trim()];
    }),
);
const accountId = env.CLOUDFLARE_ACCOUNT_ID;
const token = env.CLOUDFLARE_API_TOKEN;
if (!accountId || !token) throw new Error('CLOUDFLARE_ACCOUNT_ID ou CLOUDFLARE_API_TOKEN ausente no .env');

const REF1 = 'app/pacotes/referencias-nex/ref-1-original.jpg';

const BASE =
  'FULL-FRAME flat top-down view of a single large sheet of aged cream paper filling the entire image edge to edge, ' +
  'no table, no room, no walls, no background objects, only paper texture with very faint blueprint grid lines, uncluttered, ' +
  'the robot character Nex must look EXACTLY like reference image 1: white-blue body, glowing cyan arc eyes, orange rings on ears and joints, ' +
  'Nex SMALL, about 15 percent of the page, placed in the bottom-left corner, standing calmly, ' +
  'leaving the rest of the page light and empty for text, ' +
  'NO text, NO letters, NO words, NO numbers, NO writing, NO newspaper print, NO signature, high detail, no watermark';

const CENAS = [
  ['01-curiosidade', 'a single small green pencil and a ruler lying on the paper'],
  ['03-dica', 'a single fountain pen lying diagonally on the paper, a small red pencil'],
  ['09-viagem', 'a small folded train map sketch, a single small red pen'],
];

async function gerar(prompt, out) {
  const form = new FormData();
  form.append('prompt', prompt);
  form.append('width', '1024');
  form.append('height', '1280');
  form.append('input_image_0', new Blob([readFileSync(REF1)], { type: 'image/jpeg' }), 'ref1.jpg');
  const url = `https://api.cloudflare.com/client/v4/accounts/${accountId}/ai/run/@cf/black-forest-labs/flux-2-klein-4b`;
  const res = await fetch(url, { method: 'POST', headers: { authorization: `Bearer ${token}` }, body: form });
  const json = await res.json().catch(() => null);
  if (!res.ok || !json?.success) return { status: 'falhou', http: res.status, erros: json?.errors ?? json };
  const b64 = json.result?.image;
  if (!b64) return { status: 'falhou', erros: 'resposta sem imagem' };
  mkdirSync(dirname(out), { recursive: true });
  writeFileSync(out, Buffer.from(b64, 'base64'));
  return { status: 'ok', arquivo: out };
}

for (const [nome, cena] of CENAS) {
  const r = await gerar(`${cena}. ${BASE}`, `app/pacotes/scrapbook-piloto-2026-12-02/bg/${nome}.png`);
  console.log(JSON.stringify({ arte: nome, status: r.status, erros: r.erros ?? null }));
}
