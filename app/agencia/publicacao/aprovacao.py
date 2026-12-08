"""Aprovação explícita vinculada ao hash exato do arquivo.

O hash identifica o arquivo aprovado. Não é autorização: a autorização vem do Hícaro
no chat e é registrada aqui. Se o arquivo mudar, o hash muda e a aprovação não vale mais.
"""
import uuid
from datetime import datetime
from pathlib import Path

from .base import PASTA_DADOS, hash_arquivo, ler_json, gravar_json_atomico

APROVACOES = PASTA_DADOS / 'aprovacoes.json'


def aprovar_lote(caminhos, aprovado_por, origem, lote_id=None, arquivo=None):
    """Registra aprovação para uma lista de arquivos. Não estende a arquivos futuros."""
    arquivo = arquivo or _arquivo_padrao()
    dados = ler_json(arquivo, {'registros': {}})
    lote = lote_id or uuid.uuid4().hex[:8]
    agora = datetime.now().isoformat(timespec='seconds')
    for c in caminhos:
        sha = hash_arquivo(c)
        dados['registros'][sha] = {
            'caminho': str(c),
            'lote': lote,
            'aprovado_por': aprovado_por,
            'origem': origem,
            'aprovado_em': agora,
        }
    gravar_json_atomico(arquivo, dados)
    return lote


def _arquivo_padrao():
    from . import config
    return config.ARQUIVO_APROVACOES


def verificar(caminho, arquivo=None):
    """Retorna (ok, motivo). Recalcula o hash: alteração do arquivo invalida a aprovação."""
    arquivo = arquivo or _arquivo_padrao()
    caminho = Path(caminho)
    if not caminho.exists():
        return False, 'arquivo inexistente'
    sha = hash_arquivo(caminho)
    registros = ler_json(arquivo, {'registros': {}})['registros']
    if sha not in registros:
        return False, 'sem aprovação para este conteúdo (arquivo novo ou alterado)'
    r = registros[sha]
    if not r.get('aprovado_por'):
        return False, 'aprovação incompleta'
    return True, f"aprovado por {r['aprovado_por']} (lote {r['lote']})"
