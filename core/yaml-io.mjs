// Leitura e gravação de YAML/JSON do canal. Toda gravação é atômica:
// escreve num .tmp no mesmo diretório e troca com rename.
import { readFileSync, writeFileSync, renameSync, existsSync, mkdirSync } from 'node:fs';
import { dirname } from 'node:path';
import YAML from 'yaml';

export class ErroYaml extends Error {
  constructor(arquivo, causa) {
    const pos = causa.linePos && causa.linePos[0] ? ` (linha ${causa.linePos[0].line}, coluna ${causa.linePos[0].col})` : '';
    super(`YAML inválido em ${arquivo}${pos}: ${causa.message.split('\n')[0]}`);
    this.codigo = 'yaml_invalido';
    this.arquivo = arquivo;
  }
}

export function lerYaml(arquivo, padrao) {
  if (!existsSync(arquivo)) {
    if (padrao !== undefined) return padrao;
    const e = new Error(`Arquivo não encontrado: ${arquivo}`);
    e.codigo = 'arquivo_ausente';
    throw e;
  }
  const texto = readFileSync(arquivo, 'utf8');
  const doc = YAML.parseDocument(texto, { prettyErrors: true });
  if (doc.errors.length) throw new ErroYaml(arquivo, doc.errors[0]);
  const valor = doc.toJS();
  return valor === null || valor === undefined ? (padrao !== undefined ? padrao : {}) : valor;
}

export function gravarAtomico(arquivo, conteudo) {
  mkdirSync(dirname(arquivo), { recursive: true });
  const tmp = `${arquivo}.${process.pid}.tmp`;
  writeFileSync(tmp, conteudo, 'utf8');
  renameSync(tmp, arquivo);
}

export function gravarYaml(arquivo, valor) {
  gravarAtomico(arquivo, YAML.stringify(valor, { lineWidth: 0 }));
}

export function lerJson(arquivo, padrao) {
  if (!existsSync(arquivo)) {
    if (padrao !== undefined) return padrao;
    const e = new Error(`Arquivo não encontrado: ${arquivo}`);
    e.codigo = 'arquivo_ausente';
    throw e;
  }
  return JSON.parse(readFileSync(arquivo, 'utf8'));
}

export function gravarJson(arquivo, valor) {
  gravarAtomico(arquivo, JSON.stringify(valor, null, 2) + '\n');
}

export function lerArquivoDados(arquivo) {
  return arquivo.endsWith('.json') ? lerJson(arquivo) : lerYaml(arquivo);
}
