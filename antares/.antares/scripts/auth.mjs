#!/usr/bin/env node
// Autorização OAuth de app desktop (loopback + PKCE) com a conta do canal.
//   node .antares/scripts/auth.mjs [--sem-navegador] [--porta N] [--timeout segundos]
// Grava _antares/conexao/token.json e o id do canal em _antares/canal.yaml.
import { createServer } from 'node:http';
import { randomBytes, createHash } from 'node:crypto';
import { spawn } from 'node:child_process';
import { executar, raizDoCanal, aviso } from '../lib/cli.mjs';
import { lerCredencial, trocarCodigo, canalAutorizado, urls, ESCOPOS } from '../lib/google.mjs';
import { caminhos } from '../lib/canal.mjs';
import { lerYaml, gravarYaml } from '../lib/yaml-io.mjs';
import { ErroAntares } from '../lib/erros.mjs';

const b64url = buf => buf.toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');

function abrirNavegador(url) {
  const [cmd, args] = process.platform === 'win32' ? ['rundll32', ['url.dll,FileProtocolHandler', url]]
    : process.platform === 'darwin' ? ['open', [url]] : ['xdg-open', [url]];
  try { spawn(cmd, args, { detached: true, stdio: 'ignore' }).unref(); } catch { /* o usuário abre à mão */ }
}

const PAGINA = (titulo, texto) => `<!doctype html><meta charset="utf-8"><title>${titulo}</title><body style="font-family:sans-serif;max-width:40em;margin:4em auto"><h1>${titulo}</h1><p>${texto}</p></body>`;

function atualizarCanal(raiz, canal, projeto) {
  const arq = caminhos(raiz).canal;
  const atual = lerYaml(arq, null) || { versao_schema: 1 };
  atual.versao_schema = atual.versao_schema || 1;
  atual.canal = { ...(atual.canal || {}), youtube_channel_id: canal.canal_id };
  if (!atual.canal.nome) atual.canal.nome = canal.canal_nome || 'Canal';
  atual.youtube = { auditado: false, cota_diaria: 10000, ...(atual.youtube || {}) };
  if (!atual.youtube.projeto_gcp && projeto) atual.youtube.projeto_gcp = projeto;
  gravarYaml(arq, atual);
}

executar(({ flags }) => new Promise((resolve, reject) => {
  const raiz = raizDoCanal(flags);
  const cred = lerCredencial(raiz);
  const verifier = b64url(randomBytes(32));
  const challenge = b64url(createHash('sha256').update(verifier).digest());
  const state = b64url(randomBytes(24));
  const timeoutSeg = Number(flags.timeout || 300);
  let redirectUri;
  let concluido = false;

  const servidor = createServer(async (req, res) => {
    const u = new URL(req.url, 'http://127.0.0.1');
    if (u.pathname !== '/callback') { res.writeHead(404); return res.end(); }
    if (u.searchParams.get('error')) {
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      res.end(PAGINA('Autorização cancelada', 'Você recusou o acesso. Volte ao Claude Code para tentar de novo.'));
      return terminar(new ErroAntares('consentimento_negado', 'A autorização foi recusada no navegador.'));
    }
    if (u.searchParams.get('state') !== state) {
      res.writeHead(400, { 'Content-Type': 'text/html; charset=utf-8' });
      return res.end(PAGINA('Retorno inválido', 'O parâmetro de segurança (state) não confere. Nada foi gravado.'));
    }
    try {
      await trocarCodigo(raiz, { code: u.searchParams.get('code'), verifier, redirectUri });
      const canal = await canalAutorizado(raiz);
      atualizarCanal(raiz, canal, cred.project_id);
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      res.end(PAGINA('Canal conectado', `Canal <b>${String(canal.canal_nome).replace(/</g, '&lt;')}</b> autorizado. Pode fechar esta aba e voltar ao Claude Code.`));
      terminar(null, { ok: true, canal_nome: canal.canal_nome, canal_id: canal.canal_id, token: 'gravado em _antares/conexao/token.json' });
    } catch (e) {
      res.writeHead(500, { 'Content-Type': 'text/html; charset=utf-8' });
      res.end(PAGINA('Falha na autorização', 'Volte ao Claude Code para ver o motivo.'));
      terminar(e);
    }
  });

  const timer = setTimeout(() => terminar(new ErroAntares('timeout', `Nenhuma autorização recebida em ${timeoutSeg} s.`)), timeoutSeg * 1000);

  function terminar(err, resultado) {
    if (concluido) return;
    concluido = true;
    clearTimeout(timer);
    servidor.close();
    servidor.closeAllConnections?.();
    if (err) reject(err); else resolve(resultado);
  }

  servidor.listen(Number(flags.porta || 0), '127.0.0.1', () => {
    redirectUri = `http://127.0.0.1:${servidor.address().port}/callback`;
    const url = new URL(urls().auth);
    Object.entries({
      client_id: cred.client_id, redirect_uri: redirectUri, response_type: 'code', scope: ESCOPOS.join(' '),
      access_type: 'offline', prompt: 'consent', state, code_challenge: challenge, code_challenge_method: 'S256',
    }).forEach(([k, v]) => url.searchParams.set(k, v));
    aviso(`Abra no navegador e autorize com a conta do canal:\n${url.href}`);
    aviso(`ANTARES_AUTH_URL ${url.href}`);
    if (!flags['sem-navegador']) abrirNavegador(url.href);
  });
}));
