"""Quarta-feira 09/12/2026, versão 2: artes compostas sobre imagens do Gemini.

Cada peça tem direção própria (não é template): tratamento de foto, tipografia e hierarquia diferentes.
- W1 Engenharia: fotografia full-bleed, título em Georgia sobre sombra à esquerda (editorial).
- W2 Humor: letterbox cinematográfico, legenda curta em Consola como legenda de filme.
- W3 Inovação: título grande em Bahnschrift Bold no espaço negativo do céu, régua fina.
- W4 Cotidiano: nota manuscrita em Corbel itálico sobre sombra inferior, como anotação no caderno.

Texto e acabamento por código. Imagem é do Gemini (bruto). Nada é publicado.
Uso: python composicao_quarta_v2.py <pasta_saida>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
BRUTO = RAIZ / 'NEX' / '11-piloto-automatico' / '20261209-quarta-v2' / 'bruto'
W, H = 1080, 1920
MARGEM = 88


def f(caminho, tam):
    return ImageFont.truetype(caminho, tam)


def cobrir(img):
    escala = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * escala), round(img.height * escala)), Image.LANCZOS)
    x0, y0 = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x0, y0, x0 + W, y0 + H))


def sombra_lateral_esquerda(img, alfa_max=190, largura=760):
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    for x in range(largura):
        d.line([(x, 0), (x, H)], fill=int(alfa_max * (1 - x / largura) ** 1.2))
    return Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), img, m)


def sombra_inferior(img, y_ini, alfa_max=200):
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    for y in range(y_ini, H):
        d.line([(0, y), (W, y)], fill=int(alfa_max * ((y - y_ini) / (H - y_ini)) ** 0.9))
    return Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), img, m)


def sombra_superior(img, y_fim, alfa_max=190):
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    for y in range(y_fim):
        d.line([(0, y), (W, y)], fill=int(alfa_max * (1 - y / y_fim) ** 1.1))
    return Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), img, m)


def vinheta(img, forca=0.35):
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([-W * 0.2, -H * 0.1, W * 1.2, H * 1.1], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(180))
    escuro = Image.new('RGB', (W, H), (0, 0, 0))
    return Image.composite(img, escuro, m.point(lambda v: int(255 * (1 - forca) + v * forca)))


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


def escrever(draw, xy, texto, fonte, cor, espaco=1.1, largura=W - 2 * MARGEM):
    x, y = xy
    for ln in quebrar(texto, fonte, largura, draw):
        draw.text((x, y), ln, font=fonte, fill=cor)
        y += int(fonte.size * espaco)
    return y


def w1_engenharia():
    img = cobrir(Image.open(BRUTO / 'w1_ponte_juntas.png').convert('RGB'))
    img = sombra_lateral_esquerda(img, 200, 820)
    img = vinheta(img, 0.3)
    d = ImageDraw.Draw(img)
    d.text((MARGEM, 760), 'ENGENHARIA · CURIOSIDADE', font=f('C:/Windows/Fonts/consola.ttf', 34), fill=(232, 196, 140))
    y = escrever(d, (MARGEM, 820), 'Por que as pontes têm juntas de dilatação?',
                 f('C:/Windows/Fonts/georgiab.ttf', 96), (248, 240, 228), 1.08, largura=640)
    escrever(d, (MARGEM, y + 48), 'Aço e concreto crescem com o calor. A junta é o espaço que deixa isso acontecer, sem a ponte trincar.',
             f('C:/Windows/Fonts/georgia.ttf', 40), (225, 214, 196), 1.36, largura=640)
    return img


def w2_humor():
    img = cobrir(Image.open(BRUTO / 'w2_robo_fila.png').convert('RGB'))
    img = sombra_superior(img, 520, 230)
    img = sombra_inferior(img, 1500, 230)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 150], fill=(0, 0, 0))
    d.rectangle([0, H - 150, W, H], fill=(0, 0, 0))
    d.text((MARGEM, 380), 'PLATAFORMA 7H12 · LOTADA', font=f('C:/Windows/Fonts/consola.ttf', 40), fill=(255, 176, 90))
    y = escrever(d, (MARGEM, 440), 'Trem lotado. O plano B também precisa de plano.',
                 f('C:/Windows/Fonts/segoeuib.ttf', 74), (255, 255, 255), 1.08)
    d.text((MARGEM, H - 110), 'Nex, sem pressa. Mas com café.', font=f('C:/Windows/Fonts/consola.ttf', 36), fill=(200, 210, 220))
    return img


def w3_inovacao():
    img = cobrir(Image.open(BRUTO / 'w3_casa_impressa.png').convert('RGB'))
    img = sombra_superior(img, 760, 150)
    img = vinheta(img, 0.25)
    d = ImageDraw.Draw(img)
    d.text((MARGEM, 200), 'INOVAÇÃO · CONSTRUÇÃO', font=f('C:/Windows/Fonts/consola.ttf', 36), fill=(170, 210, 240))
    d.rectangle([MARGEM, 280, W - MARGEM, 284], fill=(170, 210, 240))
    y = escrever(d, (MARGEM, 330), 'Casas impressas em 3D já saem do papel.',
                 f('C:/Windows/Fonts/bahnschrift.ttf', 104), (255, 255, 255), 1.0)
    escrever(d, (MARGEM, y + 36), 'A parede é depositada camada por camada, direto do modelo digital.',
             f('C:/Windows/Fonts/segoeui.ttf', 42), (205, 222, 236), 1.3)
    return img


def w4_cotidiano():
    img = cobrir(Image.open(BRUTO / 'w4_cafe_madrugada.png').convert('RGB'))
    img = sombra_inferior(img, 1000, 215)
    img = vinheta(img, 0.3)
    d = ImageDraw.Draw(img)
    y = escrever(d, (MARGEM, 1200), 'O primeiro café não passa por revisão.',
                 f('C:/Windows/Fonts/corbeli.ttf', 92), (250, 242, 228), 1.08)
    escrever(d, (MARGEM, y + 40), 'O rascunho da semana, nem ele.',
             f('C:/Windows/Fonts/corbeli.ttf', 60), (232, 200, 150), 1.2)
    d.text((MARGEM, H - 170), 'Rascunho de quarta, 05h40', font=f('C:/Windows/Fonts/consola.ttf', 32), fill=(190, 170, 140))
    return img


HISTORIAS = {
    'W1-engenharia-pontes': w1_engenharia,
    'W2-humor-trem': w2_humor,
    'W3-inovacao-casa-3d': w3_inovacao,
    'W4-cotidiano-cafe': w4_cotidiano,
}


if __name__ == '__main__':
    saida = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('.')
    saida.mkdir(parents=True, exist_ok=True)
    for nome, fn in HISTORIAS.items():
        destino = saida / f'story-{nome}.png'
        fn().save(destino, 'PNG')
        print(destino)
