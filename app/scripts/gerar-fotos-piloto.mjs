// Fotos de apoio para o scrapbook (sem Nex). Usa o modelo flux-1-schnell (mesmo de cloudflare-imagem.mjs).
// Saída: app/pacotes/scrapbook-piloto-v3-2026-12-02/fotos/
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';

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

const FOTOS = [
  ['01-foto', 'black and white vintage photo, close-up of an old glowing lightbulb, film grain, documentary style, no text'],
  ['03-foto', 'black and white photo of a fountain pen resting on an open notebook, soft window light, film grain, no text'],
  ['09-foto', 'vintage photo of a calm alpine lake with mountains and a small stone village, warm film look, no text, no people'],
];

const OUT = 'app/pacotes/scrapbook-piloto-v3-2026-12-02/fotos';
mkdirSync(OUT, { recursive: true });
for (const [nome, prompt] of FOTOS) {
  const res = await fetch(`https://api.cloudflare.com/client/v4/accounts/${accountId}/ai/run/@cf/black-forest-labs/flux-1-schnell`, {
    method: 'POST',
    headers: { authorization: `Bearer ${token}`, 'content-type': 'application/json' },
    body: JSON.stringify({ prompt, steps: 4 }),
  });
  const json = await res.json().catch(() => null);
  if (!res.ok || !json?.success || !json.result?.image) {
    console.log(JSON.stringify({ foto: nome, status: 'falhou', erros: json?.errors ?? res.status }));
    continue;
  }
  writeFileSync(`${OUT}/${nome}.png`, Buffer.from(json.result.image, 'base64'));
  console.log(JSON.stringify({ foto: nome, status: 'ok' }));
}
