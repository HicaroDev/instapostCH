#!/usr/bin/env node
// Fila de publicação.
//   fila.mjs mostrar                    backlog por status, agenda e estoque
//   fila.mjs planejar [--simular]       atribui horários aos itens empacotados
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { lerCanal } from '../lib/canal.mjs';
import { carregarBacklog, comBacklog, contarPorStatus } from '../lib/backlog.mjs';
import { planejarAgenda, aplicarAgenda, resumoEstoque } from '../lib/fila.mjs';
import { gateDoCanal } from '../lib/gate.mjs';
import { falhar } from '../lib/erros.mjs';

executar(({ pos, flags }) => {
  const raiz = raizDoCanal(flags);
  const agora = flags.agora ? new Date(flags.agora) : new Date();
  const canal = lerCanal(raiz);
  const cmd = pos[0] || 'mostrar';
  if (cmd === 'mostrar') {
    const b = carregarBacklog(raiz);
    const agenda = b.itens.filter(i => i.horarios && (i.horarios.horizontal || i.horarios.vertical))
      .map(i => ({ id: i.id, tema: i.tema, status: i.status, horarios: i.horarios }))
      .sort((a, c) => String(a.horarios.horizontal || a.horarios.vertical).localeCompare(String(c.horarios.horizontal || c.horarios.vertical)));
    return { ok: true, por_status: contarPorStatus(b), agenda, estoque: resumoEstoque(b, canal, agora) };
  }
  if (cmd === 'planejar') {
    const gate = gateDoCanal(raiz, canal);
    const executarPlano = b => {
      const plano = planejarAgenda({ backlog: b, canal, agora, gate });
      aplicarAgenda(b, plano.agendados);
      return { ...plano, estoque: resumoEstoque(b, canal, agora) };
    };
    const r = flags.simular ? executarPlano(carregarBacklog(raiz)) : comBacklog(raiz, executarPlano);
    return { ok: true, gravado: !flags.simular, ...r };
  }
  falhar('uso', 'Comandos: mostrar, planejar [--simular]');
});
