"""Contexto persistente da operação: lote atual, intervalo, pausa e plano pendente."""
from .base import ler_json, gravar_json_atomico
from . import config


def carregar(arquivo=None):
    arquivo = arquivo or config.ESTADO
    return ler_json(arquivo, {'pausado': False, 'ultimo_lote': None, 'intervalo_min': None,
                              'plano': None, 'tipo_preferido': None})


def salvar(estado, arquivo=None):
    gravar_json_atomico(arquivo or config.ESTADO, estado)


def atualizar(arquivo=None, **campos):
    arquivo = arquivo or config.ESTADO
    e = carregar(arquivo)
    e.update(campos)
    salvar(e, arquivo)
    return e
