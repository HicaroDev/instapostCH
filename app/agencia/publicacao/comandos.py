"""Interpretação e execução de comandos naturais vindos do Telegram.

Cada comando passa primeiro pela checagem de usuário autorizado. Comandos de escrita
(poste, pausar, cancelar, alterar intervalo) só são aceitos desses usuários.
Perguntas só são feitas quando falta informação que o contexto não resolve.
"""
import re
from datetime import timedelta

from . import aprovacao, config, estado, fila, ingestao


def interpretar(texto):
    t = ' '.join(texto.lower().split())
    if re.search(r'\bpause\b|\bpausar\b|\bpare as publica', t):
        return {'acao': 'pausar'}
    if re.search(r'\bcontinue\b|\bcontinuar\b|\bretome\b|\bretomar\b', t):
        return {'acao': 'continuar'}
    if re.search(r'cancele a pr[oó]xima|cancelar a pr[oó]xima|cancela a pr[oó]xima', t):
        return {'acao': 'cancelar_proxima'}
    if re.search(r'o que falta|pendentes|o que falta publicar', t):
        return {'acao': 'pendentes'}
    if re.search(r'j[aá] foi publicado|publicados|o que j[aá] saiu', t):
        return {'acao': 'publicados'}
    m = re.search(r'(?:altere|mude|troque)\b.*?intervalo.*?(\d+)\s*min', t)
    if m:
        return {'acao': 'alterar_intervalo', 'minutos': int(m.group(1))}
    m = re.search(r'publique a cada|a cada\s+\d+\s*(?:min|minuto|minutos|h|hora|horas)', t)
    if m:
        return {'acao': 'intervalo', 'minutos': fila.interpretar_intervalo(t)}
    m = re.search(r'\b(lote\s+(l\d{3}))\b', t)
    lote = m.group(2).upper() if m else None
    if re.search(r'poste|pode postar|confirmo a publica|publique essa|publique esta|publique a sequ|publique os', t):
        return {'acao': 'poste', 'lote': lote, 'tipo': 'STORIES' if 'story' in t or 'stories' in t else None}
    if re.search(r'comece|come[cç]a|inicie|daqui a|em \d+\s*min', t):
        return {'acao': 'inicio', 'texto': t}
    return {'acao': 'desconhecido'}


def executar(texto, user_id, agora=None, arquivo_fila=None, arquivo_estado=None, arquivo_aprovacoes=None,
             autorizados=None, msg_id=None):
    """Retorna dict com 'resposta' (texto para o Telegram) e 'ok'. Caminhos vêm de config em tempo de execução."""
    agora = agora or config.agora_zurich()
    arquivo_fila = arquivo_fila or config.ARQUIVO_FILA
    arquivo_estado = arquivo_estado or config.ESTADO
    arquivo_aprovacoes = arquivo_aprovacoes or config.ARQUIVO_APROVACOES
    autorizados = config.usuarios_autorizados() if autorizados is None else autorizados
    cmd = interpretar(texto)
    if int(user_id) not in autorizados:
        return {'ok': False, 'resposta': 'Não autorizado. O comando foi ignorado.', 'acao': cmd['acao']}

    acao = cmd['acao']
    if acao == 'desconhecido':
        return {'ok': False, 'resposta': 'Não entendi o comando. Exemplos: "poste essa sequência", '
                '"comece daqui a 15 minutos", "publique a cada 28 minutos".', 'acao': acao}
    if acao == 'pausar':
        estado.atualizar(arquivo_estado, pausado=True)
        return {'ok': True, 'resposta': 'Publicações pausadas.', 'acao': acao}
    if acao == 'continuar':
        estado.atualizar(arquivo_estado, pausado=False)
        return {'ok': True, 'resposta': 'Publicações retomadas.', 'acao': acao}
    if acao == 'cancelar_proxima':
        return _cancelar_proxima(arquivo_fila)
    if acao == 'pendentes':
        return _listar(arquivo_fila, 'pendente', 'Aguardando publicação')
    if acao == 'publicados':
        return _listar(arquivo_fila, 'publicado', 'Já publicados')
    if acao == 'alterar_intervalo':
        return _alterar_intervalo(cmd['minutos'], arquivo_fila, arquivo_estado)
    if acao == 'intervalo':
        estado.atualizar(arquivo_estado, intervalo_min=cmd['minutos'])
        return _tentar_agendar(user_id, agora, arquivo_fila, arquivo_estado, arquivo_aprovacoes, msg_id,
                               cabecalho=f'Intervalo definido: {cmd["minutos"]} min.')
    if acao == 'inicio':
        inicio = fila.interpretar_inicio(_trecho_horario(cmd['texto']), agora)
        estado.atualizar(arquivo_estado, plano_inicio=inicio.isoformat(timespec='seconds'))
        return _tentar_agendar(user_id, agora, arquivo_fila, arquivo_estado, arquivo_aprovacoes, msg_id,
                               cabecalho=f'Início calculado: {inicio:%d/%m %H:%M}.')
    if acao == 'poste':
        e = estado.carregar(arquivo_estado)
        lote = cmd['lote'] or e.get('ultimo_lote')
        if not lote:
            return {'ok': False, 'resposta': 'Não há mídias recebidas para publicar.', 'acao': acao}
        midias = ingestao.midias_do_lote(lote)
        if not midias:
            return {'ok': False, 'resposta': f'O lote {lote} não tem mídias.', 'acao': acao}
        aprovacao.aprovar_lote([m['caminho'] for m in midias], aprovado_por=str(user_id),
                               origem=f'telegram:{msg_id}', lote_id=lote, arquivo=arquivo_aprovacoes)
        estado.atualizar(arquivo_estado, plano_lote=lote, plano_aprovado=True)
        return _tentar_agendar(user_id, agora, arquivo_fila, arquivo_estado, arquivo_aprovacoes, msg_id,
                               cabecalho=f'Lote {lote} aprovado: {len(midias)} mídias.')
    return {'ok': False, 'resposta': 'Comando não tratado.', 'acao': acao}


def _trecho_horario(texto):
    m = re.search(r'(?:em|daqui a)\s+\d+\s*(?:min|minuto|minutos|h|hora|horas)', texto)
    if m:
        return m.group(0)
    m = re.search(r'\d{1,2}:\d{2}', texto)
    if m:
        return m.group(0)
    return 'agora'


def _tentar_agendar(user_id, agora, arquivo_fila, arquivo_estado, arquivo_aprovacoes, msg_id, cabecalho=''):
    """Agenda assim que houver lote aprovado, início e intervalo. Sem perguntas redundantes."""
    e = estado.carregar(arquivo_estado)
    faltando = []
    if not e.get('plano_aprovado'):
        faltando.append('aprovação da sequência')
    if not e.get('plano_inicio'):
        faltando.append('horário de início')
    if not e.get('intervalo_min'):
        faltando.append('intervalo entre publicações')
    if faltando:
        return {'ok': True, 'acao': 'agendamento', 'resposta': f'{cabecalho} Aguardando: {", ".join(faltando)}.'}

    midias = ingestao.midias_do_lote(e['plano_lote'])
    inicio = _parse_iso(e['plano_inicio'])
    criados = []
    for idx, m in enumerate(midias):
        tipo = config.TIPO_PADRAO_VIDEO if m['tipo'] == 'video' else config.TIPO_PADRAO_FOTO
        quando = inicio + timedelta(minutes=idx * e['intervalo_min'])
        criados += fila.agendar_sequencia([{'sha256': m['sha256'], 'caminho': m['caminho']}],
                                          quando, 0, tipo, arquivo=arquivo_fila)
    linhas = [f'{c["agendado_para"][11:16]} {c["tipo"]} {_nome(c["caminho"])}' for c in criados]
    proxima = min((i for i in fila.carregar(arquivo_fila)['itens'] if i['status'] == 'pendente'),
                  key=lambda i: i['agendado_para'], default=None)
    resto = f'\nPróxima: {proxima["agendado_para"][11:16]} ({_nome(proxima["caminho"])}).' if proxima else ''
    corpo = '\n'.join(linhas) if linhas else 'Nenhum item novo (já estavam agendados).'
    return {'ok': True, 'acao': 'agendamento', 'agendados': criados,
            'resposta': f'{cabecalho} Agendados:\n{corpo}{resto}'}


def _cancelar_proxima(arquivo_fila):
    pend = [i for i in fila.carregar(arquivo_fila)['itens'] if i['status'] == 'pendente']
    if not pend:
        return {'ok': False, 'resposta': 'Não há publicação pendente para cancelar.', 'acao': 'cancelar_proxima'}
    prox = min(pend, key=lambda i: i['agendado_para'])
    fila.atualizar(prox['id'], arquivo=arquivo_fila, status='cancelado')
    return {'ok': True, 'resposta': f'Cancelada: {prox["agendado_para"][11:16]} {_nome(prox["caminho"])}.',
            'acao': 'cancelar_proxima'}


def _listar(arquivo_fila, status, titulo):
    itens = sorted((i for i in fila.carregar(arquivo_fila)['itens'] if i['status'] == status),
                   key=lambda i: i['agendado_para'])
    if not itens:
        return {'ok': True, 'resposta': f'{titulo}: nenhum item.', 'acao': status}
    linhas = [f'{i["agendado_para"][11:16]} {i["tipo"]} {_nome(i["caminho"])}' for i in itens]
    return {'ok': True, 'resposta': f'{titulo}:\n' + '\n'.join(linhas), 'acao': status}


def _alterar_intervalo(minutos, arquivo_fila, arquivo_estado):
    """Reajusta os pendentes mantendo a ordem: a partir do primeiro, cada um a 'minutos' do anterior."""
    dados = fila.carregar(arquivo_fila)
    pend = sorted((i for i in dados['itens'] if i['status'] == 'pendente'), key=lambda i: i['agendado_para'])
    estado.atualizar(arquivo_estado, intervalo_min=minutos)
    if not pend:
        return {'ok': True, 'resposta': f'Intervalo alterado para {minutos} min. Nada pendente.', 'acao': 'alterar_intervalo'}
    base = _parse_iso(pend[0]['agendado_para'])
    for idx, i in enumerate(pend):
        i['agendado_para'] = (base + timedelta(minutes=idx * minutos)).isoformat(timespec='seconds')
    fila.gravar_itens(dados, arquivo_fila)
    return {'ok': True, 'resposta': f'Intervalo alterado para {minutos} min. {len(pend)} pendentes reajustados.',
            'acao': 'alterar_intervalo'}


def _parse_iso(s):
    from datetime import datetime
    return datetime.fromisoformat(s)


def _nome(caminho):
    from pathlib import Path
    return Path(caminho).name
