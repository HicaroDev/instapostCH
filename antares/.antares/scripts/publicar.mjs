#!/usr/bin/env node
// Publicador: sobe os itens empacotados com horário para o YouTube (agendamento nativo, publishAt).
//   publicar.mjs [--itens id1,id2] [--confirmar-privado]
// Ordem: gate de risco -> auditoria -> cota do lote inteiro -> upload por item e formato -> transições.
import { join } from 'node:path';
import { executar, raizDoCanal, aviso } from '../lib/cli.mjs';
import { lerCanal, caminhos } from '../lib/canal.mjs';
import { carregarBacklog, comBacklog, transicionar } from '../lib/backlog.mjs';
import { gateDoCanal } from '../lib/gate.mjs';
import { politicaDoItem } from '../lib/acabamento.mjs';
import { estimar } from '../lib/cota.mjs';
import { proximoResetCota } from '../lib/tempo.mjs';
import { carregarAdaptador } from '../lib/adaptadores.mjs';
import { lerYaml } from '../lib/yaml-io.mjs';
import { falhar } from '../lib/erros.mjs';

executar(async ({ flags }) => {
  const raiz = raizDoCanal(flags);
  const agora = new Date();
  const canal = lerCanal(raiz);
  const b = carregarBacklog(raiz);
  const filtro = flags.itens ? String(flags.itens).split(',') : null;
  const comHorario = b.itens.filter(i => i.status === 'empacotado' && i.horarios && (i.horarios.horizontal || i.horarios.vertical) && (!filtro || filtro.includes(i.id)));
  if (!comHorario.length) return { ok: true, publicados: [], pulados: [], mensagem: 'Nenhum item empacotado com horário. Rode /antares-fila.' };

  const gate = gateDoCanal(raiz, canal);
  const pulados = [];
  const itens = [];
  for (const i of comHorario) {
    const g = gate(i);
    const pol = politicaDoItem(raiz, i.id, canal);
    if (g.bloqueado) pulados.push({ id: i.id, motivo: 'risco_fontes', trechos: g.motivos });
    else if (pol.bloqueado) pulados.push({ id: i.id, motivo: pol.motivo, ...(pol.achados ? { achados: pol.achados } : { formatos: pol.formatos }) });
    else if (canal.revisao_humana.pacote && !(i.aprovacoes || {}).pacote) pulados.push({ id: i.id, motivo: 'aprovacao_pacote_pendente' });
    else itens.push(i);
  }

  if (!itens.length) return { ok: true, publicados: [], pulados, mensagem: 'Todos os itens com horário estão bloqueados (risco, política ou aprovação pendente).' };

  if (!canal.youtube.auditado && !flags['confirmar-privado']) {
    falhar('projeto_nao_auditado', 'O projeto do Google Cloud não é auditado: os vídeos vão subir como PRIVADOS e não serão publicados nos horários. Confirme com o usuário e rode de novo com --confirmar-privado, ou peça a auditoria (formulário YouTube API Services Audit and Quota Extension).', { itens: itens.map(i => i.id) });
  }

  const youtube = await carregarAdaptador('publicacao', 'youtube');
  const pacotes = Object.fromEntries(itens.map(i => [i.id, lerYaml(join(caminhos(raiz).item(i.id), 'pacote.yaml'), null)]));
  const semPacote = itens.filter(i => !pacotes[i.id]);
  if (semPacote.length) falhar('sem_pacote', `Itens sem pacote.yaml: ${semPacote.map(i => i.id).join(', ')}. Rode /antares-pacote.`);
  const ops = itens.flatMap(i => youtube.operacoesPendentes(raiz, i.id, canal, pacotes[i.id]));
  const est = estimar(raiz, canal, ops, agora);
  if (!est.cabe) falhar('cota_insuficiente', `O lote precisa de ${JSON.stringify(est.custo)} e o saldo do dia é ${JSON.stringify(est.restante)}. Nada foi enviado. Suba menos itens (--itens) ou espere o reset em ${est.proximo_reset}.`, est);

  const publicados = [];
  for (const i of itens) {
    const formatos = {};
    try {
      for (const f of canal.producao.formatos) {
        aviso(`${i.id}: enviando ${f}`);
        const st = await youtube.publicar(raiz, i.id, f, { canal, pacote: pacotes[i.id], horario: i.horarios[f] || i.horarios.horizontal || i.horarios.vertical, agora });
        formatos[f] = { videoId: st.videoId, publishAt: st.publishAt || null, privacidade: st.privacidade, desvio: st.desvio || null };
      }
    } catch (e) {
      if (e.codigo === 'cota_excedida') {
        return { ok: false, erro: 'cota_excedida', mensagem: `${e.message} Itens restantes ficam como estão; próximo reset em ${proximoResetCota(agora).toISOString()}.`, publicados, pulados };
      }
      throw e;
    }
    const imediato = Object.values(formatos).every(f => !f.publishAt && f.privacidade === 'public');
    comBacklog(raiz, bk => {
      transicionar(bk, i.id, 'agendado', { agente: 'antares-publicar', canal, gate });
      if (imediato) transicionar(bk, i.id, 'publicado', { agente: 'antares-publicar', canal, motivo: 'publishAt no passado com projeto auditado' });
    });
    publicados.push({ id: i.id, status: imediato ? 'publicado' : 'agendado', formatos });
  }
  const avisos = canal.youtube.auditado ? [] : ['projeto_nao_auditado: os vídeos subiram como privados e não vão ao ar sozinhos até a auditoria.'];
  return { ok: true, publicados, pulados, avisos };
});
