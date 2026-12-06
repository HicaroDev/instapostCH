// B-roll do Pexels (vídeos gratuitos com licença clara). Chave em PEXELS_API_KEY
// ou em _antares/conexao/provedores.json ({"pexels": "<chave>"}).
import { join } from 'node:path';
import { existsSync, readFileSync } from 'node:fs';
import { baixar } from '../../lib/download.mjs';
import { registrarSegredo } from '../../lib/segredos.mjs';
import { falhar } from '../../lib/erros.mjs';
import { FORMATOS } from '../../lib/midia.mjs';

function chave(raiz) {
  let k = process.env.PEXELS_API_KEY;
  const arq = join(raiz, '_antares', 'conexao', 'provedores.json');
  if (!k && existsSync(arq)) { try { k = JSON.parse(readFileSync(arq, 'utf8')).pexels; } catch { /* arquivo inválido */ } }
  if (!k) falhar('broll_sem_chave', 'Sem chave do Pexels. Crie uma grátis em https://www.pexels.com/api/ e salve em _antares/conexao/provedores.json como {"pexels": "<chave>"} (ou use o provedor cartela).');
  registrarSegredo(k);
  return k;
}

export async function buscar(descricao, duracaoSeg, formato, { dir, nome = 'broll', raiz }) {
  const k = chave(raiz);
  const url = new URL(`${process.env.ANTARES_PEXELS_API || 'https://api.pexels.com'}/videos/search`);
  url.searchParams.set('query', descricao);
  url.searchParams.set('orientation', formato === 'vertical' ? 'portrait' : 'landscape');
  url.searchParams.set('size', 'medium');
  url.searchParams.set('per_page', '10');
  let j;
  try {
    const r = await fetch(url, { headers: { Authorization: k }, signal: AbortSignal.timeout(30000) });
    if (r.status === 401) falhar('broll_chave_invalida', 'O Pexels recusou a chave.');
    if (!r.ok) falhar('broll_falhou', `Pexels respondeu HTTP ${r.status}.`);
    j = await r.json();
  } catch (e) {
    if (e.codigo) throw e;
    falhar('rede', `Falha de rede ao buscar B-roll no Pexels (${e.cause?.code || e.name}).`);
  }
  const alvo = FORMATOS[formato].w;
  const videos = (j.videos || []).filter(v => (v.video_files || []).some(f => f.file_type === 'video/mp4'));
  if (!videos.length) falhar('broll_sem_resultado', `Nenhum vídeo no Pexels para "${descricao}". Ajuste a descricao_visual da cena (termos em inglês funcionam melhor).`);
  const preferidos = videos.filter(v => !v.duration || v.duration >= duracaoSeg);
  const video = (preferidos.length ? preferidos : videos)[0];
  const arq = video.video_files.filter(f => f.file_type === 'video/mp4').sort((a, b) => Math.abs(a.width - alvo) - Math.abs(b.width - alvo))[0];
  const destino = join(dir, `${nome}.mp4`);
  await baixar(arq.link, destino);
  return { arquivo: destino, licenca: 'Pexels License (uso gratuito, atribuição opcional)', fonte: video.url, titular: video.user ? video.user.name : 'Pexels' };
}
