"""Cliente real da Meta Graph API para Stories, Feed (imagem) e Reels (vídeo).

Só é usado quando PUBLICACAO_MODO=real está definido no ambiente. Sem isso, o sistema usa ClienteSeco.
Hospedagem: a Graph API exige URL pública da mídia; usa o mesmo host do script antigo (catbox).
Erros HTTP 5xx, de rede e timeout viram ErroTemporario; 4xx viram ErroDefinitivo.
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

from .base import RAIZ
from .publicador import ErroDefinitivo, ErroTemporario

GRAPH = 'https://graph.facebook.com/v19.0'
HOST_ARQUIVOS = 'https://litterbox.catbox.moe/resources/internals/api.php'


def carregar_env():
    env = {}
    for linha in (RAIZ / '.env').read_text(encoding='utf-8').splitlines():
        if '=' in linha and not linha.strip().startswith('#'):
            k, _, v = linha.partition('=')
            env[k.strip()] = v.strip()
    return env


def modo_real_ativo():
    return os.environ.get('PUBLICACAO_MODO', '').lower() == 'real'


class ClienteGraph:
    def __init__(self, token=None, conta_id=None):
        env = carregar_env() if token is None else {}
        self.token = token or env['INSTAGRAM_ACCESS_TOKEN']
        self.conta_id = conta_id or env['INSTAGRAM_BUSINESS_ID']

    def _chamar(self, metodo, caminho, dados=None):
        url = f'{GRAPH}/{caminho}'
        cab = {'Authorization': f'Bearer {self.token}'}
        if metodo == 'GET':
            if dados:
                url += '?' + urllib.parse.urlencode(dados)
            req = urllib.request.Request(url, headers=cab)
        else:
            req = urllib.request.Request(url, data=urllib.parse.urlencode(dados or {}).encode(), headers=cab)
        try:
            return json.loads(urllib.request.urlopen(req, timeout=120).read())
        except urllib.error.HTTPError as e:
            corpo = e.read().decode(errors='ignore')[:300]
            if e.code >= 500 or e.code == 429:
                raise ErroTemporario(f'HTTP {e.code}: {corpo}')
            raise ErroDefinitivo(f'HTTP {e.code}: {corpo}')
        except (urllib.error.URLError, TimeoutError) as e:
            raise ErroTemporario(f'rede: {e}')

    def hospedar(self, caminho):
        arquivo = Path(caminho)
        boundary = uuid.uuid4().hex
        corpo = (
            f'--{boundary}\r\nContent-Disposition: form-data; name="reqtype"\r\n\r\nfileupload\r\n'
            f'--{boundary}\r\nContent-Disposition: form-data; name="time"\r\n\r\n24h\r\n'
            f'--{boundary}\r\nContent-Disposition: form-data; name="fileToUpload"; filename="{arquivo.name}"\r\n'
            f'Content-Type: application/octet-stream\r\n\r\n'
        ).encode() + arquivo.read_bytes() + f'\r\n--{boundary}--\r\n'.encode()
        req = urllib.request.Request(HOST_ARQUIVOS, data=corpo,
                                     headers={'content-type': f'multipart/form-data; boundary={boundary}'})
        try:
            url = urllib.request.urlopen(req, timeout=180).read().decode().strip()
        except (urllib.error.URLError, TimeoutError) as e:
            raise ErroTemporario(f'hospedagem: {e}')
        if not url.startswith('https://'):
            raise ErroTemporario(f'hospedagem recusou: {url[:120]}')
        return url

    def criar_container(self, tipo, caminho):
        url = self.hospedar(caminho)
        dados = {'STORIES': {'media_type': 'STORIES', 'image_url': url},
                 'FEED': {'image_url': url},
                 'REELS': {'media_type': 'REELS', 'video_url': url}}[tipo]
        return self._chamar('POST', f'{self.conta_id}/media', dados)['id']

    def aguardar_container(self, container, tentativas=12, espera=5):
        import time
        for _ in range(tentativas):
            status = self._chamar('GET', container, {'fields': 'status_code'}).get('status_code')
            if status == 'FINISHED':
                return
            if status == 'ERROR':
                raise ErroDefinitivo('container com erro na Meta')
            time.sleep(espera)
        raise ErroTemporario('container não ficou pronto a tempo')

    def publicar(self, container):
        return self._chamar('POST', f'{self.conta_id}/media_publish', {'creation_id': container})['id']

    def listar_midias(self):
        """Leitura apenas: usada na reconciliação de envios incertos."""
        dados = self._chamar('GET', f'{self.conta_id}/media',
                             {'fields': 'id,timestamp,media_type', 'limit': 50})
        return dados.get('data', [])


def cliente_padrao():
    """Real só com PUBLICACAO_MODO=real. Caso contrário, simulado."""
    from .publicador import ClienteSeco
    return ClienteGraph() if modo_real_ativo() else ClienteSeco()
