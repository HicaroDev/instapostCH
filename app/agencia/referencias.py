"""Seleção de referências por finalidade (Missão 003).

Não escolhe a imagem sozinha: devolve os candidatos registrados para a finalidade, com o hash
do manifesto de ativos. A decisão de qual usar é do diretor criativo (ou da pessoa que revisa).
Não usa I001 como padrão: a finalidade define o candidato.
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
MANIFESTO = RAIZ / 'ativos' / 'manifest.json'

# Candidatos por finalidade, com o motivo observado na folha de contato dos 15 originais.
CANDIDATOS = {
    'identidade_do_personagem': [
        ('I001', 'personagem de referência aprovada, fundo escuro, olhar frontal'),
        ('I010', 'personagem de corpo inteiro, segurando um painel, sem texto de fundo'),
    ],
    'direcao_de_arte': [
        ('I009', 'mesa de desenho com luz fria: linguagem de projeto e revisão'),
        ('I012', 'tela de interface sobre superfície escura: linguagem de tecnologia'),
    ],
    'composicao': [
        ('I006', 'personagem pequena na base, céu livre acima para o texto'),
    ],
    'ambiente': [
        ('I006', 'amanhecer urbano com prédio em construção'),
        ('I007', 'maquetes em vidro sobre piso escuro'),
        ('I015', 'corredor de servidores em perspectiva'),
    ],
    'iluminacao': [
        ('I006', 'sol baixo de amanhecer, luz quente lateral'),
        ('I013', 'luz vermelha e azul contrastada'),
        ('I015', 'luz linear fria dos corredores'),
    ],
    'narrativa': [
        ('I003', 'pessoa e personagem na mesma cena: relação de trabalho'),
        ('I008', 'personagem apontando para um circuito: decisão em andamento'),
        ('I009', 'revisão de projeto: ciclo de aprimoramento'),
    ],
}


def _manifesto():
    dados = json.loads(MANIFESTO.read_text(encoding='utf-8'))
    return {a['caminho']: a for a in dados['ativos']}


def selecionar(finalidade):
    """Devolve os candidatos da finalidade, cada um com caminho, motivo, sha256 e presença local."""
    if finalidade not in CANDIDATOS:
        raise ValueError(f'finalidade desconhecida: {finalidade!r}. Use: {", ".join(sorted(CANDIDATOS))}')
    manifesto = _manifesto()
    saida = []
    for i001_ou_outro, motivo in CANDIDATOS[finalidade]:
        caminho = f'app/pacotes/imagens/{i001_ou_outro}/art_raw.png'
        entrada = manifesto.get(caminho, {})
        saida.append({'id': i001_ou_outro, 'caminho': caminho, 'motivo': motivo,
                      'sha256': entrada.get('sha256'), 'presente': (RAIZ / caminho).exists()})
    return saida
