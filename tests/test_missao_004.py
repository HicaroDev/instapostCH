"""Missão 004: testes de ponta a ponta do fluxo Telegram -> registro -> aprovação -> fila -> executor.

Tudo em modo simulado: nenhum teste chama a Meta. Os caminhos de dados apontam para uma pasta temporária.
"""
import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from app.agencia.publicacao import (config, comandos, estado, executor, fila, ingestao,  # noqa: E402
                                    roteador, publicador, aprovacao)
from app.agencia.publicacao.publicador import ClienteSeco, ErroTemporario, ErroDefinitivo  # noqa: E402

DONO = 640645307
INTRUSO = 999000111
AGORA = datetime(2026, 12, 8, 6, 0, 0)
CAMPOS = ['ARQUIVO_FILA', 'ESTADO', 'ARQUIVO_APROVACOES', 'LEDGER_MIDIAS', 'LOTES', 'LOCK', 'USUARIOS']


class Ambiente(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix='m004_'))
        self.midias = self.dir / 'midias'
        self.midias.mkdir()
        self.salvos = {c: getattr(config, c) for c in CAMPOS}
        config.ARQUIVO_FILA = self.dir / 'fila.json'
        config.ESTADO = self.dir / 'estado.json'
        config.ARQUIVO_APROVACOES = self.dir / 'aprovacoes.json'
        config.LEDGER_MIDIAS = self.dir / 'midias.jsonl'
        config.LOTES = self.dir / 'lotes.json'
        config.LOCK = self.dir / 'executor.lock'
        config.USUARIOS = self.dir / 'usuarios.json'
        config.USUARIOS.write_text(json.dumps({'autorizados': [DONO]}), encoding='utf-8')
        self.relogio = [AGORA]
        self.cliente = ClienteSeco(relogio=lambda: self.relogio[0])
        self.addCleanup(self._restaurar)

    def _restaurar(self):
        for c, v in self.salvos.items():
            setattr(config, c, v)
        shutil.rmtree(self.dir, ignore_errors=True)

    # ---- helpers ----
    def foto(self, n, extensao='.png'):
        p = self.midias / f'arte_{n:02d}{extensao}'
        p.write_bytes(f'conteudo-{n}'.encode())
        return p

    def msg(self, mid, path=None, text=None, user=DONO, grupo='album-1', date=None):
        m = {'message_id': mid, 'user_id': user, 'date': date or 1_800_000_000}
        if path is not None:
            m['path'] = str(path)
            m['media_group_id'] = grupo
        if text is not None:
            m['text'] = text
        return m

    def comando(self, texto, user=DONO, mid=900):
        return roteador.processar(self.msg(mid, text=texto, user=user), agora=self.relogio[0])

    def rodar(self, minutos_depois=None, espera=lambda s: None):
        if minutos_depois is not None:
            self.relogio[0] = AGORA + timedelta(minutes=minutos_depois)
        return executor.rodar(self.cliente, agora=self.relogio[0], espera=espera)

    def fila_itens(self):
        return fila.carregar(config.ARQUIVO_FILA)['itens']


class TestFluxoCompletoOitoMidias(Ambiente):
    def _receber_oito(self):
        """Oito mídias chegam fora de ordem de message_id; 7 fotos e 1 vídeo."""
        ids = [105, 101, 107, 103, 108, 102, 106, 104]
        arquivos = {}
        for n, mid in enumerate(ids, start=1):
            ext = '.mp4' if mid == 106 else '.png'
            arquivos[mid] = self.foto(n, ext)
        for mid in ids:
            r = roteador.processar(self.msg(mid, path=arquivos[mid]), agora=AGORA)
            self.assertTrue(r['ok'], r['texto'])
        return arquivos

    def test_sequencia_completa_pelo_telegram_na_ordem_correta(self):
        arquivos = self._receber_oito()
        lote = config.LOTES.read_text(encoding='utf-8')
        self.assertEqual(len(json.loads(lote)['lotes']), 1, 'álbum deve formar um único lote')

        r1 = self.comando('Poste essa sequência.')
        self.assertIn('Aguardando', r1['texto'])
        self.assertEqual(len(json.loads(config.ARQUIVO_APROVACOES.read_text(encoding='utf-8'))['registros']), 8)

        r2 = self.comando('Comece daqui a 15 minutos.')
        self.assertIn('Aguardando', r2['texto'])
        self.assertIn('intervalo', r2['texto'])

        r3 = self.comando('Publique a cada 28 minutos.')
        self.assertTrue(r3['ok'], r3['texto'])
        itens = self.fila_itens()
        self.assertEqual(len(itens), 8)
        horarios = [i['agendado_para'] for i in itens]
        self.assertEqual(horarios[0], '2026-12-08T06:15:00')
        self.assertEqual(horarios[1], '2026-12-08T06:43:00')
        self.assertEqual(horarios[7], '2026-12-08T09:31:00')
        # ordem de recebimento pelo message_id: 101..108 -> arquivos 101,102,...
        ordem_esperada = [arquivos[m].name for m in sorted(arquivos)]
        self.assertEqual([Path(i['caminho']).name for i in itens], ordem_esperada)
        tipos = [i['tipo'] for i in itens]
        self.assertEqual(tipos.count('REELS'), 1)
        self.assertEqual(tipos.count('FEED'), 7)

        # executa cada horário; publica exatamente uma por passada
        publicados = []
        for minuto in [15, 15, 43, 71, 99, 127, 155, 183, 211]:
            rel = self.rodar(minutos_depois=minuto - 15 + 15)  # minuto absoluto a partir de 06:00
            publicados += [p['id'] for p in rel['publicados']]
        self.assertEqual(len(publicados), 8)
        self.assertEqual(set(publicados), {i['id'] for i in itens})
        self.assertTrue(all(i['status'] == 'publicado' for i in self.fila_itens()))
        # ordem real de publicação = ordem da fila
        self.assertEqual(publicados, [i['id'] for i in itens])

    def test_mensagem_de_resposta_informa_lote_e_horarios(self):
        self._receber_oito()
        self.comando('Poste essa sequência.')
        self.comando('Comece daqui a 15 minutos.')
        r = self.comando('Publique a cada 28 minutos.')
        self.assertIn('06:15', r['texto'])
        self.assertIn('Próxima', r['texto'])


class TestRecebimento(Ambiente):
    def test_usuario_nao_autorizado_nao_registra_midia(self):
        r = roteador.processar(self.msg(1, path=self.foto(1), user=INTRUSO), agora=AGORA)
        self.assertFalse(r['ok'])
        self.assertFalse(config.LEDGER_MIDIAS.exists())

    def test_usuario_nao_autorizado_nao_comanda(self):
        roteador.processar(self.msg(1, path=self.foto(1)), agora=AGORA)
        r = self.comando('Poste essa sequência.', user=INTRUSO)
        self.assertFalse(r['ok'])
        self.assertIn('Não autorizado', r['texto'])
        self.assertFalse(config.ARQUIVO_APROVACOES.exists())

    def test_mesma_midia_duas_vezes_nao_duplica(self):
        f = self.foto(1)
        roteador.processar(self.msg(1, path=f), agora=AGORA)
        roteador.processar(self.msg(2, path=f), agora=AGORA)
        self.assertEqual(len(ingestao.midias_do_lote('L001')), 1)

    def test_lote_por_janela_de_tempo_sem_album(self):
        a, b = self.foto(1), self.foto(2)
        base = 1_800_000_000
        roteador.processar(self.msg(1, path=a, grupo=None, date=base), agora=AGORA)
        roteador.processar(self.msg(2, path=b, grupo=None, date=base + 30), agora=AGORA)
        lotes = json.loads(config.LOTES.read_text(encoding='utf-8'))['lotes']
        self.assertEqual(len(lotes), 1)
        self.assertEqual(lotes[0]['mensagens'], [1, 2])

    def test_mensagem_fora_da_janela_abre_lote_novo(self):
        a, b = self.foto(1), self.foto(2)
        base = 1_800_000_000
        roteador.processar(self.msg(1, path=a, grupo=None, date=base), agora=AGORA)
        roteador.processar(self.msg(2, path=b, grupo=None, date=base + 600), agora=AGORA)
        lotes = json.loads(config.LOTES.read_text(encoding='utf-8'))['lotes']
        self.assertEqual(len(lotes), 2)


class TestAprovacaoEAlteracao(Ambiente):
    def test_alterar_arquivo_depois_de_aprovado_bloqueia_publicacao(self):
        f = self.foto(1)
        roteador.processar(self.msg(1, path=f), agora=AGORA)
        self.comando('Poste essa sequência.')
        self.comando('Comece daqui a 15 minutos.')
        self.comando('Publique a cada 28 minutos.')
        f.write_bytes(b'ALTERADO')
        rel = self.rodar(minutos_depois=15)
        self.assertEqual(rel['publicados'], [])
        self.assertEqual(rel['falhas'][0]['status'], 'bloqueado')

    def test_lote_aprovado_nao_cobre_arquivo_novo(self):
        f = self.foto(1)
        roteador.processar(self.msg(1, path=f), agora=AGORA)
        self.comando('Poste essa sequência.')
        novo = self.foto(2)
        self.assertFalse(aprovacao.verificar(novo)[0])


class TestComandos(Ambiente):
    def _preparar(self, n=3):
        for i in range(1, n + 1):
            roteador.processar(self.msg(100 + i, path=self.foto(i)), agora=AGORA)
        self.comando('Poste essa sequência.')
        self.comando('Comece daqui a 15 minutos.')
        self.comando('Publique a cada 28 minutos.')

    def test_pausar_impede_envio_e_continuar_libera(self):
        self._preparar()
        self.comando('Pause as publicações.')
        rel = self.rodar(minutos_depois=15)
        self.assertTrue(rel['pausado'])
        self.assertEqual(rel['publicados'], [])
        self.comando('Continue as publicações.')
        rel = self.rodar(minutos_depois=15)
        self.assertEqual(len(rel['publicados']), 1)

    def test_cancelar_proxima(self):
        self._preparar()
        r = self.comando('Cancele a próxima publicação.')
        self.assertTrue(r['ok'])
        self.assertEqual(self.fila_itens()[0]['status'], 'cancelado')
        rel = self.rodar(minutos_depois=15)
        self.assertEqual(rel['publicados'], [])  # a primeira foi cancelada e não é republicada

    def test_mostrar_pendentes_e_publicados(self):
        self._preparar()
        self.rodar(minutos_depois=15)
        pend = self.comando('Mostre o que falta publicar.')
        pub = self.comando('Mostre o que já foi publicado.')
        self.assertIn('Aguardando publicação', pend['texto'])
        self.assertIn('Já publicados', pub['texto'])
        self.assertIn('06:15', pub['texto'])

    def test_alterar_intervalo_reajusta_pendentes_mantendo_ordem(self):
        self._preparar()
        r = self.comando('Altere o intervalo para 30 minutos.')
        self.assertTrue(r['ok'], r['texto'])
        horarios = [i['agendado_para'] for i in self.fila_itens()]
        self.assertEqual(horarios, ['2026-12-08T06:15:00', '2026-12-08T06:45:00', '2026-12-08T07:15:00'])

    def test_comando_desconhecido(self):
        r = self.comando('faz um café')
        self.assertFalse(r['ok'])
        self.assertIn('Não entendi', r['texto'])

    def test_nao_agenda_duas_vezes_se_mandar_de_novo(self):
        self._preparar()
        self.comando('Poste essa sequência.')
        self.comando('Publique a cada 28 minutos.')
        self.assertEqual(len(self.fila_itens()), 3)

    def test_sem_lote_nao_aprova(self):
        r = self.comando('Poste essa sequência.')
        self.assertFalse(r['ok'])


class TestExecutor(Ambiente):
    def _preparar(self, n=3):
        for i in range(1, n + 1):
            roteador.processar(self.msg(100 + i, path=self.foto(i)), agora=AGORA)
        self.comando('Poste essa sequência.')
        self.comando('Comece daqui a 15 minutos.')
        self.comando('Publique a cada 28 minutos.')

    def test_sem_publicacao_duplicada_em_repeticao(self):
        self._preparar()
        self.rodar(minutos_depois=15)
        rel = self.rodar(minutos_depois=15)
        self.assertEqual(rel['publicados'], [])
        self.assertEqual(len(self.cliente.chamadas), 3)  # criar, aguardar, publicar de uma só mídia

    def test_execucoes_simultaneas_sao_bloqueadas(self):
        self._preparar()
        config.LOCK.write_text('outro')
        rel = self.rodar(minutos_depois=15)
        self.assertTrue(rel['ocupado'])
        self.assertEqual(self.fila_itens()[0]['status'], 'pendente')

    def test_lock_abandonado_expira(self):
        self._preparar()
        config.LOCK.write_text('morto')
        antigo = (AGORA + timedelta(minutes=15)).timestamp() - 3600
        import os
        os.utime(config.LOCK, (antigo, antigo))
        rel = self.rodar(minutos_depois=15)
        self.assertFalse(rel['ocupado'])
        self.assertEqual(len(rel['publicados']), 1)

    def test_atrasados_alem_da_janela_nao_publicam_sozinhos(self):
        self._preparar()
        rel = self.rodar(minutos_depois=120)  # 08:00: tudo que estava antes de 07:30 está fora da janela
        self.assertEqual(rel['publicados'], [])
        self.assertEqual(len(rel['vencidos']), 3)
        self.assertTrue(all(i['status'] == 'vencido' for i in self.fila_itens()))

    def test_dentro_da_janela_publica_mesmo_atrasado(self):
        self._preparar()
        rel = self.rodar(minutos_depois=35)  # 20 min de atraso: dentro da janela
        self.assertEqual(len(rel['publicados']), 1)

    def test_erro_temporario_antes_do_container_reenvia_e_publica(self):
        self._preparar(n=1)

        class Instavel(ClienteSeco):
            def __init__(self):
                super().__init__(relogio=lambda: AGORA)
                self.falhas = 1

            def criar_container(self, tipo, caminho):
                if self.falhas:
                    self.falhas -= 1
                    raise ErroTemporario('HTTP 500')
                return super().criar_container(tipo, caminho)

        esperas = []
        rel = executor.rodar(Instavel(), agora=AGORA + timedelta(minutes=15), espera=esperas.append)
        self.assertEqual(len(rel['publicados']), 1)
        self.assertEqual(esperas, [5])

    def test_500_persistente_marca_falha_sem_publicar(self):
        self._preparar(n=1)

        class Morto(ClienteSeco):
            def criar_container(self, tipo, caminho):
                raise ErroTemporario('HTTP 500')

        rel = executor.rodar(Morto(relogio=lambda: AGORA), agora=AGORA + timedelta(minutes=15),
                             espera=lambda s: None)
        self.assertEqual(rel['publicados'], [])
        self.assertEqual(rel['falhas'][0]['status'], 'falhou')

    def test_erro_permanente_nao_reenvia(self):
        self._preparar(n=1)

        class Recusado(ClienteSeco):
            def criar_container(self, tipo, caminho):
                raise ErroDefinitivo('HTTP 400: mídia recusada')

        esperas = []
        rel = executor.rodar(Recusado(relogio=lambda: AGORA), agora=AGORA + timedelta(minutes=15),
                             espera=esperas.append)
        self.assertEqual(esperas, [])
        self.assertIn('400', rel['falhas'][0]['detalhe'])


class TestRecuperacaoEReconciliacao(Ambiente):
    def _preparar(self, n=2):
        for i in range(1, n + 1):
            roteador.processar(self.msg(100 + i, path=self.foto(i)), agora=AGORA)
        self.comando('Poste essa sequência.')
        self.comando('Comece daqui a 15 minutos.')
        self.comando('Publique a cada 28 minutos.')

    def test_reinicio_no_meio_do_envio_vira_incerto_e_nao_reenvia_sem_checar(self):
        self._preparar()
        item = self.fila_itens()[0]
        fila.atualizar(item['id'], arquivo=config.ARQUIVO_FILA, status='enviando',
                       enviando_em=(AGORA + timedelta(minutes=15)).isoformat(timespec='seconds'))
        # o processo caiu aqui; a conta JÁ tem a mídia (publicou antes de cair)
        self.cliente.midias_na_conta.append({'id': 'post-ja-existente',
                                             'timestamp': (AGORA + timedelta(minutes=16)).isoformat(timespec='seconds'),
                                             'media_type': 'IMAGE'})
        rel = self.rodar(minutos_depois=20)
        reconc = {r[0]: r[1] for r in rel['reconciliados']}
        self.assertIn('publicado (reconciliado)', reconc[item['id']])
        self.assertEqual(self.fila_itens()[0]['post_id'], 'post-ja-existente')
        self.assertEqual(sum(1 for c in self.cliente.chamadas if c[0] == 'publicar'), 0)

    def test_reinicio_sem_publicacao_na_conta_libera_novo_envio(self):
        self._preparar()
        item = self.fila_itens()[0]
        fila.atualizar(item['id'], arquivo=config.ARQUIVO_FILA, status='enviando',
                       enviando_em=(AGORA + timedelta(minutes=15)).isoformat(timespec='seconds'))
        rel = self.rodar(minutos_depois=20)
        self.assertIn('pendente', dict(rel['reconciliados'])[item['id']])
        self.assertEqual(len(rel['publicados']), 1)  # reenvia o item incerto; o segundo ainda não está no horário

    def test_estado_persiste_entre_processos(self):
        self._preparar()
        # simula reinício: releitura direta dos arquivos, sem nada em memória
        itens_antes = json.loads(config.ARQUIVO_FILA.read_text(encoding='utf-8'))['itens']
        self.assertEqual(len(itens_antes), 2)
        self.comando('Pause as publicações.')
        self.assertTrue(estado.carregar()['pausado'])

    def test_arquivo_de_fila_nao_fica_corrompido_por_escrita_parcial(self):
        self._preparar()
        self.assertFalse(Path(str(config.ARQUIVO_FILA) + '.tmp').exists())


class TestSeguranca(Ambiente):
    def test_fluxo_antigo_com_data_fixa_esta_desativado(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location('antigo', RAIZ / 'app' / 'scripts' / 'publicar-story.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertTrue(mod.FLUXO_DESATIVADO)  # main() não é chamado aqui para não escrever no log real

    def test_fuso_e_zurique(self):
        from zoneinfo import ZoneInfo
        self.assertEqual(str(config.FUSO), 'Europe/Zurich')
        agora = config.agora_zurich()
        self.assertIsNone(agora.tzinfo)


if __name__ == '__main__':
    unittest.main()
