"""Registro persistente de mídias recebidas, preservando a ordem de chegada."""
import json
from datetime import datetime
from pathlib import Path

from .base import PASTA_DADOS, hash_arquivo

LEDGER = PASTA_DADOS / 'midias.jsonl'
TIPOS = {'.png': 'imagem', '.jpg': 'imagem', '.jpeg': 'imagem', '.mp4': 'video'}


def _ler():
    if not LEDGER.exists():
        return []
    return [json.loads(l) for l in LEDGER.read_text(encoding='utf-8').splitlines() if l.strip()]


def registrar(caminho, origem_msg_id=None, ledger=LEDGER):
    """Registra um arquivo. Se o mesmo conteúdo (hash) já existe, devolve o registro existente."""
    caminho = Path(caminho)
    if not caminho.exists():
        raise FileNotFoundError(caminho)
    sha = hash_arquivo(caminho)
    existentes = _ler_de(ledger)
    for r in existentes:
        if r['sha256'] == sha:
            return r
    registro = {
        'seq': len(existentes) + 1,
        'sha256': sha,
        'caminho': str(caminho),
        'tipo': TIPOS.get(caminho.suffix.lower(), 'desconhecido'),
        'origem_msg_id': origem_msg_id,
        'registrado_em': datetime.now().isoformat(timespec='seconds'),
    }
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open('a', encoding='utf-8') as f:
        f.write(json.dumps(registro, ensure_ascii=False) + '\n')
    return registro


def _ler_de(ledger):
    if not ledger.exists():
        return []
    return [json.loads(l) for l in ledger.read_text(encoding='utf-8').splitlines() if l.strip()]


def listar(ledger=LEDGER):
    """Mídias na ordem de recebimento."""
    return sorted(_ler_de(ledger), key=lambda r: r['seq'])
