"""Adaptador Cloudflare FLUX.2 klein: contrato, orçamento e registro. Usa transporte simulado (sem cobrança)."""
import base64
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'app' / 'agencia'))
import fornecedor_visual as fv  # noqa: E402

PNG_MINI = base64.b64encode(b'\x89PNG\r\n\x1a\nsimulado').decode('ascii')


class Estimativa(unittest.TestCase):
    def test_saida_1080x1920_tem_12_tiles(self):
        # ceil(1080/512)=3, ceil(1920/512)=4 -> 12 tiles x 26,05 neurônios x US$ 0,011/1000
        esperado = round(12 * 26.05 * 0.011 / 1000, 6)
        self.assertEqual(fv.estimar_usd(1080, 1920), esperado)

    def test_referencias_somam_custo(self):
        base = fv.estimar_usd(1080, 1920)
        com_ref = fv.estimar_usd(1080, 1920, [(864, 1184)])
        self.assertGreater(com_ref, base)


class Orcamento(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.ledger = self.tmp / 'custos.jsonl'
        self.ref = self.tmp / 'ref.png'
        Image.new('RGB', (864, 1184), (10, 20, 30)).save(self.ref)

    def _ok(self, *_a, **_k):
        return 200, {'success': True, 'result': {'image': PNG_MINI}}

    def test_chamada_simulada_grava_arquivo_e_registra_custo(self):
        saida = self.tmp / 'out.png'
        r = fv.gerar_cloudflare('teste', [self.ref], 1080, 1920, saida, 'teste-ok',
                                transporte=self._ok, ledger=self.ledger)
        self.assertEqual(r['status'], 'ok')
        self.assertTrue(saida.exists())
        self.assertGreater(fv.gasto_realizado(self.ledger), 0)

    def test_teto_recusa_antes_de_chamar(self):
        chamadas = []

        def espiao(*a, **k):
            chamadas.append(1)
            return self._ok()

        # Gasto anterior que, somado à estimativa, passa do teto atual (TETO_BENCHMARK_USD).
        self.ledger.write_text(json.dumps({'contabiliza': True, 'custo_usd': fv.TETO_BENCHMARK_USD - 0.001}) + '\n', encoding='utf-8')
        r = fv.gerar_cloudflare('teste', [], 1080, 1920, self.tmp / 'y.png', 'estouro',
                                transporte=espiao, ledger=self.ledger)
        self.assertEqual(r['status'], 'recusado_teto')
        self.assertEqual(chamadas, [])  # nenhuma chamada foi feita

    def test_falha_http_nao_conta_como_gasto(self):
        def falha(*a, **k):
            return 500, {'success': False, 'errors': ['simulado']}

        r = fv.gerar_cloudflare('teste', [], 1080, 1920, self.tmp / 'z.png', 'falha',
                                transporte=falha, ledger=self.ledger)
        self.assertEqual(r['status'], 'falhou')
        self.assertEqual(fv.gasto_realizado(self.ledger), 0.0)

    def test_erro_de_rede_reserva_a_estimativa(self):
        def rede(*a, **k):
            raise OSError('simulado')

        r = fv.gerar_cloudflare('teste', [], 1080, 1920, self.tmp / 'w.png', 'rede',
                                transporte=rede, ledger=self.ledger)
        self.assertEqual(r['status'], 'erro_transporte')
        self.assertAlmostEqual(fv.gasto_realizado(self.ledger), fv.estimar_usd(1080, 1920), places=6)


class Gemini(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.ledger = self.tmp / 'custos.jsonl'

    def test_402_nao_cobra_e_nao_gera_arquivo(self):
        def pagamento(*a, **k):
            return 402, {'error': {'message': 'simulado: billing'}}

        r = fv.gerar_gemini('teste', [], self.tmp / 'g.png', 'g402', transporte=pagamento, ledger=self.ledger)
        self.assertEqual(r['status'], 'falhou')
        self.assertFalse((self.tmp / 'g.png').exists())
        self.assertEqual(fv.gasto_realizado(self.ledger), 0.0)

    def test_sucesso_grava_imagem_e_reserva_o_valor_conservador(self):
        def ok(*a, **k):
            return 200, {'candidates': [{'content': {'parts': [{'inlineData': {'data': PNG_MINI}}]}}]}

        r = fv.gerar_gemini('teste', [], self.tmp / 'ok.png', 'gok', transporte=ok, ledger=self.ledger)
        self.assertEqual(r['status'], 'ok')
        self.assertTrue((self.tmp / 'ok.png').exists())
        self.assertAlmostEqual(fv.gasto_realizado(self.ledger), fv.RESERVA_POR_MODELO[fv.GEMINI_MODELO_PADRAO], places=6)

    def test_chave_nao_aparece_na_url(self):
        capturado = {}

        def espiao(url, chave, corpo):
            capturado['url'] = url
            capturado['chave'] = chave
            return 200, {'candidates': [{'content': {'parts': [{'inlineData': {'data': PNG_MINI}}]}}]}

        fv.gerar_gemini('teste', [], self.tmp / 'k.png', 'gk', transporte=espiao, chave='SEGREDO', ledger=self.ledger)
        self.assertNotIn('SEGREDO', capturado['url'])
        self.assertEqual(capturado['chave'], 'SEGREDO')


if __name__ == '__main__':
    unittest.main()
