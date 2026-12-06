#!/usr/bin/env node
// Itens de produção.
//   item.mjs novo --tema "..." [--keyword "..."] --agente <nome> [--extra '{"sinais":...}']
//   item.mjs mostrar <id>
//   item.mjs canal            (imprime o canal.yaml com valores padrão)
import { existsSync } from 'node:fs';
import { executar, raizDoCanal } from '../lib/cli.mjs';
import { comBacklog, carregarBacklog, acharItem, novoItem, criarPastaItem } from '../lib/backlog.mjs';
import { lerCanal, caminhos } from '../lib/canal.mjs';
import { falhar } from '../lib/erros.mjs';

executar(({ pos, flags }) => {
  const raiz = raizDoCanal(flags);
  const [cmd, id] = pos;
  if (cmd === 'novo') {
    let extra = {};
    if (flags.extra) {
      try { extra = JSON.parse(flags.extra); } catch { falhar('extra_invalido', '--extra precisa ser JSON.'); }
    }
    const item = comBacklog(raiz, b => novoItem(b, { tema: flags.tema, keyword: flags.keyword || null, agente: flags.agente, extra }));
    const pasta = criarPastaItem(raiz, item.id);
    return { ok: true, id: item.id, pasta };
  }
  if (cmd === 'mostrar') {
    if (!id) falhar('uso', 'Uso: item.mjs mostrar <id>');
    const item = acharItem(carregarBacklog(raiz), id);
    const pasta = caminhos(raiz).item(id);
    const arquivos = ['pesquisa.md', 'fontes.yaml', 'roteiro.md', 'pacote.yaml', 'publicacao.yaml']
      .filter(a => existsSync(`${pasta}/${a}`));
    return { ok: true, item, pasta, arquivos };
  }
  if (cmd === 'canal') return { ok: true, canal: lerCanal(raiz) };
  falhar('uso', 'Comandos: novo, mostrar, canal');
});
