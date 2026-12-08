"""Testes do fluxo de publicação. Nenhum teste chama a API da Meta: usa ClienteSeco ou fakes."""
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

import sys
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from app.agencia.publicacao import aprovacao, fila, midias, publicador  # noqa: E402
from app.agencia.publicacao.publicador import ClienteSeco, ErroTemporario, ErroDefinitivo  # noqa: E402

AGORA = datetime(2026, 12, 8, 6, 0, 0)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.fila = self.tmp / 'fila.json'
        self.apr = self.tmp / 'aprovacoes.json'
        self.led = self.tmp / 'midias.jsonl'

    def arq(self, nome, conteudo):
        p = self.tmp / nome
        p.write_bytes(conteudo)
        return p


class TestMidias(Base):
    def test_ordem_de_chegada_preservada_e_sem_duplicata(self):
        a = self.arq('a.png', b'AAA')
        b = self.arq('b.png', b'BBB')
        midias.registrar(a, origem_msg_id=1, ledger=self.led)
        midias.registrar(b, origem_msg_id=2, ledger=self.led)
        midias.registrar(a, origem_msg_id=3, ledger=self.led)  # mesmo conteúdo
        lista = midias.listar(ledger=self.led)
        self.assertEqual([r['seq'] for r in lista], [1, 2])
        self.assertEqual([Path(r['caminho']).name for r in lista], ['a.png', 'b.png'])
        self.assertEqual(lista[0]['tipo'], 'imagem')


class TestAprovacao(Base):
    def test_aprovacao_vale_so_para_o_hash_aprovado(self):
        a = self.arq('a.png', b'AAA')
        aprovacao.aprovar_lote([a], aprovado_por='Hícaro', origem='telegram:7670', arquivo=self.apr)
        ok, _ = aprovacao.verificar(a, arquivo=self.apr)
        self.assertTrue(ok)

    def test_alterar_arquivo_invalida_aprovacao(self):
        a = self.arq('a.png', b'AAA')
        aprovacao.aprovar_lote([a], aprovado_por='Hícaro', origem='x', arquivo=self.apr)
        a.write_bytes(b'AAAx')
        ok, motivo = aprovacao.verificar(a, arquivo=self.apr)
        self.assertFalse(ok)
        self.assertIn('sem aprovação', motivo)

    def test_lote_nao_se_estende_a_arquivo_novo(self):
        a = self.arq('a.png', b'AAA')
        novo = self.arq('novo.png', b'NOVO')
        aprovacao.aprovar_lote([a], aprovado_por='Hícaro', origem='x', arquivo=self.apr)
        ok, _ = aprovacao.verificar(novo, arquivo=self.apr)
        self.assertFalse(ok)


class TestAgendamento(Base):
    def test_horario_relativo_e_intervalo(self):
        self.assertEqual(fila.interpretar_inicio('em 15 minutos', AGORA), datetime(2026, 12, 8, 6, 15))
        self.assertEqual(fila.interpretar_inicio('05:52', AGORA), datetime(2026, 12, 8, 5, 52)
                         .replace(day=9))  # já passou -> amanhã
        self.assertEqual(fila.interpretar_intervalo('publique a cada 28 minutos'), 28)

    def test_sequencia_na_ordem_com_intervalo_e_sem_reagendar(self):
        itens = [{'sha256': 's1', 'caminho': 'a'}, {'sha256': 's2', 'caminho': 'b'}]
        criados = fila.agendar_sequencia(itens, datetime(2026, 12, 8, 6, 15), 28, 'STORIES', arquivo=self.fila)
        self.assertEqual([c['sha256'] for c in criados], ['s1', 's2'])
        self.assertEqual(criados[1]['agendado_para'], '2026-12-08T06:43:00')
        again = fila.agendar_sequencia(itens, datetime(2026, 12, 8, 9, 0), 28, 'STORIES', arquivo=self.fila)
        self.assertEqual(again, [])

    def test_tipo_invalido_recusado(self):
        with self.assertRaises(ValueError):
            fila.agendar_sequencia([{'sha256': 'x', 'caminho': 'x'}], AGORA, 28, 'TIKTOK', arquivo=self.fila)


class TestPublicacao(Base):
    def _preparar(self, nome=b'AAA', aprovar=True):
        a = self.arq('a.png', nome)
        if aprovar:
            aprovacao.aprovar_lote([a], aprovado_por='Hícaro', origem='x', arquivo=self.apr)
        fila.agendar_sequencia([{'sha256': 'h', 'caminho': str(a)}], AGORA, 28, 'STORIES', arquivo=self.fila)
        return fila.carregar(self.fila)['itens'][0]

    def _patch_aprov(self):
        original = aprovacao.verificar
        aprovacao.verificar = lambda c, arquivo=self.apr: original(c, arquivo=self.apr)
        self.addCleanup(lambda: setattr(aprovacao, 'verificar', original))

    def test_sem_aprovacao_nao_envia(self):
        self._patch_aprov()
        item = self._preparar(aprovar=False)
        cliente = ClienteSeco()
        status, _ = publicador.executar(item, cliente, AGORA, self.fila, espera=lambda s: None)
        self.assertEqual(status, 'bloqueado')
        self.assertEqual(cliente.chamadas, [])

    def test_fluxo_feliz_publica_uma_vez(self):
        self._patch_aprov()
        item = self._preparar()
        cliente = ClienteSeco()
        status, post = publicador.executar(item, cliente, AGORA, self.fila, espera=lambda s: None)
        self.assertEqual(status, 'publicado')
        self.assertEqual([c[0] for c in cliente.chamadas], ['criar', 'aguardar', 'publicar'])
        self.assertEqual(fila.carregar(self.fila)['itens'][0]['status'], 'publicado')
        # rodar de novo não republica
        self.assertEqual(fila.devidos(AGORA, arquivo=self.fila), [])

    def test_erro_5xx_antes_do_container_e_reenviado(self):
        self._patch_aprov()
        item = self._preparar()

        class Instavel(ClienteSeco):
            def criar_container(self, tipo, caminho):
                if len(self.chamadas) == 0:
                    self.chamadas.append('falha')
                    raise ErroTemporario('HTTP 500')
                return super().criar_container(tipo, caminho)

        esperas = []
        status, _ = publicador.executar(item, Instavel(), AGORA, self.fila, espera=esperas.append)
        self.assertEqual(status, 'publicado')
        self.assertEqual(esperas, [5])

    def test_500_persistente_falha_sem_criar_nada(self):
        self._patch_aprov()
        item = self._preparar()

        class Morto(ClienteSeco):
            def criar_container(self, tipo, caminho):
                raise ErroTemporario('HTTP 500')

        status, _ = publicador.executar(item, Morto(), AGORA, self.fila, espera=lambda s: None)
        self.assertEqual(status, 'falhou')
        self.assertEqual(fila.carregar(self.fila)['itens'][0]['status'], 'falhou')

    def test_erro_depois_do_container_vira_incerto_sem_reenviar(self):
        self._patch_aprov()
        item = self._preparar()

        class PublicacaoQuebra(ClienteSeco):
            def publicar(self, container):
                raise ErroTemporario('HTTP 500 na publicação')

        status, _ = publicador.executar(item, PublicacaoQuebra(), AGORA, self.fila, espera=lambda s: None)
        self.assertEqual(status, 'incerto')
        self.assertEqual(fila.devidos(AGORA, arquivo=self.fila), [])  # incerto não entra na fila de envio

    def test_interrompido_vira_incerto_ao_reiniciar(self):
        self._patch_aprov()
        item = self._preparar()
        fila.atualizar(item['id'], arquivo=self.fila, status='enviando')
        self.assertEqual(fila.recuperar_interrompidos(self.fila), 1)
        self.assertEqual(fila.carregar(self.fila)['itens'][0]['status'], 'incerto')

    def test_erro_definitivo_nao_reenvia(self):
        self._patch_aprov()
        item = self._preparar()

        class Recusado(ClienteSeco):
            def criar_container(self, tipo, caminho):
                raise ErroDefinitivo('mídia recusada')

        esperas = []
        status, _ = publicador.executar(item, Recusado(), AGORA, self.fila, espera=esperas.append)
        self.assertEqual(status, 'falhou')
        self.assertEqual(esperas, [])


if __name__ == '__main__':
    unittest.main()
