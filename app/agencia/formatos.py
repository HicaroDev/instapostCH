"""Formatos além do feed: carrossel (5 quadros), story (9:16) e reel (MP4 9:16, 12 s).

Usa a mesma linguagem visual do conceito escolhido (editorial claro, paleta P4, personagem recortado).
Textos vêm de memoria/nex/propostas_formatos.json (escritos na sessão). Nada é publicado aqui.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

import imageio.v2 as iio
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))

import agencia as ag  # noqa: E402
from memoria import RAIZ, pasta_cliente, ler_json, ler_jsonl, gravar_json  # noqa: E402

CLIENTE = 'nex'


def _rel(arq):
    """Caminho relativo à raiz do projeto quando possível; absoluto em pastas temporárias."""
    try:
        return str(Path(arq).relative_to(RAIZ))
    except ValueError:
        return str(arq)


SAIDA = RAIZ / 'NEX' / '11-piloto-automatico'
FUNDO = ag.CORES_CLARAS['fundo']
COR_TITULO = ag.CORES_CLARAS['titulo']
COR_CORPO = ag.CORES_CLARAS['subtitulo']
ACENTO = ag.PALETA['acento']
MARGEM = 72


def _nex(nh):
    nw = int(nh * ag.PROPORCAO_NEX)
    img = Image.open(ag.BASE_NEX).convert('RGB').resize((nw, nh), Image.LANCZOS)
    alfa = ag._alfa_personagem().resize((nw, nh), Image.BILINEAR)
    alfa = alfa.point(lambda v: 0 if v < 70 else min(255, int((v - 70) * 1.5)))
    return img, alfa, nw, nh


def _bloco(draw, texto, papel, tam, x, y, largura, cor, espaco=12):
    fonte = ag._fonte_layout('swiss', papel, tam)
    linhas = ag._quebrar(ag._ligar(texto, True), fonte, largura, draw)
    itens = []
    for linha in linhas:
        bb = draw.textbbox((x, y), linha, font=fonte)
        itens.append({'tipo': papel, 'texto': linha, 'bbox': bb, 'cor': cor, 'fonte': fonte, 'xy': (x, y)})
        y = bb[3] + espaco
    return itens, y


def compor_quadro(peca, w, h, topo, base, nh_nex=None, tam_titulo=104):
    """Monta um quadro estático: kicker, título, corpo, CTA e personagem. Reduz o título até caber."""
    img = Image.new('RGB', (w, h), FUNDO)
    nex = _nex(nh_nex) if nh_nex else None
    largura = w - 2 * MARGEM
    if nex:
        _, _, nw, nh = nex
        nx = w - nw - 40
        ny = h - nh - base
        largura = nx - 16 - MARGEM
    tam = tam_titulo
    for _ in range(40):
        draw = ImageDraw.Draw(img)
        itens, y = [], topo
        kick, y = _bloco(draw, peca['kicker'], 'cta', 30, MARGEM, y, largura, COR_CORPO, espaco=18)
        itens += kick
        tit, y = _bloco(draw, ' '.join(peca['titulo']), 'titulo', tam, MARGEM, y + 10, largura, COR_TITULO)
        itens += tit
        if peca.get('corpo'):
            cor, y = _bloco(draw, peca['corpo'], 'subtitulo', 46, MARGEM, y + 22, largura, COR_CORPO)
            itens += cor
        if peca.get('cta'):
            ctaf = ag._fonte_layout('swiss', 'cta', 38)
            alt = sum(draw.textbbox((0, 0), l, font=ctaf)[3] for l in ag._quebrar(ag._ligar(peca['cta'], True), ctaf, largura, draw))
            cta, _ = _bloco(draw, peca['cta'], 'cta', 38, MARGEM, h - base - alt - 30, largura, COR_CORPO)
            itens += cta
        dentro = all(it['bbox'][1] >= 0 and it['bbox'][3] <= h - base + 1 and it['bbox'][2] <= w - MARGEM + 1 for it in itens)
        if dentro and not ag._sobreposicoes_texto(itens):
            break
        tam = int(tam * 0.96)
        img = Image.new('RGB', (w, h), FUNDO)
        if tam < 60:
            break
    img = Image.new('RGB', (w, h), FUNDO)
    draw = ImageDraw.Draw(img)
    for it in itens:
        draw.text(it['xy'], it['texto'], font=it['fonte'], fill=it['cor'])
    # barra de acento acima do título (linguagem suíça)
    # barra logo abaixo do indicador (kicker), sem tocar o texto
    kick = [it for it in itens if it['tipo'] == 'cta' and it['xy'][1] == topo]
    base_barra = max(it['bbox'][3] for it in kick) if kick else min(it['bbox'][1] for it in itens if it['tipo'] == 'titulo') - 34
    draw.rectangle([MARGEM, base_barra + 8, MARGEM + 150, base_barra + 20], fill=ACENTO)
    if nex:
        img_nex, alfa, nw, nh = nex
        img.paste(img_nex, (nx, ny), alfa)
        caixa_nex = (nx, ny, nx + nw, ny + nh)
    else:
        caixa_nex = None
    return img, itens, caixa_nex, tam


def auditar_quadro(img, itens, caixa_nex, w, h, topo, base):
    falhas, evid = [], {}
    contraste = ag.razao_contraste(COR_TITULO, FUNDO)
    evid['contraste_titulo'] = round(contraste, 2)
    if contraste < 4.5:
        falhas.append(('contraste', f'titulo {contraste:.2f}:1'))
    for it in itens:
        bb = it['bbox']
        # tolerância de 6 px no topo: a caixa do glifo inclui o ascendente da fonte, acima do corpo visível
        if bb[0] < MARGEM - 2 or bb[2] > w - MARGEM + 2 or bb[1] < topo - 6 or bb[3] > h - base + 2:
            falhas.append(('area_segura', f"{it['tipo']}: {it['texto']}"))
        if caixa_nex and not (bb[2] + ag.MARGEM_PERSONAGEM < caixa_nex[0] or bb[0] > caixa_nex[2] + ag.MARGEM_PERSONAGEM
                              or bb[3] < caixa_nex[1] - ag.MARGEM_PERSONAGEM or bb[1] > caixa_nex[3] + ag.MARGEM_PERSONAGEM):
            falhas.append(('colisao', f"{it['tipo']}: {it['texto']}"))
    linhas = [it['texto'] for it in itens if it['tipo'] == 'titulo']
    for texto in linhas:
        palavras = texto.strip().rstrip('?.!,:;').split()
        if len(linhas) > 1 and len(palavras) == 1 and len(palavras[0]) <= 3:
            falhas.append(('orfao', f'titulo: palavra curta isolada ("{texto}")'))
    for par in ag._sobreposicoes_texto(itens):
        falhas.append(('sobreposicao', par))
    return {'status': 'PASS' if not falhas else 'FAIL', 'falhas': falhas, 'evidencias': evid}


def carrossel(textos, run_dir):
    quadros = []
    for i, peca in enumerate(textos['carrossel']):
        nh = peca.get('nex')
        img, itens, caixa, tam = compor_quadro(peca, 1080, 1350, topo=120, base=120, nh_nex=nh)
        arq = run_dir / f"carrossel-{i + 1:02d}.png"
        img.save(arq, 'PNG')
        aud = auditar_quadro(img, itens, caixa, 1080, 1350, 120, 120)
        quadros.append({'arquivo': _rel(arq), 'tamanho_titulo': tam, **aud})
    return quadros


def story(textos, run_dir):
    peca = textos['story']
    img, itens, caixa, tam = compor_quadro(peca, 1080, 1920, topo=250, base=250, nh_nex=peca.get('nex'), tam_titulo=112)
    arq = run_dir / 'story.png'
    img.save(arq, 'PNG')
    aud = auditar_quadro(img, itens, caixa, 1080, 1920, 250, 250)
    return {'arquivo': _rel(arq), 'tamanho_titulo': tam, 'dimensoes': img.size, **aud}


def reel(textos, run_dir, fps=24, segundos=12):
    """Cenas com entrada suave: título (0-3 s), personagem e corpo (3-6 s), segundo corpo (6-9 s), CTA (9-12 s)."""
    r = textos['reel']
    w, h = 1080, 1920
    nh = 560
    nimg, nalfa, nw, nh = _nex(nh)
    nx_final, ny = w - nw - 40, h - nh - 250
    cenas = {
        'titulo': (0.0, 1.0, 520, 'titulo', 124, r['titulo'], MARGEM, w - 2 * MARGEM),
        'corpo1': (3.0, 1.0, 900, 'subtitulo', 52, r['corpo1'], MARGEM, w - 2 * MARGEM),
        'corpo2': (6.0, 1.0, 980, 'subtitulo', 52, r['corpo2'], MARGEM, w - 2 * MARGEM),
        'cta': (9.0, 1.0, 1250, 'cta', 46, r['cta'], MARGEM, nx_final - 16 - MARGEM),
    }
    prep = {}
    tmp = Image.new('RGB', (w, h), FUNDO)
    d0 = ImageDraw.Draw(tmp)
    for chave, (ini, _, y0, papel, tam, texto, x0, larg) in cenas.items():
        itens, _ = _bloco(d0, texto, papel, tam, x0, y0, larg, COR_TITULO if papel == 'titulo' else COR_CORPO, espaco=14)
        prep[chave] = (ini, itens)
    total = int(segundos * fps)
    arq = run_dir / 'reel.mp4'
    escritor = iio.get_writer(str(arq), fps=fps, codec='libx264', macro_block_size=1, pixelformat='yuv420p',
                              quality=8)
    ultimo = None
    try:
        for f in range(total):
            t = f / fps
            quadro = Image.new('RGB', (w, h), FUNDO)
            d = ImageDraw.Draw(quadro)
            # personagem: entra da direita entre 3 s e 3,8 s
            if t >= 3.0:
                k = min(1.0, (t - 3.0) / 0.8)
                k = 1 - (1 - k) ** 3
                dx = int((1 - k) * 220)
                alfa = nalfa.point(lambda v, kk=k: int(v * kk))
                quadro.paste(nimg, (nx_final + dx, ny), alfa)
            for chave, (ini, itens) in prep.items():
                if t < ini:
                    continue
                k = min(1.0, (t - ini) / 0.5)
                k = 1 - (1 - k) ** 2
                dy = int((1 - k) * 30)
                for it in itens:
                    cor = tuple(int(FUNDO[i] + (it['cor'][i] - FUNDO[i]) * k) for i in range(3))
                    d.text((it['xy'][0], it['xy'][1] + dy), it['texto'], font=it['fonte'], fill=cor)
            arr = np.asarray(quadro, dtype=np.uint8)
            escritor.append_data(arr)
            ultimo = quadro
    finally:
        escritor.close()
    # verificação do arquivo gerado
    leitor = iio.get_reader(str(arq))
    frames = leitor.count_frames()
    meta = leitor.get_meta_data()
    leitor.close()
    final = ultimo
    caixas = [it for _, its in prep.values() for it in its]
    aud = auditar_quadro(final, caixas, (nx_final, ny, nx_final + nw, ny + nh), w, h, 250, 250)
    return {'arquivo': _rel(arq), 'frames': frames, 'fps': fps,
            'duracao_s': round(frames / fps, 2), 'tamanho_bytes': arq.stat().st_size,
            'dimensoes': [w, h], 'auditoria_quadro_final': aud, 'codec': meta.get('codec', 'libx264')}


def produzir(run_id, reexecucao_de=None):
    textos = ler_json(pasta_cliente(CLIENTE) / 'propostas_formatos.json', None)
    if not textos:
        return {'status': 'ERROR', 'detalhe': 'propostas_formatos.json ausente'}
    historico = ler_jsonl(pasta_cliente(CLIENTE) / 'historico_producao.jsonl')
    marca = ler_json(pasta_cliente(CLIENTE) / 'brand_dna.json', {})
    # Checagens de originalidade e de copy antes de renderizar
    problemas = []
    verificar = reexecucao_de is None
    for chave, pecas in ([] if not verificar else [('carrossel', textos['carrossel']), ('story', [textos['story']])]):
        for p in pecas:
            c = {'id': chave, 'titulo': p['titulo'], 'subtitulo': p.get('corpo', ''), 'cta': p.get('cta') or ''}
            if ag._repete(c, historico):
                problemas.append(f"{chave}: título repete o histórico ({' '.join(p['titulo'])})")
            cop = ag.copywriter({**c, 'tratamento': 'editorial_suico', 'layout': 'swiss'})
            problemas += [f"{chave}: {a}" for a in cop['achados']]
    if problemas:
        return {'status': 'ERROR', 'detalhe': problemas}
    run_dir = SAIDA / run_id / 'formatos'
    run_dir.mkdir(parents=True, exist_ok=True)
    inicio = datetime.now()
    res = {'run_id': run_id, 'carrossel': carrossel(textos, run_dir), 'story': story(textos, run_dir),
           'reel': reel(textos, run_dir), 'quando': inicio.isoformat(timespec='seconds')}
    res['reexecucao_de'] = reexecucao_de
    gravar_json(run_dir / 'relatorio_formatos.json', res)
    if reexecucao_de:
        return res  # mesmos textos já produzidos: não é nova produção, não entra no histórico
    # Registra o que foi produzido: o histórico impede repetição em produções futuras.
    from memoria import anexar_jsonl
    caminho_hist = pasta_cliente(CLIENTE) / 'historico_producao.jsonl'
    for q_ in res['carrossel']:
        anexar_jsonl(caminho_hist, {'origem': 'formato_carrossel', 'run_id': run_id, 'arquivo': q_['arquivo'], 'status': q_['status']})
    anexar_jsonl(caminho_hist, {'origem': 'formato_story', 'run_id': run_id, 'titulo': ' '.join(textos['story']['titulo']),
                                'subtitulo': textos['story'].get('corpo', ''), 'arquivo': res['story']['arquivo'], 'status': res['story']['status']})
    return res


if __name__ == '__main__':
    print(json.dumps(produzir(sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime('%Y%m%d-%H%M%S')),
                     ensure_ascii=False, indent=2)[:4000])
