// Download simples com fetch, gravando atômico no destino.
import { writeFileSync, renameSync, mkdirSync } from 'node:fs';
import { dirname } from 'node:path';
import { falhar } from './erros.mjs';

export const USER_AGENT = 'Antares/0.1 (framework de canais; https://github.com/sandeco)';

export async function baixar(url, destino, { headers = {} } = {}) {
  let resp;
  try {
    resp = await fetch(url, { headers: { 'User-Agent': USER_AGENT, ...headers }, signal: AbortSignal.timeout(120000) });
  } catch (e) {
    falhar('rede', `Falha de rede ao baixar ${new URL(url).host} (${e.cause?.code || e.name}).`);
  }
  if (!resp.ok) falhar('download_falhou', `Download recusado por ${new URL(url).host} (HTTP ${resp.status}).`);
  const buf = Buffer.from(await resp.arrayBuffer());
  mkdirSync(dirname(destino), { recursive: true });
  const tmp = `${destino}.${process.pid}.tmp`;
  writeFileSync(tmp, buf);
  renameSync(tmp, destino);
  return { arquivo: destino, bytes: buf.length, tipo: resp.headers.get('content-type') };
}

export function extensaoDaUrl(url, padrao = '.bin') {
  const m = new URL(url).pathname.match(/\.([a-z0-9]{2,5})$/i);
  return m ? `.${m[1].toLowerCase()}` : padrao;
}
