"""Acesso à biblioteca criativa aprovada do InstaPost (antes de qualquer geração).

Regra permanente (metodologia-direcao-criativa.md): toda geração nova consulta esta biblioteca e usa pelo menos
um modelo aprovado como referência multimodal. Não usar saídas de testes anteriores como referência.

Fontes:
- NEX/01-modelos-artes/MODELO-G1..G4 (aprovados pelo Hícaro em 03/12/2026).
- modelos/padroes/paletas.md (P4 Nex aprovada; P1 a P3, P5 e P6 são propostas).
- modelos/padroes/scrapbook.md (padrão pendente de aprovação).
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
MODELOS = RAIZ / 'NEX' / '01-modelos-artes'

ESTILOS_APROVADOS = {
    'bom-dia-neblina': {
        'arquivo': MODELOS / 'MODELO-G1-R01-A-bom-dia.png',
        'uso': 'Bom dia, paisagem com neblina, tipografia condensada grande, frase em caixa translúcida.'},
    'escritorio-pausa': {
        'arquivo': MODELOS / 'MODELO-G2-R05-A-hora-da-pausa.png',
        'uso': 'Foto de detalhe (teclado), hora e citação em serifada.'},
    'colagem-fim-de-tarde': {
        'arquivo': MODELOS / 'MODELO-G3-R09-A-fim-de-tarde.png',
        'uso': 'Colagem de papel rasgado, fotos em moldura, citação.'},
    'grade-dicas': {
        'arquivo': MODELOS / 'MODELO-G4-R13-A-dicas.png',
        'uso': 'Grade de carrossel, post-its, fita adesiva; ideal para dicas e tutoriais.'},
}


def referencia(estilo):
    """Devolve (caminho, descrição) do modelo aprovado. Levanta erro se o estilo não estiver aprovado."""
    if estilo not in ESTILOS_APROVADOS:
        raise KeyError(f'estilo sem modelo aprovado: {estilo}')
    item = ESTILOS_APROVADOS[estilo]
    if not item['arquivo'].exists():
        raise FileNotFoundError(item['arquivo'])
    return item['arquivo'], item['uso']
