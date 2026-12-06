"""Fluxo de produção da agência (piloto NEX), com personas executáveis.

Personas (cada uma é uma função com entrada estruturada e saída verificável):
  estrategista()      -> objetivo, KPI e formato
  diretor_criativo()  -> três conceitos distintos (só especificação, sem render)
  copywriter()        -> textos checados contra promessas proibidas, acentuação e tamanho
  planejar()          -> calcula as caixas de texto sem desenhar (usado na pontuação e no designer)
  designer()          -> renderização local com PIL (sem API paga)
  auditor()           -> mede o PNG final: contraste, área segura, colisão, identidade
  aprendiz()          -> registra erro, causa, correção e teste de não reincidência

Contrato de retorno de cada persona: {'status': 'SUCCESS'|'NEEDS_INPUT'|'ERROR', ...}.
"""
import hashlib
import re
import unicodedata
import uuid
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from memoria import RAIZ, pasta_cliente, ler_json, gravar_json, anexar_jsonl, ler_jsonl

W, H = 1080, 1350
MARGEM_SEG = {'esq': 64, 'dir': 64, 'topo': 120, 'base': 150}
MARGEM_PERSONAGEM = 16
FONTE_TITULO = 'C:/Windows/Fonts/segoeuib.ttf'
FONTE_CORPO = 'C:/Windows/Fonts/segoeui.ttf'
BASE_NEX = RAIZ / 'app' / 'pacotes' / 'imagens' / 'I001' / 'art_raw.png'
PROPORCAO_NEX = 864 / 1184
PALETA = {'fundo': (11, 31, 51), 'fundo_base': (20, 42, 64), 'texto': (255, 255, 255),
          'acento': (255, 122, 0), 'tec': (0, 200, 255)}
PESOS = {'estrategia': 20, 'identidade': 20, 'originalidade': 25, 'copy': 15, 'tecnica': 20}
PALAVRAS_PROIBIDAS = ['garantido', 'garantia', '100%', 'melhor do mundo', 'resultado certo', 'milagre']
# Palavras comuns sem acento que costumam sair errado em português (heurística de ortografia).
SEM_ACENTO = {'voce': 'você', 'nao': 'não', 'tambem': 'também', 'ate': 'até', 'esta': 'está',
              'so': 'só', 'proprio': 'próprio', 'automacao': 'automação', 'decisao': 'decisão'}


_FUNDO2D = None


def _fundo_2d():
    """Estimativa 2D do fundo do arquivo aprovado: interpola a faixa esquerda e a direita de cada linha."""
    global _FUNDO2D
    if _FUNDO2D is None:
        src = Image.open(BASE_NEX).convert('RGB')
        sw, sh = src.size
        faixa = Image.new('RGB', (2, sh))
        for y in range(sh):
            yy = max(y, 10)  # as primeiras linhas do arquivo têm um reflexo claro; não entram no fundo
            esq = sorted((src.getpixel((x, yy)) for x in range(0, 30)), key=sum)[15]
            dir_ = sorted((src.getpixel((x, yy)) for x in range(sw - 30, sw)), key=sum)[15]
            faixa.putpixel((0, y), esq)
            faixa.putpixel((1, y), dir_)
        _FUNDO2D = faixa.resize((W, H), Image.BILINEAR)
    return _FUNDO2D


_ALFA_NEX = None


def _alfa_personagem():
    """Máscara do personagem: 0 onde o pixel é igual ao fundo estimado, 1 onde é personagem."""
    global _ALFA_NEX
    if _ALFA_NEX is None:
        src = Image.open(BASE_NEX).convert('RGB')
        sw, sh = src.size
        fundo = _fundo_2d().resize((sw, sh), Image.BILINEAR)
        alfa = Image.new('L', (sw, sh), 0)
        pa, pf = src.load(), fundo.load()
        pl = alfa.load()
        for y in range(sh):
            for x in range(sw):
                a, b = pa[x, y], pf[x, y]
                d = max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]))
                pl[x, y] = int(255 * min(1.0, max(0.0, (d - 6) / 12)))
        # Moldura de 14 px da fonte não tem personagem: fica transparente para não aparecer a borda do arquivo.
        borda = 14
        for y in range(sh):
            for x in range(sw):
                if x < borda or y < borda or x >= sw - borda or y >= sh - borda:
                    pl[x, y] = 0
        _ALFA_NEX = alfa.filter(ImageFilter.GaussianBlur(1.2))
    return _ALFA_NEX


def cor_fundo_em(x, y):
    return _fundo_2d().getpixel((min(W - 1, max(0, x)), min(H - 1, max(0, y))))


def _fonte(caminho, tamanho):
    return ImageFont.truetype(caminho, tamanho)


FONTE_SUICA = 'C:/Windows/Fonts/bahnschrift.ttf'
FONTE_TECNICA = 'C:/Windows/Fonts/consola.ttf'
CORES_CLARAS = {'titulo': (11, 31, 51), 'subtitulo': (24, 36, 49), 'cta': (11, 31, 51),
                'diagrama': (11, 31, 51), 'fundo': (231, 234, 240), 'acento': (255, 122, 0)}
# Tratamento -> layout: cada linguagem visual tem sua composição própria.
TRATAMENTO_LAYOUT = {'minimalista': 'lateral', 'cinematografico': 'centro', 'tipografica': 'tipografico',
                     'editorial_suico': 'swiss', 'tecnologico_infografico': 'infografico'}


def cores_de(layout):
    if layout == 'swiss':
        return dict(CORES_CLARAS)
    return {'titulo': PALETA['texto'], 'subtitulo': PALETA['acento'], 'cta': PALETA['tec'],
            'diagrama': PALETA['tec'], 'fundo': PALETA['fundo'], 'acento': PALETA['acento']}


def _fonte_layout(layout, papel, tamanho):
    """Fonte por linguagem visual. Bahnschrift (grotesca, técnica) para swiss e infográfico."""
    if layout in ('swiss', 'infografico'):
        f = ImageFont.truetype(FONTE_SUICA, tamanho)
        try:
            f.set_variation_by_name('Bold' if papel == 'titulo' else 'Regular')
        except Exception:
            pass
        if layout == 'infografico' and papel == 'cta':
            return ImageFont.truetype(FONTE_TECNICA, tamanho)
        return f
    return _fonte(FONTE_TITULO if papel == 'titulo' else FONTE_CORPO, tamanho)


def _ligar(texto, ativo):
    """Correção de órfão sem reescrever o texto: partículas curtas (até 3 letras) grudam na palavra
    seguinte e as duas últimas palavras ficam unidas, com espaço não quebrável."""
    if not ativo:
        return texto
    palavras = [w for w in texto.split(' ') if w]
    if len(palavras) < 2:
        return texto
    unidos, carry = [], ''
    for idx, w in enumerate(palavras):
        if carry:
            w = carry + ' ' + w
            carry = ''
        base = w.rstrip('.,!?:;')
        if idx < len(palavras) - 1 and len(base) <= 3 and base.isalpha():
            carry = w
            continue
        unidos.append(w)
    if len(unidos) >= 2:
        unidos[-2:] = [unidos[-2] + ' ' + unidos[-1]]
    return ' '.join(unidos)


def _norm(texto):
    t = unicodedata.normalize('NFKD', texto.lower())
    return ''.join(c for c in t if not unicodedata.combining(c) and (c.isalnum() or c.isspace())).split()


def _lum(rgb):
    def canal(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * canal(r) + 0.7152 * canal(g) + 0.0722 * canal(b)


def razao_contraste(a, b):
    la, lb = sorted([_lum(a), _lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _quebrar_simples(texto, fonte, largura_max, draw):
    palavras, linhas, atual = [], [], ''
    for p in [p for p in texto.split(' ') if p]:
        # Unidade ligada (com espaço não quebrável) que não cabe na largura volta a ser separável.
        if ' ' in p and draw.textlength(p, font=fonte) > largura_max:
            palavras.extend(q for q in p.split(' ') if q)
        else:
            palavras.append(p)
    for p in palavras:
        teste = (atual + ' ' + p).strip()
        if draw.textlength(teste, font=fonte) <= largura_max:
            atual = teste
        else:
            if atual:
                linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def _quebrar(texto, fonte, largura_max, draw):
    """Quebra em linhas que cabem na largura. Se virar 2 linhas, equilibra para evitar linha órfã."""
    linhas = _quebrar_simples(texto, fonte, largura_max, draw)
    if len(linhas) != 2:
        return linhas
    palavras = [p for p in texto.split(' ') if p]
    melhor = None
    for k in range(1, len(palavras)):
        a, b = ' '.join(palavras[:k]), ' '.join(palavras[k:])
        if draw.textlength(a, font=fonte) > largura_max or draw.textlength(b, font=fonte) > largura_max:
            continue
        pior = max(draw.textlength(a, font=fonte), draw.textlength(b, font=fonte))
        if melhor is None or pior < melhor[0]:
            melhor = (pior, [a, b])
    return melhor[1] if melhor else linhas


# ---------------------------------------------------------------- personas

def estrategista(entrada):
    """A04: define objetivo, KPI e formato. Não pede o que já está disponível."""
    faltando = [c for c in ('cliente', 'universo', 'formato') if not entrada.get(c)]
    if faltando:
        return {'status': 'NEEDS_INPUT', 'faltando': faltando}
    return {'status': 'SUCCESS', 'objetivo': 'engajamento com comentário sobre o tema do universo',
            'kpi': 'comentários e salvamentos', 'formato': entrada['formato'],
            'universo': entrada['universo'], 'publicar': False}


BANCO_TEXTOS = {
    'lateral': [
        {'titulo': ['A IA executa.', 'Você decide.'],
         'subtitulo': 'Automação com critério, não no piloto automático.',
         'cta': 'Qual tarefa você entregaria à IA hoje?'},
        {'titulo': ['Tarefa repetida?', 'Deixe a máquina cuidar.'],
         'subtitulo': 'Você ganha tempo e mantém o controle.',
         'cta': 'Qual rotina você passaria adiante?'},
        {'titulo': ['Sua rotina,', 'mais leve.'],
         'subtitulo': 'Automação para quem quer foco no que importa.',
         'cta': 'O que você faria com o tempo livre?'},
        {'titulo': ['Menos atalho manual.', 'Mais método.'],
         'subtitulo': 'Automação que organiza o caminho.',
         'cta': 'Qual processo você colocaria em ordem primeiro?'},
        {'titulo': ['Tarefa automática,', 'olhar humano.'],
         'subtitulo': 'A IA prepara. Você revisa e publica.',
         'cta': 'Em que momento você ainda revisa tudo à mão?'},
    ],
    'centro': [
        {'titulo': ['Repetir é com a máquina.'],
         'subtitulo': 'Pensar continua sendo com você.',
         'cta': 'Qual tarefa do seu dia você automatizaria?'},
        {'titulo': ['O rascunho é da IA.'],
         'subtitulo': 'A decisão final é sua.',
         'cta': 'Qual rascunho você deixaria para a máquina?'},
        {'titulo': ['Tempo de volta,', 'decisão mantida.'],
         'subtitulo': 'Automatize a rotina e preserve o julgamento.',
         'cta': 'Qual parte do seu trabalho sairia da lista?'},
        {'titulo': ['Mais tempo', 'para pensar.'],
         'subtitulo': 'Deixe a rotina com o sistema.',
         'cta': 'O que você pensaria primeiro com esse tempo?'},
        {'titulo': ['Rotina no automático.', 'Decisão no manual.'],
         'subtitulo': 'Você define o critério. A IA executa.',
         'cta': 'Qual decisão você não delegaria?'},
    ],
    'tipografico': [
        {'titulo': ['Menos tarefa manual.', 'Mais estratégia.'],
         'subtitulo': 'Automação para quem ainda decide.',
         'cta': 'Salve este post para lembrar.'},
        {'titulo': ['Sua rotina, mais leve.', 'Seu critério, intacto.'],
         'subtitulo': 'Menos clique repetido, mais decisão.',
         'cta': 'Compartilhe com quem automatiza demais.'},
        {'titulo': ['Automatize o trabalho.', 'Não o julgamento.'],
         'subtitulo': 'A máquina executa. A pessoa escolhe.',
         'cta': 'Salve para a próxima revisão da semana.'},
        {'titulo': ['Menos ruído no dia.', 'Mais foco no que importa.'],
         'subtitulo': 'A automação cuida do repetitivo.',
         'cta': 'O que você tiraria da sua lista?'},
    ],
}
NOMES = {'lateral': 'Personagem lateral', 'centro': 'Centro e pausa', 'tipografico': 'Tipografia dominante'}
DIRECOES = {
    'lateral': 'título alto à esquerda, Nex grande ancorado na base direita',
    'centro': 'Nex centralizado na base, título e subtítulo acima, sem sobreposição',
    'tipografico': 'título grande ocupando a parte superior, Nex pequeno no canto inferior direito',
}


def carregar_banco_textos():
    """Textos alternativos persistidos em memoria/nex/textos_banco.json (crescem sem alterar código)."""
    from memoria import pasta_cliente
    dados = ler_json(pasta_cliente('nex') / 'textos_banco.json', None)
    if dados is None:
        return BANCO_TEXTOS
    return dados['layouts']


def _repete(texto, historico):
    titulo = ' '.join(texto['titulo'])
    return any(_similar(titulo, h.get('titulo', '')) or _similar(texto['subtitulo'], h.get('subtitulo', ''))
               for h in historico)


TRATAMENTO_PADRAO = {'lateral': 'minimalista', 'centro': 'cinematografico', 'tipografico': 'tipografica'}
NARRATIVA_PADRAO = {'lateral': 'pergunta', 'centro': 'pausa e reflexão', 'tipografico': 'afirmação'}
HIERARQUIA_PADRAO = {'lateral': 'personagem e título', 'centro': 'personagem central', 'tipografico': 'título dominante'}


def diretor_criativo(estrategia, historico=(), propostas=None):
    """A05: três conceitos distintos. Usa propostas completas (escritas na sessão) quando existem;
    caso contrário, escolhe no repertório textos_banco.json o primeiro texto que não repete o histórico."""
    if estrategia.get('status') != 'SUCCESS':
        return {'status': 'ERROR', 'motivo': 'estratégia ausente'}
    if propostas and propostas.get('conceitos'):
        return {'status': 'SUCCESS', 'origem': 'propostas_da_sessao', 'conceitos': propostas['conceitos']}
    banco = carregar_banco_textos()
    conceitos = []
    for letra, layout in zip('ABC', ['lateral', 'centro', 'tipografico']):
        escolhido = next((o for o in banco[layout] if not _repete(o, historico)), None)
        if escolhido is None:
            return {'status': 'NEEDS_INPUT', 'motivo': f'sem textos novos para o layout {layout}'}
        conceitos.append({'id': letra, 'nome': NOMES[layout], 'layout': layout, 'direcao': DIRECOES[layout],
                          'tratamento': TRATAMENTO_PADRAO[layout], 'narrativa': NARRATIVA_PADRAO[layout],
                          'hierarquia': HIERARQUIA_PADRAO[layout], **escolhido})
    return {'status': 'SUCCESS', 'origem': 'repertorio_textos_banco', 'conceitos': conceitos}


def copywriter(conceito):
    """A06: confere promessas proibidas, tamanho do título e acentuação (heurística)."""
    textos = ' '.join(conceito['titulo'] + [conceito['subtitulo'], conceito['cta']])
    achados = []
    for termo in PALAVRAS_PROIBIDAS:
        if termo in textos.lower():
            achados.append(f'termo proibido: {termo}')
    for palavra in re.findall(r'[A-Za-zÀ-ÿ]+', textos):
        chave = unicodedata.normalize('NFKD', palavra.lower()).encode('ascii', 'ignore').decode()
        if palavra.lower() == chave and chave in SEM_ACENTO:
            achados.append(f'possível falta de acento: {palavra} -> {SEM_ACENTO[chave]}')
    if len(' '.join(conceito['titulo']).split()) > 8:
        achados.append('título longo (acima de 8 palavras)')
    return {'status': 'SUCCESS' if not achados else 'ERROR', 'achados': achados}


def _similar(a, b):
    sa, sb = set(_norm(a)), set(_norm(b))
    return bool(sa) and len(sa & sb) / len(sa | sb) >= 0.5


def geometria_personagem(layout, ajustes):
    """Retângulo onde o personagem é colado. Garante que nada sai do quadro."""
    fat = ajustes.get('escala_personagem', 1.0)
    if layout == 'lateral':
        nh = int(780 * fat)
        nw = int(nh * PROPORCAO_NEX)
        x, y = W - nw - 20, H - nh - 10
    elif layout == 'centro':
        nh = int(720 * fat)
        nw = int(nh * PROPORCAO_NEX)
        x, y = (W - nw) // 2, H - nh - 20
    elif layout == 'swiss':
        nh = int(640 * fat)
        nw = int(nh * PROPORCAO_NEX)
        x, y = W - nw - 40, H - nh - 40
    elif layout == 'infografico':
        nh = int(460 * fat)
        nw = int(nh * PROPORCAO_NEX)
        x, y = W - nw - 20, H - nh - 20
    else:
        nh = int(500 * fat)
        nw = int(nh * PROPORCAO_NEX)
        x, y = W - nw - 20, H - nh - 20
    return (max(0, min(x, W - nw)), max(0, min(y, H - nh)), nw, nh)


def _planejar_com_tamanho(conceito, ajustes, draw, tam_titulo):
    layout = conceito['layout']
    nx, ny, nw, nh = geometria_personagem(layout, ajustes)
    f_t = _fonte_layout(layout, 'titulo', tam_titulo)
    f_s = _fonte_layout(layout, 'subtitulo', 46)
    f_c = _fonte_layout(layout, 'cta', 38)
    cores = cores_de(layout)
    x = {'lateral': 88, 'centro': 80, 'tipografico': 72, 'swiss': 72, 'infografico': 72}[layout]
    y = {'lateral': 150, 'centro': 130, 'tipografico': 150, 'swiss': 140, 'infografico': 130}[layout]
    centrado = layout == 'centro'
    # Largura máxima: o texto nunca avança sobre a área do personagem (regra R-G-002).
    if centrado:
        larg = W - 160
    else:
        larg = (nx - MARGEM_PERSONAGEM - x) if ajustes.get('respeitar_personagem', True) else (W - MARGEM_SEG['dir'] - x)
    larg = max(larg, 200)
    itens = []

    def posicionar(texto, fonte, cor, ypos, tipo, largura=None):
        for linha in _quebrar(texto, fonte, largura or larg, draw):
            lw = draw.textlength(linha, font=fonte)
            px = (W - lw) // 2 if centrado else x
            bb = draw.textbbox((px, ypos), linha, font=fonte)
            itens.append({'tipo': tipo, 'texto': linha, 'fonte_tam': fonte.size, 'xy': (px, ypos),
                          'cor': cor, 'bbox': bb})
            ypos = bb[3] + (12 if tipo == 'titulo' else 6)
        return ypos

    ligar = ajustes.get('ligar_orfaos', False)
    # Suíço: personagem no canto inferior, então título e apoio usam a largura total (a colisão é checada).
    larg_topo = (W - 2 * MARGEM_SEG['esq'] - MARGEM_SEG['dir']) if layout == 'swiss' else larg
    for bloco in conceito['titulo']:
        y = posicionar(_ligar(bloco, ligar), f_t, cores['titulo'], y, 'titulo', larg_topo)
    y = posicionar(_ligar(conceito['subtitulo'], ligar), f_s, cores['subtitulo'], y + 18, 'subtitulo', larg_topo)
    diagrama = None
    if layout == 'infografico' and conceito.get('diagrama'):
        yd = max(y + 40, 640)
        n_nos = len(conceito['diagrama'])
        x0, x1 = x, min(nx - 24, W - 72)
        gap = 56
        largura = (x1 - x0 - gap * (n_nos - 1)) // n_nos
        nos = []
        for i, rotulo in enumerate(conceito['diagrama']):
            ax = x0 + i * (largura + gap)
            nos.append({'bbox': (ax, yd, ax + largura, yd + 150), 'texto': rotulo})
        diagrama = {'nos': nos, 'y': yd, 'bbox': (x0, yd, x1, yd + 150)}
        itens.append({'tipo': 'diagrama', 'texto': '', 'fonte_tam': 0, 'xy': (x0, yd), 'cor': None,
                      'bbox': diagrama['bbox']})
    if layout == 'centro':
        y_cta = y + 30
    else:
        # CTA ancorado na base da área segura: a altura é medida antes de posicionar.
        alt = sum(draw.textbbox((0, 0), l, font=f_c)[3] for l in _quebrar(conceito['cta'], f_c, larg, draw))
        alt += 6 * max(0, len(_quebrar(conceito['cta'], f_c, larg, draw)) - 1)
        y_cta = H - MARGEM_SEG['base'] - alt
    posicionar(_ligar(conceito['cta'], ligar), f_c, cores['cta'], y_cta, 'cta')
    return {'nex': (nx, ny, nw, nh), 'itens': itens, 'diagrama': diagrama,
            'tamanhos': {'titulo': tam_titulo, 'subtitulo': 46, 'cta': 38}}


def planejar(conceito, ajustes, draw):
    """Calcula as caixas de texto sem desenhar. Se o título não couber sem colisão, reduz o corpo
    do título em passos de 4% (até 60px). O tamanho final fica registrado em 'autoajuste'."""
    tam_base = int({'lateral': 104, 'centro': 96, 'tipografico': 150, 'swiss': 112, 'infografico': 104}[conceito['layout']]
                   * ajustes.get('escala_titulo', 1.0))
    tam = tam_base
    plano = _planejar_com_tamanho(conceito, ajustes, draw, tam)
    for _ in range(30):
        if not (_colisoes(plano) or _fora_area_segura(plano) or _sobreposicoes_texto(plano['itens'])
                or _orfaos_titulo(plano['itens'])) or tam <= 60:
            break
        tam = int(tam * 0.96)
        plano = _planejar_com_tamanho(conceito, ajustes, draw, tam)
    plano['autoajuste'] = {'titulo_base': tam_base, 'titulo_final': tam} if tam != tam_base else None
    return plano


def pontuar_conceito(conceito, cliente, ajustes):
    """Pontuação da SPEC feita antes do render. Só a proposta escolhida é renderizada."""
    historico = ler_jsonl(pasta_cliente(cliente) / 'historico_producao.jsonl')
    titulo = ' '.join(conceito['titulo'])
    repete_texto = any(_similar(titulo, h.get('titulo', '')) or _similar(conceito['subtitulo'], h.get('subtitulo', ''))
                       for h in historico)
    repete_layout = any(h.get('layout') == conceito['layout'] for h in historico[-3:])
    plano = planejar(conceito, ajustes, ImageDraw.Draw(Image.new('RGB', (4, 4))))
    colisoes = _colisoes(plano)
    fora = _fora_area_segura(plano)
    notas = {
        'estrategia': 5 if conceito.get('cta') else 1,
        'identidade': 5,  # personagem aprovado e paleta P4, sem geração nova
        'originalidade': 1 if repete_texto else (3 if repete_layout else 5),
        'copy': 5 if not copywriter(conceito)['achados'] else 2,
        'tecnica': 5 if not (colisoes or fora) else 2,
    }
    total = sum(PESOS[k] * notas[k] / 5 for k in PESOS)
    return {'id': conceito['id'], 'notas': notas, 'score': round(total, 1),
            'colisoes_previstas': colisoes, 'fora_area_segura_previstas': fora,
            'aprovado_na_especificacao': total >= 85 and min(notas.values()) >= 3}


def _colisoes(plano):
    nx, ny, nw, nh = plano['nex']
    m = MARGEM_PERSONAGEM
    pers = (nx - m, ny - m, nx + nw + m, ny + nh + m)
    achados = []
    for it in plano['itens']:
        bb = it['bbox']
        if not (bb[2] < pers[0] or bb[0] > pers[2] or bb[3] < pers[1] or bb[1] > pers[3]):
            achados.append(f"{it['tipo']}: {it['texto']}")
    return achados


def _orfaos_titulo(itens):
    """Linha de título com uma palavra só que não é a última linha do título (linha solta).
    Palavras curtas (até 3 letras) isoladas também contam, mesmo na última linha."""
    linhas = [it['texto'] for it in itens if it['tipo'] == 'titulo']
    if len(linhas) < 2:
        return []
    achados = []
    for k, t in enumerate(linhas):
        palavras = t.strip().rstrip('?.!,:;').split()
        if len(palavras) != 1:
            continue
        if k < len(linhas) - 1 or len(palavras[0]) <= 3:
            achados.append(t)
    return achados


def _sobreposicoes_texto(itens, folga_bloco=22, folga_linha=0):
    """Texto contra texto. Linhas do mesmo bloco ficam juntas (folga pequena); blocos diferentes
    (título, subtítulo, CTA) precisam de folga maior para não ficarem apertados."""
    achados = []
    for i in range(len(itens)):
        for j in range(i + 1, len(itens)):
            a, b = itens[i]['bbox'], itens[j]['bbox']
            mesmo = itens[i].get('tipo') == itens[j].get('tipo')
            folga = folga_linha if mesmo else folga_bloco
            if not (a[2] + folga < b[0] or b[2] + folga < a[0] or a[3] + folga < b[1] or b[3] + folga < a[1]):
                achados.append(f"{itens[i].get('texto', '')} x {itens[j].get('texto', '')}")
    return achados


def _fora_area_segura(plano):
    achados = []
    for it in plano['itens']:
        bb = it['bbox']
        if bb[0] < MARGEM_SEG['esq'] or bb[2] > W - MARGEM_SEG['dir'] or bb[1] < MARGEM_SEG['topo'] or bb[3] > H - MARGEM_SEG['base']:
            achados.append(f"{it['tipo']}: {it['texto']}")
    return achados


def desenhar_decoracao(base, plano, conceito):
    """Elementos gráficos próprios de cada linguagem visual. Não altera o personagem."""
    layout = conceito['layout']
    if layout == 'swiss':
        titulos = [it for it in plano['itens'] if it['tipo'] == 'titulo']
        if titulos:
            # Barra laranja acima do título (convenção suíça), sem encostar no subtítulo.
            topo = min(it['bbox'][1] for it in titulos)
            ImageDraw.Draw(base).rectangle([72, topo - 34, 72 + 150, topo - 22], fill=PALETA['acento'])
    if layout == 'infografico':
        grade = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dg = ImageDraw.Draw(grade)
        for gx in range(0, W, 108):
            dg.line([(gx, 0), (gx, H)], fill=(0, 200, 255, 22), width=1)
        for gy in range(0, H, 108):
            dg.line([(0, gy), (W, gy)], fill=(0, 200, 255, 22), width=1)
        base.paste(Image.alpha_composite(base.convert('RGBA'), grade).convert('RGB'), (0, 0))
        if plano.get('diagrama'):
            d = ImageDraw.Draw(base)
            nos = plano['diagrama']['nos']
            for i, no in enumerate(nos):
                x0, y0, x1, y1 = no['bbox']
                d.rounded_rectangle([x0, y0, x1, y1], radius=14, outline=PALETA['tec'], width=3, fill=(11, 31, 51))
                fonte = ImageFont.truetype(FONTE_TECNICA, 28)
                linhas = _quebrar(no['texto'], fonte, (x1 - x0) - 24, d)
                alt = sum(d.textbbox((0, 0), l, font=fonte)[3] for l in linhas) + 6 * (len(linhas) - 1)
                ty = y0 + ((y1 - y0) - alt) // 2
                for l in linhas:
                    lw = d.textlength(l, font=fonte)
                    d.text((x0 + ((x1 - x0) - lw) // 2, ty), l, font=fonte, fill=PALETA['tec'])
                    ty += d.textbbox((0, 0), l, font=fonte)[3] + 6
                if i < len(nos) - 1:
                    ax0, ay = x1 + 10, (y0 + y1) // 2
                    ax1 = nos[i + 1]['bbox'][0] - 10
                    d.line([(ax0, ay), (ax1, ay)], fill=PALETA['acento'], width=4)
                    d.polygon([(ax1, ay - 9), (ax1, ay + 9), (ax1 + 14, ay)], fill=PALETA['acento'])


def designer(conceito, ajustes, saida):
    """A07: compõe a arte localmente. Título, subtítulo e CTA são aplicados por código."""
    claro = cores_de(conceito['layout'])['fundo'] == CORES_CLARAS['fundo']
    if claro:
        base = Image.new('RGB', (W, H), CORES_CLARAS['fundo'])
    else:
        base = Image.new('RGB', (W, H), PALETA['fundo'])
        base.paste(_fundo_2d(), (0, 0))
    # Sem brilho de fundo: o canvas segue exatamente o fundo do arquivo aprovado, sem emenda.
    if conceito.get('tratamento') == 'cinematografico':
        # Faixas de cena nas bordas (fora da área segura de texto).
        faixas = ImageDraw.Draw(base)
        faixas.rectangle([0, 0, W, 70], fill=(0, 0, 0))
        faixas.rectangle([0, H - 70, W, H], fill=(0, 0, 0))
    if ajustes.get('painel_escuro') and not claro:
        # Correção de contraste: escurece o fundo antes do texto (o personagem não é alterado).
        base = Image.blend(base, Image.new('RGB', (W, H), (0, 0, 0)), 0.35)

    plano = planejar(conceito, ajustes, ImageDraw.Draw(base))
    nx, ny, nw, nh = plano['nex']
    desenhar_decoracao(base, plano, conceito)
    nex = Image.open(BASE_NEX).convert('RGB').resize((nw, nh), Image.LANCZOS)
    # Personagem recortado por diferença de cor ao fundo: sem retângulo, sem emenda.
    canvas_sem_personagem = base.copy()
    alfa_nex = _alfa_personagem().resize((nw, nh), Image.BILINEAR)
    if claro:
        # Fundo claro: remove o brilho suave da arte original (vira mancha cinza sobre o claro).
        alfa_nex = alfa_nex.point(lambda v: 0 if v < 70 else min(255, int((v - 70) * 1.5)))
    base.paste(nex, (nx, ny), alfa_nex)

    img = base.copy()
    d = ImageDraw.Draw(img)
    for it in plano['itens']:
        if it['tipo'] == 'diagrama':
            continue
        fonte = _fonte_layout(conceito['layout'], it['tipo'], it['fonte_tam'])
        d.text(it['xy'], it['texto'], font=fonte, fill=it['cor'])
    saida.parent.mkdir(parents=True, exist_ok=True)
    img.save(saida, 'PNG')
    caixas = {}
    for it in plano['itens']:
        caixas.setdefault(it['tipo'], []).append(it['bbox'])
    return {'status': 'SUCCESS', 'arquivo': str(saida), 'nex': plano['nex'], 'caixas': caixas,
            'tamanhos': plano['tamanhos'], 'fundo': base, 'ajustes': dict(ajustes),
            'canvas': canvas_sem_personagem, 'alfa': alfa_nex, 'cores': cores_de(conceito['layout']),
            'linhas': [(it['tipo'], it['texto']) for it in plano['itens']]}


DIMENSOES_DIVERSIDADE = ['layout', 'tratamento', 'narrativa', 'hierarquia']


def diversidade(conceitos):
    """SPEC: propostas devem variar pelo menos três dimensões flexíveis."""
    medidas = {d: len({c.get(d) for c in conceitos}) for d in DIMENSOES_DIVERSIDADE}
    distintas = sum(1 for d in DIMENSOES_DIVERSIDADE if medidas[d] == len(conceitos))
    return {'dimensoes_totalmente_distintas': distintas, 'detalhe': medidas, 'aprovada': distintas >= 3}


def validar_conceitos(conceitos, historico, marca):
    """Checagens antes do render: inéditos, copy, tratamento permitido pela marca, diversidade."""
    problemas = []
    permitidos = set(marca.get('estilos_permitidos', []))
    for c in conceitos:
        if _repete(c, historico):
            problemas.append(f"{c['id']}: texto repete o histórico")
        cop = copywriter(c)
        problemas += [f"{c['id']}: {a}" for a in cop['achados']]
        if TRATAMENTO_LAYOUT.get(c.get('tratamento')) != c.get('layout'):
            problemas.append(f"{c['id']}: tratamento '{c.get('tratamento')}' não corresponde ao layout '{c.get('layout')}'")
        if c.get('tratamento') == 'tecnologico_infografico' and len(c.get('diagrama') or []) < 2:
            problemas.append(f"{c['id']}: infográfico precisa de diagrama com pelo menos 2 nós")
        if c.get('tratamento') not in permitidos:
            problemas.append(f"{c['id']}: tratamento '{c.get('tratamento')}' não permitido pelo Brand DNA")
    div = diversidade(conceitos)
    if not div['aprovada']:
        problemas.append(f"diversidade insuficiente: {div['dimensoes_totalmente_distintas']} de 4 dimensões distintas")
    return {'ok': not problemas, 'problemas': problemas, 'diversidade': div}


def nivel_c(conceito, estrategia, marca):
    """Nível C (estratégico e comunicacional): objetivo, chamada para ação e aderência à marca."""
    texto = ' '.join(conceito['titulo'] + [conceito['subtitulo'], conceito['cta']]).lower()
    checks = {
        'objetivo_definido': bool(estrategia.get('objetivo')),
        'cta_acionavel': conceito['cta'].rstrip().endswith('?') or conceito['cta'].lower().startswith(('salve', 'compartilhe')),
        'sem_promessa': not any(t in texto for t in PALAVRAS_PROIBIDAS),
        'tratamento_da_marca': conceito.get('tratamento') in set(marca.get('estilos_permitidos', [])),
        'narrativa_declarada': bool(conceito.get('narrativa')),
    }
    return {'aprovado': all(checks.values()), 'checks': checks}


def _hash(caminho):
    return hashlib.sha256(Path(caminho).read_bytes()).hexdigest()


def auditor(render, conceito):
    """A09: mede o PNG final. Não altera a peça. Retorna falhas com evidência numérica."""
    img = Image.open(render['arquivo']).convert('RGB')
    falhas, evid = [], {}
    if img.size != (W, H):
        falhas.append(('dimensoes', f'tamanho {img.size}, esperado {(W, H)}'))
    fundo = render['fundo']
    limites = {'titulo': 3.0, 'subtitulo': 4.5, 'cta': 4.5, 'diagrama': 3.0}
    cores = render.get('cores') or cores_de('lateral')
    for chave, lista in render['caixas'].items():
        if chave not in limites:
            continue
        piores = []
        for bb in lista:
            px = sorted(fundo.crop(bb).getdata(), key=_lum)
            fundo_med = px[len(px) // 2]
            piores.append(razao_contraste(cores[chave], fundo_med))
        pior = min(piores)
        evid[f'contraste_{chave}'] = round(pior, 2)
        if pior < limites[chave]:
            falhas.append(('contraste', f'{chave}: {pior:.2f}:1 (mínimo {limites[chave]}:1)'))
    plano_pos = {'nex': render['nex'], 'itens': [{'tipo': k, 'texto': '', 'bbox': bb}
                                                  for k, lista in render['caixas'].items() for bb in lista]}
    for item in _fora_area_segura(plano_pos):
        falhas.append(('area_segura', f'{item} fora da área segura'))
    for item in _colisoes(plano_pos):
        falhas.append(('colisao', f'{item} invade a área do personagem'))
    linhas = render.get('linhas', [])
    for t in _orfaos_titulo([{'tipo': tp, 'texto': tx} for tp, tx in linhas]):
        falhas.append(('orfao', f'titulo: linha solta ("{t}")'))
    for tipo, texto in []:
        palavras = texto.strip().rstrip('?.!,:;').split()
    for par in _sobreposicoes_texto(plano_pos['itens']):
        falhas.append(('sobreposicao', f'textos se cruzam: {par}'))
    nx0, ny0, nw0, nh0 = render['nex']
    if 'canvas' in render:
        # Emenda: pixel opaco do personagem com a cor do fundo deixa a borda do recorte visível.
        final_nex = img.crop((nx0, ny0, nx0 + nw0, ny0 + nh0)).load()
        canvas_nex = render['canvas'].crop((nx0, ny0, nx0 + nw0, ny0 + nh0)).load()
        alfa = render['alfa'].load()
        opacos, parecidos = 0, 0
        for y in range(nh0):
            for x in range(nw0):
                if alfa[x, y] >= 200:
                    opacos += 1
                    a, b = final_nex[x, y], canvas_nex[x, y]
                    if abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2]) <= 12:
                        parecidos += 1
        fracao = round(parecidos / opacos, 4) if opacos else 0
    else:
        fracao = 0
    evid['emenda_fracao_pixels_de_fundo_opacos'] = fracao
    if fracao > 0.02:
        falhas.append(('emenda', f'{fracao:.1%} dos pixels opacos do personagem têm cor de fundo (borda visível)'))
    if render['tamanhos']['subtitulo'] < 36:
        falhas.append(('legibilidade', 'subtítulo abaixo de 36px'))
    # Identidade: o personagem deve vir do arquivo aprovado, sem distorção de proporção.
    nx, ny, nw, nh = render['nex']
    proporcao_ok = abs((nw / nh) - PROPORCAO_NEX) / PROPORCAO_NEX < 0.01
    evid['proporcao_personagem_ok'] = proporcao_ok
    if not proporcao_ok:
        falhas.append(('identidade', 'proporção do personagem distorcida'))
    evid['hash_asset_personagem'] = _hash(BASE_NEX)
    return {'status': 'FAIL' if falhas else 'PASS', 'falhas': falhas, 'evidencias': evid,
            'hash_arquivo': _hash(render['arquivo'])}


# Correções automáticas por categoria. 'identidade' não tem correção automática: vai para humano.
CORRECOES = {
    'orfao': ({'ligar_orfaos': True}, 'R-G-006'),
    'contraste': ({'painel_escuro': True}, 'R-G-001'),
    'colisao': ({'respeitar_personagem': True, 'escala_personagem': 0.9}, 'R-G-002'),
    'area_segura': ({'escala_titulo': 0.92}, 'R-G-003'),
    'legibilidade': ({'escala_titulo': 0.95}, 'R-G-003'),
    'emenda': ({'mascara_suave': True}, 'R-G-004'),
}


def aprendiz(cliente, run_id, falha, correcao, regra_id, evidencia_antes, evidencia_depois):
    """A10: registra erro, causa, correção e regra. Registro append-only."""
    pasta = pasta_cliente(cliente)
    regras = ler_json(pasta / 'regras.json', [])
    regra_nova = None
    if regra_id not in {r['id'] for r in regras}:
        regra_nova = {'id': regra_id, 'nivel': 'global' if regra_id.startswith('R-G') else 'cliente',
                      'descricao': f'Aprendida no run {run_id}: corrigir {falha[0]} antes da entrega.',
                      'origem': 'autocorreção do auditor', 'status': 'aprendida_pelo_fluxo_aguarda_validacao_humana'}
        regras.append(regra_nova)
        gravar_json(pasta / 'regras.json', regras)
    registro = {'id': f'AP-{uuid.uuid4().hex[:8]}', 'quando': datetime.now().isoformat(timespec='seconds'),
                'run_id': run_id, 'cliente': cliente, 'erro': falha[1], 'categoria': falha[0],
                'causa': 'elemento de texto fora da regra técnica de composição', 'correcao': correcao,
                'regra_aprendida': regra_id, 'evidencia_antes': evidencia_antes,
                'evidencia_depois': evidencia_depois, 'teste_nao_reincidencia': f'auditor:{falha[0]}'}
    anexar_jsonl(pasta / 'aprendizado.jsonl', registro)
    return registro, regra_nova


def atualizar_evidencia(cliente, registro_id, evidencia):
    """Acrescenta uma nova linha de evidência ao registro (o arquivo é append-only)."""
    anexar_jsonl(pasta_cliente(cliente) / 'aprendizado.jsonl',
                 {'tipo': 'evidencia', 'referencia': registro_id, 'evidencia_depois': evidencia,
                  'quando': datetime.now().isoformat(timespec='seconds')})


def regras_ativas(cliente):
    from conhecimento import carregar, REGRAS_INICIAIS
    conhecimento, _ = carregar(cliente)
    extra = ler_json(pasta_cliente(cliente) / 'regras.json', [])
    vistas, saida = set(), []
    for r in conhecimento.get('regras_iniciais', REGRAS_INICIAIS) + extra:
        if r['id'] not in vistas:
            vistas.add(r['id'])
            saida.append(r)
    return saida, conhecimento
