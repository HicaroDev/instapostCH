"""Stories de segunda-feira (07/12/2026) da campanha NEX. Texto aplicado por código, sobre fundos gerados ou
desenhados. Medição de contraste pelo mesmo critério do benchmark (fundo real de cada caixa).

Uso: python app/agencia/stories_campanha_0712.py <pasta_de_saida>
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageStat

import benchmark_003 as bm

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / 'app' / 'pacotes' / 'imagens'
GEN = RAIZ / 'NEX' / '11-piloto-automatico' / '20261206-benchmark-visual-003'
BIM = RAIZ / 'NEX' / '11-piloto-automatico' / '20261207-campanha-semana' / 'fundo_bim_9x16.png'
W, H = 1080, 1920
MARGEM = 88
LARANJA = (255, 140, 40)
CIANO = (0, 200, 255)
BRANCO = (255, 255, 255)
CLARO = (215, 226, 236)
AZUL = (11, 31, 51)


def fonte(caminho, tam):
    return ImageFont.truetype(caminho, tam)


def cobrir(img):
    """Ajusta a imagem a 1080x1920 sem deformar (corte central)."""
    escala = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * escala), round(img.height * escala)), Image.LANCZOS)
    x0, y0 = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x0, y0, x0 + W, y0 + H))


def degrade_topo(img, altura, alfa_max=215):
    """Escurece a faixa superior, para o texto ter contraste sobre a arte."""
    sombra = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(sombra)
    for y in range(altura):
        d.line([(0, y), (W, y)], fill=int(alfa_max * (1 - y / altura) ** 0.7))
    return Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), img, sombra)


def historia_bom_dia():
    fundo = cobrir(Image.open(GEN / 'gemini_outpaint_I006_9x16.png').convert('RGB'))
    fundo = degrade_topo(fundo, 1000)
    img = fundo.copy()
    d = ImageDraw.Draw(img)
    fk, ft, fs = fonte(bm.FONT_K, 40), fonte(bm.FONT_B, 104), fonte(bm.FONT_R, 46)
    caixas = [bm.bloco(d, (MARGEM, 230), ['BOM DIA · 07.12.2026'], fk, LARANJA, 1.0)]
    caixas.append(bm.bloco(d, (MARGEM, caixas[-1][3] + 40),
                           bm.quebrar('Segunda pede foco, não pressa.', ft, W - 2 * MARGEM, d), ft, BRANCO, 1.05))
    caixas.append(bm.bloco(d, (MARGEM, caixas[-1][3] + 40),
                           bm.quebrar('Escolha uma coisa que importa e comece por ela.', fs, W - 2 * MARGEM, d),
                           fs, CLARO, 1.3))
    return fundo, img, caixas


def historia_ia_processo():
    fundo = Image.new('RGB', (W, H), AZUL)
    d0 = ImageDraw.Draw(fundo)
    for x in range(MARGEM, W - MARGEM + 1, (W - 2 * MARGEM) // 3):
        d0.line([(x, 0), (x, H)], fill=(22, 48, 72), width=1)
    img = fundo.copy()
    d = ImageDraw.Draw(img)
    fk, ft, fb, fs = fonte(bm.FONT_K, 40), fonte(bm.FONT_B, 112), fonte(bm.FONT_B, 54), fonte(bm.FONT_R, 40)
    caixas = [bm.bloco(d, (MARGEM, 430), ['IA · PROCESSO'], fk, LARANJA, 1.0)]
    caixas.append(bm.bloco(d, (MARGEM, caixas[-1][3] + 36),
                           bm.quebrar('A IA organiza a fila. Você decide o que entra.', ft, W - 2 * MARGEM, d),
                           ft, BRANCO, 1.05))
    y = caixas[-1][3] + 90
    for i, passo in enumerate(['Triagem automática', 'Rascunho com critério', 'Decisão humana'], 1):
        d.line([(MARGEM, y), (W - MARGEM, y)], fill=(40, 70, 96), width=2)
        d.text((MARGEM, y + 34), f'{i:02d}', font=fk, fill=CIANO)
        caixas.append(bm.bloco(d, (MARGEM + 110, y + 28), [passo], fb, BRANCO, 1.0))
        y += 130
    caixas.append(bm.bloco(d, (MARGEM, H - 330), ['Salve para revisar depois.'], fs, CIANO, 1.0))
    return fundo, img, caixas


def historia_bim():
    fundo = cobrir(Image.open(BIM).convert('RGB'))
    sombra = Image.new('L', (W, H), 0)
    ds = ImageDraw.Draw(sombra)
    for y in range(1380, H):
        ds.line([(0, y), (W, y)], fill=int(235 * ((y - 1380) / (H - 1380)) ** 0.8))
    fundo = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), fundo, sombra)
    img = fundo.copy()
    d = ImageDraw.Draw(img)
    fk, ft, fs = fonte(bm.FONT_K, 38), fonte(bm.FONT_B, 84), fonte(bm.FONT_R, 40)
    caixas = [bm.bloco(d, (MARGEM, 1440), ['ENGENHARIA · BIM'], fk, LARANJA, 1.0)]
    caixas.append(bm.bloco(d, (MARGEM, caixas[-1][3] + 30),
                           bm.quebrar('Teste no modelo antes de construir.', ft, W - 2 * MARGEM, d),
                           ft, BRANCO, 1.05))
    caixas.append(bm.bloco(d, (MARGEM, caixas[-1][3] + 36),
                           bm.quebrar('Conflito no 3D custa menos que na obra.', fs, W - 2 * MARGEM, d),
                           fs, CLARO, 1.3))
    return fundo, img, caixas


def historia_registro_reservado():
    fundo = Image.new('RGB', (W, H), AZUL)
    img = fundo.copy()
    d = ImageDraw.Draw(img)
    # Moldura tracejada: espaço reservado, sem conteúdo inventado.
    x0, y0, x1, y1 = MARGEM, 800, W - MARGEM, 1300
    for x in range(x0, x1, 36):
        d.line([(x, y0), (min(x + 18, x1), y0)], fill=(70, 100, 130), width=3)
        d.line([(x, y1), (min(x + 18, x1), y1)], fill=(70, 100, 130), width=3)
    for y in range(y0, y1, 36):
        d.line([(x0, y), (x0, min(y + 18, y1))], fill=(70, 100, 130), width=3)
        d.line([(x1, y), (x1, min(y + 18, y1))], fill=(70, 100, 130), width=3)
    fk, ft, fs = fonte(bm.FONT_K, 40), fonte(bm.FONT_B, 92), fonte(bm.FONT_R, 42)
    caixas = [bm.bloco(d, (MARGEM, 300), ['REGISTRO REAL DO DIA'], fk, LARANJA, 1.0)]
    caixas.append(bm.bloco(d, (MARGEM, caixas[-1][3] + 40),
                           bm.quebrar('Espaço reservado para o registro do Hícaro.', ft, W - 2 * MARGEM, d),
                           ft, BRANCO, 1.05))
    caixas.append(bm.bloco(d, (MARGEM, 1340),
                           bm.quebrar('Foto ou texto real, enviado pelo Hícaro. Nada foi inventado para este espaço.',
                                      fs, W - 2 * MARGEM, d), fs, CLARO, 1.3))
    caixas.append(bm.bloco(d, (MARGEM, H - 330), ['STATUS: aguardando material'], fk, CIANO, 1.0))
    return fundo, img, caixas


HISTORIAS = {
    '01-bom-dia': historia_bom_dia,
    '02-ia-processo': historia_ia_processo,
    '03-bim': historia_bim,
    '04-registro-reservado': historia_registro_reservado,
}


def main(saida):
    saida = Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    relatorio = {}
    for nome, fn in HISTORIAS.items():
        fundo, img, caixas = fn()
        arquivo = saida / f'story-{nome}.png'
        img.save(arquivo, 'PNG')
        medicao = bm.auditar(fundo, caixas)
        relatorio[nome] = {'arquivo': str(arquivo), 'medicao': medicao}
    (saida / 'medicao.json').write_text(json.dumps(relatorio, ensure_ascii=False, indent=2), encoding='utf-8')
    return relatorio


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('uso: python app/agencia/stories_campanha_0712.py <pasta_de_saida>')
    print(json.dumps(main(sys.argv[1]), ensure_ascii=False, indent=2))
