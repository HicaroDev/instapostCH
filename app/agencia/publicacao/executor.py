"""Executor automático: consulta a fila, reconcilia incertos, respeita pausa e vencidos, sem duplicar.

Pontos de segurança:
- Lock em arquivo (O_EXCL). Duas execuções simultâneas não entram; lock abandonado expira.
- Itens 'incerto' são reconciliados contra a conta antes de qualquer nova tentativa.
- Itens vencidos há mais que JANELA_ATRASO_MIN não são publicados sozinhos: viram 'vencido'.
- Pausa global impede qualquer envio.
"""
import os
from datetime import datetime, timedelta

from . import config, estado, fila, publicador


class Ocupado(Exception):
    pass


def _adquirir_lock(caminho, agora):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    if caminho.exists():
        idade = agora - datetime.fromtimestamp(caminho.stat().st_mtime)
        if idade < timedelta(minutes=config.LOCK_EXPIRA_MIN):
            raise Ocupado('outra execução está em andamento')
        caminho.unlink()  # processo anterior caiu: lock abandonado
    fd = os.open(caminho, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.write(fd, str(os.getpid()).encode())
    os.close(fd)


def _liberar_lock(caminho):
    try:
        caminho.unlink()
    except FileNotFoundError:
        pass


def reconciliar_incertos(cliente, arquivo_fila=config.ARQUIVO_FILA):
    """Para cada 'incerto': se a conta já tem uma mídia criada após o início do envio, marca como publicado.
    Caso contrário, volta para 'pendente' (nada foi publicado, pode tentar de novo)."""
    resultados = []
    midias = cliente.listar_midias()
    for item in fila.carregar(arquivo_fila)['itens']:
        if item['status'] != 'incerto':
            continue
        inicio = item.get('enviando_em')
        achado = None
        for m in midias:
            if inicio and m['timestamp'] >= inicio:
                achado = m
                break
        if achado:
            fila.atualizar(item['id'], arquivo=arquivo_fila, status='publicado', post_id=achado['id'],
                           erro=None, reconciliado=True)
            resultados.append((item['id'], 'publicado (reconciliado)'))
        else:
            fila.atualizar(item['id'], arquivo=arquivo_fila, status='pendente',
                           erro='reconciliado: nada encontrado na conta; pode reenviar')
            resultados.append((item['id'], 'pendente (reconciliado, sem publicação encontrada)'))
    return resultados


def marcar_vencidos(agora, arquivo_fila=config.ARQUIVO_FILA):
    marcados = []
    limite = agora - timedelta(minutes=config.JANELA_ATRASO_MIN)
    for item in fila.carregar(arquivo_fila)['itens']:
        if item['status'] == 'pendente' and datetime.fromisoformat(item['agendado_para']) < limite:
            fila.atualizar(item['id'], arquivo=arquivo_fila, status='vencido',
                           erro='vencido por indisponibilidade: reagende para publicar')
            marcados.append(item['id'])
    return marcados


def rodar(cliente, agora=None, arquivo_fila=None, arquivo_estado=None, lock=None, espera=None):
    """Uma passada do executor. Retorna um relatório (dict) com o que aconteceu."""
    agora = agora or config.agora_zurich()
    arquivo_fila = arquivo_fila or config.ARQUIVO_FILA
    arquivo_estado = arquivo_estado or config.ESTADO
    lock = lock or config.LOCK
    relatorio = {'agora': agora.isoformat(timespec='seconds'), 'pausado': False,
                 'reconciliados': [], 'vencidos': [], 'publicados': [], 'falhas': [], 'ocupado': False}
    try:
        _adquirir_lock(lock, agora)
    except Ocupado:
        relatorio['ocupado'] = True
        return relatorio
    try:
        if estado.carregar(arquivo_estado).get('pausado'):
            relatorio['pausado'] = True
            return relatorio
        relatorio['interrompidos'] = fila.recuperar_interrompidos(arquivo_fila)
        relatorio['reconciliados'] = reconciliar_incertos(cliente, arquivo_fila)
        relatorio['vencidos'] = marcar_vencidos(agora, arquivo_fila)
        kwargs = {} if espera is None else {'espera': espera}
        for item in fila.devidos(agora, arquivo=arquivo_fila):
            if item['status'] != 'pendente':
                continue
            status, detalhe = publicador.executar(item, cliente, agora, arquivo_fila, **kwargs)
            alvo = relatorio['publicados'] if status == 'publicado' else relatorio['falhas']
            alvo.append({'id': item['id'], 'status': status, 'detalhe': detalhe})
        return relatorio
    finally:
        _liberar_lock(lock)
