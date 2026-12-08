"""Fila persistente de publicação, sem datas fixas de validade.

Estados: pendente -> enviando -> publicado | falhou | incerto.
'incerto' = o processo parou após enviar algo e não há como confirmar: exige checagem humana,
nunca é reenviado automaticamente (evita publicação duplicada).
"""
import re
import uuid
from datetime import datetime, timedelta

from .base import PASTA_DADOS, ler_json, gravar_json_atomico

FILA = PASTA_DADOS / 'fila.json'
TIPOS_VALIDOS = {'STORIES', 'FEED', 'REELS'}


def interpretar_inicio(texto, agora):
    """'em 15 minutos', 'daqui a 2 horas', 'agora', 'HH:MM' -> datetime."""
    t = texto.lower().strip()
    if t in ('agora', 'já', 'ja'):
        return agora
    m = re.search(r'(?:em|daqui a)\s+(\d+)\s*(min|minuto|minutos|h|hora|horas)', t)
    if m:
        n = int(m.group(1))
        delta = timedelta(hours=n) if m.group(2).startswith('h') else timedelta(minutes=n)
        return agora + delta
    m = re.search(r'(\d{1,2}):(\d{2})', t)
    if m:
        h, mi = int(m.group(1)), int(m.group(2))
        alvo = agora.replace(hour=h, minute=mi, second=0, microsecond=0)
        return alvo if alvo > agora else alvo + timedelta(days=1)
    raise ValueError(f'horário não reconhecido: {texto!r}')


def interpretar_intervalo(texto):
    """'a cada 28 minutos' -> 28 (minutos)."""
    m = re.search(r'a cada\s+(\d+)\s*(min|minuto|minutos|h|hora|horas)', texto.lower())
    if not m:
        raise ValueError(f'intervalo não reconhecido: {texto!r}')
    n = int(m.group(1))
    return n * 60 if m.group(2).startswith('h') else n


def carregar(arquivo=FILA):
    return ler_json(arquivo, {'itens': []})


def _salvar(dados, arquivo):
    gravar_json_atomico(arquivo, dados)


def agendar_sequencia(itens, inicio, intervalo_min, tipo, arquivo=FILA):
    """itens: lista de dicts com sha256, caminho. Agenda na ordem recebida, a cada intervalo.
    Não reagenda um sha256 que já esteja pendente, enviando ou publicado."""
    if tipo not in TIPOS_VALIDOS:
        raise ValueError(f'tipo inválido: {tipo}')
    dados = carregar(arquivo)
    ativos = {i['sha256'] for i in dados['itens'] if i['status'] in ('pendente', 'enviando', 'publicado', 'incerto')}
    criados = []
    quando = inicio
    for it in itens:
        if it['sha256'] in ativos:
            continue
        registro = {
            'id': uuid.uuid4().hex[:10],
            'sha256': it['sha256'],
            'caminho': it['caminho'],
            'tipo': tipo,
            'agendado_para': quando.isoformat(timespec='seconds'),
            'status': 'pendente',
            'tentativas': 0,
            'post_id': None,
            'erro': None,
        }
        dados['itens'].append(registro)
        criados.append(registro)
        quando = quando + timedelta(minutes=intervalo_min)
    _salvar(dados, arquivo)
    return criados


def devidos(agora, arquivo=FILA):
    dados = carregar(arquivo)
    res = [i for i in dados['itens']
           if i['status'] in ('pendente', 'falhou')
           and datetime.fromisoformat(i['agendado_para']) <= agora]
    return sorted(res, key=lambda i: i['agendado_para'])


def gravar_itens(dados, arquivo=FILA):
    """Persiste uma fila já modificada em memória (usado ao reajustar horários)."""
    _salvar(dados, arquivo)


def atualizar(item_id, arquivo=FILA, **campos):
    dados = carregar(arquivo)
    for i in dados['itens']:
        if i['id'] == item_id:
            i.update(campos)
            _salvar(dados, arquivo)
            return i
    raise KeyError(item_id)


def recuperar_interrompidos(arquivo=FILA):
    """Ao iniciar, itens que estavam 'enviando' viram 'incerto' (não reenviar automaticamente)."""
    dados = carregar(arquivo)
    trocados = 0
    for i in dados['itens']:
        if i['status'] == 'enviando':
            i['status'] = 'incerto'
            i['erro'] = 'interrompido durante o envio: verificar no Instagram antes de reenviar'
            trocados += 1
    if trocados:
        _salvar(dados, arquivo)
    return trocados
