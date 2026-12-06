// Diagnóstico do canal e regra de roteamento do orquestrador (/antares).
import { readdirSync, existsSync } from 'node:fs';
import { caminhos, estadoCanal, temConexao, lerCanal } from './canal.mjs';
import { carregarBacklog, contarPorStatus, APROVACAO_NA_SAIDA } from './backlog.mjs';
import { itensProntos, diasDeEstoque, limiarEstoque } from './estoque.mjs';
import { gateDoCanal } from './gate.mjs';
import { formatosPendentes } from './acabamento.mjs';

const EM_ANDAMENTO = ['ideia', 'com_fontes', 'roteirizado', 'produzido'];

export function ultimaAnalise(raiz) {
  const dir = caminhos(raiz).analise;
  if (!existsSync(dir)) return null;
  const datas = readdirSync(dir).map(f => (f.match(/^(\d{4}-\d{2}-\d{2})\.md$/) || [])[1]).filter(Boolean).sort();
  return datas.length ? datas[datas.length - 1] : null;
}

function porIdade(a, b) {
  return (a.historico[0]?.em || '').localeCompare(b.historico[0]?.em || '') || a.id.localeCompare(b.id);
}

export function diagnosticar(raiz, agora = new Date()) {
  const conexao = temConexao(raiz);
  const ec = estadoCanal(raiz);
  const d = { conexao, identidade: ec.valido, erros_identidade: ec.valido ? [] : ec.erros };
  let backlog;
  try {
    backlog = carregarBacklog(raiz);
  } catch (e) {
    return { diagnostico: { ...d, erro_backlog: e.message }, proximo: { comando: null, motivo: `backlog.yaml ilegível: ${e.message}`, itens: [] } };
  }
  const canal = ec.valido ? lerCanal(raiz) : null;
  const itens = [...backlog.itens].sort(porIdade);
  d.por_status = contarPorStatus(backlog);
  d.estoque_dias = canal ? diasDeEstoque(backlog, canal, agora) : 0;
  d.limiar_estoque = limiarEstoque(canal);
  const acabamentoPendente = i => !!canal && i.status === 'produzido' && formatosPendentes(raiz, i.id, canal).length > 0;
  d.aguardando_acabamento = itens.filter(acabamentoPendente).map(i => i.id);
  d.aguardando_aprovacao = canal ? itens.filter(i => {
    if (acabamentoPendente(i)) return false;
    const etapa = APROVACAO_NA_SAIDA[i.status];
    return etapa && canal.revisao_humana[etapa] && !(i.aprovacoes || {})[etapa];
  }).map(i => ({ id: i.id, etapa: APROVACAO_NA_SAIDA[i.status] })) : [];
  const gate = canal ? gateDoCanal(raiz, canal) : null;
  d.bloqueados_risco = canal ? itens.filter(i => i.status === 'empacotado' && gate(i).bloqueado).map(i => i.id) : [];
  d.ultima_analise = ultimaAnalise(raiz);
  return { diagnostico: d, proximo: decidir({ d, canal, itens, backlog, agora }) };
}

function decidir({ d, canal, itens, backlog, agora }) {
  if (!d.conexao) return { comando: '/antares-config', motivo: 'O canal ainda não está conectado ao YouTube (sem _antares/conexao/token.json).', itens: [] };
  if (!d.identidade) return { comando: '/antares-estrategia', motivo: 'O canal ainda não tem identidade válida em _antares/canal.yaml.', itens: [] };

  const emAndamento = itens.filter(i => EM_ANDAMENTO.includes(i.status));
  const prontos = itensProntos(backlog, agora);
  const aprovacaoIds = new Set(d.aguardando_aprovacao.map(a => a.id));
  const livres = emAndamento.filter(i => !aprovacaoIds.has(i.id));

  if (prontos.length === 0 && livres.length > 0) {
    return { comando: '/antares lote', motivo: 'Estoque zerado: nenhum item pronto para publicar. Priorize produzir os itens em andamento.', itens: livres.map(i => i.id) };
  }
  if (!itens.some(i => i.status === 'ideia') && d.estoque_dias < d.limiar_estoque) {
    return { comando: '/antares-pesquisa', motivo: `Backlog sem ideias e estoque de ${d.estoque_dias} dia(s), abaixo do limiar de ${d.limiar_estoque}.`, itens: [] };
  }
  if (d.aguardando_aprovacao.length || d.bloqueados_risco.length) {
    return {
      comando: 'aprovar', motivo: 'Há itens esperando aprovação humana (revisão configurada ou fonte de risco acima do limite).',
      itens: [...d.aguardando_aprovacao.map(a => `${a.id}:${a.etapa}`), ...d.bloqueados_risco.map(id => `${id}:risco_fontes`)],
    };
  }
  if (livres.length) {
    const i = livres[0];
    const comando = d.aguardando_acabamento.includes(i.id) ? '/antares-acabamento' : {
      ideia: canal.fontes.usa_material_real ? '/antares-fontes' : '/antares-roteiro',
      com_fontes: '/antares-roteiro', roteirizado: '/antares-producao', produzido: '/antares-pacote',
    }[i.status];
    return { comando, motivo: `Item ${i.id} está parado em ${i.status}.`, itens: livres.filter(x => x.status === i.status).map(x => x.id) };
  }
  const semHorario = itens.filter(i => i.status === 'empacotado' && !(i.horarios && (i.horarios.horizontal || i.horarios.vertical)));
  if (semHorario.length) return { comando: '/antares-fila', motivo: `${semHorario.length} item(ns) empacotado(s) sem horário de publicação.`, itens: semHorario.map(i => i.id) };
  const comHorario = itens.filter(i => i.status === 'empacotado' && i.horarios && (i.horarios.horizontal || i.horarios.vertical));
  if (comHorario.length) return { comando: '/antares-publicar', motivo: `${comHorario.length} item(ns) com horário aguardando upload.`, itens: comHorario.map(i => i.id) };

  const noAr = itens.filter(i => i.status === 'publicado' || (i.status === 'agendado' && Object.values(i.horarios || {}).filter(Boolean).some(t => new Date(t) <= agora)));
  const diasDesdeAnalise = d.ultima_analise ? (agora - new Date(`${d.ultima_analise}T00:00:00`)) / 86400000 : Infinity;
  if (noAr.length && diasDesdeAnalise > 7) return { comando: '/antares-analise', motivo: d.ultima_analise ? `Última análise em ${d.ultima_analise}, há mais de 7 dias.` : 'Há vídeos no ar e nenhuma análise ainda.', itens: [] };

  return { comando: null, motivo: `Tudo em dia: ${d.estoque_dias} dia(s) de estoque. Se quiser adiantar, rode /antares-pesquisa ou /antares lote.`, itens: [] };
}
