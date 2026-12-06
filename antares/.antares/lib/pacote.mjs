// Empacotamento: escolha pelo maior score e validações do pacote.
import { join } from 'node:path';
import { existsSync } from 'node:fs';
import { lerCreditos } from './creditos.mjs';
import { normalizarKeyword } from './backlog.mjs';
import { validarComo, formatarErros } from './schema.mjs';
import { falhar } from './erros.mjs';

// Maior score vence; score nulo perde para qualquer número; empate fica com o primeiro.
export function escolherMaior(candidatos) {
  if (!candidatos || !candidatos.length) return null;
  return candidatos.reduce((melhor, c) => ((typeof c.score === 'number' ? c.score : -Infinity) > (typeof melhor.score === 'number' ? melhor.score : -Infinity) ? c : melhor));
}

export function linhasDeCreditos(pastaItem) {
  return lerCreditos(pastaItem).creditos
    .filter(c => c.tipo === 'fonte' || c.tipo === 'broll' || c.tipo === 'musica')
    .map(c => `${c.titular || 'Autor não informado'} (${c.origem})${c.licenca ? `, ${c.licenca}` : ''}`);
}

// rascunho: { titulos: [{texto, score}], titulo_vertical, descricao, descricao_vertical, tags, thumbnails: [{arquivo, score}] }
export function montarPacote(rascunho, { item, pastaItem, canal }) {
  const erros = [];
  const titulo = escolherMaior(rascunho.titulos || []);
  if (!titulo) falhar('pacote_sem_titulos', 'O rascunho precisa de pelo menos um título candidato.');
  const thumb = escolherMaior(rascunho.thumbnails || []);
  const pacote = {
    titulo: { escolhido: titulo.texto, candidatos: rascunho.titulos.map(t => ({ texto: t.texto, score: typeof t.score === 'number' ? t.score : null })) },
    descricao: String(rascunho.descricao || ''),
    tags: rascunho.tags || [],
  };
  if (canal.producao.formatos.includes('vertical')) {
    pacote.titulo_vertical = String(rascunho.titulo_vertical || '');
    if (rascunho.descricao_vertical) pacote.descricao_vertical = String(rascunho.descricao_vertical);
    if (pacote.titulo_vertical.length > 70) erros.push('titulo_vertical: máximo de 70 caracteres para o Short.');
  }
  if (thumb) pacote.thumbnail = { escolhida: thumb.arquivo, candidatos: rascunho.thumbnails.map(t => ({ arquivo: t.arquivo, score: typeof t.score === 'number' ? t.score : null })) };
  if (canal.producao.formatos.includes('horizontal') && !thumb) erros.push('thumbnail: o formato horizontal precisa de ao menos uma thumbnail candidata.');
  if (thumb && !existsSync(join(pastaItem, thumb.arquivo))) erros.push(`thumbnail: arquivo ${thumb.arquivo} não existe na pasta do item.`);
  if (item.keyword) {
    const inicio = pacote.descricao.split('\n').slice(0, 2).join(' ');
    if (!normalizarKeyword(inicio).includes(normalizarKeyword(item.keyword))) erros.push(`descricao: a keyword "${item.keyword}" precisa aparecer nas 2 primeiras linhas.`);
  }
  const creditos = linhasDeCreditos(pastaItem);
  for (const [campo, texto] of [['descricao', pacote.descricao], ['descricao_vertical', pacote.descricao_vertical]]) {
    if (texto === undefined) continue;
    const faltando = creditos.filter(l => !texto.includes(l.split(' (')[0]));
    if (faltando.length) erros.push(`${campo}: faltam os créditos de ${faltando.join('; ')}. Use "pacote.mjs creditos <id>".`);
  }
  erros.push(...formatarErros(validarComo('pacote', pacote)));
  if (erros.length) falhar('pacote_invalido', 'O pacote não passa nas validações; nada foi gravado.', erros);
  return pacote;
}
