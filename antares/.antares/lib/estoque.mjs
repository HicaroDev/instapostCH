// Estoque de publicação: itens prontos para ir ao ar e quantos dias eles cobrem.
function horarioFuturo(item, agora) {
  const h = item.horarios || {};
  return [h.horizontal, h.vertical].filter(Boolean).some(t => new Date(t).getTime() >= agora.getTime());
}

export function itensProntos(backlog, agora = new Date()) {
  return (backlog.itens || []).filter(i => i.status === 'empacotado' || (i.status === 'agendado' && horarioFuturo(i, agora)));
}

export function diasDeEstoque(backlog, canal, agora = new Date()) {
  const porDia = (canal && canal.publicacao && canal.publicacao.videos_por_dia) || 1;
  return Math.floor((itensProntos(backlog, agora).length / porDia) * 100) / 100;
}

export function limiarEstoque(canal) {
  const v = canal && canal.publicacao && canal.publicacao.alerta_estoque_dias;
  return typeof v === 'number' ? v : 3;
}
