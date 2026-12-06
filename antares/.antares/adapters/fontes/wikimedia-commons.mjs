// Fontes abertas do Wikimedia Commons (licença nos metadados de cada arquivo).
import { join } from 'node:path';
import { baixar, extensaoDaUrl, USER_AGENT } from '../../lib/download.mjs';

export const tipo = 'aberta';

const api = () => process.env.ANTARES_WIKIMEDIA_API || 'https://commons.wikimedia.org/w/api.php';
const texto = html => String(html || '').replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();

export async function buscar(necessidade, _idioma, _pais, { termo, limite = 10 } = {}) {
  const q = termo || necessidade.descricao || String(necessidade);
  const url = new URL(api());
  Object.entries({ action: 'query', format: 'json', generator: 'search', gsrsearch: q, gsrnamespace: '6', gsrlimit: String(limite), prop: 'imageinfo', iiprop: 'url|extmetadata|mime' })
    .forEach(([k, v]) => url.searchParams.set(k, v));
  let j;
  try {
    const r = await fetch(url, { headers: { 'User-Agent': USER_AGENT }, signal: AbortSignal.timeout(30000) });
    if (!r.ok) return [];
    j = await r.json();
  } catch {
    return [];
  }
  const paginas = Object.values((j.query && j.query.pages) || {});
  return paginas.filter(p => p.imageinfo && p.imageinfo[0]).map((p, i) => {
    const info = p.imageinfo[0];
    const meta = info.extmetadata || {};
    return {
      id: `commons-${i + 1}`, necessidade: necessidade.id || necessidade, tipo: 'aberta',
      titular: texto(meta.Artist && meta.Artist.value) || 'Autor no Wikimedia Commons',
      url: info.descriptionurl || info.url, arquivo_url: info.url, mime: info.mime || null,
      licenca: texto(meta.LicenseShortName && meta.LicenseShortName.value) || null,
      uso_editorial: null, trecho: null,
    };
  });
}

export async function obter(fonte, { pastaItem }) {
  const origem = fonte.arquivo_url || fonte.url;
  if (!/upload\.wikimedia\.org|\/\/127\.0\.0\.1/.test(origem)) return { obtencao: 'manual' };
  const destino = join(pastaItem, 'midia', 'fontes', `${fonte.id}${extensaoDaUrl(origem, '.jpg')}`);
  try {
    await baixar(origem, destino);
  } catch {
    return { obtencao: 'manual' };
  }
  return { obtencao: 'api_provedor', arquivo: destino };
}
