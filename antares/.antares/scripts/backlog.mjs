#!/usr/bin/env node
// Operações do backlog. Toda saída é JSON numa linha.
//   backlog.mjs listar [--status s]
//   backlog.mjs transicionar <id> <status> --agente <nome> [--motivo txt]
//   backlog.mjs aprovar <id> <roteiro|producao|pacote|risco_fontes>
//   backlog.mjs reabrir <id> <fontes|roteiro|producao|pacote|fila> --agente <nome> [--motivo txt]
import { join } from 'node:path';
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { comBacklog, carregarBacklog, transicionar, aprovar, reabrir, contarPorStatus } from '../lib/backlog.mjs';
import { lerCanal, caminhos } from '../lib/canal.mjs';
import { lerYaml } from '../lib/yaml-io.mjs';
import { gateDoCanal } from '../lib/gate.mjs';
import { exigirAcabamento } from '../lib/acabamento.mjs';
import { falhar } from '../lib/erros.mjs';

executar(({ pos, flags }) => {
  const raiz = raizDoCanal(flags);
  const [cmd, id, arg] = pos;
  switch (cmd) {
    case 'listar': {
      const b = carregarBacklog(raiz);
      const itens = b.itens.filter(i => !flags.status || i.status === flags.status)
        .map(i => ({ id: i.id, tema: i.tema, status: i.status, horarios: i.horarios || null, aprovacoes: i.aprovacoes || {} }));
      return { ok: true, por_status: contarPorStatus(b), itens };
    }
    case 'transicionar': {
      if (!id || !arg) falhar('uso', 'Uso: transicionar <id> <status> --agente <nome>');
      const canal = lerCanal(raiz);
      const item = comBacklog(raiz, b => transicionar(b, id, arg, { agente: flags.agente, canal, motivo: flags.motivo, gate: gateDoCanal(raiz, canal) }));
      return { ok: true, id: item.id, status: item.status };
    }
    case 'aprovar': {
      if (!id || !arg) falhar('uso', 'Uso: aprovar <id> <etapa>');
      // A revisão de produção olha a versão acabada.
      if (arg === 'producao') exigirAcabamento(raiz, id, lerCanal(raiz));
      const item = comBacklog(raiz, b => aprovar(b, id, arg));
      return { ok: true, id: item.id, aprovacoes: item.aprovacoes };
    }
    case 'reabrir': {
      if (!id || !arg) falhar('uso', 'Uso: reabrir <id> <etapa> --agente <nome>');
      // Upload já iniciado: a sessão carrega os metadados antigos e o tamanho do arquivo antigo.
      // Reabrir aqui publicaria o conteúdo velho sem aviso (ou travaria o upload).
      const pub = lerYaml(join(caminhos(raiz).item(id), 'publicacao.yaml'), {});
      const iniciados = Object.entries(pub).filter(([, st]) => st && (st.videoId || st.sessao)).map(([f]) => f);
      if (iniciados.length) falhar('reabertura_proibida', `Item ${id} já tem upload iniciado (${iniciados.join(', ')}). Termine com /antares-publicar e ajuste título, descrição ou thumbnail no YouTube Studio.`, { formatos: iniciados });
      const canal = lerCanal(raiz);
      const item = comBacklog(raiz, b => reabrir(b, id, arg, { canal, agente: flags.agente, motivo: flags.motivo }));
      return { ok: true, id: item.id, status: item.status };
    }
    default:
      falhar('uso', 'Comandos: listar, transicionar, aprovar, reabrir');
  }
});
