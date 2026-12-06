// Diagnóstico da pasta do canal: dependências, Mira, conexão e MCPs.
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { homedir } from 'node:os';
import { spawnSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';

function roda(cmd, args) {
  try {
    const r = spawnSync(cmd, args, { encoding: 'utf8', timeout: 15000, shell: false });
    return r.status === 0 ? (r.stdout || r.stderr || '').split('\n')[0].trim() : null;
  } catch {
    return null;
  }
}

function acharChrome() {
  if (process.env.MIRA_CHROME) return existsSync(process.env.MIRA_CHROME) ? process.env.MIRA_CHROME : null;
  const la = (process.env.LOCALAPPDATA || '').replace(/\\/g, '/');
  return ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
    la ? `${la}/Google/Chrome/Application/chrome.exe` : null, 'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
    '/usr/bin/google-chrome', '/usr/bin/chromium-browser', '/usr/bin/chromium', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']
    .filter(Boolean).find(p => existsSync(p)) || null;
}

function lerTexto(arq) {
  try { return readFileSync(arq, 'utf8'); } catch { return ''; }
}

async function lerCanalSeguro(raiz) {
  try {
    const { lerYaml } = await import(pathToFileURL(join(raiz, '.antares', 'lib', 'yaml-io.mjs')).href);
    return lerYaml(join(raiz, '_antares', 'canal.yaml'), null);
  } catch {
    return null;
  }
}

export async function diagnosticar(raiz, { online = false } = {}) {
  const itens = [];
  const add = (item, ok, detalhe, correcao, obrigatorio = true) => itens.push({ item, ok, detalhe, correcao: ok ? null : correcao, obrigatorio });

  const maior = Number(process.versions.node.split('.')[0]);
  add('node', maior >= 18, `v${process.versions.node}`, 'Instale o Node 18 ou mais novo: https://nodejs.org');

  const ffmpeg = roda(process.env.ANTARES_FFMPEG || 'ffmpeg', ['-version']);
  add('ffmpeg', !!ffmpeg, ffmpeg || 'faltando', 'Instale o ffmpeg e deixe no PATH (Windows: winget install Gyan.FFmpeg; macOS: brew install ffmpeg; Linux: apt install ffmpeg)');
  const ffprobe = roda(process.env.ANTARES_FFPROBE || 'ffprobe', ['-version']);
  add('ffprobe', !!ffprobe, ffprobe || 'faltando', 'O ffprobe vem junto com o ffmpeg; confira o PATH');

  const runtimeOk = existsSync(join(raiz, '.antares', 'node_modules', 'yaml', 'package.json'));
  add('runtime .antares', runtimeOk, runtimeOk ? 'ok' : 'faltando', 'Rode: npx antares-agents update');

  const canal = await lerCanalSeguro(raiz);
  const motor = canal && canal.producao && canal.producao.motor_video;
  const precisaMira = !canal || motor === 'mira' || motor === 'hibrido';
  const mira = existsSync(join(raiz, '.mira', 'state.json'));
  const miraVideo = existsSync(join(raiz, '.claude', 'skills', 'mira-history', 'scripts', 'video.mjs'));
  add('mira', mira && miraVideo, mira ? (miraVideo ? 'instalado' : 'instalado sem o skill mira-history') : 'faltando',
    'Rode: npx mira-animator install (na pasta do canal)', precisaMira && !!canal);
  if (mira && miraVideo) {
    // O render do mira-history usa puppeteer (dependência de desenvolvimento do Mira, não vem na instalação) e o Chrome da máquina.
    const pup = ['puppeteer', 'puppeteer-core'].find(m => { try { createRequire(join(raiz, 'x.js')).resolve(m); return true; } catch { return false; } });
    add('puppeteer (render do Mira)', !!pup, pup || 'faltando', 'Rode na pasta do canal: npm install puppeteer-core (usa o Chrome instalado)', precisaMira && !!canal);
    const chrome = acharChrome();
    add('Chrome (render do Mira)', !!chrome, chrome || 'faltando', 'Instale o Google Chrome ou defina MIRA_CHROME com o caminho do navegador', precisaMira && !!canal);
  }

  const provedorVoz = canal && canal.producao && canal.producao.adaptadores && canal.producao.adaptadores.voz ? canal.producao.adaptadores.voz.provedor : 'edge-tts';
  if (provedorVoz === 'edge-tts') {
    const edge = roda('edge-tts', ['--version']) || roda('python', ['-m', 'edge_tts', '--version']) || roda('python3', ['-m', 'edge_tts', '--version']);
    add('edge-tts (voz)', !!edge, edge || 'faltando', 'Instale com: pip install edge-tts', !!canal);
  }

  const temToken = existsSync(join(raiz, '_antares', 'conexao', 'token.json'));
  let detalheConexao = temToken ? 'token.json presente' : 'sem token';
  let conexaoOk = temToken;
  if (temToken && online) {
    try {
      const { testarConexao } = await import(pathToFileURL(join(raiz, '.antares', 'lib', 'google.mjs')).href);
      const r = await testarConexao(raiz);
      conexaoOk = r.ok;
      detalheConexao = r.ok ? `canal ${r.canal_nome} (${r.canal_id})` : `falha: ${r.motivo}`;
    } catch (e) {
      conexaoOk = false;
      detalheConexao = `falha: ${e.codigo || 'teste indisponível'}`;
    }
  }
  add('conexão YouTube', conexaoOk, detalheConexao, 'Rode /antares-config no Claude Code', false);

  const gitignore = lerTexto(join(raiz, '.gitignore'));
  add('.gitignore protege credenciais', gitignore.includes('_antares/conexao/'), gitignore.includes('_antares/conexao/') ? 'ok' : 'bloco ausente', 'Rode: npx antares-agents update');

  const configs = [lerTexto(join(raiz, '.mcp.json')), lerTexto(join(homedir(), '.claude.json'))].join('\n').toLowerCase();
  for (const mcp of ['vidiq', 'ubersuggest']) {
    const achou = configs.includes(mcp);
    add(`MCP ${mcp}`, achou, achou ? 'configurado' : 'não encontrado nas configs locais (pode estar como conector do claude.ai; confira com /mcp)',
      `Conecte o MCP ${mcp} no Claude Code (/mcp) ou nos conectores do claude.ai`, false);
  }

  // Nimo e EDITEX só existem por MCP: os scripts param e esperam o agente gerar o arquivo.
  const prod = (canal && canal.producao) || {};
  if (prod.uso_nimo && prod.uso_nimo !== 'nenhum') {
    const achou = configs.includes('"nimo"') || configs.includes('"editex"');
    add('MCP nimo (cenas clipe)', achou, achou ? 'configurado; precisa estar ativo na sessão do agente' : 'não encontrado nas configs locais',
      'Conecte o MCP nimo (ou o editex, que pede ao Nimo pela skill pede-animacao) no Claude Code (/mcp). Sem ele a produção fica parada em clipe_sem_arquivo.', false);
  }
  if (prod.acabamento) {
    const achou = configs.includes('"editex"');
    add('MCP editex (acabamento)', achou, achou ? 'configurado; precisa estar ativo na sessão do agente' : 'não encontrado nas configs locais',
      'Conecte o MCP editex no Claude Code (/mcp). Sem ele o item fica parado em produzido com acabamento_pendente.', false);
  }
  return itens;
}

export function formatarRelatorio(itens) {
  const linhas = ['Antares doctor', ''];
  for (const i of itens) {
    const marca = i.ok ? 'ok' : i.obrigatorio ? 'FALTANDO' : 'atenção';
    linhas.push(`  [${marca}] ${i.item}: ${i.detalhe}`);
    if (!i.ok) linhas.push(`        como resolver: ${i.correcao}`);
  }
  const faltas = itens.filter(i => i.obrigatorio && !i.ok).length;
  linhas.push('', faltas ? `${faltas} item(ns) obrigatório(s) faltando.` : 'Tudo o que é obrigatório está ok.');
  return linhas.join('\n');
}
