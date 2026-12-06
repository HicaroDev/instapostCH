"""Stories de terça-feira (08/12/2026), produzidos antes do dia, com linguagens visuais diferentes.

T1 Bom dia: fundo de ambiente (Gemini), tipografia Bahnschrift.
T2 Dica prática: papel claro, número gigante e lista, tipografia Corbel.
T3 Engenharia: cena de quadro 2 (I006), faixa inferior, Segoe UI Bold.
T4 Pergunta: fundo navy, tipografia Consola grande, sem imagem.

Texto aplicado por código. Nada é publicado. Uso: python conteudo_terca_0812.py <pasta>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
GEN = RAIZ / 'NEX' / '11-piloto-automatico' / '20261206-benchmark-visual-003'
W, H = 1080, 1920
MARGEM = 88
F_BAHN = 'C:/Windows/Fonts/bahnschrift.ttf'
F_BAHN_B = 'C:/Windows/Fonts/bahnschrift.ttf'
F_CORBEL_B = 'C:/Windows/Fonts/corbelb.ttf'
F_CORBEL = 'C:/Windows/Fonts/corbel.ttf'
F_SEGOE_B = 'C:/Windows/Fonts/segoeuib.ttf'
F_SEGOE = 'C:/Windows/Fonts/segoeui.ttf'
F_CONSOLA = 'C:/Windows/Fonts/consola.ttf'
PAPEL = (244, 240, 230)
TINTA = (25, 34, 48)
LARANJA = (224, 110, 30)
AZUL = (11, 31, 51)
CIANO = (0, 200, 255)
CLARO = (215, 226, 236)


def f(caminho, tam):
    return ImageFont.truetype(caminho, tam)


def cobrir(img):
    escala = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * escala), round(img.height * escala)), Image.LANCZOS)
    x0, y0 = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x0, y0, x0 + W, y0 + H))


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


def escurecer_faixa(img, y_ini, y_fim, alfa_max):
    sombra = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(sombra)
    for y in range(y_ini, y_fim):
        k = (y - y_ini) / max(1, y_fim - y_ini)
        d.line([(0, y), (W, y)], fill=int(alfa_max * k ** 0.8))
    return Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), img, sombra)


def t1_bom_dia():
    img = cobrir(Image.open(GEN / 'gemini_ambiente_original.png').convert('RGB'))
    img = escurecer_faixa(img, 0, 1000, 0)  # sem escurecimento extra: o céu já é escuro
    sombra = Image.new('L', (W, H), 0)
    ds = ImageDraw.Draw(sombra)
    for y in range(0, 1100):
        ds.line([(0, y), (W, y)], fill=int(210 * (1 - y / 1100) ** 0.8))
    img = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), img, sombra)
    d = ImageDraw.Draw(img)
    fk, ft, fs = f(F_CONSOLA, 38), f(F_BAHN, 110), f(F_BAHN, 44)
    d.text((MARGEM, 240), 'TERÇA · BOM DIA', font=fk, fill=LARANJA)
    y = escrever(d, (MARGEM, 310), 'Terça é dia de fazer, não de planejar de novo.', ft, (255, 255, 255), 1.05)
    escrever(d, (MARGEM, y + 40), 'Escolha o passo que destrava o resto.', fs, CLARO, 1.3)
    return img


def t2_dica_pratica():
    img = Image.new('RGB', (W, H), PAPEL)
    d = ImageDraw.Draw(img)
    d.text((MARGEM, 200), 'DICA PRÁTICA', font=f(F_CONSOLA, 38), fill=LARANJA)
    d.text((MARGEM - 14, 290), '3', font=f(F_BAHN, 520), fill=(232, 222, 205))
    fb = f(F_CORBEL_B, 84)
    y = escrever(d, (MARGEM, 760), 'Três informações antes de pedir qualquer texto à IA:', fb, TINTA, 1.08)
    itens = ['Para quem é?', 'Qual decisão ele deve tomar?', 'O que não pode aparecer?']
    y += 60
    for i, texto in enumerate(itens, 1):
        d.text((MARGEM, y), f'{i}.', font=f(F_CORBEL_B, 60), fill=LARANJA)
        y = escrever(d, (MARGEM + 80, y + 4), texto, f(F_CORBEL, 56), TINTA, 1.1, W - 2 * MARGEM - 80) + 28
    d.line([(MARGEM, y + 40), (W - MARGEM, y + 40)], fill=TINTA, width=2)
    escrever(d, (MARGEM, y + 80), 'Contexto melhor gera resposta melhor.', f(F_CORBEL, 40), (0, 120, 160), 1.2)
    return img


def t3_engenharia():
    base = cobrir(Image.open(GEN / 'gemini_cena_quadro2.png').convert('RGB'))
    sombra = Image.new('L', (W, H), 0)
    ds = ImageDraw.Draw(sombra)
    for y in range(1300, H):
        ds.line([(0, y), (W, y)], fill=int(240 * ((y - 1300) / (H - 1300)) ** 0.8))
    img = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), base, sombra)
    d = ImageDraw.Draw(img)
    d.text((MARGEM, 1400), 'ENGENHARIA · COORDENAÇÃO', font=f(F_CONSOLA, 38), fill=LARANJA)
    escrever(d, (MARGEM, 1470), 'A detecção de conflitos aponta a interferência antes da obra.',
             f(F_SEGOE_B, 76), (255, 255, 255), 1.06)
    return img


def t4_pergunta():
    img = Image.new('RGB', (W, H), AZUL)
    d = ImageDraw.Draw(img)
    for x in range(MARGEM, W - MARGEM + 1, 220):
        d.line([(x, 0), (x, H)], fill=(20, 44, 68), width=1)
    d.text((MARGEM, 560), '> PERGUNTA_DO_DIA', font=f(F_CONSOLA, 44), fill=CIANO)
    escrever(d, (MARGEM, 680), 'Qual foi a última vez que você testou uma ideia antes de decidir?',
             f(F_CONSOLA, 80), (255, 255, 255), 1.22)
    d.text((MARGEM, H - 330), 'Responda nos comentários.', font=f(F_SEGOE, 42), fill=CLARO)
    return img


HISTORIAS = {
    'T1-bom-dia': t1_bom_dia,
    'T2-dica-pratica': t2_dica_pratica,
    'T3-engenharia': t3_engenharia,
    'T4-pergunta': t4_pergunta,
}


if __name__ == '__main__':
    saida = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('.')
    saida.mkdir(parents=True, exist_ok=True)
    for nome, fn in HISTORIAS.items():
        fn().save(saida / f'story-{nome}.png', 'PNG')
        print(saida / f'story-{nome}.png')
