// Fotos suíças para os modelos de "bom dia" (sem Nex). Modelo flux-1-schnell.
// Saída: app/pacotes/modelos-aprovacao/lote-1/fotos/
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
  ['floresta-neblina', 'misty alpine forest at dawn in Ticino Switzerland, fog between pine trees, cool morning light, vertical composition, photographic, no text, no people'],
  ['trilha-montanha', 'a person walking on a mountain trail in the Swiss Alps with snowy peaks, soft morning light, vertical composition, photographic, no text'],
  ['lago-entardecer', 'calm Lake Lugano at sunset with Alpine mountains and a small village, warm light, vertical composition, photographic, no text, no people'],
];

const OUT = 'app/pacotes/modelos-aprovacao/lote-1/fotos';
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
