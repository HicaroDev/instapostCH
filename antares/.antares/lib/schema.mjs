// Validador de JSON Schema (subconjunto) com mensagens em português.
// Suporta: type (string ou lista), required, properties, additionalProperties,
// enum, const, pattern, minLength, maxLength, minimum, maximum, items, minItems.
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const DIR_SCHEMAS = join(dirname(fileURLToPath(import.meta.url)), '..', 'schemas');

function tipoDe(v) {
  if (v === null) return 'null';
  if (Array.isArray(v)) return 'array';
  if (Number.isInteger(v)) return 'integer';
  return typeof v;
}

function casaTipo(v, tipo) {
  const t = tipoDe(v);
  if (tipo === 'number') return t === 'number' || t === 'integer';
  return t === tipo;
}

const NOMES = { string: 'texto', number: 'número', integer: 'inteiro', boolean: 'sim/não (true/false)', object: 'objeto', array: 'lista', null: 'nulo' };

export function validar(valor, schema, caminho = '') {
  const erros = [];
  const onde = caminho || '(raiz)';
  if (schema.type) {
    const tipos = Array.isArray(schema.type) ? schema.type : [schema.type];
    if (!tipos.some(t => casaTipo(valor, t))) {
      erros.push({ caminho: onde, motivo: `esperado ${tipos.map(t => NOMES[t] || t).join(' ou ')}, recebido ${NOMES[tipoDe(valor)] || tipoDe(valor)}` });
      return erros;
    }
  }
  if (schema.const !== undefined && valor !== schema.const) erros.push({ caminho: onde, motivo: `deve ser ${JSON.stringify(schema.const)}` });
  if (schema.enum && !schema.enum.includes(valor)) erros.push({ caminho: onde, motivo: `valor ${JSON.stringify(valor)} fora das opções: ${schema.enum.map(v => JSON.stringify(v)).join(', ')}` });
  if (typeof valor === 'string') {
    if (schema.minLength !== undefined && valor.length < schema.minLength) erros.push({ caminho: onde, motivo: schema.minLength === 1 ? 'não pode ser vazio' : `mínimo de ${schema.minLength} caracteres` });
    if (schema.maxLength !== undefined && valor.length > schema.maxLength) erros.push({ caminho: onde, motivo: `máximo de ${schema.maxLength} caracteres` });
    if (schema.pattern && !new RegExp(schema.pattern).test(valor)) erros.push({ caminho: onde, motivo: schema.patternDescricao ? `formato inválido: ${schema.patternDescricao}` : `formato inválido (padrão ${schema.pattern})` });
  }
  if (typeof valor === 'number') {
    if (schema.minimum !== undefined && valor < schema.minimum) erros.push({ caminho: onde, motivo: `mínimo ${schema.minimum}` });
    if (schema.maximum !== undefined && valor > schema.maximum) erros.push({ caminho: onde, motivo: `máximo ${schema.maximum}` });
  }
  if (Array.isArray(valor)) {
    if (schema.minItems !== undefined && valor.length < schema.minItems) erros.push({ caminho: onde, motivo: `lista precisa de pelo menos ${schema.minItems} item(ns)` });
    if (schema.items) valor.forEach((v, i) => erros.push(...validar(v, schema.items, `${caminho}[${i}]`)));
  }
  if (tipoDe(valor) === 'object') {
    for (const req of schema.required || []) {
      if (valor[req] === undefined) erros.push({ caminho: caminho ? `${caminho}.${req}` : req, motivo: 'obrigatório' });
    }
    const props = schema.properties || {};
    for (const [k, v] of Object.entries(valor)) {
      const sub = caminho ? `${caminho}.${k}` : k;
      if (props[k]) erros.push(...validar(v, props[k], sub));
      else if (schema.additionalProperties === false) erros.push({ caminho: sub, motivo: 'campo desconhecido' });
      else if (typeof schema.additionalProperties === 'object') erros.push(...validar(v, schema.additionalProperties, sub));
    }
  }
  return erros;
}

export function carregarSchema(nome) {
  return JSON.parse(readFileSync(join(DIR_SCHEMAS, `${nome}.schema.json`), 'utf8'));
}

export function validarComo(nome, valor) {
  return validar(valor, carregarSchema(nome));
}

// Deduz o schema pelo nome do arquivo (canal.yaml -> canal).
export function schemaPorArquivo(arquivo) {
  const base = arquivo.replace(/\\/g, '/').split('/').pop().replace(/\.(ya?ml|json)$/, '');
  return ['canal', 'backlog', 'pacote', 'publicacao', 'fontes'].includes(base) ? base : null;
}

export function formatarErros(erros) {
  return erros.map(e => `${e.caminho}: ${e.motivo}`);
}
