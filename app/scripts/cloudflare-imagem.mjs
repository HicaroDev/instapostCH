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

const prompt = process.argv[2];
const out = process.argv[3] || 'app/pacotes/teste-cloudflare/teste.png';
if (!prompt) throw new Error('Uso: node cloudflare-imagem.mjs "<prompt>" [saida.png]');

const url = `https://api.cloudflare.com/client/v4/accounts/${accountId}/ai/run/@cf/black-forest-labs/flux-1-schnell`;
const res = await fetch(url, {
  method: 'POST',
  headers: { authorization: `Bearer ${token}`, 'content-type': 'application/json' },
  body: JSON.stringify({ prompt, steps: 4 }),
});
const json = await res.json().catch(() => null);
if (!res.ok || !json?.success) {
  console.log(JSON.stringify({ status: res.status, erros: json?.errors ?? json }));
  process.exit(1);
}
const b64 = json.result?.image;
if (!b64) throw new Error('Resposta sem imagem: ' + JSON.stringify(json).slice(0, 200));
mkdirSync(out.replace(/[\\/][^\\/]+$/, ''), { recursive: true });
writeFileSync(out, Buffer.from(b64, 'base64'));
console.log(JSON.stringify({ status: 'ok', arquivo: out }));
