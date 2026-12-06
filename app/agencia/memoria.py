"""Armazenamento persistente da agência (JSON e JSONL), por cliente.

Cada cliente fica isolado em app/agencia/memoria/<cliente_id>/.
Nada aqui depende da sessão, da persona ou do modelo de IA: são arquivos versionáveis.
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
MEMORIA = RAIZ / 'app' / 'agencia' / 'memoria'


def pasta_cliente(cliente_id):
    if not cliente_id.replace('-', '').isalnum():
        raise ValueError('client_id inválido')
    pasta = MEMORIA / cliente_id
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def ler_json(caminho, padrao):
    if not caminho.exists():
        return padrao
    return json.loads(caminho.read_text(encoding='utf-8'))


def gravar_json(caminho, dados):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding='utf-8')


def anexar_jsonl(caminho, registro):
    """Registro append-only: não reescreve nem apaga entradas anteriores."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open('a', encoding='utf-8') as f:
        f.write(json.dumps(registro, ensure_ascii=False) + '\n')


def ler_jsonl(caminho):
    if not caminho.exists():
        return []
    return [json.loads(l) for l in caminho.read_text(encoding='utf-8').splitlines() if l.strip()]
