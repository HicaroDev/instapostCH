// Classificação heurística de risco das fontes reais e gate antes da publicação.
// Serve de alerta; não é parecer jurídico (pre-specs, fora de escopo).
import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { caminhos } from './canal.mjs';
import { lerYaml, gravarYaml } from './yaml-io.mjs';

export const NIVEIS = ['baixo', 'medio', 'alto'];
const ordem = n => NIVEIS.indexOf(n);
const maior = (a, b) => (ordem(a) >= ordem(b) ? a : b);

export function classificarLicenca(licenca) {
  const l = String(licenca || '').toLowerCase().replace(/[\s_-]+/g, ' ');
  if (!l.trim()) return null;
  if (/\bnc\b|non ?commercial|\bnd\b|no ?deriv/.test(l)) return { risco: 'alto', motivo: 'licenca_nc_ou_nd' };
  if (/cc0|dom[ií]nio p[uú]blico|public domain|\bpd\b|cc by( sa)?\b/.test(l)) return { risco: 'baixo', motivo: null };
  return { risco: 'medio', motivo: 'licenca_aberta_nao_reconhecida' };
}

export function lerTitulares(raiz) {
  return (lerYaml(caminhos(raiz).titulares, { titulares: [] }).titulares || []).map(t => String(t.nome).toLowerCase().trim());
}

// Devolve { risco, motivos } para uma fonte do fontes.yaml.
export function classificarFonte(fonte, { duracaoMax = 12, titulares = [] } = {}) {
  const motivos = [];
  let risco;
  switch (fonte.tipo) {
    case 'oficial':
      risco = 'baixo';
      break;
    case 'licenciada':
      risco = fonte.licenca ? 'baixo' : 'medio';
      if (!fonte.licenca) motivos.push('licenca_nao_registrada');
      break;
    case 'aberta': {
      const c = classificarLicenca(fonte.licenca);
      if (!c) { risco = 'medio'; motivos.push('licenca_ausente'); } else { risco = c.risco; if (c.motivo) motivos.push(c.motivo); }
      break;
    }
    case 'terceiro_uso_justo':
      risco = 'alto';
      motivos.push('terceiro_uso_justo: risco de Content ID');
      break;
    default:
      risco = 'alto';
      motivos.push('tipo_desconhecido');
  }
  if (fonte.emissora_direitos_esportivos) { risco = 'alto'; motivos.push('emissora_com_direitos_esportivos'); }
  if (titulares.includes(String(fonte.titular || '').toLowerCase().trim())) { risco = 'alto'; motivos.push('titular_com_reclamacao_anterior'); }
  const dur = fonte.trecho && typeof fonte.trecho.duracao_seg === 'number' ? fonte.trecho.duracao_seg : null;
  if (dur !== null && dur > duracaoMax) { risco = 'alto'; motivos.push(`trecho_acima_do_teto (${dur}s > ${duracaoMax}s)`); }
  if (fonte.uso_thumbnail) { risco = 'alto'; motivos.push('uso_na_thumbnail'); }
  if (fonte.coracao_da_obra) { risco = maior(risco, 'medio'); motivos.push('coracao_da_obra'); }
  return { risco, motivos: [...new Set(motivos)] };
}

export function caminhoFontes(raiz, id) {
  return join(caminhos(raiz).item(id), 'fontes.yaml');
}

export function lerFontes(raiz, id) {
  const arq = caminhoFontes(raiz, id);
  return existsSync(arq) ? lerYaml(arq) : null;
}

// Reclassifica e grava todas as fontes do item.
export function classificarItem(raiz, id, canal) {
  const f = lerFontes(raiz, id);
  if (!f) return null;
  const titulares = lerTitulares(raiz);
  for (const fonte of f.fontes || []) {
    const c = classificarFonte(fonte, { duracaoMax: canal.fontes.duracao_max_trecho_seg, titulares });
    fonte.risco = c.risco;
    fonte.motivos_risco = c.motivos;
  }
  gravarYaml(caminhoFontes(raiz, id), f);
  return f;
}

export function fontesAcimaDoLimite(fontesYaml, canal) {
  const limite = canal.fontes.risco_maximo_auto;
  return ((fontesYaml && fontesYaml.fontes) || []).filter(f => ordem(f.risco) > ordem(limite));
}

// Gate (RF-26): bloqueia item com fonte acima do limite e sem aprovação registrada.
export function verificarGate(item, fontesYaml, canal) {
  const acima = fontesAcimaDoLimite(fontesYaml, canal);
  const aprovado = !!(item.aprovacoes && item.aprovacoes.risco_fontes);
  return {
    bloqueado: acima.length > 0 && !aprovado,
    aprovado,
    motivos: acima.map(f => `${f.id}: ${f.risco} (${(f.motivos_risco || []).join(', ') || 'sem motivo registrado'}) ${f.titular} ${f.url}`),
  };
}

export function registrarTitularProblematico(raiz, nome, motivo) {
  const arq = caminhos(raiz).titulares;
  const dados = lerYaml(arq, { titulares: [] });
  dados.titulares = dados.titulares || [];
  if (!dados.titulares.some(t => String(t.nome).toLowerCase().trim() === String(nome).toLowerCase().trim())) {
    dados.titulares.push({ nome, motivo: motivo || 'reclamação de Content ID informada pelo usuário', em: new Date().toISOString() });
    gravarYaml(arq, dados);
  }
  return dados.titulares;
}
