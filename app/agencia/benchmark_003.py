"""Benchmark criativo da Missão 003 (cliente NEX, um briefing, três direções).

Não altera o pipeline de produção. Lê o briefing (decisões criativas em briefing_003.json,
escritas na sessão e registradas com origem) e compõe três peças de feed 1080x1350:
  - o texto é aplicado por código (Pillow), nunca gerado pela imagem;
  - as referências são escolhidas por finalidade, não fixas em I001;
  - não há chamada a fornecedor pago.

Uso: python -I app/agencia/benchmark_003.py <pasta_de_saida>
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageStat

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / 'app' / 'pacotes' / 'imagens'
BRIEFING = Path(__file__).with_name('briefing_003.json')
W, H = 1080, 1350
SEG = {'esq': 64, 'dir': 64, 'topo': 120, 'base': 150}
AZUL = (11, 31, 51)
CIANO = (0, 200, 255)
LARANJA = (255, 140, 40)
BRANCO = (255, 255, 255)
CINZA = (120, 135, 150)
FONT_B = 'C:/Windows/Fonts/segoeuib.ttf'
FONT_R = 'C:/Windows/Fonts/segoeui.ttf'
FONT_K = 'C:/Windows/Fonts/consola.ttf'


def fonte(caminho, tamanho):
    return ImageFont.truetype(caminho, tamanho)


def quebrar(texto, f, largura, draw):
    """Quebra o texto por palavras para caber na largura."""
    linhas, atual = [], ''
    for palavra in texto.split():
        tentativa = f'{atual} {palavra}'.strip()
        if draw.textlength(tentativa, font=f) <= largura:
            atual = tentativa
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def bloco(draw, xy, linhas, f, cor, espaco):
    """Desenha linhas e devolve a caixa ocupada (x0, y0, x1, y1, cor do texto)."""
    x, y = xy
    x1 = x
    for ln in linhas:
        draw.text((x, y), ln, font=f, fill=cor)
        x1 = max(x1, x + draw.textlength(ln, font=f))
        y += int(f.size * espaco)
    return (x, xy[1], x1, y, cor)


def luminancia(rgb):
    def canal(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (canal(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a, b):
    la, lb = sorted([luminancia(a), luminancia(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def cena_de(numero, enquadramento='topo'):
    """Carrega o original sem texto (art_raw) e preenche o quadro 1080x1350 sem distorcer."""
    im = Image.open(RAW / f'I{numero:03d}' / 'art_raw.png').convert('RGB')
    escala = W / im.width
    im = im.resize((W, round(im.height * escala)), Image.LANCZOS)
    if im.height >= H:
        y0 = 0 if enquadramento == 'topo' else (im.height - H) // 2
        return im.crop((0, y0, W, y0 + H))
    fundo = Image.new('RGB', (W, H), AZUL)
    fundo.paste(im, (0, (H - im.height) // 2))
    return fundo


def peca_a(dados):
    """A. Cinematográfica: cena da I006 (amanhecer, personagem pequena), faixas de cena, título na sombra alta."""
    base = cena_de(6, 'topo')
    sombra = Image.new('L', (W, H), 0)
    ds = ImageDraw.Draw(sombra)
    for y in range(0, 740):
        ds.line([(0, y), (W, y)], fill=int(225 * (1 - y / 740) ** 0.6))
    base = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), base, sombra)
    d = ImageDraw.Draw(base)
    d.rectangle([0, 0, W, 70], fill=(0, 0, 0))
    d.rectangle([0, H - 70, W, H], fill=(0, 0, 0))
    fundo = base.copy()
    ft, fs, fc = fonte(FONT_B, 84), fonte(FONT_R, 38), fonte(FONT_B, 34)
    x = SEG['esq'] + 20
    caixas = []
    caixas.append(bloco(d, (x, 210), quebrar(dados['titulo'], ft, W - 2 * x - 40, d), ft, BRANCO, 1.08))
    caixas.append(bloco(d, (x, caixas[-1][3] + 30), quebrar(dados['subtitulo'], fs, W - 2 * x - 40, d), fs, (235, 235, 235), 1.3))
    cta = dados['cta']
    lt = d.textlength(cta, font=fc)
    caixas.append(bloco(d, (x, H - 230), [cta], fc, BRANCO, 1.0))
    return fundo, base, caixas


def peca_b(dados):
    """B. Editorial: fundo azul sólido, grade de colunas, kicker, passos numerados. Sem personagem."""
    base = Image.new('RGB', (W, H), AZUL)
    d = ImageDraw.Draw(base)
    for x in range(SEG['esq'], W - SEG['dir'] + 1, (W - 2 * SEG['esq']) // 4):
        d.line([(x, 0), (x, H)], fill=(22, 48, 72), width=1)
    fundo = base.copy()
    fk, ft, fb, fs = fonte(FONT_K, 30), fonte(FONT_B, 76), fonte(FONT_B, 40), fonte(FONT_R, 32)
    x = SEG['esq']
    caixas = [bloco(d, (x, 170), [dados['kicker']], fk, LARANJA, 1.0)]
    d.rectangle([x, caixas[-1][3] + 18, x + 120, caixas[-1][3] + 24], fill=LARANJA)
    caixas.append(bloco(d, (x, caixas[-1][3] + 50), quebrar(dados['titulo'], ft, W - 2 * x, d), ft, BRANCO, 1.08))
    y = caixas[-1][3] + 80
    for i, passo in enumerate(dados['passos'], 1):
        d.line([(x, y), (W - SEG['dir'], y)], fill=(40, 70, 96), width=2)
        d.text((x, y + 28), f'{i:02d}', font=fk, fill=CIANO)
        cabeca, _, corpo = passo.partition(': ')
        caixas.append(bloco(d, (x + 100, y + 24), [cabeca], fb, BRANCO, 1.0))
        caixas.append(bloco(d, (x + 100, y + 76), quebrar(corpo, fs, W - x - 100 - SEG['dir'], d), fs, (190, 205, 220), 1.3))
        y = caixas[-1][3] + 36
    caixas.append(bloco(d, (x, H - 230), quebrar(dados['subtitulo'], fs, W - 2 * x, d), fs, (190, 205, 220), 1.3))
    return fundo, base, caixas


def peca_c(dados):
    """C. Conceitual: régua de 24 blocos de tempo. 17 apagados (tarefa automatizada); 7 acesos (julgamento).
    A metáfora é a própria régua: o tempo liberado é o que sobra aceso para decisão humana."""
    base = Image.new('RGB', (W, H), (8, 20, 34))
    d = ImageDraw.Draw(base)
    n, gap = 24, 10
    larg = (W - 2 * SEG['esq'] - gap * (n - 1)) // n
    acesos = set(dados['blocos_acesos'])
    base_y, topo_y = 1000, 560
    for i in range(n):
        x = SEG['esq'] + i * (larg + gap)
        altura = topo_y + (i * 37) % 180
        if i in acesos:
            d.rectangle([x, altura, x + larg, base_y], fill=CIANO)
        else:
            d.rectangle([x, altura, x + larg, base_y], fill=(34, 52, 70))
    d.line([(SEG['esq'], base_y + 22), (W - SEG['dir'], base_y + 22)], fill=CINZA, width=2)
    fundo = base.copy()
    ft, fs, fk = fonte(FONT_B, 80), fonte(FONT_R, 34), fonte(FONT_K, 28)
    x = SEG['esq']
    caixas = [bloco(d, (x, 170), [dados['kicker']], fk, CINZA, 1.0)]
    caixas.append(bloco(d, (x, caixas[-1][3] + 30), quebrar(dados['titulo'], ft, W - 2 * x, d), ft, BRANCO, 1.08))
    caixas.append(bloco(d, (x, base_y + 70), quebrar(dados['subtitulo'], fs, W - 2 * x, d), fs, (190, 205, 220), 1.3))
    caixas.append(bloco(d, (x, H - 150), [dados['cta']], fk, CIANO, 1.0))
    return fundo, base, caixas


PECAS = {'A': peca_a, 'B': peca_b, 'C': peca_c}


def auditar(fundo, caixas):
    """Medição técnica: contraste texto x fundo real de cada caixa, área segura e sobreposição."""
    minimo = 99.0
    largura_img, altura_img = fundo.size
    for c in caixas:
        x0, y0, x1, y1, cor = c
        box = (max(0, int(x0)), max(0, int(y0)), min(largura_img, int(x1)), min(altura_img, int(y1)))
        if box[2] <= box[0] or box[3] <= box[1]:
            continue
        mediana = tuple(ImageStat.Stat(fundo.crop(box)).median)
        minimo = min(minimo, contraste(cor, mediana))
    largura, altura = fundo.size
    fora = [c for c in caixas if c[0] < SEG['esq'] - 2 or c[2] > largura - SEG['dir'] + 2 or c[1] < 60 or c[3] > altura - 60]
    sobrepostas = 0
    for i in range(len(caixas)):
        for j in range(i + 1, len(caixas)):
            a, b = caixas[i], caixas[j]
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                sobrepostas += 1
    return {'contraste_minimo_medido': round(minimo, 2), 'caixas_fora_da_area_segura': len(fora),
            'sobreposicoes': sobrepostas, 'caixas': len(caixas)}


def main(saida):
    saida = Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    briefing = json.loads(BRIEFING.read_text(encoding='utf-8'))
    familias = {f['id'] for f in json.loads((Path(__file__).with_name('conhecimento') / 'familias_criativas.json')
                                           .read_text(encoding='utf-8'))['familias']}
    relatorio = {'briefing': briefing['briefing'], 'pecas': {}}
    for letra in 'ABC':
        direcao = briefing['direcoes'][letra]
        dados = {**direcao['texto'], 'blocos_acesos': direcao.get('blocos_acesos', [])}
        fundo, img, caixas = PECAS[letra](dados)
        arquivo = saida / f'benchmark-{letra}.png'
        img.save(arquivo, 'PNG')
        referenciadas = direcao.get('familias_criativas', [])
        medicao = auditar(fundo, caixas)
        medicao['familias_criativas_validas'] = all(f in familias for f in referenciadas)
        medicao['familias_criativas'] = referenciadas
        relatorio['pecas'][letra] = {'arquivo': str(arquivo), 'medicao': medicao}
    (saida / 'medicao.json').write_text(json.dumps(relatorio, ensure_ascii=False, indent=2), encoding='utf-8')
    return relatorio


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('uso: python -I app/agencia/benchmark_003.py <pasta_de_saida>')
    print(json.dumps(main(sys.argv[1]), ensure_ascii=False, indent=2))
