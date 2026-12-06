// Créditos de todo material de terceiros usado num item (midia/creditos.yaml).
import { join } from 'node:path';
import { lerYaml, gravarYaml } from './yaml-io.mjs';

export function caminhoCreditos(pastaItem) {
  return join(pastaItem, 'midia', 'creditos.yaml');
}

export function lerCreditos(pastaItem) {
  const c = lerYaml(caminhoCreditos(pastaItem), { creditos: [] });
  c.creditos = c.creditos || [];
  return c;
}

// Insere ou substitui pela chave (fonte_ref ou arquivo).
export function registrarCreditos(pastaItem, novos) {
  const c = lerCreditos(pastaItem);
  for (const n of novos) {
    const chave = x => x.fonte_ref || x.arquivo;
    const i = c.creditos.findIndex(x => chave(x) === chave(n));
    if (i >= 0) c.creditos[i] = n; else c.creditos.push(n);
  }
  gravarYaml(caminhoCreditos(pastaItem), c);
  return c;
}
