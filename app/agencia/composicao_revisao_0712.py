"""Tipografia por código sobre as bases do Gemini sem texto (semana 07/12, revisão de diversidade).

Motivo: o Gemini 2.5 Flash Image erra ortografia e cria rótulos quando escreve texto na imagem.
Por isso a imagem é gerada sem texto e a tipografia é aplicada aqui, com fontes e posições por peça.
Uso: python composicao_revisao_0712.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PASTA = Path('C:/DEV/instaPost/NEX/11-piloto-automatico/semana-0712-revisao-diversidade')
W, H = 1080, 1920
M = 88
GEORGIA, GEORGIA_B = 'C:/Windows/Fonts/georgia.ttf', 'C:/Windows/Fonts/georgiab.ttf'
CORBEL_I, CORBEL, CORBEL_B = 'C:/Windows/Fonts/corbeli.ttf', 'C:/Windows/Fonts/corbel.ttf', 'C:/Windows/Fonts/corbelb.ttf'
SEGOE_B, SEGOE = 'C:/Windows/Fonts/segoeuib.ttf', 'C:/Windows/Fonts/segoeui.ttf'
BAHN_B = 'C:/Windows/Fonts/bahnschrift.ttf'
CONSOLA = 'C:/Windows/Fonts/consola.ttf'
CREME, BRANCO, CIANO, LARANJA = (242, 234, 218), (255, 255, 255), (0, 200, 255), (255, 122, 0)


def f(p, t):
    return ImageFont.truetype(p, t)


def quebrar(d, texto, fonte, largura):
    linhas, atual = [], ''
    for p in texto.split():
        t = f'{atual} {p}'.strip()
        if d.textlength(t, font=fonte) <= largura:
            atual = t
        else:
            linhas.append(atual); atual = p
    if atual:
        linhas.append(atual)
    return linhas


def bloco(d, xy, texto, fonte, cor, esp=1.1, largura=W - 2 * M, centro=False):
    x, y = xy
    for ln in quebrar(d, texto, fonte, largura):
        if centro:
            w = d.textlength(ln, font=fonte)
            d.text((x + (largura - w) / 2, y), ln, font=fonte, fill=cor)
        else:
            d.text((x, y), ln, font=fonte, fill=cor)
        y += int(fonte.size * esp)
    return y


def painel(img, box, alfa=150, raio=36):
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle(box, radius=raio, fill=(0, 0, 0, alfa))
    return Image.alpha_composite(img.convert('RGBA'), ov).convert('RGB')


def scrim_topo(img, altura, alfa):
    ov = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(ov)
    for y in range(altura):
        d.line([(0, y), (W, y)], fill=int(alfa * (1 - y / altura) ** 1.2))
    return Image.composite(Image.new('RGB', (W, H), (8, 12, 18)), img, ov)


def base(nome):
    return Image.open(PASTA / nome).convert('RGB').resize((W, H), Image.LANCZOS)


def cobrir_trecho(img, src, dst):
    """Cobre texto indevido copiando uma faixa vizinha de mesma altura (mesma textura). src/dst = (x0,y0,x1,y1)."""
    recorte = img.crop(src)
    img.paste(recorte.resize((dst[2] - dst[0], dst[3] - dst[1])), (dst[0], dst[1]))
    return img


def r1():
    img = scrim_topo(base('R1-dicas-revisar-modelo-semtexto.png'), 700, 170)
    d = ImageDraw.Draw(img)
    y = bloco(d, (M, 220), 'Revisar um modelo 3D em 3 passos.', f(GEORGIA_B, 86), CREME, 1.08)
    img = painel(img, (M - 24, 1010, W - M + 24, 1560))
    d = ImageDraw.Draw(img)
    yy = 1060
    for i, t in enumerate(['Confira a origem de cada família.', 'Rode a detecção de colisões.', 'Registre as decisões.'], 1):
        d.text((M, yy), f'{i}', font=f(GEORGIA_B, 56), fill=LARANJA)
        yy = bloco(d, (M + 70, yy + 4), t, f(GEORGIA, 50), BRANCO, 1.15, largura=W - 2 * M - 110) + 46
    d.text((M, H - 150), 'ENGENHARIA · BIM', font=f(CONSOLA, 36), fill=CREME)
    return img


def r2():
    img = base('R2-pausa-escritorio-semtexto.png')
    img = cobrir_trecho(img, (35, 1700, 215, 1775), (30, 1828, 210, 1903))
    img = scrim_topo(img, 820, 200)
    d = ImageDraw.Draw(img)
    y = bloco(d, (M, 230), 'Hora da pausa.', f(GEORGIA_B, 118), CREME, 1.05)
    bloco(d, (M, y + 30), 'Até o cronograma também precisa respirar.', f(CORBEL, 56), BRANCO, 1.25, largura=760)
    return img


def r3():
    img = base('R3-notas-de-obra-semtexto.png')
    img = cobrir_trecho(img, (60, 470, 460, 530), (100, 368, 500, 428))
    img = cobrir_trecho(img, (20, 1820, 240, 1880), (100, 1740, 320, 1800))
    img = scrim_topo(img, 760, 150)
    d = ImageDraw.Draw(img)
    y = bloco(d, (M, 240), 'Notas de obra.', f(CORBEL_I, 128), (232, 200, 150), 1.0)
    bloco(d, (M, y + 26), 'Revisar antes de executar.', f(SEGOE, 50), CREME, 1.2, largura=800)
    return img


def r4():
    img = base('R4-humor-duto-tubulacao-semtexto.png')
    img = painel(img, (0, 1500, W, H), alfa=190, raio=0)
    d = ImageDraw.Draw(img)
    y = bloco(d, (M, 200), 'Eu cheguei primeiro.', f(BAHN_B, 108), BRANCO, 1.02)
    y = bloco(d, (M, y + 10), 'Não, eu cheguei antes.', f(BAHN_B, 108), BRANCO, 1.02)
    bloco(d, (M, 1580), 'Esse teto já tem dono.', f(BAHN_B, 84), LARANJA, 1.0)
    return img


def r5():
    img = base('R5-ia-fonte-semtexto.png')
    m = Image.new('L', (W, H), 0)
    dm = ImageDraw.Draw(m)
    for y in range(1040, H):
        k = min(1.0, (y - 1040) / 300)
        dm.line([(0, y), (W, y)], fill=int(215 * k ** 0.9))
    img = Image.composite(Image.new('RGB', (W, H), (10, 8, 6)), img, m)
    img = painel(img, (0, 1040, W, H), alfa=175, raio=0)
    d = ImageDraw.Draw(img)
    y = bloco(d, (M, 1130), 'Antes de confiar, pergunte a fonte.', f(GEORGIA_B, 92), CREME, 1.08)
    bloco(d, (M, y + 40), 'Respostas de IA também precisam de origem.', f(GEORGIA, 52), BRANCO, 1.3, largura=W - 2 * M)
    return img


def r6():
    img = base('R6-comparacao-varredura-semtexto.png')
    d = ImageDraw.Draw(img)
    bloco(d, (M, 200), 'Laser ou fotogrametria?', f(SEGOE_B, 96), CREME, 1.06)
    colunas = [(187, 511, 'Laser', 'Nuvem de pontos precisa, medida direta.'),
               (577, 903, 'Fotogrametria', 'Fotos sobrepostas, reconstrução 3D.')]
    for x0, x1, titulo, corpo in colunas:
        w = x1 - x0
        d.text((x0 + (w - d.textlength(titulo, font=f(SEGOE_B, 46))) / 2, 620), titulo, font=f(SEGOE_B, 46), fill=CIANO)
        bloco(d, (x0, 1070), corpo, f(SEGOE, 40), BRANCO, 1.25, largura=w, centro=True)
    bloco(d, (M, 1700), 'Escolha pelo objetivo do levantamento.', f(SEGOE, 46), CREME, 1.2)
    return img


SAIDAS = {
    'R1-dicas-revisar-modelo.png': r1,
    'R2-pausa-escritorio.png': r2,
    'R3-notas-de-obra.png': r3,
    'R4-humor-duto-tubulacao.png': r4,
    'R5-ia-fonte.png': r5,
    'R6-comparacao-varredura.png': r6,
}

if __name__ == '__main__':
    for nome, fn in SAIDAS.items():
        fn().save(PASTA / nome, 'PNG')
        print(PASTA / nome)
