"""Recebimento de mídias do Telegram: registro persistente, ordem por message_id, lotes automáticos.

Uma mensagem do Telegram com foto/vídeo chega aqui com: message_id, user_id, date (unix),
media_group_id (álbum, opcional) e o caminho local já baixado pelo plugin.
Lote: mesmo media_group_id, ou mídias do mesmo usuário com até JANELA_LOTE_S segundos de diferença.
"""
import json
from datetime import datetime

from . import config, estado
from .base import ler_json, gravar_json_atomico
from .midias import registrar


def ingerir(msg, autorizados=None, ledger=None, arquivo_estado=None, arquivo_lotes=None):
    """Registra uma mídia. Retorna dict com o registro, o lote e quantas mídias o lote tem agora."""
    ledger = ledger or config.LEDGER_MIDIAS
    arquivo_estado = arquivo_estado or config.ESTADO
    arquivo_lotes = arquivo_lotes or config.LOTES
    autorizados = config.usuarios_autorizados() if autorizados is None else autorizados
    if int(msg['user_id']) not in autorizados:
        return {'ok': False, 'motivo': 'usuário não autorizado: mídia ignorada'}

    reg = registrar(msg['path'], origem_msg_id=msg['message_id'], ledger=ledger)
    reg['user_id'] = msg['user_id']
    reg['data_unix'] = msg['date']

    lotes = ler_json(arquivo_lotes, {'lotes': []})
    lote = _lote_para(msg, lotes['lotes'])
    if lote is None:
        lote = {'id': f"L{len(lotes['lotes']) + 1:03d}", 'user_id': msg['user_id'],
                'media_group_id': msg.get('media_group_id'), 'ultimo_date': msg['date'],
                'mensagens': []}
        lotes['lotes'].append(lote)
    if msg['message_id'] not in lote['mensagens']:
        lote['mensagens'].append(msg['message_id'])
    lote['ultimo_date'] = max(lote['ultimo_date'], msg['date'])
    gravar_json_atomico(arquivo_lotes, lotes)

    estado.atualizar(arquivo_estado, ultimo_lote=lote['id'])
    return {'ok': True, 'registro': reg, 'lote': lote['id'], 'tamanho_lote': len(lote['mensagens'])}


def _lote_para(msg, lotes):
    for lote in reversed(lotes):
        if msg.get('media_group_id') and lote['media_group_id'] == msg['media_group_id']:
            return lote
    if msg.get('media_group_id'):
        return None
    for lote in reversed(lotes):
        if (lote['user_id'] == msg['user_id'] and lote['media_group_id'] is None
                and abs(msg['date'] - lote['ultimo_date']) <= config.JANELA_LOTE_S):
            return lote
    return None


def midias_do_lote(lote_id, ledger=None, arquivo_lotes=None):
    """Mídias de um lote, na ordem original (message_id), sem repetir conteúdo."""
    ledger = ledger or config.LEDGER_MIDIAS
    arquivo_lotes = arquivo_lotes or config.LOTES
    lotes = ler_json(arquivo_lotes, {'lotes': []})['lotes']
    lote = next((l for l in lotes if l['id'] == lote_id), None)
    if lote is None:
        return []
    registros = [json.loads(l) for l in ledger.read_text(encoding='utf-8').splitlines() if l.strip()] \
        if ledger.exists() else []
    por_msg = {}
    for r in registros:
        por_msg.setdefault(r['origem_msg_id'], r)
    return [por_msg[m] for m in sorted(lote['mensagens']) if m in por_msg]


def texto_recebimento(res):
    """Mensagem curta para o Telegram após receber uma mídia."""
    if not res.get('ok'):
        return res.get('motivo', 'Mídia ignorada.')
    return (f"Recebida mídia {res['registro']['seq']} do lote {res['lote']} "
            f"({res['tamanho_lote']} no lote até agora).")
