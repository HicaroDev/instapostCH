# -*- coding: utf-8 -*-
# Piloto v2 do scrapbook: recorte de jornal, post-it, balão apontando para o Nex e caneta azul.
# Menos elementos sobrepostos para o texto ficar legível. Nex vem do fundo gerado (referência 1).
from pathlib import Path
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG = Path('app/pacotes/scrapbook-piloto-2026-12-02/bg')
OUT = Path('app/pacotes/scrapbook-piloto-v2-2026-12-02')
W, H = 1024, 1280
FONTES = 'C:/Windows/Fonts/'

JORNAL = (239, 235, 224)
TINTA_JORNAL = (20, 20, 20)
AZUL = (28, 66, 168)            # caneta azul
VERMELHO = (196, 32, 40)        # linha vermelha
MARCA = (255, 226, 90, 150)     # marca-texto
POSTIT = (252, 238, 130)
BALAO = (252, 252, 250)

def fonte(nome, tam):
    return ImageFont.truetype(FONTES + nome, tam)

F_MANCHETE = fonte('georgiab.ttf', 62)
F_JORNAL = fonte('georgia.ttf', 29)
F_JORNAL_B = fonte('georgiab.ttf', 30)
F_CANETA = fonte('segoescb.ttf', 40)
F_CANETA_P = fonte('segoescb.ttf', 36)

ARTES = [
    dict(n='01-curiosidade', bg='01-curiosidade.png', manchete='VOCÊ SABIA?',
         corpo='Seu cérebro pesa cerca de 2% do corpo, mas usa cerca de 20% da energia do organismo.',
         marca='20%', balao='Ele trabalha até dormindo.',
         postit=['Por isso o sono importa', 'Durma bem']),
    dict(n='03-dica', bg='03-dica.png', manchete='DICA DO DIA',
         corpo='Antes de pedir algo à IA, diga o contexto: público, objetivo e formato.',
         marca='o contexto', balao='Pense antes de pedir!',
         postit=['1. Quem vai ler?', '2. O que você quer?', '3. Em que formato?']),
    dict(n='09-viagem', bg='09-viagem.png', manchete='SUÍÇA · TICINO',
         corpo='No sul da Suíça a fala é italiana: lagos, vilarejos de pedra e merlot.',
         marca='merlot', balao='Dia 1: lago de Lugano',
         postit=['Dia 2: vilarejos de pedra', 'Dia 3: polenta e merlot']),
]

_m = ImageDraw.Draw(Image.new('RGBA', (4, 4)))

def quebrar(texto, fnt, largura):
    linhas, atual = [], ''
    for p in texto.split():
        t = (atual + ' ' + p).strip()
        if _m.textlength(t, font=fnt) <= largura:
            atual = t
        else:
            linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas

def tela_recorte(largura, altura, rot):
    """Canvas com sombra leve pronto para receber um papel."""
    m = 26
    return m, Image.new('RGBA', (largura + 2 * m, altura + 2 * m), (0, 0, 0, 0))

def finalizar(papel, m, rot, sombra_forca=90):
    sh = Image.new('RGBA', papel.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((m + 4, m + 6, papel.width - m + 4, papel.height - m + 6), fill=(0, 0, 0, 0))
    base = Image.new('RGBA', (papel.width + 2 * m, papel.height + 2 * m), (0, 0, 0, 0))
    s = Image.new('RGBA', base.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rectangle((m + 5, m + 7, m + papel.width + 5, m + papel.height + 7), fill=(0, 0, 0, sombra_forca))
    s = s.filter(ImageFilter.GaussianBlur(6))
    base.alpha_composite(s)
    base.alpha_composite(papel, (m, m))
    if rot:
        base = base.rotate(rot, resample=Image.Resampling.BICUBIC, expand=True)
    return base

def recorte_jornal(largura, manchete, corpo, marca, rot):
    """Recorte de jornal: manchete em negrito, linhas finas, corpo em serifa e marca-texto."""
    pad = 34
    linhas_m = quebrar(manchete, F_MANCHETE, largura - 2 * pad)
    linhas_c = quebrar(corpo, F_JORNAL, largura - 2 * pad)
    alt = pad * 2 + len(linhas_m) * 68 + 16 + 28 + len(linhas_c) * 38 + 10
    papel = Image.new('RGBA', (largura, alt), JORNAL + (255,))
    d = ImageDraw.Draw(papel, 'RGBA')
    d.rectangle((0, 0, largura - 1, alt - 1), outline=(60, 56, 50, 255), width=2)
    d.line((pad, pad - 6, largura - pad, pad - 6), fill=TINTA_JORNAL + (255,), width=3)
    y = pad
    for ln in linhas_m:
        d.text((pad, y), ln, font=F_MANCHETE, fill=TINTA_JORNAL)
        y += 68
    y += 16
    d.line((pad, y, largura - pad, y), fill=TINTA_JORNAL + (255,), width=2)
    y += 12
    for ln in linhas_c:
        i = ln.find(marca)
        if i >= 0:
            x0 = pad + _m.textlength(ln[:i], font=F_JORNAL)
            x1 = pad + _m.textlength(ln[:i + len(marca)], font=F_JORNAL)
            d.rectangle((x0 - 3, y + 6, x1 + 3, y + 36), fill=MARCA)
        d.text((pad, y), ln, font=F_JORNAL, fill=TINTA_JORNAL)
        y += 38
    return finalizar(papel, 26, rot)

def post_it(largura, linhas, rot):
    pad = 26
    tam = F_CANETA_P
    corpo = []
    for t in linhas:
        corpo += quebrar(t, tam, largura - 2 * pad)
    alt = pad * 2 + len(corpo) * 48 + 14
    papel = Image.new('RGBA', (largura, alt), POSTIT + (255,))
    d = ImageDraw.Draw(papel)
    y = pad
    for ln in corpo:
        d.text((pad, y), ln, font=tam, fill=AZUL)
        y += 48
    return finalizar(papel, 26, rot, sombra_forca=70)

def balao(largura, texto, rot):
    pad = 24
    linhas = quebrar(texto, F_CANETA, largura - 2 * pad)
    alt = pad * 2 + len(linhas) * 50
    m = 26
    img = Image.new('RGBA', (largura + 2 * m, alt + 2 * m + 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle((m, m, m + largura, m + alt), radius=34, fill=BALAO + (255,), outline=(40, 40, 40, 255), width=3)
    # rabinho do balão, apontando para a esquerda (para a cabeça do Nex)
    cy = m + alt // 2
    d.polygon([(m + 8, cy - 22), (m - 40, cy + 2), (m + 8, cy + 26)], fill=BALAO + (255,), outline=(40, 40, 40, 255))
    d.polygon([(m + 10, cy - 18), (m - 34, cy + 2), (m + 10, cy + 22)], fill=BALAO + (255,))
    y = m + pad
    for ln in linhas:
        d.text((m + pad, y), ln, font=F_CANETA, fill=AZUL)
        y += 50
    # linha vermelha desenhando um traço à mão, sob o texto
    random.seed(7)
    pts = [(m + 20 + i * 18, m + alt - 12 + math.sin(i * 0.9) * 2 + random.uniform(-1, 1)) for i in range(int((largura - 40) / 18))]
    d.line(pts, fill=VERMELHO + (255,), width=4, joint='curve')
    return img

def colocar(fundo, img, x, y):
    x = max(0, min(x, W - img.width))
    y = max(0, min(y, H - img.height))
    fundo.alpha_composite(img, (x, y))
    return y + img.height

def montar(arte):
    fundo = Image.open(BG / arte['bg']).convert('RGBA').resize((W, H))

    # 1) manchete/recorte de jornal no topo
    j = recorte_jornal(640, arte['manchete'], arte['corpo'], arte['marca'], rot=-1)
    fim = colocar(fundo, j, 60, 50)

    # 2) balão de fala apontando para o Nex (canto inferior esquerdo)
    b = balao(330, arte['balao'], rot=0)
    colocar(fundo, b, 470, 600)

    # 3) post-it com os passos (lado direito, embaixo)
    p = post_it(330, arte['postit'], rot=-4)
    colocar(fundo, p, W - 330 - 70, max(H - p.height - 110, 840))

    OUT.mkdir(parents=True, exist_ok=True)
    destino = OUT / f"{arte['n']}.png"
    fundo.convert('RGB').save(destino, 'PNG')
    return destino

if __name__ == '__main__':
    for arte in ARTES:
        print(montar(arte))
