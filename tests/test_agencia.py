"""Testes locais da agência (piloto NEX). Sem API paga e sem publicação.

Executar: python -I -m unittest discover -s tests -p "test_*.py"
"""
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'app' / 'agencia'))

import agencia as ag  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def _conceito(layout):
    return next(c for c in ag.diretor_criativo({'status': 'SUCCESS'}, [])['conceitos'] if c['layout'] == layout)


class Contraste(unittest.TestCase):
    def test_branco_sobre_azul_marinho_passa_limite(self):
        self.assertGreater(ag.razao_contraste((255, 255, 255), (11, 31, 51)), 4.5)

    def test_cores_iguais_reprovam(self):
        self.assertAlmostEqual(ag.razao_contraste((10, 10, 10), (10, 10, 10)), 1.0)


class Planejamento(unittest.TestCase):
    def test_personagem_fica_dentro_do_quadro(self):
        for layout in ('lateral', 'centro', 'tipografico'):
            nx, ny, nw, nh = ag.geometria_personagem(layout, {})
            self.assertGreaterEqual(nx, 0)
            self.assertLessEqual(nx + nw, ag.W)
            self.assertLessEqual(ny + nh, ag.H)

    def test_texto_respeitando_personagem_nao_colide(self):
        draw = ImageDraw.Draw(Image.new('RGB', (4, 4)))
        for layout in ('lateral', 'centro', 'tipografico'):
            plano = ag.planejar(_conceito(layout), {'respeitar_personagem': True}, draw)
            self.assertEqual(ag._colisoes(plano), [], layout)
            self.assertEqual(ag._fora_area_segura(plano), [], layout)

    def test_regra_aprendida_evita_reincidencia_da_colisao(self):
        """Controle: sem a regra aprendida, o layout lateral reincide na colisão (ver aprendizado.jsonl)."""
        draw = ImageDraw.Draw(Image.new('RGB', (4, 4)))
        sem_regra = ag.planejar(_conceito('lateral'), {'respeitar_personagem': False}, draw)
        com_regra = ag.planejar(_conceito('lateral'), {'respeitar_personagem': True}, draw)
        self.assertGreater(len(ag._colisoes(sem_regra)), 0)
        self.assertEqual(ag._colisoes(com_regra), [])


class Diretor(unittest.TestCase):
    def test_nao_repete_texto_do_historico(self):
        historico = [{'titulo': 'A IA executa. Você decide.', 'subtitulo': 'x', 'layout': 'lateral'}]
        dc = ag.diretor_criativo({'status': 'SUCCESS'}, historico)
        lateral = next(c for c in dc['conceitos'] if c['layout'] == 'lateral')
        self.assertNotEqual(' '.join(lateral['titulo']), 'A IA executa. Você decide.')


class Copywriter(unittest.TestCase):
    def test_promessa_proibida_e_reprovada(self):
        c = dict(_conceito('centro'), cta='Resultado garantido hoje?')
        self.assertEqual(ag.copywriter(c)['status'], 'ERROR')

    def test_falta_de_acento_e_detectada(self):
        c = dict(_conceito('centro'), subtitulo='voce decide')
        self.assertEqual(ag.copywriter(c)['status'], 'ERROR')


class Identidade(unittest.TestCase):
    def test_asset_aprovado_existe_e_tem_proporcao_original(self):
        self.assertTrue(
            ag.BASE_NEX.exists(),
            'ativo essencial ausente: restaurar app/pacotes/imagens/I001/art_raw.png do armazenamento privado '
            'e conferir com: python -I ativos/verificar.py')
        with Image.open(ag.BASE_NEX) as im:
            self.assertAlmostEqual(im.size[0] / im.size[1], ag.PROPORCAO_NEX, places=3)


class ValidacaoConceitos(unittest.TestCase):
    def setUp(self):
        import sys
        sys.path.insert(0, str(RAIZ / 'app' / 'agencia'))
        import agencia
        self.ag = agencia
        import json
        self.marca = json.loads((RAIZ / 'app' / 'agencia' / 'memoria' / 'nex' / 'brand_dna.json').read_text(encoding='utf-8'))
        self.propostas = json.loads((RAIZ / 'app' / 'agencia' / 'memoria' / 'nex' / 'propostas_conceitos.json').read_text(encoding='utf-8'))

    def test_sobreposicao_de_textos_e_detectada(self):
        itens = [{'texto': 'a', 'bbox': (0, 0, 100, 50)}, {'texto': 'b', 'bbox': (90, 40, 200, 90)}]
        self.assertTrue(self.ag._sobreposicoes_texto(itens))
        longe = [{'texto': 'a', 'bbox': (0, 0, 100, 50)}, {'texto': 'b', 'bbox': (0, 200, 100, 250)}]
        self.assertEqual(self.ag._sobreposicoes_texto(longe), [])

    def test_tratamento_fora_da_marca_reprova(self):
        conceitos = [dict(c) for c in self.propostas['conceitos']]
        conceitos[0]['tratamento'] = 'brutalista'
        resultado = self.ag.validar_conceitos(conceitos, [], self.marca)
        self.assertFalse(resultado['ok'])
        self.assertTrue(any('não permitido' in p for p in resultado['problemas']))

    def test_propostas_da_sessao_sao_validas_e_diversas(self):
        resultado = self.ag.validar_conceitos(self.propostas['conceitos'], [], self.marca)
        self.assertTrue(resultado['ok'], resultado['problemas'])
        self.assertTrue(resultado['diversidade']['aprovada'])


if __name__ == '__main__':
    unittest.main()
