// Agência ou banco de mídia licenciado, genérico: lê o catálogo local
// _antares/fontes-licenciadas.yaml mantido pelo usuário (itens com titular e licença do contrato).
import { existsSync, copyFileSync, mkdirSync } from 'node:fs';
import { join, isAbsolute, extname, dirname } from 'node:path';
import { lerYaml } from '../../lib/yaml-io.mjs';
import { normalizarKeyword } from '../../lib/backlog.mjs';

export const tipo = 'licenciada';

const palavras = t => normalizarKeyword(t).split(/[^a-z0-9]+/).filter(p => p.length > 2);

export async function buscar(necessidade, _idioma, _pais, { raiz }) {
  const cat = lerYaml(join(raiz, '_antares', 'fontes-licenciadas.yaml'), { itens: [] });
  const alvo = new Set(palavras(necessidade.descricao || necessidade));
  return (cat.itens || [])
    .map((it, i) => ({ it, i, pontos: palavras(`${it.titulo} ${(it.tags || []).join(' ')}`).filter(p => alvo.has(p)).length }))
    .filter(x => x.pontos > 0)
    .sort((a, b) => b.pontos - a.pontos)
    .map(({ it, i }) => ({
      id: `licenciada-${i + 1}`, necessidade: necessidade.id || necessidade, tipo: 'licenciada',
      titular: it.titular, url: it.url || 'https://catalogo.local/', licenca: it.licenca || null,
      arquivo_catalogo: it.arquivo || null, trecho: it.trecho || null, uso_editorial: it.titulo,
    }));
}

export async function obter(fonte, { pastaItem, raiz }) {
  if (!fonte.arquivo_catalogo) return { obtencao: 'manual' };
  const origem = isAbsolute(fonte.arquivo_catalogo) ? fonte.arquivo_catalogo : join(raiz, fonte.arquivo_catalogo);
  if (!existsSync(origem)) return { obtencao: 'manual' };
  const destino = join(pastaItem, 'midia', 'fontes', `${fonte.id}${extname(origem)}`);
  mkdirSync(dirname(destino), { recursive: true });
  copyFileSync(origem, destino);
  return { obtencao: 'api_provedor', arquivo: destino };
}
