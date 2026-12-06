"""Knowledge Engine: recupera o conhecimento existente da NEX a partir dos arquivos do projeto.

Gera memoria/nex/conhecimento.json com:
- fontes (caminho, sha256, existe) para detectar mudanças;
- itens de conhecimento, cada um com status: aprovado | inferido | contraditório | não validado;
- regras de produção, cada uma com nível: global | cliente | campanha.

Se as fontes mudarem, o índice é regenerado automaticamente na próxima execução.
"""
import hashlib
from pathlib import Path

from memoria import RAIZ, pasta_cliente, ler_json, gravar_json

CLIENTE = 'nex'

FONTES = [
    'MINI_CLAUDE_FICHA_VISUAL.md',
    'NEX/03-briefs/ficha-visual-nex.md',
    'NEX/01-modelos-artes/README.md',
    'NEX/01-modelos-artes/HISTORICO-MODELOS.md',
    'NEX/04-paletas/paletas.md',
    'NEX/02-tipografias/tipografias.md',
    'NEX/04-paletas/nex-origem.md',
    'app/pacotes/imagens/I001/art_raw.png',
    'app/pacotes/imagens/I001/caption.txt',
    'app/pacotes/imagens/I002/caption.txt',
    'NEX/01-modelos-artes/MODELO-G1-R01-A-bom-dia.png',
    'NEX/01-modelos-artes/MODELO-G2-R05-A-hora-da-pausa.png',
    'NEX/01-modelos-artes/MODELO-G3-R09-A-fim-de-tarde.png',
    'NEX/01-modelos-artes/MODELO-G4-R13-A-dicas.png',
]

# Itens de conhecimento: cada um cita a fonte que o sustenta.
ITENS = [
    {'id': 'marca.paleta_p4', 'tipo': 'marca', 'status': 'aprovado',
     'valor': {'fundo': '#0B1F33', 'superficie': '#E7EAF0', 'juntas': '#182431',
               'acento': '#FF7A00', 'tecnologia': '#00C8FF'},
     'fontes': ['NEX/04-paletas/paletas.md'], 'evidencia': 'Aprovada pelo Hicaro em 03/12/2026.'},
    {'id': 'marca.personagem', 'tipo': 'marca', 'status': 'aprovado',
     'valor': 'Nex: robô semirrealista, cabeça com visor e olhos em arco, orbe laranja no peito, disco lateral, antena.',
     'fontes': ['NEX/03-briefs/ficha-visual-nex.md', 'app/pacotes/imagens/I001/art_raw.png'],
     'evidencia': 'Ficha oficial e 15 imagens aprovadas (I001 a I015).'},
    {'id': 'marca.referencia_obrigatoria', 'tipo': 'regra_de_geracao', 'status': 'aprovado',
     'valor': 'Qualquer geração nova do Nex deve usar imagem real aprovada como referência (image-to-image).',
     'fontes': ['NEX/03-briefs/ficha-visual-nex.md'], 'evidencia': 'Definido na ficha após geração incorreta.'},
    {'id': 'marca.texto_por_codigo', 'tipo': 'regra_de_producao', 'status': 'aprovado',
     'valor': 'Sem texto gerado pela IA. Título, subtítulo e CTA são aplicados por código sobre a arte.',
     'fontes': ['NEX/02-tipografias/tipografias.md'],
     'evidencia': 'Resposta do Hicaro no Telegram (sem texto na imagem; tipografia, cores e efeitos pré-definidos).'},
    {'id': 'marca.tipografia', 'tipo': 'marca', 'status': 'provisório',
     'valor': {'proposta_briefing': ['Bahnschrift', 'Gill Sans', 'Segoe Script', 'Georgia'],
               'observado_I001': 'sans-serif tipo Segoe UI, negrito no título e laranja no subtítulo',
               'observado_G1': 'serifada tipo Georgia, dourada sobre foto'},
     'fontes': ['NEX/02-tipografias/tipografias.md', 'app/pacotes/imagens/I001/art.jpg'],
     'evidencia': 'Segoe UI usada como provisória. Não é padrão definitivo da marca. As artes aprovadas usam fontes diferentes entre si.'},
    {'id': 'marca.marca_no_personagem', 'tipo': 'pendencia', 'status': 'não validado',
     'valor': 'Aparece texto ilegível no peito do Nex nas imagens aprovadas. A ficha diz para não inventar outra marca. Decisão: preservar o arquivo original e aguardar análise visual antes de qualquer alteração.',
     'fontes': ['NEX/03-briefs/ficha-visual-nex.md', 'app/pacotes/imagens/I001/art_raw.png'],
     'evidencia': 'Observação visual. Decisão humana pendente: manter, cobrir ou regerar.'},
    {'id': 'modelos.g1_g4', 'tipo': 'modelo', 'status': 'aprovado',
     'valor': ['G1 Bom dia (P1)', 'G2 Hora da pausa (P1)', 'G3 Fim de tarde (P3)', 'G4 Dicas (P2)'],
     'fontes': ['NEX/01-modelos-artes/README.md'], 'evidencia': 'Aprovados pelo Hicaro em 03/12/2026.'},
    {'id': 'paletas.p1_p3', 'tipo': 'paleta', 'status': 'candidato',
     'valor': 'P1 calma e natureza, P2 energia e conquista, P3 memória e afeto.',
     'fontes': ['NEX/04-paletas/paletas.md'], 'evidencia': 'Proposta aguardando aprovação.'},
    {'id': 'copy.tom', 'tipo': 'copy', 'status': 'aprovado',
     'valor': 'Tecnológico e humano. Mistura referência técnica com humor e reflexão. Nunca tutorial puro.',
     'fontes': ['NEX/03-briefs/ficha-visual-nex.md'], 'evidencia': 'Direção registrada na ficha.'},
    {'id': 'copy.universos', 'tipo': 'copy', 'status': 'aprovado',
     'valor': ['IA e automação', 'Engenharia e obras', 'Projetos e BIM', 'Programação', 'Cibersegurança'],
     'fontes': ['NEX/03-briefs/ficha-visual-nex.md'], 'evidencia': 'Cinco universos de conteúdo da ficha.'},
    {'id': 'copy.cta_pergunta', 'tipo': 'copy', 'status': 'inferido',
     'valor': 'Os textos aprovados terminam em pergunta de engajamento.',
     'fontes': ['app/pacotes/imagens/I001/caption.txt', 'app/pacotes/imagens/I002/caption.txt'],
     'evidencia': 'Padrão observado em 2 legendas. Não foi declarado como regra.'},
    {'id': 'regra.nao_copiar_referencia', 'tipo': 'regra_criativa', 'status': 'aprovado',
     'valor': 'Referências são inspiração. Não reproduzir o layout literalmente.',
     'fontes': ['NEX/01-modelos-artes/HISTORICO-MODELOS.md'], 'evidencia': 'Pedido do Hicaro e regra da SPEC.'},
    {'id': 'regra.nao_inventar_provas', 'tipo': 'regra_de_copy', 'status': 'aprovado',
     'valor': 'Copy não promete resultado e não inventa prova social, oferta ou número.',
     'fontes': ['PDF SPEC V1.0, persona A06'], 'evidencia': 'Limite da persona copywriter na SPEC.'},
]

# Regras aprendidas: nascem de correções e podem ser ampliadas pelo módulo de aprendizado.
REGRAS_INICIAIS = [
    {'id': 'R-G-001', 'nivel': 'global', 'descricao': 'Contraste mínimo de 4,5:1 para textos pequenos e 3:1 para títulos grandes.',
     'origem': 'Regra técnica (WCAG AA), usada pelo auditor.', 'status': 'aprovado'},
    {'id': 'R-G-003', 'nivel': 'global', 'descricao': 'Textos dentro da área segura: 64 px nas laterais, 120 px no topo, 150 px na base.',
     'origem': 'Padrão de feed 1080x1350 da SPEC (áreas seguras).', 'status': 'inferido'},
    {'id': 'R-C-001', 'nivel': 'cliente', 'descricao': 'Nex: usar apenas paleta P4 e a imagem aprovada como base.',
     'origem': 'Ficha visual e paleta P4 aprovada.', 'status': 'aprovado'},
    {'id': 'R-C-002', 'nivel': 'cliente', 'descricao': 'Não reutilizar título ou layout de publicação anterior.',
     'origem': 'Regra de diversidade da SPEC (memória criativa).', 'status': 'aprovado'},
]


def _sha256(caminho):
    return hashlib.sha256(caminho.read_bytes()).hexdigest() if caminho.exists() else None


def _versao_itens():
    import json
    return hashlib.sha256(json.dumps([ITENS, REGRAS_INICIAIS], ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def indexar(cliente=CLIENTE):
    pasta = pasta_cliente(cliente)
    fontes = [{'caminho': c, 'sha256': _sha256(RAIZ / c), 'existe': (RAIZ / c).exists()} for c in FONTES]
    ausentes = [f['caminho'] for f in fontes if not f['existe']]
    indice = {'cliente': cliente, 'fontes': fontes, 'itens': ITENS, 'regras_iniciais': REGRAS_INICIAIS,
              'fontes_ausentes': ausentes, 'versao_itens': _versao_itens()}
    gravar_json(pasta / 'conhecimento.json', indice)
    return indice


def carregar(cliente=CLIENTE):
    """Carrega o índice persistido. Regenera se faltar ou se alguma fonte mudou."""
    caminho = pasta_cliente(cliente) / 'conhecimento.json'
    atual = ler_json(caminho, None)
    if atual is None:
        return indexar(cliente), 'gerado'
    if atual.get('versao_itens') != _versao_itens():
        return indexar(cliente), 'regenerado (itens alterados)'
    for f in atual['fontes']:
        if _sha256(RAIZ / f['caminho']) != f['sha256']:
            return indexar(cliente), 'regenerado (fonte alterada)'
    return atual, 'carregado do disco'
