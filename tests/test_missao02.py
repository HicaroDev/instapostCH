"""Testes da Missão 02: regras de composição, formatos, conhecimento e fornecedor de IA.

Sem chamada de rede e sem API paga. Executar: python -I -m unittest discover -s tests -p "test_*.py"
"""
import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
AGENCIA = RAIZ / 'app' / 'agencia'
sys.path.insert(0, str(AGENCIA))


class LinhaSolta(unittest.TestCase):
    def setUp(self):
        import agencia
        self.ag = agencia

    def test_linha_solta_no_meio_do_titulo_e_detectada(self):
        itens = [{'tipo': 'titulo', 'texto': 'Foco no que'}, {'tipo': 'titulo', 'texto': 'pede'},
                 {'tipo': 'titulo', 'texto': 'julgamento.'}]
        self.assertEqual(self.ag._orfaos_titulo(itens), ['pede'])

    def test_titulo_de_duas_linhas_com_palavras_inteiras_passa(self):
        itens = [{'tipo': 'titulo', 'texto': 'Foco no que'}, {'tipo': 'titulo', 'texto': 'pede julgamento.'}]
        self.assertEqual(self.ag._orfaos_titulo(itens), [])

    def test_ligar_orfaos_prende_particulas_e_ultimas_palavras(self):
        ligado = self.ag._ligar('é abrir mão.', True)
        self.assertIn('é\u00a0abrir', ligado)
        self.assertIn('abrir\u00a0mão.', ligado)
        self.assertEqual(self.ag._ligar('texto qualquer', False), 'texto qualquer')

    def test_quebra_nao_quebra_unidade_maior_que_a_largura(self):
        from PIL import Image, ImageDraw
        d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
        fonte = self.ag._fonte_layout('swiss', 'titulo', 112)
        linhas = self.ag._quebrar('muito longo\u00a0mesmo\u00a0assim\u00a0para\u00a0caber', fonte, 300, d)
        self.assertTrue(all(d.textlength(l, font=fonte) <= 300 or ' ' not in l for l in linhas))


class Estilos(unittest.TestCase):
    def setUp(self):
        import agencia
        self.ag = agencia
        marca = json.loads((AGENCIA / 'memoria' / 'nex' / 'brand_dna.json').read_text(encoding='utf-8'))
        self.marca = marca

    def test_tratamento_precisa_bater_com_layout(self):
        c = {'id': 'X', 'titulo': ['Um', 'dois'], 'subtitulo': 'x', 'cta': 'y?', 'layout': 'centro',
             'tratamento': 'editorial_suico', 'narrativa': 'n', 'hierarquia': 'h'}
        r = self.ag.validar_conceitos([c], [], self.marca)
        self.assertFalse(r['ok'])

    def test_infografico_exige_diagrama(self):
        c = {'id': 'X', 'titulo': ['Três', 'passos.'], 'subtitulo': 'x', 'cta': 'y?', 'layout': 'infografico',
             'tratamento': 'tecnologico_infografico', 'narrativa': 'n', 'hierarquia': 'h'}
        r = self.ag.validar_conceitos([c], [], self.marca)
        self.assertTrue(any('diagrama' in p for p in r['problemas']))

    def test_lote_de_direcoes_do_piloto_e_valido(self):
        propostas = json.loads((AGENCIA / 'memoria' / 'nex' / 'propostas_conceitos.json').read_text(encoding='utf-8'))
        r = self.ag.validar_conceitos(propostas['conceitos'], [], self.marca)
        self.assertTrue(r['ok'], r['problemas'])
        self.assertTrue(r['diversidade']['aprovada'])


class Formatos(unittest.TestCase):
    """Usa a base sintética (tests/fixtures.py): não depende do original aprovado,
    que não está no repositório. As verificações de geometria são as mesmas."""

    def setUp(self):
        import agencia as ag
        from fixtures import base_sintetica
        self._base_original = ag.BASE_NEX
        ag.BASE_NEX = base_sintetica()

    def tearDown(self):
        import agencia as ag
        ag.BASE_NEX = self._base_original

    def test_reel_tem_288_quadros_e_12_segundos(self):
        import formatos
        import tempfile
        pasta = Path(tempfile.mkdtemp())
        textos = json.loads((AGENCIA / 'memoria' / 'nex' / 'propostas_formatos.json').read_text(encoding='utf-8'))
        r = formatos.reel(textos, pasta, fps=24, segundos=12)
        self.assertEqual(r['frames'], 288)
        self.assertEqual(r['duracao_s'], 12.0)
        self.assertGreater(r['tamanho_bytes'], 0)
        self.assertEqual(r['auditoria_quadro_final']['status'], 'PASS')

    def test_carrossel_tem_cinco_quadros_dentro_da_area_segura(self):
        import formatos
        import tempfile
        pasta = Path(tempfile.mkdtemp())
        textos = json.loads((AGENCIA / 'memoria' / 'nex' / 'propostas_formatos.json').read_text(encoding='utf-8'))
        quadros = formatos.carrossel(textos, pasta)
        self.assertEqual(len(quadros), 5)
        self.assertTrue(all(q['status'] == 'PASS' for q in quadros), [q['falhas'] for q in quadros])


class Conhecimento(unittest.TestCase):
    def test_skills_tem_todos_os_campos_obrigatorios(self):
        skills = json.loads((AGENCIA / 'conhecimento' / 'skills_criativas.json').read_text(encoding='utf-8'))['skills']
        obrigatorios = ['conhecimento', 'principios', 'metodos', 'ferramentas', 'exemplos', 'criterios_qualidade',
                        'teste_competencia', 'aplicabilidade_nex']
        for s in skills:
            for campo in obrigatorios:
                self.assertTrue(s.get(campo), f"{s['id']} sem {campo}")

    def test_todas_as_skills_pedidas_existem(self):
        pedidas = ['direcao_de_arte', 'gestalt', 'semiotica', 'teoria_das_cores', 'tipografia', 'grids_composicao',
                   'design_editorial', 'swiss_design', 'scrapbook', 'brutalismo', 'minimalismo', 'design_cinematografico',
                   'liquid_glass', 'infograficos', 'design_3d', 'bauhaus', 'retrofuturismo', 'mixed_media', 'fotografia',
                   'storytelling', 'copywriting', 'motion_design', 'producao_audiovisual']
        ids = {s['id'] for s in json.loads((AGENCIA / 'conhecimento' / 'skills_criativas.json').read_text(encoding='utf-8'))['skills']}
        self.assertEqual([p for p in pedidas if p not in ids], [])

    def test_personas_referenciam_skills_existentes(self):
        ids = {s['id'] for s in json.loads((AGENCIA / 'conhecimento' / 'skills_criativas.json').read_text(encoding='utf-8'))['skills']}
        personas = json.loads((AGENCIA / 'conhecimento' / 'personas.json').read_text(encoding='utf-8'))['personas']
        faltando = [(p['id'], s) for p in personas for s in p['skills'] if s not in ids]
        self.assertEqual(faltando, [])

    def test_niveis_apontam_para_arquivos_existentes(self):
        niveis = json.loads((AGENCIA / 'conhecimento' / 'niveis.json').read_text(encoding='utf-8'))['niveis']
        for n in niveis:
            caminho = n['arquivo'].split(' ')[0]
            self.assertTrue((AGENCIA / 'conhecimento' / caminho).exists(), caminho)


class Fornecedor(unittest.TestCase):
    def test_api_paga_bloqueada_sem_autorizacao(self):
        import fornecedores
        with self.assertRaises(PermissionError):
            fornecedores.obter({'ativo': 'api_paga', 'autorizado_pago': False})

    def test_api_paga_nao_responde_mesmo_se_chamada_direta(self):
        import fornecedores
        with self.assertRaises(PermissionError):
            fornecedores.FornecedorApiPaga().propor({})

    def test_sessao_le_lote_salvo(self):
        import fornecedores
        lote = fornecedores.FornecedorSessao().propor({'arquivo': str(AGENCIA / 'memoria' / 'nex' / 'propostas_conceitos.json')})
        self.assertIn('conceitos', lote)

    def test_ollama_indisponivel_nao_quebra(self):
        import fornecedores
        ok, _ = fornecedores.FornecedorOllama().disponivel()
        self.assertIsInstance(ok, bool)


if __name__ == '__main__':
    unittest.main()
