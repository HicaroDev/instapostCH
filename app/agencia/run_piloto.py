"""Piloto da NEX: fluxo ponta a ponta, sem API paga e sem publicação.

Uso:
  python -I app/agencia/run_piloto.py                 # executa uma produção
  python -I app/agencia/run_piloto.py --sessao 2      # nova execução (outro processo)

Fluxo: recuperação do conhecimento -> propostas (fornecedor) -> validação -> render e autocorreção
de CADA proposta -> seleção entre as que passam na auditoria -> entrega. Status final é sempre
AGUARDANDO_APROVACAO_HUMANA (ou REVISAO/REPROVADO); nada é publicado por este script.
"""
import argparse
import json
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import agencia as ag  # noqa: E402
from conhecimento import carregar  # noqa: E402
from memoria import RAIZ, pasta_cliente, ler_json, gravar_json, anexar_jsonl, ler_jsonl  # noqa: E402

CLIENTE = 'nex'
SAIDA = RAIZ / 'NEX' / '11-piloto-automatico'
MAX_TENTATIVAS = 2

# Textos aprovados anteriormente: entram no histórico para a checagem de originalidade.
HISTORICO_APROVADO = [
    {'origem': 'aprovado_historico', 'arte': 'I001', 'titulo': 'O futuro começa com uma pergunta',
     'subtitulo': 'A tecnologia responde melhor quando você pergunta melhor.', 'layout': 'aprovado_I001'},
    {'origem': 'aprovado_historico', 'arte': 'I002', 'titulo': 'Automatizar não é deixar de pensar.',
     'subtitulo': 'Automatize o repetitivo. Preserve o julgamento.', 'layout': 'aprovado_I002'},
]


def semear_historico():
    caminho = pasta_cliente(CLIENTE) / 'historico_producao.jsonl'
    existentes = {h.get('arte') for h in ler_jsonl(caminho)}
    for h in HISTORICO_APROVADO:
        if h['arte'] not in existentes:
            anexar_jsonl(caminho, {**h, 'quando': 'importado_do_historico'})


def ajustes_aprendidos():
    return ler_json(pasta_cliente(CLIENTE) / 'ajustes_aprendidos.json', {})


def salvar_ajuste_aprendido(categoria, ajuste):
    caminho = pasta_cliente(CLIENTE) / 'ajustes_aprendidos.json'
    dados = ler_json(caminho, {})
    dados[categoria] = {**dados.get(categoria, {}), **ajuste}
    gravar_json(caminho, dados)


def corrigir(conceito, ajustes_base, pasta, run_id):
    """Render + auditoria + autocorreção de UM conceito (até MAX_TENTATIVAS correções).
    Ajuste só é persistido se a categoria sumir na reauditoria."""
    ajustes = dict(ajustes_base)
    tentativas, pendentes = [], []
    render = auditoria = None
    for n in range(1, MAX_TENTATIVAS + 2):
        arquivo = pasta / f"{conceito['id']}-tentativa-{n}.png"
        render = ag.designer(conceito, ajustes, arquivo)
        auditoria = ag.auditor(render, conceito)
        categorias_atuais = {f for f, _ in auditoria['falhas']}
        for pend in pendentes:
            resolvida = pend['categoria'] not in categorias_atuais
            ag.atualizar_evidencia(CLIENTE, pend['registro_id'],
                                   'resolvida na reauditoria' if resolvida else 'NÃO resolvida na reauditoria')
            if resolvida:
                salvar_ajuste_aprendido(pend['categoria'], pend['ajuste'])
        pendentes = []
        tentativas.append({'tentativa': n, 'ajustes': dict(ajustes), 'status': auditoria['status'],
                           'falhas': auditoria['falhas'], 'evidencias': auditoria['evidencias']})
        if auditoria['status'] == 'PASS' or n > MAX_TENTATIVAS:
            break
        vistas = set()
        for falha, detalhe in auditoria['falhas']:
            if falha not in ag.CORRECOES or falha in vistas:
                continue
            vistas.add(falha)
            ajuste, regra_id = ag.CORRECOES[falha]
            ajustes.update(ajuste)
            registro, _ = ag.aprendiz(CLIENTE, run_id, (falha, detalhe), f'ajuste {ajuste}', regra_id,
                                      evidencia_antes=detalhe, evidencia_depois='aguardando reauditoria')
            pendentes.append({'categoria': falha, 'ajuste': ajuste, 'registro_id': registro['id']})
    return {'conceito': conceito, 'render': render, 'auditoria': auditoria, 'ajustes': ajustes,
            'tentativas': tentativas}


def executar(sessao):
    inicio = time.perf_counter()
    run_id = f"{datetime.now():%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:6]}"
    log = []

    # Etapa 1: recuperação do conhecimento
    conhecimento, origem_indice = carregar(CLIENTE)
    semear_historico()
    regras, _ = ag.regras_ativas(CLIENTE)
    aprendidos = ajustes_aprendidos()
    log.append({'etapa': 'recuperacao', 'indice': origem_indice,
                'itens': len(conhecimento['itens']),
                'aprovados': sum(1 for i in conhecimento['itens'] if i['status'] == 'aprovado'),
                'contraditorios': [i['id'] for i in conhecimento['itens'] if i['status'] == 'contraditório'],
                'nao_validados': [i['id'] for i in conhecimento['itens'] if i['status'] == 'não validado'],
                'regras': [r['id'] for r in regras], 'ajustes_aprendidos_aplicados': aprendidos,
                'fontes_ausentes': conhecimento['fontes_ausentes']})

    # Etapa 2: estratégia e propostas
    est = ag.estrategista({'cliente': CLIENTE, 'universo': 'IA e automação', 'formato': 'feed 1080x1350'})
    if est['status'] != 'SUCCESS':
        return {'status': est['status'], 'detalhe': est}
    historico = ler_jsonl(pasta_cliente(CLIENTE) / 'historico_producao.jsonl')
    marca = ler_json(pasta_cliente(CLIENTE) / 'brand_dna.json', {})
    import fornecedores
    fornecedor = fornecedores.obter()
    try:
        propostas = fornecedor.propor({'arquivo': str(pasta_cliente(CLIENTE) / 'propostas_conceitos.json')})
    except FileNotFoundError:
        propostas = None
    dc = ag.diretor_criativo(est, historico, propostas)
    if dc['status'] != 'SUCCESS':
        return {'status': dc['status'], 'detalhe': dc.get('motivo', 'sem textos novos'),
                'acao_humana': 'fornecer novas propostas (fornecedor de IA)'}
    val = ag.validar_conceitos(dc['conceitos'], historico, marca)
    log.append({'etapa': 'validacao_conceitos', 'origem': dc['origem'], 'fornecedor': fornecedor.nome, **val})
    if not val['ok']:
        return {'status': 'ERROR', 'detalhe': val['problemas']}

    ajustes_base = {}
    for ajuste in aprendidos.values():
        ajustes_base.update(ajuste)
    pontuacoes = [ag.pontuar_conceito(c, CLIENTE, ajustes_base) for c in dc['conceitos']]
    niveis_c = {c['id']: ag.nivel_c(c, est, marca) for c in dc['conceitos']}
    log.append({'etapa': 'conceitos', 'pontuacoes': pontuacoes, 'nivel_c': niveis_c})
    validos = {p['id'] for p in pontuacoes if p['aprovado_na_especificacao']}
    if not validos:
        return {'status': 'ERROR', 'detalhe': 'nenhum conceito atingiu o critério da SPEC'}

    # Etapa 3: render e autocorreção de CADA proposta, depois seleção
    pasta_run = SAIDA / run_id / 'conceitos'
    resultados = {}
    comparativo = []
    for c in dc['conceitos']:
        if c['id'] not in validos:
            continue
        r = corrigir(c, ajustes_base, pasta_run, run_id)
        resultados[c['id']] = r
        comparativo.append({'id': c['id'], 'nome': c['nome'], 'status_final': r['auditoria']['status'],
                            'tentativas': [(t['tentativa'], t['status'], [f[0] for f in t['falhas']])
                                           for t in r['tentativas']],
                            'nivel_c': niveis_c[c['id']]['aprovado']})
    log.append({'etapa': 'autocorrecao_por_conceito', 'comparativo': comparativo,
                'diversidade': val['diversidade']})

    passam = [i for i, r in resultados.items()
              if r['auditoria']['status'] == 'PASS' and niveis_c[i]['aprovado']]
    candidatos = passam or list(resultados)
    pont = {p['id']: p for p in pontuacoes}
    escolhido_id = max(candidatos, key=lambda i: pont[i]['score'])
    escolhido = resultados[escolhido_id]
    conceito = escolhido['conceito']
    cop = ag.copywriter(conceito)
    if cop['status'] != 'SUCCESS':
        return {'status': 'ERROR', 'detalhe': cop['achados']}

    # Etapa 4: entrega (sem publicar)
    auditoria = escolhido['auditoria']
    render = escolhido['render']
    pasta_run = SAIDA / run_id
    final = pasta_run / 'post-final.png'
    final.write_bytes(Path(render['arquivo']).read_bytes())
    legenda = (f"{' '.join(conceito['titulo'])} {conceito['subtitulo']}\n\n"
               f"{conceito['cta']}\n\n#Tecnologia #Inovacao #Automacao")
    (pasta_run / 'legenda.txt').write_text(legenda, encoding='utf-8')
    nivel_c_final = niveis_c[escolhido_id]
    if auditoria['status'] != 'PASS':
        status = 'REPROVADO_PELO_AUDITOR'
    elif not nivel_c_final['aprovado']:
        status = 'REVISAO_NECESSARIA_NIVEL_C'
    else:
        status = 'AGUARDANDO_APROVACAO_HUMANA'
    relatorio = {'run_id': run_id, 'sessao': sessao, 'cliente': CLIENTE, 'status': status,
                 'conceito_escolhido': conceito, 'pontuacoes': pontuacoes,
                 'copy_checagem': cop, 'tentativas': escolhido['tentativas'], 'auditoria_final': auditoria,
                 'auditoria_visual': {'nivel_A': auditoria['status'],
                                      'nivel_B': 'pendente: inspeção visual do PNG antes da aprovação',
                                      'nivel_C': nivel_c_final},
                 'comparativo_conceitos': comparativo,
                 'arquivo_final': str(final.relative_to(RAIZ)), 'legenda': legenda,
                 'tempo_segundos': round(time.perf_counter() - inicio, 2), 'custo_api_usd': 0,
                 'intervencoes_humanas_antes_da_entrega': 0, 'log': log}
    gravar_json(pasta_run / 'relatorio.json', relatorio)
    anexar_jsonl(pasta_cliente(CLIENTE) / 'historico_producao.jsonl',
                 {'origem': 'producao', 'run_id': run_id, 'sessao': sessao, 'titulo': ' '.join(conceito['titulo']),
                  'subtitulo': conceito['subtitulo'], 'layout': conceito['layout'], 'status': status,
                  'hash_final': auditoria['hash_arquivo'], 'quando': datetime.now().isoformat(timespec='seconds')})
    return relatorio


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--sessao', default='1')
    args = ap.parse_args()
    r = executar(args.sessao)
    resumo = {k: r.get(k) for k in ('run_id', 'status', 'tempo_segundos', 'custo_api_usd',
                                    'intervencoes_humanas_antes_da_entrega', 'arquivo_final')}
    if 'conceito_escolhido' in r:
        resumo['conceito'] = r['conceito_escolhido']['id'] + ' ' + r['conceito_escolhido']['nome']
        resumo['comparativo'] = r['comparativo_conceitos']
    print(json.dumps(resumo, ensure_ascii=False, indent=2))
