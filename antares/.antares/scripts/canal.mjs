#!/usr/bin/env node
// Grava campos do bloco youtube do canal.yaml sem tocar no resto.
//   canal.mjs definir youtube.auditado true|false
//   canal.mjs definir youtube.projeto_gcp <id>
//   canal.mjs definir youtube.cota_diaria <n> | youtube.cota_uploads_dia <n>
//   canal.mjs estado        (existe? válido? erros do schema)
//   canal.mjs aplicar <rascunho.yaml> [--simular]
//       valida o rascunho do Estrategista, preserva o que o Configurador gravou
//       (canal.youtube_channel_id e bloco youtube), lista as mudanças e grava.
import { unlinkSync } from 'node:fs';
import { resolve } from 'node:path';
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { caminhos, estadoCanal } from '../lib/canal.mjs';
import { lerYaml, gravarYaml } from '../lib/yaml-io.mjs';
import { validarComo, formatarErros } from '../lib/schema.mjs';
import { falhar } from '../lib/erros.mjs';

function achatar(obj, prefixo = '', r = {}) {
  for (const [k, v] of Object.entries(obj || {})) {
    const c = prefixo ? `${prefixo}.${k}` : k;
    if (v && typeof v === 'object' && !Array.isArray(v)) achatar(v, c, r);
    else r[c] = v;
  }
  return r;
}

function aplicar(raiz, arquivo, simular) {
  const rascunho = lerYaml(resolve(raiz, arquivo));
  const arq = caminhos(raiz).canal;
  const atual = lerYaml(arq, null) || {};
  const novo = { ...rascunho, versao_schema: 1 };
  novo.canal = { ...(rascunho.canal || {}) };
  if (atual.canal && atual.canal.youtube_channel_id) novo.canal.youtube_channel_id = atual.canal.youtube_channel_id;
  novo.youtube = { auditado: false, cota_diaria: 10000, ...(rascunho.youtube || {}), ...(atual.youtube || {}) };
  const erros = validarComo('canal', novo);
  if (erros.length) falhar('canal_invalido', 'O rascunho não passa no schema do canal; nada foi gravado.', formatarErros(erros));
  const a = achatar(atual), n = achatar(novo);
  const mudancas = [...new Set([...Object.keys(a), ...Object.keys(n)])].sort()
    .filter(k => JSON.stringify(a[k]) !== JSON.stringify(n[k]))
    .map(k => ({ campo: k, de: a[k] === undefined ? null : a[k], para: n[k] === undefined ? null : n[k] }));
  if (!simular) {
    gravarYaml(arq, novo);
    if (resolve(raiz, arquivo) !== arq) try { unlinkSync(resolve(raiz, arquivo)); } catch { /* rascunho já removido */ }
  }
  return { ok: true, gravado: !simular, mudancas };
}

const CAMPOS = {
  'youtube.auditado': v => { if (v !== 'true' && v !== 'false') falhar('valor_invalido', 'Use true ou false.'); return v === 'true'; },
  'youtube.projeto_gcp': v => String(v),
  'youtube.cota_diaria': v => { const n = Number(v); if (!Number.isInteger(n) || n < 1) falhar('valor_invalido', 'Use um inteiro positivo.'); return n; },
  'youtube.cota_uploads_dia': v => { const n = Number(v); if (!Number.isInteger(n) || n < 1) falhar('valor_invalido', 'Use um inteiro positivo.'); return n; },
};

executar(({ pos, flags }) => {
  const raiz = raizDoCanal(flags);
  const [cmd, campo, valor] = pos;
  if (cmd === 'estado') return { ok: true, ...estadoCanal(raiz) };
  if (cmd === 'aplicar') {
    if (!campo) falhar('uso', 'Uso: canal.mjs aplicar <rascunho.yaml> [--simular]');
    return aplicar(raiz, campo, !!flags.simular);
  }
  if (cmd !== 'definir') falhar('uso', 'Comandos: definir <campo> <valor>, aplicar <rascunho>, estado');
  if (!CAMPOS[campo]) falhar('campo_nao_permitido', `Campo não permitido: ${campo}. Permitidos: ${Object.keys(CAMPOS).join(', ')}.`);
  if (valor === undefined) falhar('uso', 'Informe o valor.');
  const arq = caminhos(raiz).canal;
  const canal = lerYaml(arq, null) || { versao_schema: 1, canal: { nome: 'Canal' } };
  canal.youtube = { auditado: false, cota_diaria: 10000, ...(canal.youtube || {}) };
  canal.youtube[campo.split('.')[1]] = CAMPOS[campo](valor);
  gravarYaml(arq, canal);
  return { ok: true, campo, valor: canal.youtube[campo.split('.')[1]] };
});
