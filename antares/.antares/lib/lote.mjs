// Modo lote: para um conjunto fixo de itens, diz a próxima etapa de cada um
// ou a aprovação humana que está segurando o item.
const EM_ANDAMENTO = ['ideia', 'com_fontes', 'roteirizado', 'produzido'];

export function escolherItens(backlog, n) {
  return (backlog.itens || [])
    .filter(i => EM_ANDAMENTO.includes(i.status))
    .sort((a, b) => (a.historico[0]?.em || '').localeCompare(b.historico[0]?.em || '') || a.id.localeCompare(b.id))
    .slice(0, n)
    .map(i => i.id);
}

// acabamentoPendente(item) -> bool: injetado pelo script (a lib não lê arquivos).
export function proximaEtapa(item, canal, acabamentoPendente = () => false) {
  const ap = item.aprovacoes || {};
  const rh = canal.revisao_humana;
  switch (item.status) {
    case 'ideia': return { proxima_etapa: canal.fontes.usa_material_real ? 'antares-fontes' : 'antares-roteiro' };
    case 'com_fontes': return { proxima_etapa: 'antares-roteiro' };
    case 'roteirizado': return rh.roteiro && !ap.roteiro ? { aguardando_aprovacao: 'roteiro' } : { proxima_etapa: 'antares-producao' };
    case 'produzido':
      if (acabamentoPendente(item)) return { proxima_etapa: 'antares-acabamento' };
      return rh.producao && !ap.producao ? { aguardando_aprovacao: 'producao' } : { proxima_etapa: 'antares-pacote' };
    case 'empacotado': return rh.pacote && !ap.pacote ? { aguardando_aprovacao: 'pacote', concluido: true } : { concluido: true };
    default: return { concluido: true };
  }
}

export function planejarLote(backlog, canal, { n, itens, acabamentoPendente } = {}) {
  const ids = itens && itens.length ? itens : escolherItens(backlog, n || 1);
  const lista = ids.map(id => {
    const item = (backlog.itens || []).find(i => i.id === id);
    if (!item) return { id, status: null, proxima_etapa: null, aguardando_aprovacao: null, concluido: false, erro: 'item_inexistente' };
    const p = proximaEtapa(item, canal, acabamentoPendente);
    return { id, status: item.status, proxima_etapa: p.proxima_etapa || null, aguardando_aprovacao: p.aguardando_aprovacao || null, concluido: !!p.concluido };
  });
  return {
    itens_do_lote: ids,
    itens: lista,
    pendentes: lista.filter(x => x.proxima_etapa).length,
    aguardando: lista.filter(x => x.aguardando_aprovacao).length,
  };
}
