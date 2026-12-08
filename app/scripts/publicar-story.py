import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import uuid
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PASTA = RAIZ / 'app' / 'pacotes' / 'posts-prontos' / 'stories'
ESTADO = RAIZ / 'app' / 'pacotes' / 'stories-publicados.json'
LOG = RAIZ / 'app' / 'pacotes' / 'stories-publicados.log'
ORDEM = [f'S{n:02d}' for n in range(1, 22) if n not in (19, 21)]
GRAPH = 'https://graph.facebook.com/v19.0'
IG_ID = None
TOKEN = None


def carregar_env():
    env = {}
    for linha in (RAIZ / '.env').read_text(encoding='utf-8').splitlines():
        if '=' in linha and not linha.strip().startswith('#'):
            k, _, v = linha.partition('=')
            env[k.strip()] = v.strip()
    return env


def log(msg):
    linha = f'{datetime.now():%Y-%m-%d %H:%M:%S} {msg}'
    print(linha, flush=True)
    with LOG.open('a', encoding='utf-8') as f:
        f.write(linha + '\n')


FIM = datetime(2026, 12, 1, 23, 59, 59)


def proximo():
    feitos = json.loads(ESTADO.read_text(encoding='utf-8')) if ESTADO.exists() else []
    if datetime.now() > FIM:
        return None, feitos
    disponiveis = [i for i in ORDEM if (PASTA / f'{i}.png').exists()]
    contagem = {i: 0 for i in disponiveis}
    for f in feitos:
        if f['id'] in contagem:
            contagem[f['id']] += 1
    if not disponiveis:
        return None, feitos
    escolhido = min(disponiveis, key=lambda i: (contagem[i], disponiveis.index(i)))
    return escolhido, feitos


def hospedar(arquivo):
    boundary = uuid.uuid4().hex
    corpo = (
        f'--{boundary}\r\nContent-Disposition: form-data; name="reqtype"\r\n\r\nfileupload\r\n'
        f'--{boundary}\r\nContent-Disposition: form-data; name="time"\r\n\r\n24h\r\n'
        f'--{boundary}\r\nContent-Disposition: form-data; name="fileToUpload"; filename="{arquivo.name}"\r\n'
        f'Content-Type: image/png\r\n\r\n'
    ).encode() + arquivo.read_bytes() + f'\r\n--{boundary}--\r\n'.encode()
    req = urllib.request.Request('https://litterbox.catbox.moe/resources/internals/api.php', data=corpo,
                                 headers={'content-type': f'multipart/form-data; boundary={boundary}'})
    url = urllib.request.urlopen(req, timeout=120).read().decode().strip()
    if not url.startswith('https://'):
        raise RuntimeError(f'upload falhou: {url[:120]}')
    return url


def chamar(metodo, caminho, dados=None):
    dados = dict(dados or {})
    url = f'{GRAPH}/{caminho}'
    cabecalhos = {'Authorization': f'Bearer {TOKEN}'}
    if metodo == 'GET':
        if dados:
            url += '?' + urllib.parse.urlencode(dados)
        req = urllib.request.Request(url, headers=cabecalhos)
    else:
        req = urllib.request.Request(url, data=urllib.parse.urlencode(dados).encode(), headers=cabecalhos)
    return json.loads(urllib.request.urlopen(req, timeout=120).read())


APROVACOES = RAIZ / 'app' / 'pacotes' / 'aprovacoes'


def verificar_aprovacao(arquivo, id_):
    """Publicação só é liberada com aprovação humana registrada para o hash exato do arquivo."""
    registro = APROVACOES / f'{id_}.json'
    if not registro.exists():
        return False, f'sem aprovação registrada para {id_}'
    dados = json.loads(registro.read_text(encoding='utf-8'))
    if dados.get('status') != 'APROVADO' or not dados.get('aprovado_por'):
        return False, f'aprovação de {id_} incompleta'
    atual = hashlib.sha256(arquivo.read_bytes()).hexdigest()
    if dados.get('sha256') != atual:
        return False, f'arquivo de {id_} alterado após a aprovação (hash divergente)'
    return True, 'aprovação válida'


FLUXO_DESATIVADO = True  # Fluxo antigo com data fixa (01/12). Preservado para auditoria.
# Substituído por app/agencia/publicacao (fila persistente, executor e reconciliação).


def main():
    global IG_ID, TOKEN
    if FLUXO_DESATIVADO:
        log('Fluxo antigo desativado (data fixa). Use app/agencia/publicacao/executor.py.')
        return 2  # mesmo código de 'bloqueado' usado pelo gate: nada publicado
    env = carregar_env()
    TOKEN = env['INSTAGRAM_ACCESS_TOKEN']
    IG_ID = env['INSTAGRAM_BUSINESS_ID']
    dry = '--dry-run' in sys.argv

    id_, feitos = proximo()
    if id_ is None:
        log('Sem stories pendentes. Nada a publicar.')
        return 0
    arquivo = PASTA / f'{id_}.png'
    ok, motivo = verificar_aprovacao(arquivo, id_)
    if not ok:
        log(f'BLOQUEADO {id_}: {motivo}. Nada publicado.')
        return 2
    if dry:
        log(f'[dry-run] próximo story: {id_} ({arquivo.name}), {motivo}')
        return 0

    log(f'Publicando {id_}...')
    url = hospedar(arquivo)
    container = chamar('POST', f'{IG_ID}/media', {'media_type': 'STORIES', 'image_url': url})['id']
    for _ in range(12):
        status = chamar('GET', container, {'fields': 'status_code'}).get('status_code')
        if status == 'FINISHED':
            break
        if status == 'ERROR':
            raise RuntimeError(f'container com erro: {status}')
        time.sleep(5)
    else:
        raise RuntimeError('container não ficou pronto a tempo')
    post = chamar('POST', f'{IG_ID}/media_publish', {'creation_id': container})['id']
    feitos.append({'id': id_, 'post_id': post, 'quando': datetime.now().isoformat(timespec='seconds'), 'url_hospedagem': url})
    ESTADO.write_text(json.dumps(feitos, ensure_ascii=False, indent=2), encoding='utf-8')
    log(f'Publicado {id_} (post {post}).')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:
        log(f'ERRO: {e}')
        sys.exit(1)
