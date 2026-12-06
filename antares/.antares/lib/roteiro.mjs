// Roteiro: extrai o bloco YAML do roteiro.md e valida as regras do Roteirista (RF-12 e RF-25).
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import YAML from 'yaml';
import { caminhos } from './canal.mjs';
import { falhar } from './erros.mjs';

export const TIPOS_MIDIA = ['mira', 'broll', 'fonte', 'texto', 'imagem', 'clipe'];
export const GERADORES_CLIPE = ['nimo'];
export const SECOES = ['hook', 'topico', 'cta', 'destaque'];

export function caminhoRoteiro(raiz, id) {
  return join(caminhos(raiz).item(id), 'roteiro.md');
}

export function extrairRoteiro(md) {
  const m = md.match(/```ya?ml\s*\n([\s\S]*?)\n```/);
  if (!m) falhar('roteiro_sem_bloco', 'roteiro.md precisa de um bloco ```yaml com a chave "roteiro".');
  let dados;
  try { dados = YAML.parse(m[1]); } catch (e) { falhar('roteiro_yaml_invalido', `Bloco YAML do roteiro inválido: ${e.message.split('\n')[0]}`); }
  if (!dados || !dados.roteiro) falhar('roteiro_sem_bloco', 'O bloco YAML precisa da chave "roteiro".');
  return dados.roteiro;
}

export function lerRoteiro(raiz, id) {
  const arq = caminhoRoteiro(raiz, id);
  if (!existsSync(arq)) falhar('sem_roteiro', `Item ${id} não tem roteiro.md. Rode /antares-roteiro.`);
  return extrairRoteiro(readFileSync(arq, 'utf8'));
}

// Devolve a lista de violações { codigo, cena, mensagem }. Lista vazia = roteiro válido.
export function validarRoteiro(roteiro, { canal, fontes = null } = {}) {
  const erros = [];
  const add = (codigo, cena, mensagem) => erros.push({ codigo, cena: cena || null, mensagem });
  const cenas = Array.isArray(roteiro.cenas) ? roteiro.cenas : [];
  if (!cenas.length) add('sem_cenas', null, 'O roteiro não tem cenas.');
  if (!roteiro.duracao_alvo_seg) add('sem_duracao_alvo', null, 'Informe duracao_alvo_seg por formato.');
  const ids = new Set();
  const porFonte = new Map(((fontes && fontes.fontes) || []).map(f => [f.id, f]));
  const motor = canal.producao.motor_video;
  const usoMira = canal.producao.uso_mira;
  const usoNimo = canal.producao.uso_nimo || 'nenhum';
  cenas.forEach((c, i) => {
    const id = c.id || `#${i + 1}`;
    if (!c.id) add('cena_sem_id', id, `Cena ${i + 1} sem id.`);
    else if (ids.has(c.id)) add('cena_id_repetido', id, `Id de cena repetido: ${c.id}.`);
    ids.add(c.id);
    if (!TIPOS_MIDIA.includes(c.tipo_midia)) add('tipo_midia_invalido', id, `tipo_midia "${c.tipo_midia}" inválido (use ${TIPOS_MIDIA.join(', ')}).`);
    if (c.tipo_midia !== 'fonte' && !String(c.narracao || '').trim()) add('sem_narracao', id, 'Cena sem narração.');
    if (typeof c.duracao_estimada_seg !== 'number' || c.duracao_estimada_seg <= 0) add('sem_duracao', id, 'duracao_estimada_seg precisa ser um número positivo.');
    if (motor === 'mira' && c.tipo_midia !== 'mira') add('motor_mira_exige_mira', id, 'Com motor_video: mira, todas as cenas são mira.');
    if (usoMira === 'nenhum' && c.tipo_midia === 'mira') add('mira_nao_permitido', id, 'uso_mira: nenhum não permite cenas mira.');
    if (c.secao != null && !SECOES.includes(c.secao)) add('secao_invalida', id, `secao "${c.secao}" inválida (use ${SECOES.join(', ')}).`);
    if (c.tipo_midia === 'clipe') {
      if (!GERADORES_CLIPE.includes(c.gerador)) add('gerador_invalido', id, `Cena clipe precisa de gerador (${GERADORES_CLIPE.join(', ')}).`);
      else if (c.gerador === 'nimo' && usoNimo === 'nenhum') add('nimo_nao_permitido', id, 'uso_nimo: nenhum não permite cenas clipe do Nimo.');
    }
    if (c.tipo_midia === 'fonte') {
      const f = porFonte.get(c.fonte_ref);
      if (!c.fonte_ref || !f) { add('fonte_ref_inexistente', id, `fonte_ref "${c.fonte_ref || ''}" não existe em fontes.yaml.`); return; }
      const dur = f.trecho && f.trecho.duracao_seg;
      if (typeof dur === 'number' && dur > canal.fontes.duracao_max_trecho_seg) add('trecho_acima_do_teto', id, `Trecho de ${dur}s passa do teto de ${canal.fontes.duracao_max_trecho_seg}s.`);
      const ant = cenas[i - 1], prox = cenas[i + 1];
      if (prox && prox.tipo_midia === 'fonte') add('fontes_seguidas', id, 'Duas cenas de fonte seguidas sem comentário entre elas.');
      if (f.risco === 'alto') {
        const comentada = x => x && x.tipo_midia !== 'fonte' && String(x.narracao || '').trim();
        if (!comentada(ant) || !comentada(prox)) add('sanduiche_incompleto', id, 'Fonte de risco alto precisa de narração própria imediatamente antes e depois (contexto e comentário).');
      }
    }
  });
  return erros;
}
