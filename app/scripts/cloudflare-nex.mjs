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

const REFS = [
  'app/pacotes/referencias-nex/ref-1-original.jpg',
  'app/pacotes/referencias-nex/ref-2-cloudflare-klein.jpg',
  'app/pacotes/referencias-nex/ref-3-cloudflare-schnell.jpg',
];

export async function gerarNex(prompt, out, largura = 768, altura = 1344) {
  const form = new FormData();
  form.append('prompt', prompt);
  form.append('width', String(largura));
  form.append('height', String(altura));
  REFS.forEach((ref, i) => {
    form.append(`input_image_${i}`, new Blob([readFileSync(ref)], { type: 'image/jpeg' }), `ref${i}.jpg`);
  });
  return enviar(form, out);
}

const [prompt, out] = process.argv.slice(2);
if (prompt && out) console.log(JSON.stringify(await gerarNex(prompt, out)));

async function enviar(form, out) {
  const url = `https://api.cloudflare.com/client/v4/accounts/${accountId}/ai/run/@cf/black-forest-labs/flux-2-klein-4b`;
  const res = await fetch(url, { method: 'POST', headers: { authorization: `Bearer ${token}` }, body: form });
  const json = await res.json().catch(() => null);
  if (!res.ok || !json?.success) {
    return { status: 'falhou', http: res.status, erros: json?.errors ?? json };
  }
  const b64 = json.result?.image;
  if (!b64) return { status: 'falhou', erros: 'resposta sem imagem' };
  mkdirSync(dirname(out), { recursive: true });
  writeFileSync(out, Buffer.from(b64, 'base64'));
  return { status: 'ok', arquivo: out };
}
