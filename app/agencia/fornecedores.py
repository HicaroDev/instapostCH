"""Interface de fornecedor de IA. Trocar de fornecedor não perde conhecimento:
o conhecimento fica em app/agencia/conhecimento/ e app/agencia/memoria/. O fornecedor só produz textos
e propostas, que passam pelas mesmas validações locais, qualquer que seja a origem.

Fornecedor pago (api_paga) só funciona com autorizado_pago=true em memoria/fornecedor.json.
Nenhum serviço é instalado ou contratado por este módulo.
"""
import json
import os
import sys
import urllib.request
from abc import ABC, abstractmethod
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from memoria import RAIZ, ler_json, gravar_json  # noqa: E402

CONFIG = RAIZ / 'app' / 'agencia' / 'memoria' / 'fornecedor.json'
CONFIG_PADRAO = {'ativo': 'sessao', 'autorizado_pago': False}


class Fornecedor(ABC):
    nome = 'base'
    pago = False

    @abstractmethod
    def disponivel(self):
        """Retorna (bool, descrição)."""

    @abstractmethod
    def propor(self, contexto):
        """Recebe contexto (cliente, objetivo, Brand DNA resumido, skills) e retorna dict de propostas."""


class FornecedorSessao(Fornecedor):
    """O modelo desta sessão escreve os lotes em memoria/<cliente>/propostas_*.json; aqui lemos o lote."""
    nome = 'sessao'

    def disponivel(self):
        return True, 'modelo da sessão atual (sem custo adicional); lotes salvos em memoria/nex/'

    def propor(self, contexto):
        dados = ler_json(Path(contexto['arquivo']), None)
        if not dados:
            raise FileNotFoundError(f"lote ausente: {contexto['arquivo']}")
        return dados


class FornecedorOllama(Fornecedor):
    """Modelo local via Ollama (http://127.0.0.1:11434). Não instala nada."""
    nome = 'ollama_local'
    url = 'http://127.0.0.1:11434'

    def disponivel(self):
        try:
            with urllib.request.urlopen(self.url + '/api/tags', timeout=2) as r:
                modelos = json.loads(r.read().decode('utf-8')).get('models', [])
            return bool(modelos), f"{len(modelos)} modelo(s) local(is)"
        except Exception:
            return False, 'Ollama não está respondendo em 127.0.0.1:11434'

    def propor(self, contexto):
        ok, motivo = self.disponivel()
        if not ok:
            raise ConnectionError(motivo)
        modelo = contexto.get('modelo')
        corpo = json.dumps({'model': modelo, 'prompt': contexto['prompt'], 'stream': False, 'format': 'json'}).encode('utf-8')
        req = urllib.request.Request(self.url + '/api/generate', data=corpo, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(json.loads(r.read().decode('utf-8'))['response'])


class FornecedorApiPaga(Fornecedor):
    """API paga. Bloqueada até autorização explícita de orçamento."""
    nome = 'api_paga'
    pago = True

    def disponivel(self):
        return False, 'bloqueado: exige autorização de orçamento do usuário'

    def propor(self, contexto):
        raise PermissionError('API paga sem autorização de orçamento')


MAPA = {'sessao': FornecedorSessao, 'ollama_local': FornecedorOllama, 'api_paga': FornecedorApiPaga}


def configuracao():
    cfg = ler_json(CONFIG, None)
    if cfg is None:
        gravar_json(CONFIG, CONFIG_PADRAO)
        cfg = dict(CONFIG_PADRAO)
    return cfg


def obter(cfg=None):
    cfg = cfg or configuracao()
    if cfg['ativo'] not in MAPA:
        raise ValueError(f"fornecedor desconhecido: {cfg['ativo']}")
    fornecedor = MAPA[cfg['ativo']]()
    if fornecedor.pago and not cfg.get('autorizado_pago'):
        raise PermissionError('fornecedor pago sem autorizado_pago=true em memoria/fornecedor.json')
    return fornecedor


def inventario():
    """Verifica o que já existe na máquina, sem instalar nada."""
    itens = []
    for nome, classe in [('sessao', FornecedorSessao), ('ollama_local', FornecedorOllama), ('api_paga', FornecedorApiPaga)]:
        ok, motivo = classe().disponivel()
        itens.append({'ferramenta': nome, 'disponivel': ok, 'detalhe': motivo})
    try:
        import imageio_ffmpeg
        itens.append({'ferramenta': 'ffmpeg (via imageio-ffmpeg)', 'disponivel': True, 'detalhe': imageio_ffmpeg.get_ffmpeg_exe()})
    except Exception as e:
        itens.append({'ferramenta': 'ffmpeg', 'disponivel': False, 'detalhe': str(e)})
    for nome, caminho in [('Bahnschrift', 'C:/Windows/Fonts/bahnschrift.ttf'), ('Consola', 'C:/Windows/Fonts/consola.ttf'),
                          ('Segoe UI', 'C:/Windows/Fonts/segoeui.ttf')]:
        itens.append({'ferramenta': f'fonte {nome}', 'disponivel': os.path.exists(caminho), 'detalhe': caminho})
    return itens


if __name__ == '__main__':
    for linha in inventario():
        print(('OK ' if linha['disponivel'] else '-- ') + linha['ferramenta'] + ' | ' + linha['detalhe'])
