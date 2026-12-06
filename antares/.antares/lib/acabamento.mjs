// Acabamento externo do render (EDITEX): registro da versão acabada por formato,
// loudness local e trava de políticas antes da publicação.
import { existsSync, mkdirSync, renameSync, copyFileSync, statSync, rmSync, readFileSync, writeFileSync } from 'node:fs';
import { join, dirname, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
import { caminhos } from './canal.mjs';
import { ffmpeg, info, ARGS_AUDIO } from './midia.mjs';
import { registrarCreditos } from './creditos.mjs';
import { falhar } from './erros.mjs';

export const TOLERANCIA_SEG = 0.5;
const VEREDITOS = ['liberado', 'ajustar', 'bloqueado'];

const arqRegistro = pasta => join(pasta, 'render', 'acabamento.json');
const arqPoliticas = pasta => join(pasta, 'midia', 'politicas.json');

function lerJson(arq, padrao) {
  if (!existsSync(arq)) return padrao;
  try { return JSON.parse(readFileSync(arq, 'utf8')); } catch { falhar('json_invalido', `${arq} não é um JSON válido.`); }
}

function gravarJson(arq, valor) {
  mkdirSync(dirname(arq), { recursive: true });
  writeFileSync(arq, JSON.stringify(valor, null, 2) + '\n', 'utf8');
}

export function lerRegistro(pasta) {
  return lerJson(arqRegistro(pasta), {});
}

// Parecer registrado para o arquivo atual (o tamanho muda se o vídeo for refeito).
function temParecer(pasta, politicas, formato) {
  const r = politicas && politicas.formatos && politicas.formatos[formato];
  const video = join(pasta, 'render', `${formato}.mp4`);
  return !!r && existsSync(video) && statSync(video).size === r.tamanho_bytes;
}

// Formatos que ainda esperam a versão acabada (e o parecer, quando checa-politicas está nos passos).
// Vazio quando o canal não tem acabamento.
export function formatosPendentes(raiz, id, canal) {
  const ac = canal.producao.acabamento;
  if (!ac) return [];
  const pasta = caminhos(raiz).item(id);
  const reg = lerRegistro(pasta);
  const exigeParecer = ac.passos.includes('checa-politicas');
  const politicas = exigeParecer ? lerJson(arqPoliticas(pasta), null) : null;
  return canal.producao.formatos.filter(f => !reg[f] || (exigeParecer && !temParecer(pasta, politicas, f)));
}

export function exigirAcabamento(raiz, id, canal) {
  const pendentes = formatosPendentes(raiz, id, canal);
  if (pendentes.length) falhar('acabamento_pendente', `Item ${id} ainda não tem a versão acabada (ou o parecer de políticas) de ${pendentes.join(', ')}. Rode /antares-acabamento.`, { formatos: pendentes });
}

// A produção chama antes de renderizar de novo: acabamento e parecer de políticas antigos deixam de valer.
export function limparAcabamento(pasta) {
  rmSync(join(pasta, 'render', 'base'), { recursive: true, force: true });
  rmSync(arqRegistro(pasta), { force: true });
  rmSync(arqPoliticas(pasta), { force: true });
}

// Valida a versão acabada contra o render base e só então troca os arquivos.
export function registrar(raiz, id, canal, { formato, arquivo, musica = null, licencaMusica = null, agente, agora = new Date() }) {
  if (!agente) falhar('agente_obrigatorio', 'Informe --agente.');
  if (!canal.producao.formatos.includes(formato)) falhar('formato_invalido', `Formato "${formato}" não está em producao.formatos (${canal.producao.formatos.join(', ')}).`);
  const acabado = arquivo ? resolve(arquivo) : null;
  if (!acabado || !existsSync(acabado)) falhar('arquivo_inexistente', `Arquivo acabado não encontrado: ${arquivo || '(vazio)'}.`);
  const pasta = caminhos(raiz).item(id);
  const atual = join(pasta, 'render', `${formato}.mp4`);
  const base = join(pasta, 'render', 'base', `${formato}.mp4`);
  const temBase = existsSync(base);
  if (!temBase && !existsSync(atual)) falhar('sem_render', `Item ${id} não tem render/${formato}.mp4. Rode /antares-producao.`);
  if (acabado === resolve(temBase ? base : atual)) falhar('arquivo_e_o_base', 'O arquivo informado é o próprio render base, não a versão acabada.');
  const ref = info(temBase ? base : atual);
  const novo = info(acabado);
  const detalhes = { base: { duracao: ref.duracao, largura: ref.largura, altura: ref.altura }, acabado: { duracao: novo.duracao, largura: novo.largura, altura: novo.altura, audio: novo.temAudio } };
  if (Math.abs(novo.duracao - ref.duracao) > TOLERANCIA_SEG) falhar('duracao_fora_da_tolerancia', `O acabado tem ${novo.duracao.toFixed(2)}s e o render base ${ref.duracao.toFixed(2)}s (tolerância de ${TOLERANCIA_SEG}s). Nada foi trocado.`, detalhes);
  if (novo.largura !== ref.largura || novo.altura !== ref.altura) falhar('resolucao_diferente', `O acabado tem ${novo.largura}x${novo.altura} e o render base ${ref.largura}x${ref.altura}. Nada foi trocado.`, detalhes);
  if (!novo.temAudio) falhar('sem_audio', 'O acabado não tem trilha de áudio. Nada foi trocado.', detalhes);
  if (!temBase) {
    mkdirSync(dirname(base), { recursive: true });
    renameSync(atual, base);
  }
  copyFileSync(acabado, atual);
  const provedor = canal.producao.acabamento ? canal.producao.acabamento.provedor : null;
  const reg = lerRegistro(pasta);
  reg[formato] = { arquivo: `render/${formato}.mp4`, base: `render/base/${formato}.mp4`, duracao: Math.round(novo.duracao * 100) / 100, provedor, musica, agente, em: agora.toISOString() };
  gravarJson(arqRegistro(pasta), reg);
  if (musica) registrarCreditos(pasta, [{ arquivo: musica, tipo: 'musica', titular: null, origem: provedor ? `${provedor}: ${musica}` : musica, licenca: licencaMusica || 'informada pelo canal' }]);
  return reg[formato];
}

// Normaliza a loudness do mix em duas passagens (loudnorm), com a imagem copiada.
export function normalizarLoudness(entrada, saida, { lufs = -14, tp = -1.5 } = {}) {
  if (!existsSync(entrada)) falhar('arquivo_inexistente', `Arquivo não encontrado: ${entrada}.`);
  const filtro = `loudnorm=I=${lufs}:TP=${tp}:LRA=11`;
  const r = spawnSync(process.env.ANTARES_FFMPEG || 'ffmpeg', ['-hide_banner', '-nostats', '-i', entrada, '-af', `${filtro}:print_format=json`, '-vn', '-f', 'null', '-'], { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  if (r.error && r.error.code === 'ENOENT') falhar('ffmpeg_ausente', 'ffmpeg não encontrado no PATH. Rode: node .antares/scripts/doctor.mjs');
  const m = (r.stderr || '').match(/\{[^{}]*"input_i"[^{}]*\}/);
  if (r.status !== 0 || !m) falhar('loudness_falhou', 'Não consegui medir a loudness do arquivo.');
  const j = JSON.parse(m[0]);
  const medido = `measured_I=${j.input_i}:measured_TP=${j.input_tp}:measured_LRA=${j.input_lra}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true`;
  mkdirSync(dirname(resolve(saida)), { recursive: true });
  ffmpeg(['-i', entrada, '-af', `${filtro}:${medido}`, '-map', '0:v', '-map', '0:a', '-c:v', 'copy', ...ARGS_AUDIO, '-movflags', '+faststart', saida]);
  return { arquivo: resolve(saida), antes_lufs: Number(j.input_i), alvo_lufs: lufs };
}

// Converte o <video>.politicas.json do checa-politicas para midia/politicas.json do item.
// Achado de risco médio ou alto é bloqueante (é o que tira o veredito de "liberado").
export function registrarPoliticas(raiz, id, canal, { formato, arquivo }) {
  if (!canal.producao.formatos.includes(formato)) falhar('formato_invalido', `Formato "${formato}" não está em producao.formatos.`);
  const pasta = caminhos(raiz).item(id);
  const video = join(pasta, 'render', `${formato}.mp4`);
  if (!existsSync(video)) falhar('sem_render', `Item ${id} não tem render/${formato}.mp4.`);
  if (!arquivo || !existsSync(arquivo)) falhar('arquivo_inexistente', `Parecer não encontrado: ${arquivo || '(vazio)'}.`);
  const d = lerJson(arquivo, null);
  if (!d || !VEREDITOS.includes(d.veredito)) falhar('politicas_invalido', `O parecer precisa de veredito (${VEREDITOS.join(', ')}).`);
  const tamanho = statSync(video).size;
  if (typeof d.tamanho_bytes === 'number' && d.tamanho_bytes !== tamanho) {
    falhar('politicas_de_outro_arquivo', `O parecer avaliou um arquivo de ${d.tamanho_bytes} bytes, mas render/${formato}.mp4 tem ${tamanho}. Rode o checa-politicas no vídeo acabado.`);
  }
  const p = lerJson(arqPoliticas(pasta), { aprovado: false, achados: [], formatos: {} });
  p.formatos = p.formatos || {};
  p.formatos[formato] = { veredito: d.veredito, tamanho_bytes: tamanho, avaliado_em: d.avaliado_em || null };
  p.achados = [...(p.achados || []).filter(a => a.formato !== formato),
    ...(d.achados || []).map(a => ({ ...a, formato, bloqueante: ['alto', 'medio'].includes(a.risco) }))];
  p.aprovado = canal.producao.formatos.every(f => p.formatos[f] && p.formatos[f].veredito === 'liberado') && !p.achados.some(a => a.bloqueante);
  gravarJson(arqPoliticas(pasta), p);
  return p;
}

// Trava de publicação: só vale quando o acabamento do canal inclui checa-politicas.
// Parecer ausente ou de um arquivo que mudou depois conta como pendente.
export function politicaDoItem(raiz, id, canal) {
  const ac = canal.producao.acabamento;
  if (!ac || !ac.passos.includes('checa-politicas')) return { bloqueado: false };
  const pasta = caminhos(raiz).item(id);
  const p = lerJson(arqPoliticas(pasta), null);
  const pendentes = canal.producao.formatos.filter(f => !temParecer(pasta, p, f));
  if (pendentes.length) return { bloqueado: true, motivo: 'politicas_pendente', formatos: pendentes };
  if (!p.aprovado || (p.achados || []).some(a => a.bloqueante)) return { bloqueado: true, motivo: 'politica_reprovada', achados: (p.achados || []).filter(a => a.bloqueante) };
  return { bloqueado: false };
}
