"""Garantias da Missão 003 (benchmark criativo). Não alteram nem removem os testes existentes."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'app' / 'agencia'))


class Benchmark003(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ativo = RAIZ / 'app' / 'pacotes' / 'imagens' / 'I006' / 'art_raw.png'
        if not ativo.exists():
            # Não executado (não aprovado): o benchmark usa o ativo real I006, que não está no repositório.
            raise unittest.SkipTest('não executado: ativo essencial I006/art_raw.png ausente (ver ativos/verificar.py)')
        import benchmark_003 as bm
        cls.bm = bm
        cls.saida = Path(tempfile.mkdtemp(prefix='bench003-'))
        cls.relatorio = bm.main(cls.saida)

    def test_tres_pecas_feed_1080x1350(self):
        for letra in 'ABC':
            with Image.open(self.saida / f'benchmark-{letra}.png') as im:
                self.assertEqual(im.size, (1080, 1350))

    def test_contraste_minimo_wcag_aa(self):
        for letra, peca in self.relatorio['pecas'].items():
            self.assertGreaterEqual(peca['medicao']['contraste_minimo_medido'], 4.5, letra)

    def test_sem_sobreposicao_e_dentro_da_area_segura(self):
        for letra, peca in self.relatorio['pecas'].items():
            self.assertEqual(peca['medicao']['sobreposicoes'], 0, letra)
            self.assertEqual(peca['medicao']['caixas_fora_da_area_segura'], 0, letra)

    def test_familias_criativas_referenciadas_existem(self):
        for letra, peca in self.relatorio['pecas'].items():
            self.assertTrue(peca['medicao']['familias_criativas_validas'], letra)



class Briefing003(unittest.TestCase):
    """Não depende de ativo real: roda em qualquer clone."""

    def test_referencias_por_finalidade_vem_do_manifesto(self):
        import referencias as rf
        manifesto = json.loads((RAIZ / 'ativos' / 'manifest.json').read_text(encoding='utf-8'))
        conhecidos = {x['caminho'] for x in manifesto['ativos']}
        for finalidade in rf.CANDIDATOS:
            cands = rf.selecionar(finalidade)
            self.assertTrue(cands, finalidade)
            for c in cands:
                self.assertIn(c['caminho'], conhecidos, finalidade)
                self.assertIsNotNone(c['sha256'], finalidade)

    def test_finalidade_desconhecida_e_recusada(self):
        import referencias as rf
        with self.assertRaises(ValueError):
            rf.selecionar('qualquer_coisa')

    def test_briefing_nao_usa_i001_como_base_obrigatoria(self):
        briefing = json.loads((RAIZ / 'app' / 'agencia' / 'briefing_003.json').read_text(encoding='utf-8'))
        for letra, d in briefing['direcoes'].items():
            self.assertNotIn('I001', d['referencias_por_finalidade']['identidade_do_personagem'], letra)


if __name__ == '__main__':
    unittest.main()
