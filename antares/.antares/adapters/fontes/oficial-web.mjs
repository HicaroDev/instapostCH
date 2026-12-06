// Fontes oficiais (canal/perfil/site do próprio personagem, clube, órgão, assessoria).
// A busca na web é feita pelo agente; este adaptador registra as candidatas que ele encontrou
// e só baixa arquivo oferecido diretamente pela fonte. Plataformas de vídeo: sempre manual.
import { join } from 'node:path';
import { baixar, extensaoDaUrl } from '../../lib/download.mjs';

const PLATAFORMAS = /(^|\.)(youtube\.com|youtu\.be|tiktok\.com|instagram\.com|facebook\.com|fb\.watch|x\.com|twitter\.com|twitch\.tv|kwai\.com|vimeo\.com|globoplay\.globo\.com)$/i;
const MIDIA = /\.(mp4|mov|webm|m4v|mp3|wav|jpg|jpeg|png|webp)$/i;

export const tipo = 'oficial';

// candidatos: [{ titular, url, descricao, trecho }] vindos da busca do agente.
export async function buscar(necessidade, _idioma, _pais, { candidatos = [] } = {}) {
  return candidatos.map((c, i) => ({
    id: c.id || `oficial-${i + 1}`, necessidade: necessidade.id || necessidade, tipo: 'oficial',
    titular: c.titular, url: c.url, licenca: c.licenca || null, trecho: c.trecho || null,
    uso_editorial: c.uso_editorial || c.descricao || null,
  }));
}

export function exigeObtencaoManual(url) {
  const u = new URL(url);
  return PLATAFORMAS.test(u.hostname) || !MIDIA.test(u.pathname);
}

export async function obter(fonte, { pastaItem }) {
  if (exigeObtencaoManual(fonte.url)) return { obtencao: 'manual' };
  const destino = join(pastaItem, 'midia', 'fontes', `${fonte.id}${extensaoDaUrl(fonte.url, '.mp4')}`);
  await baixar(fonte.url, destino);
  return { obtencao: 'download_oficial', arquivo: destino };
}
