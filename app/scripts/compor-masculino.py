# -*- coding: utf-8 -*-
# Composição do estilo masculino/elegante: cartões escuros, títulos dourados (Gill Sans),
# corpo em Georgia itálico e passos escritos à mão limpa (Segoe Script).
# Uso: python compor-masculino.py [quantidade]   (padrão: 3)
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG = Path('app/pacotes/scrapbook-masculino-2026-12-01/bg')
OUT = Path('app/pacotes/scrapbook-masculino-2026-12-01')
W, H = 1024, 1280
FONTES = 'C:/Windows/Fonts/'

CARTAO = (24, 22, 20)        # carvão
DOURADO = (201, 166, 84)
CREME = (242, 234, 218)
FITA = (201, 166, 84, 190)

def fonte(nome, tam):
    return ImageFont.truetype(FONTES + nome, tam)

F_TITULO = fonte('GILSANUB.TTF', 74)
F_CORPO = fonte('georgiai.ttf', 40)
F_MAO = fonte('segoescb.ttf', 42)

ARTES = [
    dict(n='01-curiosidade', bg='01-curiosidade.png', titulo='VOCÊ SABIA?',
         corpo='Seu cérebro pesa cerca de 2% do corpo, mas usa cerca de 20% da energia.',
         passos=['Ele trabalha até enquanto você dorme', 'Por isso o sono importa']),
    dict(n='02-curiosidade', bg='02-curiosidade.png', titulo='CURIOSIDADE',
         corpo='O termo "bug" ganhou força em 1947, quando uma mariposa presa num relé parou um computador.',
         passos=['1947, Universidade de Harvard', 'Grace Hopper registrou o caso no relatório']),
    dict(n='03-dica', bg='03-dica.png', titulo='DICA DO DIA',
         corpo='Antes de pedir algo à IA, diga o contexto: público, objetivo e formato.',
         passos=['1. Quem vai ler?', '2. O que você quer?', '3. Em que formato?']),
]

_medidor = ImageDraw.Draw(Image.new('RGBA', (4, 4)))

def quebrar(texto, fnt, largura):
    linhas, atual = [], ''
    for palavra in texto.split():
        teste = (atual + ' ' + palavra).strip()
        if _medidor.textlength(teste, font=fnt) <= largura:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas

def cartao(largura, blocos, rot=0, pad=36):
    altura = pad * 2
    for linhas, fnt, _, sp, gap in blocos:
        altura += len(linhas) * (fnt.size + sp) + gap
    papel = Image.new('RGBA', (largura, altura), CARTAO + (240,))
    d = ImageDraw.Draw(papel)
    d.rectangle((0, 0, largura - 1, altura - 1), outline=DOURADO + (255,), width=2)
    y = pad
    for linhas, fnt, cor, sp, gap in blocos:
        for ln in linhas:
            d.text((pad, y), ln, font=fnt, fill=cor)
            y += fnt.size + sp
        y += gap
    m = 24
    sombra = Image.new('RGBA', (largura + 2 * m, altura + 2 * m), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rectangle((m + 6, m + 10, m + largura + 6, m + altura + 10), fill=(0, 0, 0, 170))
    sombra = sombra.filter(ImageFilter.GaussianBlur(10))
    tela = Image.new('RGBA', sombra.size, (0, 0, 0, 0))
    tela.alpha_composite(sombra)
    tela.alpha_composite(papel, (m, m))
    fita = Image.new('RGBA', (150, 40), FITA)
    tela.alpha_composite(fita, (m + largura // 2 - 75, m - 18))
    if rot:
        tela = tela.rotate(rot, resample=Image.Resampling.BICUBIC, expand=True)
    return tela

def colocar(fundo, img, x, y):
    x = max(0, min(x, W - img.width))
    y = max(0, min(y, H - img.height))
    fundo.alpha_composite(img, (x, y))
    return y + img.height

def montar(arte):
    fundo = Image.open(BG / arte['bg']).convert('RGBA').resize((W, H))

    lar_t = 880
    t = cartao(lar_t, [(quebrar(arte['titulo'], F_TITULO, lar_t - 72), F_TITULO, DOURADO, 4, 0)], rot=-1)
    fim_t = colocar(fundo, t, 72, 56)

    lar_c = 600
    c = cartao(lar_c, [(quebrar(arte['corpo'], F_CORPO, lar_c - 72), F_CORPO, CREME, 10, 0)], rot=1)
    colocar(fundo, c, 60, fim_t + 60)

    lar_p = 480
    blocos = [(quebrar(p, F_MAO, lar_p - 72), F_MAO, CREME, 6, 16) for p in arte['passos']]
    p = cartao(lar_p, blocos, rot=-1)
    colocar(fundo, p, W - lar_p - 60, H - p.height - 70)

    OUT.mkdir(parents=True, exist_ok=True)
    destino = OUT / f"{arte['n']}.png"
    fundo.convert('RGB').save(destino, 'PNG')
    return destino

if __name__ == '__main__':
    qtd = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    for arte in ARTES[:qtd]:
        print(montar(arte))
