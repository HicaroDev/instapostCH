"""Ponto único de entrada para mensagens do Telegram.

Cada mensagem recebida (texto ou mídia) passa aqui. Mídia vai para o registro e para o lote;
texto vai para o interpretador de comandos. A resposta sai pronta para o Telegram.
"""
from . import comandos, config, ingestao


def processar(msg, agora=None, autorizados=None):
    """msg: {message_id, user_id, date, text?, path?, media_group_id?}. Retorna {'tipo', 'texto', 'ok'}."""
    if msg.get('path'):
        res = ingestao.ingerir(msg, autorizados=autorizados)
        return {'tipo': 'midia', 'ok': res['ok'], 'texto': ingestao.texto_recebimento(res), 'detalhe': res}
    texto = (msg.get('text') or '').strip()
    if not texto:
        return {'tipo': 'vazio', 'ok': False, 'texto': 'Mensagem vazia.', 'detalhe': None}
    res = comandos.executar(texto, msg['user_id'], agora=agora, msg_id=msg['message_id'],
                            autorizados=autorizados)
    return {'tipo': 'comando', 'ok': res['ok'], 'texto': res['resposta'], 'detalhe': res}
