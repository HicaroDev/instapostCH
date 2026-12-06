# -*- coding: utf-8 -*-
# Compõe o texto sobre os fundos gerados (sem texto) usando fontes reais, para ficar legível.
# Layout: título no topo, texto principal no meio, passos da história à direita embaixo.
# Nex fica no canto inferior esquerdo (vem do fundo gerado, ocupa ~25% da folha).
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG = Path('app/pacotes/scrapbook-v2-2026-12-01/bg')
OUT = Path('app/pacotes/scrapbook-v2-2026-12-01')
W, H = 1024, 1280
FONTES = 'C:/Windows/Fonts/'
PAPEL = (251, 246, 234)
TINTA = (38, 34, 30)

def fonte(nome, tam):
    return ImageFont.truetype(FONTES + nome, tam)

F_TITULO = fonte('ariblk.ttf', 76)
F_CORPO = fonte('georgia.ttf', 40)
F_PASSO = fonte('arialbd.ttf', 36)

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
    dict(n='04-dica', bg='04-dica.png', titulo='DICA RÁPIDA',
         corpo='Faça commit a cada etapa. Se algo quebrar, você volta em segundos.',
         passos=['Uma etapa, um commit', 'Mensagem curta e clara']),
    dict(n='05-ai', bg='05-ai.png', titulo='IA NO DIA A DIA',
         corpo='A IA escreve prevendo palavras. Ela pode errar com toda a confiança.',
         passos=['Confira datas e números', 'Peça sempre as fontes']),
    dict(n='06-ai', bg='06-ai.png', titulo='3 PASSOS COM IA',
         corpo='Use a IA como rascunho, não como resposta final.',
         passos=['1. Pergunte com contexto', '2. Confira o que veio', '3. Refine e ajuste']),
    dict(n='07-dev', bg='07-dev.png', titulo='DEV LIFE',
         corpo='Código lido vale mais que código esperto.',
         passos=['Nomes claros', 'Funções pequenas', 'Comentário onde o porquê não é óbvio']),
    dict(n='08-dev', bg='08-dev.png', titulo='ANTES DE CORRIGIR',
         corpo='Reproduza o erro antes de mexer no código. Sem reprodução, você corrige um palpite.',
         passos=['1. Passos para reproduzir', '2. Log do erro', '3. Um teste que falha']),
    dict(n='09-viagem', bg='09-viagem.png', titulo='SUÍÇA · TICINO',
         corpo='Sul da Suíça, fala italiana, lagos e merlot.',
         passos=['Dia 1: lago de Lugano', 'Dia 2: vilarejos de pedra', 'Dia 3: polenta e merlot']),
    dict(n='10-revit', bg='10-revit.png', titulo='PROJETO REVIT',
         corpo='Um modelo BIM único: plantas, cortes e quantitativos sempre sincronizados.',
         passos=['1. Levantamento', '2. Modelagem', '3. Pranchas e detalhes']),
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

def cartao(largura, blocos, rot=0, pad=34):
    """blocos: lista de (linhas, fonte, cor, espaco_entre_linhas, espaco_depois)."""
    altura = pad * 2
    for linhas, fnt, _, sp, gap in blocos:
        altura += len(linhas) * (fnt.size + sp) + gap
    papel = Image.new('RGBA', (largura, altura), PAPEL + (255,))
    d = ImageDraw.Draw(papel)
    y = pad
    for linhas, fnt, cor, sp, gap in blocos:
        for ln in linhas:
            d.text((pad, y), ln, font=fnt, fill=cor)
            y += fnt.size + sp
        y += gap
    # sombra suave
    m = 22
    sombra = Image.new('RGBA', (largura + 2 * m, altura + 2 * m), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rectangle((m + 6, m + 8, m + largura + 6, m + altura + 8), fill=(0, 0, 0, 120))
    sombra = sombra.filter(ImageFilter.GaussianBlur(9))
    tela = Image.new('RGBA', sombra.size, (0, 0, 0, 0))
    tela.alpha_composite(sombra)
    tela.alpha_composite(papel, (m, m))
    # fita adesiva no topo
    fita = Image.new('RGBA', (170, 44), (236, 222, 176, 215))
    tela.alpha_composite(fita, (m + largura // 2 - 85, m - 20))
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

    # 1) título no topo
    lar_t = 880
    linhas_t = quebrar(arte['titulo'], F_TITULO, lar_t - 68)
    t = cartao(lar_t, [(linhas_t, F_TITULO, TINTA, 4, 0)], rot=-2)
    fim_t = colocar(fundo, t, 72, 56)

    # 2) texto principal no meio à esquerda
    lar_c = 600
    linhas_c = quebrar(arte['corpo'], F_CORPO, lar_c - 68)
    c = cartao(lar_c, [(linhas_c, F_CORPO, TINTA, 10, 0)], rot=1)
    colocar(fundo, c, 60, fim_t + 60)

    # 3) passos da história embaixo à direita
    lar_p = 470
    blocos = []
    for passo in arte['passos']:
        blocos.append((quebrar(passo, F_PASSO, lar_p - 68), F_PASSO, TINTA, 6, 18))
    p = cartao(lar_p, blocos, rot=-1)
    colocar(fundo, p, W - lar_p - 60, H - p.height - 70)

    OUT.mkdir(parents=True, exist_ok=True)
    destino = OUT / f"{arte['n']}.png"
    fundo.convert('RGB').save(destino, 'PNG')
    return destino

if __name__ == '__main__':
    for arte in ARTES:
        print(montar(arte))
