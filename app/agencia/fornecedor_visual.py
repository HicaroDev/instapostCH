"""Adaptador de geração visual: Cloudflare Workers AI, FLUX.2 klein 4B (Missão 003, benchmark).

- Estima o custo antes de cada chamada, com a tarifa oficial por tile de 512x512.
- Recusa a chamada se o gasto realizado mais a estimativa passar do teto do benchmark.
- Registra cada operação em memoria/nex/custos_visuais.jsonl (append-only).
- O transporte é injetável: os testes usam resposta simulada e não geram cobrança.

Tarifa (developers.cloudflare.com/workers-ai/platform/pricing, consultada em 2026-12-06):
  26,05 neurônios por tile de saída, 5,37 por tile de entrada; US$ 0,011 por 1.000 neurônios.
"""
import base64
import json
import math
import urllib.request
import uuid
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
LEDGER = RAIZ / 'app' / 'agencia' / 'memoria' / 'nex' / 'custos_visuais.jsonl'
TETO_BENCHMARK_USD = 5.00  # autorizado por Hícaro (Telegram 7212)
USD_POR_NEURONIO = 0.011 / 1000
NEURONIOS_TILE_SAIDA = 26.05
NEURONIOS_TILE_ENTRADA = 5.37
MODELO = '@cf/black-forest-labs/flux-2-klein-4b'


def _tiles(w, h):
    return math.ceil(w / 512) * math.ceil(h / 512)


def estimar_usd(largura, altura, refs_dimensoes=()):
    """Custo máximo esperado de uma geração (saída + referências), em USD."""
    neuronios = _tiles(largura, altura) * NEURONIOS_TILE_SAIDA
    for rw, rh in refs_dimensoes:
        neuronios += _tiles(rw, rh) * NEURONIOS_TILE_ENTRADA
    return round(neuronios * USD_POR_NEURONIO, 6)


def gasto_realizado(ledger=LEDGER):
    """Soma o que já foi cobrado ou reservado (falhas sem cobrança não contam)."""
    if not ledger.exists():
        return 0.0
    total = 0.0
    for linha in ledger.read_text(encoding='utf-8').splitlines():
        if linha.strip():
            r = json.loads(linha)
            if r.get('contabiliza'):
                total += r.get('custo_usd', 0.0)
    return round(total, 6)


def _registrar(registro, ledger=LEDGER):
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open('a', encoding='utf-8') as f:
        f.write(json.dumps(registro, ensure_ascii=False) + '\n')


def _multipart(campos, arquivos):
    fronteira = uuid.uuid4().hex
    corpo = bytearray()
    for nome, valor in campos.items():
        corpo += f'--{fronteira}\r\nContent-Disposition: form-data; name="{nome}"\r\n\r\n{valor}\r\n'.encode('utf-8')
    for nome, (nome_arq, dados) in arquivos.items():
        corpo += (f'--{fronteira}\r\nContent-Disposition: form-data; name="{nome}"; filename="{nome_arq}"\r\n'
                  f'Content-Type: image/jpeg\r\n\r\n').encode('utf-8') + dados + b'\r\n'
    corpo += f'--{fronteira}--\r\n'.encode('utf-8')
    return bytes(corpo), f'multipart/form-data; boundary={fronteira}'


def _transporte_http(url, cabecalhos, corpo, tipo):
    req = urllib.request.Request(url, data=corpo, headers={**cabecalhos, 'Content-Type': tipo}, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.status, json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as erro:
        # Resposta HTTP de erro: a API respondeu e não cobrou. Não é falha de rede.
        try:
            corpo_erro = json.loads(erro.read().decode('utf-8'))
        except Exception:
            corpo_erro = {'success': False, 'errors': [str(erro)]}
        return erro.code, corpo_erro


def credenciais_cloudflare(env_path=RAIZ / '.env'):
    """Lê conta e token do .env sem exibir os valores."""
    dados = {}
    for linha in Path(env_path).read_text(encoding='utf-8').splitlines():
        if '=' in linha and not linha.lstrip().startswith('#'):
            k, v = linha.split('=', 1)
            dados[k.strip()] = v.strip().strip('"').strip("'")
    return dados['CLOUDFLARE_ACCOUNT_ID'], dados['CLOUDFLARE_API_TOKEN']


def gerar_cloudflare(prompt, refs, largura, altura, saida, rotulo, transporte=None, conta=None, token=None,
                     ledger=LEDGER):
    """Gera uma imagem. Devolve um dicionário com status, custo estimado e caminho do arquivo."""
    refs = [Path(r) for r in refs]
    dims = []
    for r in refs:
        from PIL import Image
        with Image.open(r) as im:
            dims.append(im.size)
    estimado = estimar_usd(largura, altura, dims)
    realizado = gasto_realizado(ledger)
    base = {'quando': datetime.now().isoformat(timespec='seconds'), 'rotulo': rotulo, 'fornecedor': 'cloudflare',
            'modelo': MODELO, 'largura': largura, 'altura': altura, 'refs': [r.name for r in refs],
            'estimado_usd': estimado, 'gasto_antes_usd': realizado, 'teto_usd': TETO_BENCHMARK_USD}
    if realizado + estimado > TETO_BENCHMARK_USD:
        registro = {**base, 'status': 'recusado_teto', 'custo_usd': 0.0, 'contabiliza': False}
        _registrar(registro, ledger)
        return {'status': 'recusado_teto', 'estimado_usd': estimado, 'gasto_usd': realizado}

    if transporte is None:
        conta, token = (conta, token) if conta and token else credenciais_cloudflare()
        url = f'https://api.cloudflare.com/client/v4/accounts/{conta}/ai/run/{MODELO}'
        cab = {'Authorization': f'Bearer {token}'}
        enviar = _transporte_http
    else:
        url, cab, enviar = 'simulado', {}, transporte

    campos = {'prompt': prompt, 'width': str(largura), 'height': str(altura)}
    arquivos = {f'input_image_{i}': (r.name, r.read_bytes()) for i, r in enumerate(refs)}
    corpo, tipo = _multipart(campos, arquivos)
    try:
        http, json_resp = enviar(url, cab, corpo, tipo)
    except Exception as erro:
        # Falha de rede: a cobrança é incerta. Conta a estimativa como reservada, por segurança.
        _registrar({**base, 'status': 'erro_transporte', 'erro': str(erro)[:200], 'custo_usd': estimado,
                    'contabiliza': True}, ledger)
        return {'status': 'erro_transporte', 'estimado_usd': estimado}

    if http >= 400 or not json_resp.get('success'):
        _registrar({**base, 'status': 'falhou', 'http': http, 'custo_usd': 0.0, 'contabiliza': False}, ledger)
        return {'status': 'falhou', 'http': http, 'erros': json_resp.get('errors')}

    saida = Path(saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_bytes(base64.b64decode(json_resp['result']['image']))
    _registrar({**base, 'status': 'ok', 'custo_usd': estimado, 'contabiliza': True, 'arquivo': str(saida)}, ledger)
    return {'status': 'ok', 'arquivo': str(saida), 'custo_usd': estimado}


# ---------------------------------------------------------------------------
# Gemini (Google). Preço não confirmado na página oficial: reserva conservadora de US$ 0,134 por imagem
# (valor citado por fontes secundárias para 1K/2K). Chave em cabeçalho, nunca na URL.
RESERVA_GEMINI_USD = 0.134
# Reserva por modelo: valores de pior caso (4K) até confirmar a tabela no painel de preços.
RESERVA_POR_MODELO = {
    "gemini-3-pro-image-preview": 0.24,
    "gemini-3.1-flash-image-preview": 0.151,
    "gemini-2.5-flash-image": 0.039,
}
GEMINI_MODELO_PADRAO = 'gemini-2.5-flash-image'


def _transporte_gemini(url, chave, corpo_json):
    req = urllib.request.Request(url, data=json.dumps(corpo_json).encode('utf-8'),
                                 headers={'Content-Type': 'application/json', 'x-goog-api-key': chave},
                                 method='POST')
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.status, json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as erro:
        try:
            corpo_erro = json.loads(erro.read().decode('utf-8'))
        except Exception:
            corpo_erro = {'error': {'message': str(erro)}}
        return erro.code, corpo_erro


def gerar_gemini(prompt, refs, saida, rotulo, modelo=GEMINI_MODELO_PADRAO, transporte=None, chave=None,
                 ledger=LEDGER, proporcao=None):
    import base64 as b64
    refs = [Path(r) for r in refs]
    realizado = gasto_realizado(ledger)
    reserva = RESERVA_POR_MODELO.get(modelo, RESERVA_GEMINI_USD)
    base = {'quando': datetime.now().isoformat(timespec='seconds'), 'rotulo': rotulo, 'fornecedor': 'gemini',
            'modelo': modelo, 'refs': [r.name for r in refs], 'estimado_usd': reserva,
            'gasto_antes_usd': realizado, 'teto_usd': TETO_BENCHMARK_USD}
    if realizado + reserva > TETO_BENCHMARK_USD:
        _registrar({**base, 'status': 'recusado_teto', 'custo_usd': 0.0, 'contabiliza': False}, ledger)
        return {'status': 'recusado_teto'}
    partes = [{'inlineData': {'mimeType': 'image/png', 'data': b64.b64encode(r.read_bytes()).decode('ascii')}}
              for r in refs] + [{'text': prompt}]
    geracao = {'responseModalities': ['TEXT', 'IMAGE']}
    if proporcao:
        geracao['imageConfig'] = {'aspectRatio': proporcao}
    corpo = {'contents': [{'parts': partes}], 'generationConfig': geracao}
    if transporte is None:
        chave = chave or _chave_gemini()
        url = f'https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent'
        enviar = _transporte_gemini
    else:
        url, chave, enviar = 'simulado', (chave or 'simulado'), transporte
    try:
        http, resp = enviar(url, chave, corpo)
    except Exception as erro:
        _registrar({**base, 'status': 'erro_transporte', 'erro': str(erro)[:200], 'custo_usd': reserva,
                    'contabiliza': True}, ledger)
        return {'status': 'erro_transporte'}
    if http >= 400:
        msg = (resp.get('error') or {}).get('message', '')[:200]
        _registrar({**base, 'status': 'falhou', 'http': http, 'erro': msg, 'custo_usd': 0.0, 'contabiliza': False},
                   ledger)
        return {'status': 'falhou', 'http': http, 'erro': msg}
    imagem = None
    for cand in resp.get('candidates', []):
        for p in cand.get('content', {}).get('parts', []):
            if p.get('inlineData', {}).get('data'):
                imagem = p['inlineData']['data']
    if not imagem:
        _registrar({**base, 'status': 'sem_imagem', 'custo_usd': reserva, 'contabiliza': True}, ledger)
        return {'status': 'sem_imagem'}
    saida = Path(saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_bytes(b64.b64decode(imagem))
    _registrar({**base, 'status': 'ok', 'custo_usd': reserva, 'contabiliza': True,
                'arquivo': str(saida), 'nota': 'custo reservado (conservador), não confirmado na fatura'}, ledger)
    return {'status': 'ok', 'arquivo': str(saida), 'custo_usd': reserva}


def _chave_gemini():
    import os
    chave = os.environ.get('GEMINI_API_KEY')
    if not chave:
        raise RuntimeError('GEMINI_API_KEY ausente no ambiente')
    return chave
