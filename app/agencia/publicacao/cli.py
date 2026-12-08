"""Entrada de linha de comando do executor. Uso:
    python -m app.agencia.publicacao.cli executar     # uma passada (use no agendador, quando for reativado)
    python -m app.agencia.publicacao.cli estado       # mostra pausa, fila e próximo item

Em modo seco é o padrão. Publicação real só com PUBLICACAO_MODO=real no ambiente.
"""
import json
import sys

from . import config, estado, executor, fila, graph


def main(argv):
    cmd = argv[1] if len(argv) > 1 else 'estado'
    if cmd == 'executar':
        rel = executor.rodar(graph.cliente_padrao())
        print(json.dumps(rel, ensure_ascii=False, indent=2))
        return 0
    if cmd == 'estado':
        e = estado.carregar()
        pend = sorted((i for i in fila.carregar()['itens'] if i['status'] == 'pendente'),
                      key=lambda i: i['agendado_para'])
        print(json.dumps({'pausado': e.get('pausado'), 'modo': 'real' if graph.modo_real_ativo() else 'seco',
                          'proximo': pend[0] if pend else None, 'pendentes': len(pend)},
                         ensure_ascii=False, indent=2))
        return 0
    print('comando desconhecido')
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
