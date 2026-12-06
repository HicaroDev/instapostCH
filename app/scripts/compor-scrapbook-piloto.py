# -*- coding: utf-8 -*-
# Piloto do scrapbook: fundo claro, verde escuro e preto.
# Título em cartão verde escuro (Gill Sans), corpo em Georgia com marca-texto amarelo,
# passos escritos à caneta (Segoe Script) com marca-texto verde-claro nas palavras-chave.
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG = Path('app/pacotes/scrapbook-piloto-2026-12-02/bg')
OUT = Path('app/pacotes/scrapbook-piloto-2026-12-02')
W, H = 1024, 1280
FONTES = 'C:/Windows/Fonts/'

VERDE = (20, 58, 44)        # verde escuro
PRETO = (22, 22, 22)
PAPEL = (250, 247, 238)
CREME = (244, 238, 222)
MARCA_AMARELA = (255, 226, 92, 170)
MARCA_VERDE = (170, 220, 170, 170)
CANETA = (18, 28, 40)

def fonte(nome, tam):
    return ImageFont.truetype(FONTES + nome, tam)

F_TITULO = fonte('GILSANUB.TTF', 72)
F_CORPO = fonte('georgiai.ttf', 40)
F_CANETA = fonte('segoescb.ttf', 42)

ARTES = [
    dict(n='01-curiosidade', bg='01-curiosidade.png', titulo='VOCÊ SABIA?',
         corpo='Seu cérebro pesa cerca de 2% do corpo, mas usa cerca de 20% da energia.',
         marcas=['20% da energia'],
         passos=['Ele trabalha até enquanto você dorme', 'Por isso o sono importa'],
         marcas_passo=['sono']),
    dict(n='03-dica', bg='03-dica.png', titulo='DICA DO DIA',
         corpo='Antes de pedir algo à IA, diga o contexto: público, objetivo e formato.',
         marcas=['o contexto'],
         passos=['1. Quem vai ler?', '2. O que você quer?', '3. Em que formato?'],
         marcas_passo=['formato']),
    dict(n='09-viagem', bg='09-viagem.png', titulo='SUÍÇA · TICINO',
         corpo='Sul da Suíça, fala italiana, lagos e merlot.',
         marcas=['merlot'],
         passos=['Dia 1: lago de Lugano', 'Dia 2: vilarejos de pedra', 'Dia 3: polenta e merlot'],
         marcas_passo=['merlot']),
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

def marca_texto(d, x, y, linha, fnt, trechos, cor):
    """Desenha retângulos de marca-texto atrás dos trechos presentes na linha."""
    for t in trechos:
        i = linha.find(t)
        if i >= 0:
            x0 = x + _medidor.textlength(linha[:i], font=fnt)
            x1 = x + _medidor.textlength(linha[:i + len(t)], font=fnt)
            d.rectangle((x0 - 4, y + fnt.size * 0.45, x1 + 4, y + fnt.size * 1.05), fill=cor)

def cartao(largura, blocos, rot=0, pad=36, fundo=PAPEL, borda=None):
    """blocos: (linhas, fonte, cor, espaco, depois, marcas, cor_marca)."""
    altura = pad * 2
    for linhas, fnt, _, sp, gap, _m, _c in blocos:
        altura += len(linhas) * (fnt.size + sp) + gap
    papel = Image.new('RGBA', (largura, altura), fundo + (255,))
    d = ImageDraw.Draw(papel, 'RGBA')
    if borda:
        d.rectangle((0, 0, largura - 1, altura - 1), outline=borda + (255,), width=2)
    y = pad
    for linhas, fnt, cor, sp, gap, marcas, cor_marca in blocos:
        for ln in linhas:
            marca_texto(d, pad, y, ln, fnt, marcas, cor_marca)
            d.text((pad, y), ln, font=fnt, fill=cor)
            y += fnt.size + sp
        y += gap
    m = 24
    sombra = Image.new('RGBA', (largura + 2 * m, altura + 2 * m), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rectangle((m + 5, m + 8, m + largura + 5, m + altura + 8), fill=(0, 0, 0, 110))
    sombra = sombra.filter(ImageFilter.GaussianBlur(8))
    tela = Image.new('RGBA', sombra.size, (0, 0, 0, 0))
    tela.alpha_composite(sombra)
    tela.alpha_composite(papel, (m, m))
    fita = Image.new('RGBA', (150, 40), (120, 170, 120, 200))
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
    t = cartao(lar_t, [(quebrar(arte['titulo'], F_TITULO, lar_t - 72), F_TITULO, CREME, 4, 0, [], None)],
               rot=-1, fundo=VERDE)
    fim_t = colocar(fundo, t, 72, 56)

    lar_c = 620
    c = cartao(lar_c, [(quebrar(arte['corpo'], F_CORPO, lar_c - 72), F_CORPO, PRETO, 10, 0,
                        arte['marcas'], MARCA_AMARELA)], rot=1, borda=VERDE)
    colocar(fundo, c, 60, fim_t + 60)

    lar_p = 480
    blocos = [(quebrar(p, F_CANETA, lar_p - 72), F_CANETA, CANETA, 6, 16, arte['marcas_passo'], MARCA_VERDE)
              for p in arte['passos']]
    p = cartao(lar_p, blocos, rot=-1, borda=VERDE)
    colocar(fundo, p, W - lar_p - 60, H - p.height - 70)

    OUT.mkdir(parents=True, exist_ok=True)
    destino = OUT / f"{arte['n']}.png"
    fundo.convert('RGB').save(destino, 'PNG')
    return destino

if __name__ == '__main__':
    for arte in ARTES:
        print(montar(arte))
