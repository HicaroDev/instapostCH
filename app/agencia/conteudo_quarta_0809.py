"""Stories de quarta-feira (09/12/2026), com direções artísticas diferentes.

Q1 Liquid Glass: painel de vidro translúcido sobre gradiente (interface líquida).
Q2 Brutalismo: blocos pretos sobre amarelo, tipografia pesada, sem imagem.
Q3 Infografia técnica: demonstração visual de interferência BIM (duto x tubulação), desenhada em isométrico.
Q4 Fotografia editorial: foto gerada (ilustrativa, não é registro real), duotom quente, legenda de editorial.

Texto e desenho aplicados por código. Nada é publicado.
Uso: python conteudo_quarta_0809.py <pasta>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

RAIZ = Path(__file__).resolve().parents[2]
GEN = RAIZ / 'NEX' / '11-piloto-automatico' / '20261206-benchmark-visual-003'
W, H = 1080, 1920
MARGEM = 88
F_BAHN = 'C:/Windows/Fonts/bahnschrift.ttf'
F_BAHN_B = 'C:/Windows/Fonts/bahnschrift.ttf'
F_SEGOE = 'C:/Windows/Fonts/segoeui.ttf'
F_SEGOE_B = 'C:/Windows/Fonts/segoeuib.ttf'
F_CONSOLA = 'C:/Windows/Fonts/consola.ttf'
F_CORBEL_B = 'C:/Windows/Fonts/corbelb.ttf'
F_CORBEL = 'C:/Windows/Fonts/corbel.ttf'


def f(caminho, tam):
    return ImageFont.truetype(caminho, tam)


def quebrar(texto, fonte, largura, draw):
    linhas, atual = [], ''
    for palavra in texto.split():
        tent = f'{atual} {palavra}'.strip()
        if draw.textlength(tent, font=fonte) <= largura:
            atual = tent
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def escrever(draw, xy, texto, fonte, cor, espaco=1.12, largura=W - 2 * MARGEM):
    x, y = xy
    for ln in quebrar(texto, fonte, largura, draw):
        draw.text((x, y), ln, font=fonte, fill=cor)
        y += int(fonte.size * espaco)
    return y


def cobrir(img):
    escala = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * escala), round(img.height * escala)), Image.LANCZOS)
    x0, y0 = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x0, y0, x0 + W, y0 + H))


def gradiente(topo, base):
    img = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(int(topo[i] * (1 - k) + base[i] * k) for i in range(3)))
    return img


# ----------------------------------------------------------------- Q1 Liquid Glass
def q1_liquid_glass():
    img = gradiente((18, 60, 90), (70, 30, 110))
    d = ImageDraw.Draw(img)
    # manchas de cor difusas (fundo líquido)
    manchas = Image.new('RGB', (W, H), (0, 0, 0))
    md = ImageDraw.Draw(manchas)
    md.ellipse([-200, 300, 600, 1100], fill=(0, 200, 255))
    md.ellipse([500, 900, 1300, 1700], fill=(255, 120, 60))
    md.ellipse([200, 1400, 900, 2000], fill=(180, 80, 255))
    manchas = manchas.filter(ImageFilter.GaussianBlur(140))
    img = Image.blend(img, Image.composite(manchas, img, manchas.convert('L').point(lambda v: 255 if v > 10 else 0)), 0.55)
    # painel de vidro: região desfocada + véu branco translúcido + borda de luz
    cx0, cy0, cx1, cy1 = MARGEM, 560, W - MARGEM, 1360
    regiao = img.crop((cx0, cy0, cx1, cy1)).filter(ImageFilter.GaussianBlur(22))
    vidro = Image.new('RGBA', (cx1 - cx0, cy1 - cy0), (255, 255, 255, 40))
    base = Image.new('RGBA', (cx1 - cx0, cy1 - cy0), (0, 0, 0, 0))
    base.paste(regiao, (0, 0))
    base = Image.alpha_composite(base.convert('RGBA'), vidro)
    mascara = Image.new('L', base.size, 0)
    ImageDraw.Draw(mascara).rounded_rectangle([0, 0, base.width - 1, base.height - 1], radius=64, fill=255)
    img.paste(base.convert('RGB'), (cx0, cy0), mascara)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=64, outline=(255, 255, 255), width=3)
    fk, ft, fs = f(F_CONSOLA, 38), f(F_BAHN, 86), f(F_SEGOE, 40)
    d.text((cx0 + 60, cy0 + 70), 'PROCESSO · REVISÃO', font=fk, fill=(255, 220, 160))
    y = escrever(d, (cx0 + 60, cy0 + 150), 'Revisar antes de publicar também é trabalho.', ft,
                 (255, 255, 255), 1.08, largura=(cx1 - cx0) - 120)
    escrever(d, (cx0 + 60, y + 40), 'Leia o texto como o leitor vai ler.', fs, (225, 235, 245), 1.3,
             largura=(cx1 - cx0) - 120)
    return img


# ----------------------------------------------------------------- Q2 Brutalismo
def q2_brutalismo():
    amarelo, preto = (255, 230, 0), (10, 10, 10)
    img = Image.new('RGB', (W, H), amarelo)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 520], fill=preto)
    d.text((MARGEM, 190), 'MANIFESTO', font=f(F_CONSOLA, 60), fill=amarelo)
    ft = f(F_BAHN_B, 170)
    y = 700
    for linha in ['A IA', 'ESCREVE.', 'VOCÊ', 'ASSINA.']:
        d.text((MARGEM - 6, y), linha, font=ft, fill=preto)
        y += 180
    d.rectangle([MARGEM, 1560, W - MARGEM, 1600], fill=preto)
    escrever(d, (MARGEM, 1650), 'Sem revisão, não é seu.', f(F_SEGOE_B, 52), preto, 1.1)
    return img


# ----------------------------------------------------------------- Q3 Infografia BIM (isométrico)
def iso(x, y, z, ox=540, oy=1000, s=70):
    """Projeção isométrica simples: x, y, z em unidades; devolve pixels."""
    px = ox + (x - y) * s * 0.866
    py = oy + (x + y) * s * 0.5 - z * s
    return px, py


def caixa_iso(d, x0, y0, z0, dx, dy, dz, cor, ox, oy):
    p = lambda x, y, z: iso(x, y, z, ox, oy)
    topo = [p(x0, y0, z0 + dz), p(x0 + dx, y0, z0 + dz), p(x0 + dx, y0 + dy, z0 + dz), p(x0, y0 + dy, z0 + dz)]
    frente = [p(x0, y0 + dy, z0), p(x0 + dx, y0 + dy, z0), p(x0 + dx, y0 + dy, z0 + dz), p(x0, y0 + dy, z0 + dz)]
    lado = [p(x0 + dx, y0, z0), p(x0 + dx, y0 + dy, z0), p(x0 + dx, y0 + dy, z0 + dz), p(x0 + dx, y0, z0 + dz)]
    c = cor
    d.polygon(frente, fill=tuple(int(v * 0.7) for v in c), outline=(15, 25, 35))
    d.polygon(lado, fill=tuple(int(v * 0.5) for v in c), outline=(15, 25, 35))
    d.polygon(topo, fill=c, outline=(15, 25, 35))


def tubo_iso(d, pontos, raio, cor, ox, oy):
    """Tubo: linha grossa mais contorno, ao longo de pontos 3D."""
    px = [iso(x, y, z, ox, oy) for x, y, z in pontos]
    for a, b in zip(px, px[1:]):
        d.line([a, b], fill=(20, 30, 40), width=raio * 2 + 6)
    for a, b in zip(px, px[1:]):
        d.line([a, b], fill=cor, width=raio * 2)


def q3_interferencia_bim():
    img = Image.new('RGB', (W, H), (12, 22, 34))
    d = ImageDraw.Draw(img)
    # grade do piso (referência de projeto)
    ox, oy = 540, 1040
    for i in range(-6, 7):
        d.line([iso(i, -6, 0, ox, oy), iso(i, 6, 0, ox, oy)], fill=(30, 50, 70), width=2)
        d.line([iso(-6, i, 0, ox, oy), iso(6, i, 0, ox, oy)], fill=(30, 50, 70), width=2)
    # duto retangular (ao longo de x) em z 2.0 a 2.6
    caixa_iso(d, -4, -0.5, 2.0, 8, 1.0, 0.6, (120, 170, 200), ox, oy)
    # tubulação (ao longo de y) cruzando o duto em z 2.3
    tubo_iso(d, [(0.5, -4.5, 2.3), (0.5, 0, 2.3), (0.5, 4.5, 2.3)], 14, (240, 150, 60), ox, oy)
    # marcação do ponto de colisão (x=0.5, y=0, z=2.3)
    cx, cy = iso(0.5, 0.0, 2.3, ox, oy)
    d.ellipse([cx - 90, cy - 90, cx + 90, cy + 90], outline=(255, 60, 60), width=8)
    d.line([(cx + 60, cy - 60), (cx + 260, cy - 260)], fill=(255, 60, 60), width=5)
    fk, fs, fl = f(F_CONSOLA, 38), f(F_SEGOE_B, 70), f(F_SEGOE, 40)
    d.text((cx + 275, cy - 300), 'COLISÃO', font=fk, fill=(255, 60, 60))
    d.text((MARGEM, 240), 'BIM · DETECÇÃO DE INTERFERÊNCIA', font=fk, fill=(255, 140, 40))
    y = escrever(d, (MARGEM, 310), 'O duto e a tubulação ocupam o mesmo espaço.', fs, (255, 255, 255), 1.08)
    escrever(d, (MARGEM, y + 30), 'Detectar isso no modelo evita o retrabalho na obra.', fl, (200, 215, 230), 1.3)
    d.text((MARGEM, H - 340), 'DUTO  ·  TUBULAÇÃO  ·  PONTO DE COLISÃO', font=f(F_CONSOLA, 34), fill=(150, 180, 205))
    d.text((MARGEM, H - 290), 'Representação esquemática, não é um projeto real.', font=f(F_SEGOE, 34), fill=(130, 150, 170))
    return img


# ----------------------------------------------------------------- Q4 Fotografia editorial
def q4_editorial():
    base = cobrir(Image.open(GEN / 'gemini_ambiente_original.png').convert('RGB'))
    pb = ImageOps.grayscale(base)
    duo = ImageOps.colorize(pb, black=(28, 18, 12), white=(246, 232, 210), mid=(150, 110, 80))
    img = duo.copy()
    d = ImageDraw.Draw(img)
    d.rectangle([MARGEM - 24, 200, MARGEM - 20, 1000], fill=(246, 232, 210))
    d.text((MARGEM, 200), 'ESPAÇO · PLANEJAMENTO', font=f(F_CONSOLA, 38), fill=(246, 232, 210))
    ft = f(F_CORBEL_B, 132)
    escrever(d, (MARGEM, 1180), 'Antes de construir, o projeto precisa caber.', ft, (246, 232, 210), 1.05)
    d.text((MARGEM, H - 130), 'Imagem ilustrativa gerada por IA. Não é um registro real.',
           font=f(F_CORBEL, 36), fill=(220, 200, 170))
    return img


HISTORIAS = {
    'Q1-liquid-glass': q1_liquid_glass,
    'Q2-brutalismo': q2_brutalismo,
    'Q3-infografia-bim': q3_interferencia_bim,
    'Q4-editorial': q4_editorial,
}


if __name__ == '__main__':
    saida = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('.')
    saida.mkdir(parents=True, exist_ok=True)
    for nome, fn in HISTORIAS.items():
        destino = saida / f'story-{nome}.png'
        fn().save(destino, 'PNG')
        print(destino)
