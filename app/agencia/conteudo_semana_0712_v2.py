"""Conteúdo da semana 07 a 13/12/2026, revisão v2 (Missão Operação NEX).

- Story 02 reformulado: linguagem editorial em papel claro, diagrama de três nós e conhecimento prático.
- Story 03 revisado: a identidade do personagem é a do original I007, sem regeneração; o texto é o pedido pelo Hícaro.
- Reel 01: 14 s, 9:16, três cenas com linguagens diferentes, narração em pt-BR (edge-tts) e legendas por cena.

Texto sempre aplicado por código. Nada é publicado.
"""
import asyncio
import json
import math
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / 'app' / 'pacotes' / 'imagens'
NEX_DIR = RAIZ / 'NEX' / '11-piloto-automatico'
GEN_VIS = NEX_DIR / '20261206-benchmark-visual-003'
CAMPANHA = NEX_DIR / '20261207-campanha-semana'
W, H = 1080, 1920
MARGEM = 88
FONT_B = 'C:/Windows/Fonts/segoeuib.ttf'
FONT_R = 'C:/Windows/Fonts/segoeui.ttf'
FONT_K = 'C:/Windows/Fonts/consola.ttf'
FONT_CORBEL_B = 'C:/Windows/Fonts/corbelb.ttf'
FONT_CORBEL = 'C:/Windows/Fonts/corbel.ttf'
FONT_SUICA = 'C:/Windows/Fonts/bahnschrift.ttf'
PAPEL = (244, 240, 230)
NAVY = (11, 31, 51)
LARANJA = (224, 110, 30)
CIANO_ESCURO = (0, 120, 160)
TINTA = (25, 34, 48)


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


def bloco(draw, xy, linhas, fonte, cor, espaco=1.15):
    x, y = xy
    x1 = x
    for ln in linhas:
        draw.text((x, y), ln, font=fonte, fill=cor)
        x1 = max(x1, x + draw.textlength(ln, font=fonte))
        y += int(fonte.size * espaco)
    return (x, xy[1], x1, y)


def cobrir(img, largura=W, altura=H, zoom=1.0, deslocamento=(0.5, 0.5)):
    """Ajusta a imagem ao quadro sem deformar. zoom > 1 amplia; deslocamento move o recorte (0 a 1)."""
    escala = max(largura / img.width, altura / img.height) * zoom
    im = img.resize((math.ceil(img.width * escala), math.ceil(img.height * escala)), Image.LANCZOS)
    x0 = int((im.width - largura) * deslocamento[0])
    y0 = int((im.height - altura) * deslocamento[1])
    return im.crop((x0, y0, x0 + largura, y0 + altura))


def estender_escuro(img_original, topo_px, base_px, cor_topo=(10, 16, 24), cor_base=(10, 16, 24)):
    """Estende a arte ORIGINAL (sem regerar o personagem) com degradê para cores escuras nas bordas."""
    w, h = img_original.size
    tela = Image.new('RGB', (w, h + topo_px + base_px), cor_base)
    tela.paste(img_original, (0, topo_px))
    borda_topo = ImageStat.Stat(img_original.crop((0, 0, w, 20))).mean
    borda_base = ImageStat.Stat(img_original.crop((0, h - 20, w, h))).mean
    borda_topo = tuple(int(v) for v in borda_topo)
    borda_base = tuple(int(v) for v in borda_base)
    d = ImageDraw.Draw(tela)
    for y in range(topo_px):
        k = (y / topo_px) ** 1.2
        d.line([(0, y), (w, y)], fill=tuple(int(cor_topo[i] * (1 - k) + borda_topo[i] * k) for i in range(3)))
    for y in range(base_px):
        k = 1 - (y / base_px) ** 1.2
        d.line([(0, topo_px + h + y), (w, topo_px + h + y)],
               fill=tuple(int(cor_base[i] * (1 - k) + borda_base[i] * k) for i in range(3)))
    return tela


# ----------------------------------------------------------------------------- Story 02 v2
def story_02_v2():
    fundo = Image.new('RGB', (W, H), PAPEL)
    d = ImageDraw.Draw(fundo)
    # Margem editorial de linha fina e numeração de nós em zigue-zague.
    ft = f(FONT_CORBEL_B, 96)
    fk = f(FONT_K, 38)
    fb = f(FONT_CORBEL_B, 50)
    fs = f(FONT_CORBEL, 40)
    caixas = [bloco(d, (MARGEM, 220), ['CHECKLIST · ANTES DE PUBLICAR'], fk, LARANJA, 1.0)]
    caixas.append(bloco(d, (MARGEM, 280), quebrar('Antes de usar um texto da IA, confira três coisas.', ft,
                                                  W - 2 * MARGEM, d), ft, TINTA, 1.05))
    d.line([(MARGEM, 640), (W - MARGEM, 640)], fill=TINTA, width=3)
    nos = [('Fonte e números', 'Cada dado tem origem?', (MARGEM, 960)),
           ('Tom para o público', 'Soa como você falaria?', (MARGEM, 1140)),
           ('Sua assinatura', 'Você sustenta o que publica?', (MARGEM, 1320))]
    # Espinha (desenhada antes dos círculos) vertical que liga os centros dos nós (fica à esquerda dos textos).
    d.line([(MARGEM + 58, 960 + 58), (MARGEM + 58, 1320 + 58)], fill=TINTA, width=3)
    for i, (titulo, pergunta, (x, y)) in enumerate(nos, 1):
        r = 58
        d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=LARANJA)
        d.text((x + r - 22, y + r - 34), f'{i}', font=f(FONT_SUICA, 56), fill=PAPEL)
        caixas.append(bloco(d, (x + 2 * r + 36, y + 6), [titulo], fb, TINTA, 1.0))
        caixas.append(bloco(d, (x + 2 * r + 36, y + 66), [pergunta], fs, CIANO_ESCURO, 1.0))
    caixas.append(bloco(d, (MARGEM, H - 300), ['Se alguma resposta for "não sei", volte à fonte.'],
                        f(FONT_CORBEL, 38), TINTA, 1.0))
    return fundo, caixas


# ----------------------------------------------------------------------------- Story 03 v2
def arte_bim_original():
    original = Image.open(RAW / 'I007' / 'art_raw.png').convert('RGB')
    return estender_escuro(original, topo_px=300, base_px=520)


def story_03_v2():
    base = cobrir(arte_bim_original(), zoom=1.0)
    img = base.copy()
    d = ImageDraw.Draw(img)
    sombra = Image.new('L', (W, H), 0)
    ds = ImageDraw.Draw(sombra)
    for y in range(1380, H):
        ds.line([(0, y), (W, y)], fill=int(235 * ((y - 1380) / (H - 1380)) ** 0.8))
    img = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), img, sombra)
    d = ImageDraw.Draw(img)
    fk, ft, fs = f(FONT_K, 38), f(FONT_SUICA, 70), f(FONT_R, 40)
    caixas = [bloco(d, (MARGEM, 1400), ['ENGENHARIA · BIM'], fk, (255, 140, 40), 1.0)]
    caixas.append(bloco(d, (MARGEM, caixas[-1][3] + 24),
                        quebrar('Identifique interferências no modelo antes que se tornem problemas na obra.',
                                ft, W - 2 * MARGEM, d), ft, (255, 255, 255), 1.04))
    return img, caixas


# ----------------------------------------------------------------------------- Reel 01 (14 s)
def cena_a_frame(t, dur):
    """Cena 1 (manchete): I006 com movimento lento de aproximação e título em entrada suave."""
    k = 1.0 + 0.10 * (t / dur)
    base = cobrir(Image.open(GEN_VIS / 'gemini_outpaint_I006_9x16.png').convert('RGB'), zoom=k,
                  deslocamento=(0.5, 0.3))
    sombra = Image.new('L', (W, H), 0)
    ds = ImageDraw.Draw(sombra)
    for y in range(1000):
        ds.line([(0, y), (W, y)], fill=int(200 * (1 - y / 1000) ** 0.7))
    img = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), base, sombra)
    d = ImageDraw.Draw(img)
    a = min(1.0, t / 0.6)
    fk, ft = f(FONT_K, 38), f(FONT_B, 116)
    d.text((MARGEM, int(300 + (1 - a) * 40)), 'CAMPANHA NEX · 07.12', font=fk, fill=(255, 140, 40))
    linhas = quebrar('A IA liberou tempo.', ft, W - 2 * MARGEM, d)
    y = int(380 + (1 - a) * 40)
    for ln in linhas:
        d.text((MARGEM, y), ln, font=ft, fill=(255, 255, 255))
        y += 124
    return img


def cena_b_frame(t, dur):
    """Cena 2 (scrapbook): papel claro, três cartões levemente girados que entram em sequência."""
    img = Image.new('RGB', (W, H), PAPEL)
    d = ImageDraw.Draw(img)
    fk, ft, fb, fn = f(FONT_K, 36), f(FONT_CORBEL_B, 86), f(FONT_CORBEL_B, 60), f(FONT_CORBEL, 40)
    d.text((MARGEM, 260), 'O QUE SOBRA PARA VOCÊ', font=fk, fill=LARANJA)
    y = 320
    for ln in quebrar('Julgamento, não repetição.', ft, W - 2 * MARGEM, d):
        d.text((MARGEM, y), ln, font=ft, fill=TINTA)
        y += 98
    cartoes = [('Triar', 'a máquina organiza', -3, 560),
               ('Rascunhar', 'a IA propõe opções', 2, 820),
               ('Julgar', 'você escolhe', -2, 1080)]
    for i, (titulo, nota, angulo, y0) in enumerate(cartoes):
        entrada = min(1.0, max(0.0, (t - i * 0.45) / 0.5))
        if entrada <= 0:
            continue
        cw, ch = 900, 300
        cartao = Image.new('RGBA', (cw, ch), (255, 255, 255, 255))
        cd = ImageDraw.Draw(cartao)
        cd.text((48, 40), titulo, font=fb, fill=TINTA)
        cd.text((48, 150), nota, font=fn, fill=CIANO_ESCURO)
        cartao = cartao.rotate(angulo, expand=True, resample=Image.BICUBIC)
        sombra = Image.new('RGBA', cartao.size, (0, 0, 0, 0))
        sombra.paste((0, 0, 0, 70), (0, 0), cartao.split()[3])
        sombra = sombra.filter(ImageFilter.GaussianBlur(12))
        dy = int((1 - entrada) * 60)
        x = (W - cartao.width) // 2
        img.paste(sombra, (x + 10, y0 + dy + 14), sombra)
        img.paste(cartao, (x, y0 + dy), cartao)
        # fita decorativa no topo do cartão
        ImageDraw.Draw(img).rectangle([x + cartao.width // 2 - 70, y0 + dy - 14, x + cartao.width // 2 + 70, y0 + dy + 6],
                                      fill=(200, 200, 190))
    return img


def cena_c_frame(t, dur):
    """Cena 3 (CTA): arte ORIGINAL do I007 estendida, movimento lento, pergunta final em sans Bahnschrift."""
    k = 1.0 + 0.06 * (t / dur)
    base = cobrir(arte_bim_original(), zoom=k, deslocamento=(0.5, 0.45))
    sombra = Image.new('L', (W, H), 0)
    ds = ImageDraw.Draw(sombra)
    for y in range(1150, H):
        ds.line([(0, y), (W, y)], fill=int(240 * ((y - 1150) / (H - 1150)) ** 0.8))
    img = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), base, sombra)
    d = ImageDraw.Draw(img)
    fk, ft = f(FONT_K, 38), f(FONT_SUICA, 88)
    d.text((MARGEM, 1390), 'PARA PENSAR', font=fk, fill=(255, 140, 40))
    return img


LEGENDAS = [
    (0.0, 0.34, 'A IA liberou tempo.'),
    (0.34, 0.68, 'O que sobra é a parte que pede julgamento. Ela organiza, rascunha e propõe. Você escolhe.'),
    (0.68, 1.0, 'Qual decisão você devolveria à sua semana?'),
]
NARRACAO = ('A IA liberou tempo. O que sobra é a parte que pede julgamento. Ela organiza, rascunha e propõe. '
            'Você escolhe. Qual decisão você devolveria à sua semana?')


def legenda_em(t, dur):
    for ini, fim, texto in LEGENDAS:
        if ini * dur <= t < fim * dur:
            return texto
    return ''


def desenhar_legenda(img, texto):
    if not texto:
        return img
    d = ImageDraw.Draw(img, 'RGBA')
    fonte = f(FONT_CORBEL_B, 44)
    linhas = quebrar(texto, fonte, W - 2 * MARGEM - 40, d)
    alt = len(linhas) * 56 + 40
    y0 = H - 260 - alt
    d.rounded_rectangle([MARGEM - 20, y0, W - MARGEM + 20, y0 + alt], radius=18, fill=(0, 0, 0, 150))
    y = y0 + 20
    for ln in linhas:
        largura = d.textlength(ln, font=fonte)
        d.text(((W - largura) / 2, y), ln, font=fonte, fill=(255, 255, 255))
        y += 56
    return img


def duracao_audio(caminho):
    import imageio_ffmpeg
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    r = subprocess.run([exe, '-i', str(caminho)], capture_output=True, text=True)
    m = re.search(r'Duration: (\d+):(\d+):(\d+\.\d+)', r.stderr)
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


async def gerar_narracao(caminho):
    import edge_tts
    com = edge_tts.Communicate(NARRACAO, 'pt-BR-AntonioNeural')
    await com.save(str(caminho))


def reel(saida_dir):
    saida_dir = Path(saida_dir)
    saida_dir.mkdir(parents=True, exist_ok=True)
    audio = saida_dir / 'reel-01-narracao.mp3'
    asyncio.run(gerar_narracao(audio))
    dur = max(duracao_audio(audio) + 0.6, 12.0)
    frames_dir = saida_dir / '_frames'
    frames_dir.mkdir(exist_ok=True)
    for old in frames_dir.glob('*.png'):
        old.unlink()
    fps = 24
    total = int(dur * fps)
    for i in range(total):
        t = i / fps
        if t < dur * 0.34:
            img = cena_a_frame(t, dur * 0.34)
        elif t < dur * 0.68:
            img = cena_b_frame(t - dur * 0.34, dur * 0.34)
        else:
            img = cena_c_frame(t - dur * 0.68, dur * 0.32)
        img = desenhar_legenda(img, legenda_em(t, dur))
        img.save(frames_dir / f'{i:05d}.png', 'PNG', optimize=False)
    import imageio_ffmpeg
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    saida = saida_dir / 'reel-01-semana-0712.mp4'
    subprocess.run([exe, '-y', '-framerate', str(fps), '-i', str(frames_dir / '%05d.png'), '-i', str(audio),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-c:a', 'aac', '-b:a', '128k',
                    '-shortest', '-movflags', '+faststart', str(saida)], check=True, capture_output=True)
    return {'arquivo': str(saida), 'duracao_s': round(dur, 2), 'quadros': total, 'fps': fps}


def stories_v2(saida_dir):
    saida_dir = Path(saida_dir)
    saida_dir.mkdir(parents=True, exist_ok=True)
    img2, _ = story_02_v2()
    img2.save(saida_dir / 'story-02-checklist-v2.png', 'PNG')
    img3, _ = story_03_v2()
    img3.save(saida_dir / 'story-03-bim-v2.png', 'PNG')
    return [str(saida_dir / 'story-02-checklist-v2.png'), str(saida_dir / 'story-03-bim-v2.png')]


if __name__ == '__main__':
    destino = Path(sys.argv[1]) if len(sys.argv) > 1 else CAMPANHA / 'v2'
    print(json.dumps({'stories': stories_v2(destino), 'reel': reel(destino)}, ensure_ascii=False, indent=2))
