#!/usr/bin/env node
// Coletor de fontes reais (só canais com fontes.usa_material_real: true).
//   fontes.mjs buscar --adaptador <oficial-web|wikimedia-commons|agencia-licenciada> --necessidade "<descrição>" [--id n1] [--termo x] [--candidatos '<json>']
//   fontes.mjs obter <id> <fonte-id>
//   fontes.mjs classificar <id>
//   fontes.mjs concluir <id> --agente antares-fontes
import { existsSync } from 'node:fs';
import { join, relative, isAbsolute } from 'node:path';
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { lerCanal, caminhos } from '../lib/canal.mjs';
import { comBacklog, transicionar } from '../lib/backlog.mjs';
import { carregarAdaptador } from '../lib/adaptadores.mjs';
import { classificarFonte, classificarItem, lerFontes, lerTitulares, fontesAcimaDoLimite, caminhoFontes } from '../lib/risco.mjs';
import { validarComo, formatarErros } from '../lib/schema.mjs';
import { gravarYaml } from '../lib/yaml-io.mjs';
import { registrarCreditos } from '../lib/creditos.mjs';
import { falhar } from '../lib/erros.mjs';

const ADAPTADOR_POR_TIPO = { oficial: 'oficial-web', aberta: 'wikimedia-commons', licenciada: 'agencia-licenciada' };

function arquivoPresente(pasta, arq) {
  if (!arq) return false;
  return existsSync(isAbsolute(arq) ? arq : join(pasta, arq));
}

executar(async ({ pos, flags }) => {
  const raiz = raizDoCanal(flags);
  const [cmd, id, fonteId] = pos;
  const canal = lerCanal(raiz);
  if (!canal.fontes.usa_material_real) falhar('etapa_nao_aplicavel', 'Este canal não usa material real (fontes.usa_material_real: false). A etapa de fontes é pulada: siga para /antares-roteiro.');

  if (cmd === 'buscar') {
    const ad = await carregarAdaptador('fontes', flags.adaptador);
    let candidatos = [];
    if (flags.candidatos) {
      try { candidatos = JSON.parse(flags.candidatos); } catch { falhar('candidatos_invalidos', '--candidatos precisa ser uma lista JSON.'); }
    }
    const necessidade = { id: flags.id || 'n1', descricao: flags.necessidade || '' };
    const lista = await ad.buscar(necessidade, canal.identidade.idioma, canal.identidade.pais, { raiz, termo: flags.termo, candidatos });
    const titulares = lerTitulares(raiz);
    return {
      ok: true, adaptador: flags.adaptador,
      candidatas: lista.map(f => ({ ...f, ...(({ risco, motivos }) => ({ risco, motivos_risco: motivos }))(classificarFonte(f, { duracaoMax: canal.fontes.duracao_max_trecho_seg, titulares })) })),
    };
  }

  if (!id) falhar('uso', 'Informe o id do item.');
  const pasta = caminhos(raiz).item(id);
  const f = lerFontes(raiz, id);
  if (!f) falhar('sem_fontes', `Item ${id} não tem fontes.yaml.`);

  if (cmd === 'obter') {
    const fonte = (f.fontes || []).find(x => x.id === fonteId);
    if (!fonte) falhar('fonte_inexistente', `Fonte ${fonteId} não existe em fontes.yaml.`);
    let r = { obtencao: 'manual' };
    const nome = fonte.adaptador || ADAPTADOR_POR_TIPO[fonte.tipo];
    if (fonte.tipo !== 'terceiro_uso_justo' && nome) r = await (await carregarAdaptador('fontes', nome)).obter(fonte, { pastaItem: pasta, raiz });
    fonte.obtencao = r.obtencao;
    if (r.arquivo) fonte.arquivo = relative(pasta, r.arquivo).replace(/\\/g, '/');
    gravarYaml(caminhoFontes(raiz, id), f);
    return { ok: true, fonte: fonte.id, obtencao: fonte.obtencao, arquivo: fonte.arquivo || null,
      aviso: r.obtencao === 'manual' ? `Sem meio permitido de download. Peça ao usuário o arquivo e salve em _antares/producao/${id}/midia/fontes/${fonte.id}.mp4, depois registre "arquivo" em fontes.yaml.` : null };
  }

  if (cmd === 'classificar' || cmd === 'concluir') {
    const erros = validarComo('fontes', f);
    if (erros.length) falhar('fontes_invalidas', 'fontes.yaml não segue o schema.', formatarErros(erros));
    const cls = classificarItem(raiz, id, canal);
    const resumo = cls.fontes.map(x => ({ id: x.id, tipo: x.tipo, risco: x.risco, motivos: x.motivos_risco, obtencao: x.obtencao || null, arquivo_presente: arquivoPresente(pasta, x.arquivo) }));
    if (cmd === 'classificar') return { ok: true, fontes: resumo };
    registrarCreditos(pasta, cls.fontes.map(x => ({ arquivo: x.arquivo || null, tipo: 'fonte', titular: x.titular, origem: x.url, licenca: x.licenca || null, fonte_ref: x.id })));
    const item = comBacklog(raiz, b => transicionar(b, id, 'com_fontes', { agente: flags.agente, canal }));
    return {
      ok: true, id, status: item.status, fontes: resumo,
      pendentes_manuais: resumo.filter(x => !x.arquivo_presente).map(x => x.id),
      acima_do_limite: fontesAcimaDoLimite(cls, canal).map(x => x.id),
    };
  }
  falhar('uso', 'Comandos: buscar, obter, classificar, concluir');
});
