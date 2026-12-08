"""Configuração operacional da publicação (fuso, usuários autorizados, políticas)."""
from datetime import datetime
from zoneinfo import ZoneInfo

from .base import PASTA_DADOS, ler_json

FUSO = ZoneInfo('Europe/Zurich')
USUARIOS = PASTA_DADOS / 'usuarios.json'
ESTADO = PASTA_DADOS / 'estado.json'
LOCK = PASTA_DADOS / 'executor.lock'
ARQUIVO_FILA = PASTA_DADOS / 'fila.json'
ARQUIVO_APROVACOES = PASTA_DADOS / 'aprovacoes.json'
LEDGER_MIDIAS = PASTA_DADOS / 'midias.jsonl'
LOTES = PASTA_DADOS / 'lotes.json'

# Item agendado que ficou para trás (indisponibilidade) só é publicado se estiver dentro desta janela.
JANELA_ATRASO_MIN = 30
# Lock mais velho que isso é considerado abandonado (processo caiu).
LOCK_EXPIRA_MIN = 10
# Mídias do mesmo lote chegam em até esta janela (segundos) quando não são álbum.
JANELA_LOTE_S = 120
TIPO_PADRAO_FOTO = 'FEED'
TIPO_PADRAO_VIDEO = 'REELS'


def agora_zurich():
    """Hora local de Zurique, sem tzinfo (datetimes do sistema são naive nesse fuso)."""
    return datetime.now(FUSO).replace(tzinfo=None)


def usuarios_autorizados():
    return set(ler_json(USUARIOS, {'autorizados': []})['autorizados'])
