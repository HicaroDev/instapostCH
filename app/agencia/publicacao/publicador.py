"""Executa um item da fila: checa aprovação, envia com retentativas controladas, registra o resultado.

O cliente da API é injetado. Em modo seco (padrão) nada é enviado à Meta.
Erros 5xx e de rede são reenviados com espera crescente, mas só antes de criar o container:
depois que o container existe, uma falha vira 'incerto' para não duplicar a publicação.
"""
import time
from datetime import datetime

from . import aprovacao, fila

MAX_TENTATIVAS = 3
ESPERA_BASE_S = 5


class ErroTemporario(Exception):
    """Falha que vale reenviar (5xx, rede, timeout) antes de criar qualquer coisa na Meta."""


class ErroDefinitivo(Exception):
    """Falha que não deve ser reenviada automaticamente (4xx, mídia recusada)."""


def executar(item, cliente, agora=None, arquivo_fila=fila.FILA, espera=time.sleep):
    agora = agora or datetime.now()
    ok, motivo = aprovacao.verificar(item['caminho'])
    if not ok:
        fila.atualizar(item['id'], arquivo=arquivo_fila, status='falhou', erro=f'bloqueado: {motivo}')
        return 'bloqueado', motivo

    fila.atualizar(item['id'], arquivo=arquivo_fila, status='enviando', tentativas=item['tentativas'] + 1,
                   enviando_em=agora.isoformat(timespec='seconds'))

    container = None
    for tentativa in range(1, MAX_TENTATIVAS + 1):
        try:
            container = cliente.criar_container(item['tipo'], item['caminho'])
            break
        except ErroTemporario as e:
            if tentativa == MAX_TENTATIVAS:
                fila.atualizar(item['id'], arquivo=arquivo_fila, status='falhou',
                               erro=f'criação do container falhou após {MAX_TENTATIVAS} tentativas: {e}')
                return 'falhou', str(e)
            espera(ESPERA_BASE_S * 2 ** (tentativa - 1))
        except ErroDefinitivo as e:
            fila.atualizar(item['id'], arquivo=arquivo_fila, status='falhou', erro=str(e))
            return 'falhou', str(e)

    # A partir daqui existe um container na Meta. Falhas não são reenviadas automaticamente.
    try:
        cliente.aguardar_container(container)
        post_id = cliente.publicar(container)
    except Exception as e:
        fila.atualizar(item['id'], arquivo=arquivo_fila, status='incerto',
                       erro=f'falha após criar container {container}: {e}')
        return 'incerto', str(e)

    fila.atualizar(item['id'], arquivo=arquivo_fila, status='publicado', post_id=post_id,
                   erro=None, publicado_em=agora.isoformat(timespec='seconds'))
    return 'publicado', post_id


def rodar_devidos(cliente, agora=None, arquivo_fila=fila.FILA, espera=time.sleep):
    agora = agora or datetime.now()
    fila.recuperar_interrompidos(arquivo_fila)
    resultados = []
    for item in fila.devidos(agora, arquivo=arquivo_fila):
        resultados.append((item['id'],) + executar(item, cliente, agora, arquivo_fila, espera))
    return resultados


class ClienteSeco:
    """Simula a API. Não há chamada de rede. Usado por padrão e nos testes."""

    def __init__(self, relogio=None):
        self.relogio = relogio or datetime.now
        self.chamadas = []
        self.midias_na_conta = []  # simula GET /{conta}/media: dicts com id, timestamp, media_type

    def criar_container(self, tipo, caminho):
        self.chamadas.append(('criar', tipo, caminho))
        return f'seco-{len(self.chamadas)}'

    def aguardar_container(self, container):
        self.chamadas.append(('aguardar', container))

    def publicar(self, container):
        self.chamadas.append(('publicar', container))
        post = f'post-seco-{container}'
        self.midias_na_conta.append({'id': post, 'timestamp': self.relogio().isoformat(timespec='seconds'),
                                     'media_type': 'IMAGE'})
        return post

    def listar_midias(self):
        return list(self.midias_na_conta)
