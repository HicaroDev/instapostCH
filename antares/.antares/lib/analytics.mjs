// Coleta de métricas da YouTube Analytics API para os vídeos publicados pelo Antares.
import { join } from 'node:path';
import { existsSync } from 'node:fs';
import { caminhos } from './canal.mjs';
import { carregarBacklog } from './backlog.mjs';
import { lerYaml } from './yaml-io.mjs';
import { urls, chamar } from './google.mjs';

export const METRICAS_PADRAO = ['views', 'estimatedMinutesWatched', 'averageViewDuration', 'averageViewPercentage', 'subscribersGained'];
export const METRICAS_BASICAS = ['views', 'estimatedMinutesWatched'];

export function videosPublicados(raiz) {
  const r = [];
  for (const item of carregarBacklog(raiz).itens.filter(i => i.status === 'agendado' || i.status === 'publicado')) {
    const arq = join(caminhos(raiz).item(item.id), 'publicacao.yaml');
    if (!existsSync(arq)) continue;
    const pub = lerYaml(arq, {});
    for (const [formato, st] of Object.entries(pub)) {
      if (st && st.videoId) r.push({ item: item.id, tema: item.tema, formato, videoId: st.videoId, publishAt: st.publishAt || null });
    }
  }
  return r;
}

const dataIso = d => d.toISOString().slice(0, 10);

async function consultar(raiz, ids, metricas, inicio, fim) {
  const url = new URL(`${urls().analytics}/reports`);
  Object.entries({ ids: 'channel==MINE', startDate: inicio, endDate: fim, metrics: metricas.join(','), dimensions: 'video', filters: `video==${ids.join(',')}`, maxResults: '200' })
    .forEach(([k, v]) => url.searchParams.set(k, v));
  const resp = await chamar(raiz, url.href, { contexto: 'youtubeAnalytics.reports', esperar: [200, 400] });
  if (resp.status === 400) return null;
  return resp.json();
}

export async function coletar(raiz, { inicio, fim, agora = new Date() } = {}) {
  const videos = videosPublicados(raiz);
  const periodo = { inicio: inicio || dataIso(new Date(agora.getTime() - 28 * 86400000)), fim: fim || dataIso(agora) };
  if (!videos.length) return { periodo, metricas: [], metricas_indisponiveis: [], videos: [], mensagem: 'sem_videos_publicados' };
  let metricas = METRICAS_PADRAO;
  let indisponiveis = [];
  const porVideo = new Map();
  for (let i = 0; i < videos.length; i += 200) {
    const ids = videos.slice(i, i + 200).map(v => v.videoId);
    let j = await consultar(raiz, ids, metricas, periodo.inicio, periodo.fim);
    if (!j && metricas !== METRICAS_BASICAS) {
      indisponiveis = METRICAS_PADRAO.filter(m => !METRICAS_BASICAS.includes(m));
      metricas = METRICAS_BASICAS;
      j = await consultar(raiz, ids, metricas, periodo.inicio, periodo.fim);
    }
    if (!j) continue;
    const nomes = (j.columnHeaders || []).map(c => c.name);
    for (const linha of j.rows || []) {
      const obj = Object.fromEntries(nomes.map((n, k) => [n, linha[k]]));
      porVideo.set(obj.video, Object.fromEntries(metricas.map(m => [m, obj[m] ?? 0])));
    }
  }
  return {
    periodo, metricas, metricas_indisponiveis: indisponiveis,
    videos: videos.map(v => ({ ...v, metricas: porVideo.get(v.videoId) || Object.fromEntries(metricas.map(m => [m, 0])) })),
  };
}
