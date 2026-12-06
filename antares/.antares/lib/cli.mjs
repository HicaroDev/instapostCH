// Utilitários dos scripts de linha de comando do runtime.
// Contrato: stdout recebe UMA linha JSON; mensagens humanas vão para o stderr.
import { resolve } from 'node:path';
import { redigir } from './segredos.mjs';

export function parseArgs(argv = process.argv.slice(2)) {
  const pos = [];
  const flags = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const [nome, valorIgual] = a.slice(2).split(/=(.*)/s);
      if (valorIgual !== undefined) flags[nome] = valorIgual;
      else if (i + 1 < argv.length && !argv[i + 1].startsWith('--')) flags[nome] = argv[++i];
      else flags[nome] = true;
    } else pos.push(a);
  }
  return { pos, flags };
}

export function raizDoCanal(flags = {}) {
  return resolve(flags.raiz || process.env.ANTARES_RAIZ || process.cwd());
}

let redator = redigir;
export function definirRedator(fn) { redator = fn; }

export function imprimir(obj) {
  process.stdout.write(redator(JSON.stringify(obj)) + '\n');
}

export function aviso(texto) {
  process.stderr.write(redator(String(texto)) + '\n');
}

export function sairComErro(err) {
  const saida = { ok: false, erro: err.codigo || 'erro_inesperado', mensagem: err.message };
  if (err.detalhes !== undefined) saida.detalhes = err.detalhes;
  imprimir(saida);
  process.exitCode = 1;
}

// Executa o corpo do script e padroniza a saída de erro.
export async function executar(corpo) {
  try {
    const r = await corpo(parseArgs());
    if (r !== undefined) imprimir(r);
  } catch (err) {
    sairComErro(err);
  }
}
