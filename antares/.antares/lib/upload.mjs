// Upload resumível e idempotente para o YouTube (RF-16, RF-17).
// Regra central: a URI da sessão é gravada em publicacao.yaml ANTES do primeiro byte;
// reexecutar consulta a sessão e retoma ou recupera o videoId, sem criar outro vídeo.
import { join } from 'node:path';
import { statSync, openSync, readSync, closeSync, readFileSync, existsSync } from 'node:fs';
import { caminhos } from './canal.mjs';
import { lerYaml, gravarYaml } from './yaml-io.mjs';
import { urls, chamar, accessToken, erroDaResposta } from './google.mjs';
import { registrar } from './cota.mjs';
import { registrarSegredo } from './segredos.mjs';
import { ErroAntares, falhar } from './erros.mjs';

const TAMANHO_BLOCO = () => {
  const n = Number(process.env.ANTARES_UPLOAD_CHUNK || 8 * 1024 * 1024);
  return Math.max(256 * 1024, Math.floor(n / (256 * 1024)) * 256 * 1024);
};

export function caminhoPublicacao(raiz, id) {
  return join(caminhos(raiz).item(id), 'publicacao.yaml');
}

export function lerPublicacao(raiz, id) {
  return lerYaml(caminhoPublicacao(raiz, id), {});
}

function salvar(raiz, id, pub) {
  gravarYaml(caminhoPublicacao(raiz, id), pub);
}

export function metadados({ canal, pacote, formato, horario, agora = new Date() }) {
  const vertical = formato === 'vertical';
  const titulo = vertical && pacote.titulo_vertical ? pacote.titulo_vertical : pacote.titulo.escolhido;
  const descricao = vertical && pacote.descricao_vertical ? pacote.descricao_vertical : pacote.descricao;
  const status = { selfDeclaredMadeForKids: !!canal.identidade.feito_para_criancas, containsSyntheticMedia: !!canal.publicacao.midia_sintetica };
  let desvio = null;
  const quando = horario ? new Date(horario) : null;
  if (quando && quando.getTime() > agora.getTime() + 60000) {
    status.privacyStatus = 'private';
    status.publishAt = quando.toISOString();
  } else if (canal.youtube.auditado) {
    status.privacyStatus = 'public';
    desvio = quando ? `publishAt no passado (${horario}): publicado imediatamente como público` : null;
  } else {
    status.privacyStatus = 'private';
    desvio = `publishAt no passado (${horario || 'sem horário'}) e projeto não auditado: vídeo fica privado`;
  }
  return {
    corpo: {
      snippet: { title: titulo, description: descricao, tags: pacote.tags || [], categoryId: String(canal.publicacao.categoria_id || '24'), defaultLanguage: canal.identidade.idioma, defaultAudioLanguage: canal.identidade.idioma },
      status,
    },
    desvio,
  };
}

async function criarSessao(raiz, corpo, total) {
  const resp = await chamar(raiz, `${urls().upload}/videos?uploadType=resumable&part=snippet,status`, {
    metodo: 'POST', corpo: JSON.stringify(corpo), contexto: 'videos.insert (criar sessão)',
    headers: { 'Content-Type': 'application/json; charset=UTF-8', 'X-Upload-Content-Length': String(total), 'X-Upload-Content-Type': 'video/mp4' },
  });
  const loc = resp.headers.get('location');
  if (!loc) falhar('upload_sem_sessao', 'O YouTube não devolveu a URI da sessão de upload.');
  registrarSegredo(loc);
  return loc;
}

async function put(raiz, sessao, headers, corpo) {
  const token = await accessToken(raiz);
  try {
    return await fetch(sessao, { method: 'PUT', headers: { Authorization: `Bearer ${token}`, ...headers }, body: corpo, signal: AbortSignal.timeout(300000) });
  } catch (e) {
    throw new ErroAntares('upload_interrompido', `A conexão caiu durante o upload (${e.cause?.code || e.name}). O progresso foi salvo; rode o Publicador de novo para retomar.`);
  }
}

// Consulta a sessão: { concluido: videoId } | { offset } | { expirada: true }
async function consultarSessao(raiz, sessao, total) {
  const r = await put(raiz, sessao, { 'Content-Length': '0', 'Content-Range': `bytes */${total}` });
  if (r.status === 200 || r.status === 201) return { concluido: (await r.json()).id };
  if (r.status === 308) {
    const range = r.headers.get('range');
    return { offset: range ? Number(range.split('-')[1]) + 1 : 0 };
  }
  if (r.status === 404 || r.status === 410) return { expirada: true };
  throw await erroDaResposta(r, 'videos.insert (consultar sessão)');
}

function lerFatia(arquivo, inicio, fim) {
  const fd = openSync(arquivo, 'r');
  try {
    const buf = Buffer.alloc(fim - inicio);
    readSync(fd, buf, 0, buf.length, inicio);
    return buf;
  } finally {
    closeSync(fd);
  }
}

async function enviarBytes(raiz, sessao, arquivo, total, offset) {
  const bloco = TAMANHO_BLOCO();
  let pos = offset;
  while (pos < total) {
    const fim = Math.min(total, pos + bloco);
    const r = await put(raiz, sessao, { 'Content-Length': String(fim - pos), 'Content-Range': `bytes ${pos}-${fim - 1}/${total}` }, lerFatia(arquivo, pos, fim));
    if (r.status === 200 || r.status === 201) return (await r.json()).id;
    if (r.status !== 308) throw await erroDaResposta(r, 'videos.insert (enviar bytes)');
    const range = r.headers.get('range');
    pos = range ? Number(range.split('-')[1]) + 1 : 0;
  }
  const c = await consultarSessao(raiz, sessao, total);
  if (c.concluido) return c.concluido;
  falhar('upload_incompleto', 'Todos os bytes foram enviados mas o YouTube não confirmou o vídeo. Rode de novo.');
}

// Sobe um formato de um item. Devolve o estado final do formato em publicacao.yaml.
export async function subirFormato(raiz, id, formato, { canal, pacote, horario, agora = new Date() }) {
  const pasta = caminhos(raiz).item(id);
  const arquivo = join(pasta, 'render', `${formato}.mp4`);
  if (!existsSync(arquivo)) falhar('sem_render', `Item ${id} não tem render/${formato}.mp4.`);
  const total = statSync(arquivo).size;
  const pub = lerPublicacao(raiz, id);
  const st = pub[formato] || { videoId: null, upload: 'pendente', thumbnail: formato === 'horizontal' ? 'pendente' : 'n/a' };
  pub[formato] = st;

  if (!st.videoId) {
    if (st.sessao) {
      registrarSegredo(st.sessao);
      const c = await consultarSessao(raiz, st.sessao, st.bytes_total || total);
      if (c.concluido) st.videoId = c.concluido;
      else if (c.expirada) st.sessao = null;
      else st.videoId = await enviarBytes(raiz, st.sessao, arquivo, total, c.offset);
    }
    if (!st.videoId) {
      const { corpo, desvio } = metadados({ canal, pacote, formato, horario, agora });
      const sessao = await criarSessao(raiz, corpo, total);
      registrar(raiz, canal, 'videos.insert', agora);
      Object.assign(st, { sessao, bytes_total: total, upload: 'em_andamento', publishAt: corpo.status.publishAt || null, privacidade: corpo.status.privacyStatus, desvio });
      salvar(raiz, id, pub);
      st.videoId = await enviarBytes(raiz, sessao, arquivo, total, 0);
    }
    Object.assign(st, { upload: 'ok', sessao: null });
    salvar(raiz, id, pub);
  }

  if (formato === 'horizontal' && st.thumbnail !== 'ok' && pacote.thumbnail && pacote.thumbnail.escolhida) {
    const thumb = join(pasta, pacote.thumbnail.escolhida);
    await chamar(raiz, `${urls().upload}/thumbnails/set?videoId=${encodeURIComponent(st.videoId)}`, {
      metodo: 'POST', corpo: readFileSync(thumb), contexto: 'thumbnails.set',
      headers: { 'Content-Type': thumb.endsWith('.png') ? 'image/png' : 'image/jpeg' },
    });
    registrar(raiz, canal, 'thumbnails.set', agora);
    st.thumbnail = 'ok';
    salvar(raiz, id, pub);
  }
  return st;
}

// Operações de cota que ainda faltam para um item (para a estimativa do lote).
export function operacoesPendentes(raiz, id, canal, pacote) {
  const pub = lerPublicacao(raiz, id);
  const ops = [];
  for (const f of canal.producao.formatos) {
    const st = pub[f] || {};
    if (!st.videoId && !st.sessao) ops.push('videos.insert');
    if (f === 'horizontal' && st.thumbnail !== 'ok' && pacote && pacote.thumbnail && pacote.thumbnail.escolhida) ops.push('thumbnails.set');
  }
  return ops;
}
