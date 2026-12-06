#!/usr/bin/env node
// Empacotamento de um item.
//   pacote.mjs creditos <id>                         linhas de crédito para a descrição
//   pacote.mjs gravar <id> [--rascunho arquivo] --agente antares-pacote
//       lê producao/<id>/pacote.rascunho.yaml (padrão), escolhe título e thumbnail de maior score,
//       valida e grava pacote.yaml; transiciona produzido -> empacotado.
import { join, resolve } from 'node:path';
import { unlinkSync } from 'node:fs';
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { lerCanal, caminhos } from '../lib/canal.mjs';
import { comBacklog, carregarBacklog, acharItem, transicionar } from '../lib/backlog.mjs';
import { montarPacote, linhasDeCreditos } from '../lib/pacote.mjs';
import { lerYaml, gravarYaml } from '../lib/yaml-io.mjs';
import { exigirAcabamento } from '../lib/acabamento.mjs';
import { falhar } from '../lib/erros.mjs';

executar(({ pos, flags }) => {
  const raiz = raizDoCanal(flags);
  const [cmd, id] = pos;
  if (!id) falhar('uso', 'Uso: pacote.mjs creditos|gravar <id>');
  const pasta = caminhos(raiz).item(id);
  if (cmd === 'creditos') return { ok: true, id, linhas: linhasDeCreditos(pasta) };
  if (cmd !== 'gravar') falhar('uso', 'Comandos: creditos, gravar');
  const canal = lerCanal(raiz);
  const item = acharItem(carregarBacklog(raiz), id);
  if (!['produzido', 'empacotado'].includes(item.status)) falhar('status_incompativel', `Item ${id} está em ${item.status}; o empacotamento exige produzido.`);
  if (item.status === 'produzido') exigirAcabamento(raiz, id, canal);
  const arqRascunho = flags.rascunho ? resolve(raiz, flags.rascunho) : join(pasta, 'pacote.rascunho.yaml');
  const pacote = montarPacote(lerYaml(arqRascunho), { item, pastaItem: pasta, canal });
  gravarYaml(join(pasta, 'pacote.yaml'), pacote);
  try { unlinkSync(arqRascunho); } catch { /* já removido */ }
  let status = item.status;
  if (item.status === 'produzido') status = comBacklog(raiz, b => transicionar(b, id, 'empacotado', { agente: flags.agente || 'antares-pacote', canal })).status;
  return { ok: true, id, status, titulo: pacote.titulo.escolhido, thumbnail: pacote.thumbnail ? pacote.thumbnail.escolhida : null };
});
