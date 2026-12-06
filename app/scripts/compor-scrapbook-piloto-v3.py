# -*- coding: utf-8 -*-
# Piloto v3 do scrapbook: papel inteiro como base, recortes de jornal, fotos em polaroid,
# fita adesiva, post-it e escrita à caneta com variação de traço (cada letra levemente deslocada/rotacionada).
from pathlib import Path
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG = Path('app/pacotes/scrapbook-piloto-2026-12-02/bg')
FOTOS = Path('app/pacotes/scrapbook-piloto-v3-2026-12-02/fotos')
OUT = Path('app/pacotes/scrapbook-piloto-v3-2026-12-02')
W, H = 1024, 1280
FONTES = 'C:/Windows/Fonts/'

JORNAL = (238, 234, 222)
TINTA_JORNAL = (20, 20, 20)
AZUL = (30, 66, 170)
VERMELHO = (196, 32, 40)
MARCA = (255, 226, 90, 150)
POSTIT = (252, 238, 130)
BALAO = (252, 252, 250)
FITA = (236, 226, 182, 190)

def fonte(nome, tam):
    return ImageFont.truetype(FONTES + nome, tam)

F_MANCHETE = fonte('georgiab.ttf', 62)
F_JORNAL = fonte('georgia.ttf', 29)
F_CANETA = fonte('segoescb.ttf', 40)
F_CANETA_P = fonte('segoescb.ttf', 36)
F_LEGENDA = fonte('segoescb.ttf', 30)

ARTES = [
    dict(n='01-curiosidade', bg='01-curiosidade.png', foto='01-foto.png', manchete='VOCÊ SABIA?',
         corpo='Seu cérebro pesa cerca de 2% do corpo, mas usa cerca de 20% da energia do organismo.',
         marca='20%', balao='Ele trabalha até dormindo.', legenda='a lâmpada que nunca desliga',
         postit=['Por isso o sono importa', 'Durma bem']),
    dict(n='03-dica', bg='03-dica.png', foto='03-foto.png', manchete='DICA DO DIA',
         corpo='Antes de pedir algo à IA, diga o contexto: público, objetivo e formato.',
         marca='o contexto', balao='Pense antes de pedir!', legenda='caneta e caderno',
         postit=['1. Quem vai ler?', '2. O que você quer?', '3. Em que formato?']),
    dict(n='09-viagem', bg='09-viagem.png', foto='09-foto.png', manchete='SUÍÇA · TICINO',
         corpo='No sul da Suíça a fala é italiana: lagos, vilarejos de pedra e merlot.',
         marca='merlot', balao='Dia 1: lago de Lugano', legenda='Ticino, sul da Suíça',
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

def escrever_caneta(img, x, y, texto, fnt, cor, rnd):
    """Escreve letra a letra, com deslocamento vertical e rotação leves, para parecer caneta à mão."""
    x0 = x
    for ch in texto:
        if ch == ' ':
            x += fnt.size * 0.28
            continue
        tam = fnt.size * 2
        glyph = Image.new('RGBA', (tam, tam), (0, 0, 0, 0))
        ImageDraw.Draw(glyph).text((fnt.size // 2, fnt.size // 4), ch, font=fnt,
                                   fill=cor + (rnd.randint(215, 255),))
        glyph = glyph.rotate(rnd.uniform(-3.0, 3.0), resample=Image.Resampling.BICUBIC)
        img.alpha_composite(glyph, (int(x - fnt.size // 2), int(y + rnd.uniform(-1.6, 1.6) - fnt.size // 4)))
        x += _m.textlength(ch, font=fnt) + rnd.uniform(-0.8, 1.2)
    return x

def linha_caneta(img, x, y, largura, rnd):
    """Traço de caneta vermelho à mão, levemente ondulado e com espessura irregular."""
    pts = [(x + i * 16, y + math.sin(i * 0.8) * 1.6 + rnd.uniform(-0.8, 0.8)) for i in range(int(largura / 16))]
    d = ImageDraw.Draw(img, 'RGBA')
    d.line(pts, fill=VERMELHO + (235,), width=4, joint='curve')

def fita(img, x, y, w, h, rot):
    t = Image.new('RGBA', (w, h), FITA)
    t = t.rotate(rot, resample=Image.Resampling.BICUBIC, expand=True)
    img.alpha_composite(t, (int(x), int(y)))

def sombra(base, cx, cy, w, h, forca=85, raio=6):
    s = Image.new('RGBA', base.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rectangle((cx + 5, cy + 7, cx + w + 5, cy + h + 7), fill=(0, 0, 0, forca))
    s = s.filter(ImageFilter.GaussianBlur(raio))
    base.alpha_composite(s)

def recorte_jornal(largura, manchete, corpo, marca, rot):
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
    return papel.rotate(rot, resample=Image.Resampling.BICUBIC, expand=True)

def polaroid(foto_path, tam, rot):
    """Foto com moldura de polaroid e espaço embaixo para a legenda à mão."""
    foto = Image.open(foto_path).convert('RGB')
    lado = min(foto.size)
    foto = foto.crop(((foto.width - lado) // 2, (foto.height - lado) // 2,
                      (foto.width + lado) // 2, (foto.height + lado) // 2)).resize((tam, tam))
    moldura = Image.new('RGBA', (tam + 40, tam + 110), (250, 250, 248, 255))
    moldura.paste(foto, (20, 20))
    return moldura.rotate(rot, resample=Image.Resampling.BICUBIC, expand=True)

def balao(largura, texto, rnd, rabo='esquerda'):
    pad = 24
    linhas = quebrar(texto, F_CANETA, largura - 2 * pad)
    alt = pad * 2 + len(linhas) * 50
    m = 40
    img = Image.new('RGBA', (largura + 2 * m, alt + 2 * m + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle((m, m, m + largura, m + alt), radius=34, fill=BALAO + (255,), outline=(40, 40, 40, 255), width=3)
    if rabo == 'esquerda':
        cy = m + alt // 2
        d.polygon([(m + 8, cy - 22), (m - 36, cy + 2), (m + 8, cy + 26)], fill=BALAO + (255,), outline=(40, 40, 40, 255))
    else:  # rabo para baixo, apontando para o Nex
        cx = m + 90
        d.polygon([(cx - 22, m + alt - 4), (cx - 4, m + alt + 36), (cx + 22, m + alt - 4)], fill=BALAO + (255,), outline=(40, 40, 40, 255))
    y = m + pad
    for ln in linhas:
        escrever_caneta(img, m + pad, y, ln, F_CANETA, AZUL, rnd)
        y += 50
    linha_caneta(img, m + 20, m + alt - 12, largura - 40, rnd)
    return img

def post_it(largura, linhas, rnd):
    pad = 26
    corpo = []
    for t in linhas:
        corpo += quebrar(t, F_CANETA_P, largura - 2 * pad)
    alt = pad * 2 + len(corpo) * 48 + 14
    papel = Image.new('RGBA', (largura, alt), POSTIT + (255,))
    y = pad
    for ln in corpo:
        escrever_caneta(papel, pad, y, ln, F_CANETA_P, AZUL, rnd)
        y += 48
    return papel

def colar(fundo, img, x, y, forca=85):
    """Cola um elemento no fundo com sombra leve (sem recortar, respeitando a transparência)."""
    x, y = int(x), int(y)
    alfa = img.split()[-1]
    s = Image.new('RGBA', fundo.size, (0, 0, 0, 0))
    sh = Image.new('RGBA', img.size, (0, 0, 0, forca))
    s.paste(sh, (x + 5, y + 7), alfa)
    s = s.filter(ImageFilter.GaussianBlur(6))
    fundo.alpha_composite(s)
    fundo.alpha_composite(img, (x, y))

def montar(arte, idx):
    rnd = random.Random(40 + idx)
    fundo = Image.open(BG / arte['bg']).convert('RGBA').resize((W, H))

    # 1) recorte de jornal principal, no topo
    j = recorte_jornal(640, arte['manchete'], arte['corpo'], arte['marca'], rot=-1)
    colar(fundo, j, 56, 46)
    fita(fundo, 300, 40, 120, 34, -2)

    # 2) polaroid com foto e legenda à caneta (direita, meio)
    p = polaroid(FOTOS / arte['foto'], 300, rot=5)
    colar(fundo, p, 610, 430)
    fita(fundo, 690, 420, 110, 30, 8)
    # legenda à caneta dentro da faixa branca de baixo da polaroid (quebrada para caber)
    linhas_leg = quebrar(arte['legenda'], F_LEGENDA, 250)
    for k, ln in enumerate(linhas_leg):
        escrever_caneta(fundo, 650, 790 + k * 38, ln, F_LEGENDA, AZUL, rnd)

    # 3) balão de fala apontando para o Nex (canto inferior esquerdo, acima da cabeça dele)
    b = balao(330, arte['balao'], rnd, rabo='baixo')
    colar(fundo, b, 110, 500)

    # 4) post-it com os passos, embaixo à direita
    pi = post_it(320, arte['postit'], rnd)
    colar(fundo, pi, 600, max(H - pi.height - 90, 880))
    fita(fundo, 720, max(H - pi.height - 90, 880) - 16, 110, 30, -4)

    OUT.mkdir(parents=True, exist_ok=True)
    destino = OUT / f"{arte['n']}.png"
    fundo.convert('RGB').save(destino, 'PNG')
    return destino

if __name__ == '__main__':
    for i, arte in enumerate(ARTES):
        print(montar(arte, i))
