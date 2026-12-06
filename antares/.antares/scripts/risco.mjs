#!/usr/bin/env node
// Gate de risco das fontes reais.
//   risco.mjs listar <id>                  fontes acima do limite e situação do gate
//   risco.mjs classificar <id>             reclassifica fontes.yaml
//   risco.mjs aprovar <id>                 registra aprovação explícita do usuário (aprovacoes.risco_fontes)
//   risco.mjs titular-problematico <nome> [--motivo txt] [--item id --fonte fid]
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { lerCanal } from '../lib/canal.mjs';
import { comBacklog, carregarBacklog, acharItem, aprovar } from '../lib/backlog.mjs';
import { lerFontes, classificarItem, verificarGate, fontesAcimaDoLimite, registrarTitularProblematico, caminhoFontes } from '../lib/risco.mjs';
import { gravarYaml } from '../lib/yaml-io.mjs';
import { falhar } from '../lib/erros.mjs';

executar(({ pos, flags }) => {
  const raiz = raizDoCanal(flags);
  const [cmd, alvo] = pos;
  if (cmd === 'titular-problematico') {
    if (!alvo) falhar('uso', 'Uso: risco.mjs titular-problematico <nome> [--motivo txt]');
    const titulares = registrarTitularProblematico(raiz, alvo, flags.motivo);
    if (flags.item && flags.fonte) {
      const f = lerFontes(raiz, flags.item);
      const fonte = f && (f.fontes || []).find(x => x.id === flags.fonte);
      if (fonte) {
        fonte.motivos_risco = [...new Set([...(fonte.motivos_risco || []), 'reclamacao_content_id_apos_publicar'])];
        fonte.risco = 'alto';
        gravarYaml(caminhoFontes(raiz, flags.item), f);
      }
    }
    return { ok: true, titulares: titulares.map(t => t.nome) };
  }
  if (!alvo) falhar('uso', 'Informe o id do item.');
  const canal = lerCanal(raiz);
  if (cmd === 'classificar') {
    const f = classificarItem(raiz, alvo, canal);
    if (!f) falhar('sem_fontes', `Item ${alvo} não tem fontes.yaml.`);
    return { ok: true, fontes: f.fontes.map(x => ({ id: x.id, tipo: x.tipo, risco: x.risco, motivos: x.motivos_risco })) };
  }
  if (cmd === 'listar') {
    const item = acharItem(carregarBacklog(raiz), alvo);
    const f = lerFontes(raiz, alvo);
    const g = verificarGate(item, f, canal);
    return {
      ok: true, risco_maximo_auto: canal.fontes.risco_maximo_auto, bloqueado: g.bloqueado, aprovado: g.aprovado,
      acima_do_limite: fontesAcimaDoLimite(f, canal).map(x => ({ id: x.id, tipo: x.tipo, risco: x.risco, motivos: x.motivos_risco, titular: x.titular, url: x.url, trecho: x.trecho || null, uso_editorial: x.uso_editorial || null })),
    };
  }
  if (cmd === 'aprovar') {
    const item = comBacklog(raiz, b => aprovar(b, alvo, 'risco_fontes'));
    const f = lerFontes(raiz, alvo);
    if (f) {
      for (const x of fontesAcimaDoLimite(f, canal)) x.aprovado_por_usuario = item.aprovacoes.risco_fontes;
      gravarYaml(caminhoFontes(raiz, alvo), f);
    }
    return { ok: true, id: alvo, aprovado_em: item.aprovacoes.risco_fontes };
  }
  falhar('uso', 'Comandos: listar, classificar, aprovar, titular-problematico');
});
