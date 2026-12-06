// Carrega adaptadores por tipo e nome: .antares/adapters/<tipo>/<nome>.mjs (RF-14 das pre-specs).
import { existsSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { falhar } from './erros.mjs';

const DIR = join(dirname(fileURLToPath(import.meta.url)), '..', 'adapters');

export function disponiveis(tipo) {
  const d = join(DIR, tipo);
  return existsSync(d) ? readdirSync(d).filter(f => f.endsWith('.mjs')).map(f => f.replace(/\.mjs$/, '')).sort() : [];
}

export async function carregarAdaptador(tipo, nome) {
  if (!nome) falhar('adaptador_nao_configurado', `Nenhum provedor de ${tipo} configurado no canal.yaml.`);
  const arq = join(DIR, tipo, `${nome}.mjs`);
  if (!/^[a-z0-9-]+$/.test(nome) || !existsSync(arq)) {
    falhar('adaptador_inexistente', `Provedor de ${tipo} "${nome}" não existe. Disponíveis: ${disponiveis(tipo).join(', ') || 'nenhum'}.`);
  }
  return import(pathToFileURL(arq).href);
}
