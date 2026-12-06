import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
import uuid
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PASTA = RAIZ / 'app' / 'pacotes' / 'videos-stories'
ESTADO = RAIZ / 'app' / 'pacotes' / 'videos-publicados.json'
LOG = RAIZ / 'app' / 'pacotes' / 'stories-publicados.log'
GRAPH = 'https://graph.facebook.com/v19.0'


def carregar_env():
    env = {}
    for linha in (RAIZ / '.env').read_text(encoding='utf-8').splitlines():
        if '=' in linha and not linha.strip().startswith('#'):
            k, _, v = linha.partition('=')
            env[k.strip()] = v.strip()
    return env


def log(msg):
    linha = f'{datetime.now():%Y-%m-%d %H:%M:%S} [video] {msg}'
    print(linha, flush=True)
    with LOG.open('a', encoding='utf-8') as f:
        f.write(linha + '\n')


def hospedar(arquivo):
    boundary = uuid.uuid4().hex
    corpo = (
        f'--{boundary}\r\nContent-Disposition: form-data; name="reqtype"\r\n\r\nfileupload\r\n'
        f'--{boundary}\r\nContent-Disposition: form-data; name="time"\r\n\r\n24h\r\n'
        f'--{boundary}\r\nContent-Disposition: form-data; name="fileToUpload"; filename="{arquivo.name}"\r\n'
        f'Content-Type: video/mp4\r\n\r\n'
    ).encode() + arquivo.read_bytes() + f'\r\n--{boundary}--\r\n'.encode()
    req = urllib.request.Request('https://litterbox.catbox.moe/resources/internals/api.php', data=corpo,
                                 headers={'content-type': f'multipart/form-data; boundary={boundary}'})
    url = urllib.request.urlopen(req, timeout=300).read().decode().strip()
    if not url.startswith('https://'):
        raise RuntimeError(f'upload falhou: {url[:120]}')
    return url


def chamar(token, metodo, caminho, dados=None):
    dados = dict(dados or {})
    url = f'{GRAPH}/{caminho}'
    cabecalhos = {'Authorization': f'Bearer {token}'}
    if metodo == 'GET':
        if dados:
            url += '?' + urllib.parse.urlencode(dados)
        req = urllib.request.Request(url, headers=cabecalhos)
    else:
        req = urllib.request.Request(url, data=urllib.parse.urlencode(dados).encode(), headers=cabecalhos)
    return json.loads(urllib.request.urlopen(req, timeout=120).read())


APROVACOES = RAIZ / 'app' / 'pacotes' / 'aprovacoes'


def verificar_aprovacao(arquivo):
    """Publicação só é liberada com aprovação humana registrada para o hash exato do arquivo."""
    registro = APROVACOES / f'{arquivo.stem}.json'
    if not registro.exists():
        return False, f'sem aprovação registrada para {arquivo.name}'
    dados = json.loads(registro.read_text(encoding='utf-8'))
    if dados.get('status') != 'APROVADO' or not dados.get('aprovado_por'):
        return False, f'aprovação de {arquivo.name} incompleta'
    if dados.get('sha256') != hashlib.sha256(arquivo.read_bytes()).hexdigest():
        return False, f'arquivo {arquivo.name} alterado após a aprovação (hash divergente)'
    return True, 'aprovação válida'


def publicar(arquivo, env, dry=False):
    token = env['INSTAGRAM_ACCESS_TOKEN']
    ig = env['INSTAGRAM_BUSINESS_ID']
    ok, motivo = verificar_aprovacao(arquivo)
    if not ok:
        log(f'BLOQUEADO: {motivo}. Nada publicado.')
        raise RuntimeError(motivo)
    if dry:
        log(f'[dry-run] publicaria {arquivo.name} ({motivo})')
        return
    log(f'Publicando {arquivo.name}...')
    url = hospedar(arquivo)
    container = chamar(token, 'POST', f'{ig}/media',
                       {'media_type': 'STORIES', 'video_url': url})['id']
    for _ in range(40):
        status = chamar(token, 'GET', container, {'fields': 'status_code'}).get('status_code')
        if status == 'FINISHED':
            break
        if status == 'ERROR':
            raise RuntimeError(f'container com erro em {arquivo.name}')
        time.sleep(5)
    else:
        raise RuntimeError(f'container de {arquivo.name} não ficou pronto a tempo')
    post = chamar(token, 'POST', f'{ig}/media_publish', {'creation_id': container})['id']
    feitos = json.loads(ESTADO.read_text(encoding='utf-8')) if ESTADO.exists() else []
    feitos.append({'arquivo': arquivo.name, 'post_id': post,
                   'quando': datetime.now().isoformat(timespec='seconds'), 'url_hospedagem': url})
    ESTADO.write_text(json.dumps(feitos, ensure_ascii=False, indent=2), encoding='utf-8')
    log(f'Publicado {arquivo.name} (post {post}).')


def main():
    env = carregar_env()
    dry = '--dry-run' in sys.argv
    nomes = [a for a in sys.argv[1:] if not a.startswith('--')] or ['V01.mp4', 'V02.mp4']
    for nome in nomes:
        publicar(PASTA / nome, env, dry)
        time.sleep(60)  # intervalo entre os dois vídeos
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:
        log(f'ERRO: {e}')
        sys.exit(1)
