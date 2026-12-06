"""Testes locais do gate de aprovação e da autenticação dos scripts de publicação.

Nenhuma chamada de rede real: urllib.request.urlopen é substituído por um mock.
Executar: python -I -m unittest discover -s tests -p "test_*.py"
"""
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parents[1]
SCRIPTS = RAIZ / 'app' / 'scripts'


def carregar(nome):
    spec = importlib.util.spec_from_file_location(nome.replace('-', '_'), SCRIPTS / f'{nome}.py')
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class GateStory(unittest.TestCase):
    def setUp(self):
        self.m = carregar('publicar-story')
        self.tmp = Path(tempfile.mkdtemp())
        self.pasta = self.tmp / 'stories'
        self.aprov = self.tmp / 'aprovacoes'
        self.pasta.mkdir()
        self.aprov.mkdir()
        self.arquivo = self.pasta / 'S01.png'
        self.arquivo.write_bytes(b'png-de-teste')
        self.m.APROVACOES = self.aprov
        # Isolamento: o log real de publicação não pode receber linhas de teste.
        self.m.LOG = self.tmp / 'log.txt'

    def _aprovar(self, **extra):
        dados = {'status': 'APROVADO', 'aprovado_por': 'humano',
                 'sha256': hashlib.sha256(self.arquivo.read_bytes()).hexdigest()}
        dados.update(extra)
        (self.aprov / 'S01.json').write_text(json.dumps(dados), encoding='utf-8')

    def test_sem_aprovacao_bloqueia(self):
        ok, motivo = self.m.verificar_aprovacao(self.arquivo, 'S01')
        self.assertFalse(ok)
        self.assertIn('sem aprovação', motivo)

    def test_aprovacao_incompleta_bloqueia(self):
        self._aprovar(aprovado_por='')
        ok, _ = self.m.verificar_aprovacao(self.arquivo, 'S01')
        self.assertFalse(ok)

    def test_arquivo_alterado_invalida_aprovacao(self):
        self._aprovar()
        self.arquivo.write_bytes(b'png-alterado')
        ok, motivo = self.m.verificar_aprovacao(self.arquivo, 'S01')
        self.assertFalse(ok)
        self.assertIn('hash divergente', motivo)

    def test_aprovacao_valida_libera(self):
        self._aprovar()
        ok, _ = self.m.verificar_aprovacao(self.arquivo, 'S01')
        self.assertTrue(ok)

    def test_main_bloqueado_nao_chama_rede(self):
        self.m.PASTA = self.pasta
        self.m.ESTADO = self.tmp / 'estado.json'
        self.m.LOG = self.tmp / 'log.txt'
        with mock.patch.object(self.m, 'carregar_env', return_value={'INSTAGRAM_ACCESS_TOKEN': 'x', 'INSTAGRAM_BUSINESS_ID': 'y'}), \
             mock.patch.object(self.m, 'proximo', return_value=('S01', [])), \
             mock.patch.object(self.m.urllib.request, 'urlopen') as rede, \
             mock.patch('sys.argv', ['publicar-story.py']):
            codigo = self.m.main()
        self.assertEqual(codigo, 2)
        rede.assert_not_called()

    def test_token_vai_no_header_e_nao_na_url(self):
        self.m.TOKEN = 'TOKEN-FAKE'
        resposta = mock.MagicMock()
        resposta.read.return_value = b'{"id": "1"}'
        with mock.patch.object(self.m.urllib.request, 'urlopen', return_value=resposta) as rede:
            self.m.chamar('GET', '123', {'fields': 'status_code'})
        req = rede.call_args[0][0]
        self.assertNotIn('TOKEN-FAKE', req.full_url)
        self.assertNotIn('access_token', req.full_url)
        self.assertEqual(req.get_header('Authorization'), 'Bearer TOKEN-FAKE')


class GateVideo(unittest.TestCase):
    def setUp(self):
        self.m = carregar('publicar-video-story')
        self.tmp = Path(tempfile.mkdtemp())
        self.aprov = self.tmp / 'aprovacoes'
        self.aprov.mkdir()
        self.m.APROVACOES = self.aprov
        # Isolamento: o log real de publicação não pode receber linhas de teste.
        self.m.LOG = self.tmp / 'log.txt'
        self.video = self.tmp / 'V01.mp4'
        self.video.write_bytes(b'mp4-de-teste')

    def test_sem_aprovacao_bloqueia_e_nao_chama_rede(self):
        with mock.patch.object(self.m.urllib.request, 'urlopen') as rede:
            with self.assertRaises(RuntimeError):
                self.m.publicar(self.video, {'INSTAGRAM_ACCESS_TOKEN': 'x', 'INSTAGRAM_BUSINESS_ID': 'y'})
        rede.assert_not_called()

    def test_token_no_header(self):
        resposta = mock.MagicMock()
        resposta.read.return_value = b'{}'
        with mock.patch.object(self.m.urllib.request, 'urlopen', return_value=resposta) as rede:
            self.m.chamar('TOKEN-FAKE', 'POST', '1/media', {'media_type': 'STORIES'})
        req = rede.call_args[0][0]
        self.assertNotIn('access_token', req.full_url)
        self.assertNotIn('TOKEN-FAKE', req.full_url)
        self.assertEqual(req.get_header('Authorization'), 'Bearer TOKEN-FAKE')


if __name__ == '__main__':
    unittest.main()
