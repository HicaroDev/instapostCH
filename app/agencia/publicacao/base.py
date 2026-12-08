"""Caminhos e utilidades compartilhados pelo pacote de publicação."""
import hashlib
import json
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
PASTA_DADOS = RAIZ / 'app' / 'pacotes' / 'publicacao'


def hash_arquivo(caminho):
    h = hashlib.sha256()
    with open(caminho, 'rb') as f:
        for bloco in iter(lambda: f.read(1 << 20), b''):
            h.update(bloco)
    return h.hexdigest()


def ler_json(caminho, padrao):
    caminho = Path(caminho)
    if not caminho.exists():
        return padrao
    return json.loads(caminho.read_text(encoding='utf-8'))


def gravar_json_atomico(caminho, dados):
    """Grava via arquivo temporário e os.replace, para sobreviver a interrupções."""
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    tmp = caminho.with_suffix(caminho.suffix + '.tmp')
    tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding='utf-8')
    os.replace(tmp, caminho)
