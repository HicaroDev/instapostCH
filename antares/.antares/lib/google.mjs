// Cliente mínimo do Google com fetch nativo: credencial, token, renovação,
// chamadas autenticadas com mapeamento de erros e teste de conexão.
import { existsSync, readFileSync, chmodSync } from 'node:fs';
import { caminhos } from './canal.mjs';
import { gravarJson } from './yaml-io.mjs';
import { ErroAntares, falhar } from './erros.mjs';
import { registrarSegredo } from './segredos.mjs';

export const ESCOPOS = [
  'https://www.googleapis.com/auth/youtube.upload',
  'https://www.googleapis.com/auth/youtube.readonly',
  'https://www.googleapis.com/auth/yt-analytics.readonly',
  'https://www.googleapis.com/auth/youtube.force-ssl',
];

export function urls() {
  const e = process.env;
  return {
    auth: e.ANTARES_OAUTH_AUTH_URL || 'https://accounts.google.com/o/oauth2/v2/auth',
    token: e.ANTARES_OAUTH_TOKEN_URL || 'https://oauth2.googleapis.com/token',
    api: e.ANTARES_YT_API || 'https://www.googleapis.com/youtube/v3',
    upload: e.ANTARES_YT_UPLOAD || 'https://www.googleapis.com/upload/youtube/v3',
    analytics: e.ANTARES_YTA_API || 'https://youtubeanalytics.googleapis.com/v2',
  };
}

export function lerCredencial(raiz) {
  const arq = caminhos(raiz).clientSecret;
  if (!existsSync(arq)) falhar('sem_client_secret', 'Não encontrei _antares/conexao/client_secret.json. Baixe a credencial "App para computador" no Google Cloud e salve nesse caminho.');
  let j;
  try { j = JSON.parse(readFileSync(arq, 'utf8')); } catch { falhar('credencial_invalida', 'client_secret.json não é um JSON válido. Baixe de novo no Google Cloud.'); }
  if (!j.installed) falhar('credencial_tipo_errado', 'A credencial precisa ser do tipo "App para computador" (o JSON deve ter a chave "installed").');
  const { client_id, client_secret, project_id } = j.installed;
  if (!client_id || !client_secret) falhar('credencial_invalida', 'client_secret.json sem client_id ou client_secret.');
  registrarSegredo(client_secret);
  return { client_id, client_secret, project_id: project_id || null };
}

export function lerToken(raiz) {
  const arq = caminhos(raiz).token;
  if (!existsSync(arq)) falhar('sem_token', 'Canal sem autorização: _antares/conexao/token.json não existe. Rode /antares-config.');
  const t = JSON.parse(readFileSync(arq, 'utf8'));
  registrarSegredo(t.refresh_token);
  registrarSegredo(t.access_token);
  return t;
}

export function gravarToken(raiz, token) {
  const arq = caminhos(raiz).token;
  gravarJson(arq, token);
  try { chmodSync(arq, 0o600); } catch { /* Windows ignora o modo POSIX */ }
  registrarSegredo(token.refresh_token);
  registrarSegredo(token.access_token);
}

async function postForm(url, campos) {
  let resp;
  try {
    resp = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(campos), signal: AbortSignal.timeout(30000) });
  } catch (e) {
    falhar('rede', `Falha de rede ao falar com o Google (${e.cause?.code || e.name}).`);
  }
  const corpo = await resp.json().catch(() => ({}));
  return { status: resp.status, corpo };
}

export async function trocarCodigo(raiz, { code, verifier, redirectUri }) {
  const cred = lerCredencial(raiz);
  const { status, corpo } = await postForm(urls().token, {
    code, client_id: cred.client_id, client_secret: cred.client_secret, redirect_uri: redirectUri, grant_type: 'authorization_code', code_verifier: verifier,
  });
  if (status !== 200 || !corpo.access_token) falhar(corpo.error === 'invalid_grant' ? 'invalid_grant' : 'oauth_falhou', `O Google recusou a troca do código (${corpo.error || status}).`);
  if (!corpo.refresh_token) falhar('sem_refresh_token', 'O Google não devolveu refresh token. Revogue o acesso em myaccount.google.com/permissions e autorize de novo.');
  const token = { refresh_token: corpo.refresh_token, access_token: corpo.access_token, expiry_date: Date.now() + (corpo.expires_in || 3600) * 1000, scope: corpo.scope || ESCOPOS.join(' '), token_type: corpo.token_type || 'Bearer' };
  gravarToken(raiz, token);
  return token;
}

export async function renovar(raiz) {
  const cred = lerCredencial(raiz);
  const token = lerToken(raiz);
  const { status, corpo } = await postForm(urls().token, {
    refresh_token: token.refresh_token, client_id: cred.client_id, client_secret: cred.client_secret, grant_type: 'refresh_token',
  });
  if (corpo.error === 'invalid_grant') falhar('invalid_grant', 'O refresh token foi revogado ou expirou (app OAuth em modo Teste expira em 7 dias). Reautorize com /antares-config.');
  if (status !== 200 || !corpo.access_token) falhar('oauth_falhou', `O Google recusou a renovação do token (${corpo.error || status}).`);
  const novo = { ...token, access_token: corpo.access_token, expiry_date: Date.now() + (corpo.expires_in || 3600) * 1000 };
  gravarToken(raiz, novo);
  return novo.access_token;
}

export async function accessToken(raiz, { forcar = false } = {}) {
  const t = lerToken(raiz);
  if (!forcar && t.access_token && t.expiry_date && t.expiry_date - 60000 > Date.now()) return t.access_token;
  return renovar(raiz);
}

// Converte uma resposta de erro do Google num ErroAntares com código estável.
export async function erroDaResposta(resp, contexto) {
  const corpo = await resp.json().catch(() => ({}));
  const err = corpo.error || {};
  const razoes = (err.errors || []).map(e => e.reason).concat((err.details || []).map(d => d.reason));
  const msg = typeof err === 'string' ? err : err.message || `HTTP ${resp.status}`;
  if (razoes.includes('accessNotConfigured') || razoes.includes('SERVICE_DISABLED')) return new ErroAntares('api_desativada', `A API não está ativada no projeto do Google Cloud (${contexto}). Ative a YouTube Data API v3 e a YouTube Analytics API no console.`);
  if (razoes.includes('quotaExceeded') || razoes.includes('dailyLimitExceeded') || razoes.includes('uploadLimitExceeded')) return new ErroAntares('cota_excedida', `Cota diária do YouTube esgotada (${contexto}). A cota reinicia à meia-noite do horário do Pacífico.`);
  if (resp.status === 401) return new ErroAntares('nao_autorizado', `O YouTube recusou a credencial (${contexto}). Rode /antares-config.`);
  return new ErroAntares('api_erro', `Erro da API do YouTube em ${contexto}: ${msg}`, { status: resp.status, razoes });
}

// Chamada autenticada. Em 401 renova o token uma vez e repete.
export async function chamar(raiz, url, { metodo = 'GET', corpo, headers = {}, contexto = url.split('?')[0], esperar = [200] } = {}) {
  for (let tentativa = 0; tentativa < 2; tentativa++) {
    const token = await accessToken(raiz, { forcar: tentativa > 0 });
    let resp;
    try {
      resp = await fetch(url, { method: metodo, headers: { Authorization: `Bearer ${token}`, ...headers }, body: corpo, signal: AbortSignal.timeout(60000), duplex: corpo ? 'half' : undefined });
    } catch (e) {
      falhar('rede', `Falha de rede ao chamar ${contexto} (${e.cause?.code || e.name}).`);
    }
    if (resp.status === 401 && tentativa === 0) continue;
    if (!esperar.includes(resp.status)) throw await erroDaResposta(resp, contexto);
    return resp;
  }
}

export async function canalAutorizado(raiz) {
  const resp = await chamar(raiz, `${urls().api}/channels?part=snippet&mine=true`, { contexto: 'channels.list' });
  const j = await resp.json();
  const item = (j.items || [])[0];
  if (!item) falhar('sem_canal', 'A conta autorizada não tem canal do YouTube. Autorize com a conta (ou conta de marca) do canal.');
  return { canal_id: item.id, canal_nome: item.snippet && item.snippet.title };
}

// Nunca lança: devolve {ok:true,...} ou {ok:false, motivo, mensagem}.
export async function testarConexao(raiz) {
  try {
    lerCredencial(raiz);
    lerToken(raiz);
    await accessToken(raiz, { forcar: true });
    const c = await canalAutorizado(raiz);
    return { ok: true, ...c };
  } catch (e) {
    return { ok: false, motivo: e.codigo || 'erro_inesperado', mensagem: e.message };
  }
}
