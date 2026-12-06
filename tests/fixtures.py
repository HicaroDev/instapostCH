"""Fixtures sintéticas. Não são imagens da NEX: são geradas por código, com as mesmas dimensões
do original aprovado, para que os testes de geometria e formato rodem em qualquer clone.
"""
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

DIMENSOES_BASE = (864, 1184)  # mesmas dimensões de app/pacotes/imagens/I001/art_raw.png


def base_sintetica():
    """Cria um PNG de teste em diretório temporário e devolve o caminho."""
    pasta = Path(tempfile.mkdtemp(prefix='fixture-base-'))
    caminho = pasta / 'base_sintetica.png'
    w, h = DIMENSOES_BASE
    img = Image.new('RGBA', (w, h), (11, 31, 51, 255))
    d = ImageDraw.Draw(img)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=(11 + y // 40, 31 + y // 60, 51 + y // 30, 255))
    d.ellipse([w * 0.3, h * 0.3, w * 0.7, h * 0.6], fill=(0, 200, 255, 120))  # forma sintética
    img.save(caminho)
    return caminho
