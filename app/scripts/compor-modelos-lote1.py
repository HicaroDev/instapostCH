# -*- coding: utf-8 -*-
# Lote 1 de modelos de postagem (8 modelos = 2 por referência das imagens 1 a 4 da pasta modelos).
# Referências: bom dia 02 (M1), Bom dia 03 (M2), Bomdia modelo01 (M3), Elegante de ouro (M4).
# Bom dia = sempre Suíça (fotos alpinas geradas). Nex não aparece nestes modelos.
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FOTOS = Path('app/pacotes/modelos-aprovacao/lote-1/fotos')
OUT = Path('app/pacotes/modelos-aprovacao/lote-1')
FONTES = 'C:/Windows/Fonts/'
W_STORY, H_STORY = 1080, 1920
W_FEED, H_FEED = 1080, 1350
BRANCO = (255, 255, 255)
OURO = (212, 175, 90)
PRETO = (14, 14, 14)

def f(nome, tam):
    return ImageFont.truetype(FONTES + nome, tam)

def cobrir(path, w, h, deslocamento=0.5):
    """Recorta a foto para preencher w x h sem distorcer."""
    img = Image.open(path).convert('RGB')
    escala = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * escala) + 1, int(img.height * escala) + 1))
    x = int((img.width - w) * deslocamento)
    y = (img.height - h) // 2
    return img.crop((x, y, x + w, y + h)).convert('RGBA')

def texto_sombra(d, xy, txt, fnt, fill=BRANCO, sombra=(0, 0, 0, 170), off=4):
    x, y = xy
    d.text((x + off, y + off), txt, font=fnt, fill=sombra)
    d.text((x, y), txt, font=fnt, fill=fill)

def centro(d, y, txt, fnt, w, fill=BRANCO):
    tw = d.textlength(txt, font=fnt)
    d.text(((w - tw) / 2, y), txt, font=fnt, fill=fill)

def caixa(base, box, raio=34, cor=(0, 0, 0, 120)):
    """Caixa translúcida arredondada (estilo legenda de story)."""
    c = Image.new('RGBA', base.size, (0, 0, 0, 0))
    ImageDraw.Draw(c).rounded_rectangle(box, radius=raio, fill=cor, outline=(255, 255, 255, 90), width=2)
    base.alpha_composite(c)

def quebrar(d, txt, fnt, larg):
    linhas, atual = [], ''
    for p in txt.split():
        t = (atual + ' ' + p).strip()
        if d.textlength(t, font=fnt) <= larg:
            atual = t
        else:
            linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas

# ---------- M1A: bom dia 02 -> foto cheia, BOM/DIA empilhado, legenda em caixa ----------
def m1a():
    base = cobrir(FOTOS / 'floresta-neblina.png', W_STORY, H_STORY)
    d = ImageDraw.Draw(base)
    d.text((70, 90), 'QUA, 16  ·  TICINO 17°', font=f('bahnschrift.ttf', 40), fill=BRANCO)
    f_big = f('bahnschrift.ttf', 330)
    texto_sombra(d, (70, 260), 'BOM', f_big)
    texto_sombra(d, (70, 560), 'DIA', f_big)
    caixa(base, (60, 1420, W_STORY - 60, 1700))
    d = ImageDraw.Draw(base)
    f_leg = f('georgiai.ttf', 52)
    for i, ln in enumerate(quebrar(d, 'Cada dia é uma nova chance de vencer o que ontem parecia impossível.', f_leg, 900)):
        centro(d, 1460 + i * 70, ln, f_leg, W_STORY)
    d.text((70, 1820), 'Suíça · Ticino', font=f('segoeuisl.ttf', 42), fill=BRANCO)
    return base

# ---------- M1B: bom dia 02 (variação) -> foto em faixa superior, faixa escura embaixo ----------
def m1b():
    base = Image.new('RGBA', (W_STORY, H_STORY), PRETO + (255,))
    foto = cobrir(FOTOS / 'lago-entardecer.png', W_STORY, 1260)
    base.paste(foto, (0, 0))
    d = ImageDraw.Draw(base)
    f_big = f('bahnschrift.ttf', 230)
    d.rectangle((0, 1260, W_STORY, H_STORY), fill=PRETO + (255,))
    d.text((70, 1300), 'BOM DIA', font=f_big, fill=OURO)
    f_leg = f('georgia.ttf', 58)
    for i, ln in enumerate(quebrar(d, 'Hoje pode ser mais um dia. Também pode ser o dia.', f_leg, 940)):
        d.text((70, 1560 + i * 80), ln, font=f_leg, fill=BRANCO)
    d.text((70, 1800), 'Lago Ceresio · Ticino', font=f('segoeuisl.ttf', 42), fill=OURO)
    return base

# ---------- M2A: Bom dia 03 -> BOM DIA! em destaque, texto em caixa preta ----------
def m2a():
    base = cobrir(FOTOS / 'trilha-montanha.png', W_STORY, H_STORY)
    d = ImageDraw.Draw(base)
    centro(d, 170, 'BOM DIA!', f('ariblk.ttf', 140), W_STORY)
    caixa(base, (80, 1380, W_STORY - 80, 1720), raio=20, cor=(0, 0, 0, 150))
    d = ImageDraw.Draw(base)
    f_leg = f('arialbd.ttf', 60)
    y = 1420
    for ln in ['HOJE A MONTANHA', 'ESPERA POR VOCÊ.']:
        centro(d, y, ln, f_leg, W_STORY)
        y += 78
    centro(d, 1600, 'SÓ DEPENDE DE VOCÊ', f('arialbd.ttf', 46), W_STORY, fill=OURO)
    return base

# ---------- M2B: Bom dia 03 (variação) -> texto sobre foto com faixa dourada ----------
def m2b():
    base = cobrir(FOTOS / 'lago-entardecer.png', W_STORY, H_STORY)
    d = ImageDraw.Draw(base)
    d.rectangle((0, 1120, W_STORY, 1200), fill=OURO + (255,))
    centro(d, 1310, 'BOM DIA!', f('ariblk.ttf', 150), W_STORY)
    f_leg = f('arialbd.ttf', 48)
    centro(d, 1520, 'PASSEIE PELO LAGO HOJE.', f_leg, W_STORY)
    centro(d, 1590, 'O DIA É SEU.', f_leg, W_STORY, fill=OURO)
    return base

# ---------- M3A: Bomdia modelo01 -> título contornado, cartão de clima ----------
def m3a():
    base = cobrir(FOTOS / 'lago-entardecer.png', W_STORY, H_STORY)
    d = ImageDraw.Draw(base)
    fo = f('bahnschrift.ttf', 230)
    d.text((90, 250), 'bom dia', font=fo, fill=(0, 0, 0, 0), stroke_width=4, stroke_fill=BRANCO)
    # cartão de clima (estilo widget)
    cartao = Image.new('RGBA', (460, 300), (0, 0, 0, 0))
    dc = ImageDraw.Draw(cartao)
    dc.rounded_rectangle((0, 0, 460, 300), radius=40, fill=(20, 40, 70, 210))
    dc.text((40, 30), 'Lugano', font=f('bahnschrift.ttf', 50), fill=BRANCO)
    dc.text((40, 100), '17°', font=f('bahnschrift.ttf', 110), fill=BRANCO)
    dc.text((40, 230), 'Ensolarado · Máx 19°', font=f('segoeui.ttf', 34), fill=BRANCO)
    base.alpha_composite(cartao, (90, 1040))
    cal = Image.new('RGBA', (260, 260), (0, 0, 0, 0))
    dl = ImageDraw.Draw(cal)
    dl.rounded_rectangle((0, 0, 260, 260), radius=36, fill=(255, 255, 255, 240))
    dl.text((58, 26), 'QUA.', font=f('bahnschrift.ttf', 46), fill=(220, 40, 40))
    dl.text((50, 70), '16', font=f('bahnschrift.ttf', 150), fill=(20, 20, 20))
    base.alpha_composite(cal, (600, 1000))
    d = ImageDraw.Draw(base)
    d.text((90, 1600), 'Estação: inverno nos Alpes', font=f('segoeui.ttf', 58), fill=BRANCO)
    return base

# ---------- M3B: Bomdia modelo01 (variação) -> cartão de estação e título sólido ----------
def m3b():
    base = cobrir(FOTOS / 'trilha-montanha.png', W_STORY, H_STORY)
    # véu escuro no topo para o texto branco ficar legível sobre o céu claro
    veu = Image.new('RGBA', (W_STORY, 760), (0, 0, 0, 0))
    dv = ImageDraw.Draw(veu)
    for yv in range(760):
        dv.line((0, yv, W_STORY, yv), fill=(10, 20, 40, int(170 * (1 - yv / 760))))
    base.alpha_composite(veu)
    d = ImageDraw.Draw(base)
    d.text((90, 240), 'bom dia', font=f('bahnschrift.ttf', 250), fill=BRANCO)
    cartao = Image.new('RGBA', (900, 260), (0, 0, 0, 0))
    dc = ImageDraw.Draw(cartao)
    dc.rounded_rectangle((0, 0, 900, 260), radius=40, fill=(255, 255, 255, 230))
    dc.text((50, 40), 'Estação da semana', font=f('segoeui.ttf', 46), fill=(40, 40, 40))
    dc.text((50, 110), 'Outono nos Alpes', font=f('georgiab.ttf', 84), fill=(20, 20, 20))
    base.alpha_composite(cartao, (90, 1400))
    return base

# ---------- M4A: Elegante de ouro -> feed escuro, moldura dourada, título e lista ----------
def m4a():
    base = Image.new('RGBA', (W_FEED, H_FEED), PRETO + (255,))
    d = ImageDraw.Draw(base)
    d.rectangle((40, 40, W_FEED - 40, H_FEED - 40), outline=OURO + (255,), width=3)
    d.text((100, 110), 'DICA', font=f('georgiab.ttf', 150), fill=OURO)
    d.line((100, 300, W_FEED - 100, 300), fill=OURO + (255,), width=2)
    f_it = f('georgia.ttf', 58)
    y = 360
    for ln in quebrar(d, 'Antes de pedir algo à IA, defina contexto, público e formato.', f_it, W_FEED - 200):
        d.text((100, y), ln, font=f_it, fill=BRANCO)
        y += 76
    for i, item in enumerate(['Quem vai ler?', 'O que você quer?', 'Em que formato?']):
        yy = 760 + i * 130
        d.ellipse((100, yy + 12, 132, yy + 44), outline=OURO + (255,), width=3)
        d.text((160, yy), item, font=f('arialbd.ttf', 56), fill=BRANCO)
    d.text((100, 1200), 'MODELO DE TEXTO · SUÍÇA & IA', font=f('arialbd.ttf', 34), fill=OURO)
    return base

# ---------- M4B: Elegante de ouro (variação) -> foto em círculo com anel dourado ----------
def m4b():
    base = Image.new('RGBA', (W_FEED, H_FEED), PRETO + (255,))
    foto = cobrir(FOTOS / 'floresta-neblina.png', 620, 620)
    mascara = Image.new('L', (620, 620), 0)
    ImageDraw.Draw(mascara).ellipse((0, 0, 619, 619), fill=255)
    base.paste(foto, (230, 110), mascara)
    d = ImageDraw.Draw(base)
    d.ellipse((220, 100, 860, 740), outline=OURO + (255,), width=6)
    centro(d, 820, 'BOM DIA', f('georgiab.ttf', 120), W_FEED, fill=OURO)
    f_it = f('georgia.ttf', 50)
    for i, ln in enumerate(quebrar(d, 'Cada dia é uma nova chance. Escolha o seu caminho.', f_it, 860)):
        centro(d, 980 + i * 70, ln, f_it, W_FEED)
    centro(d, 1210, 'Ticino · Suíça', f('arialbd.ttf', 36), W_FEED, fill=OURO)
    return base

MODELOS = [
    ('M1A-bomdia02', m1a, W_STORY, H_STORY),
    ('M1B-bomdia02', m1b, W_STORY, H_STORY),
    ('M2A-bomdia03', m2a, W_STORY, H_STORY),
    ('M2B-bomdia03', m2b, W_STORY, H_STORY),
    ('M3A-bomdiamodelo01', m3a, W_STORY, H_STORY),
    ('M3B-bomdiamodelo01', m3b, W_STORY, H_STORY),
    ('M4A-eleganteouro', m4a, W_FEED, H_FEED),
    ('M4B-eleganteouro', m4b, W_FEED, H_FEED),
]

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for nome, fn, _, _ in MODELOS:
        img = fn().convert('RGB')
        destino = OUT / f'{nome}.png'
        img.save(destino, 'PNG')
        print(destino)
