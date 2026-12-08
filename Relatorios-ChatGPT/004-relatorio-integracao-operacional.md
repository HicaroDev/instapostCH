# Relatório 004 — Integração operacional e autonomia

Data: 08/12/2026. Branch: `missao-003-recuperacao-criativa`.
Evidência de testes: `Relatorios-ChatGPT/evidencia-missao-004-testes.txt` (97 testes, OK).

## 1. Diagnóstico do HTTP 500 (Etapa 4)

Fonte: `app/pacotes/stories-publicados.log` (9 falhas do S16, de 30/11 a 01/12).

- Todas as falhas do S16 são `HTTP Error 500: Internal Server Error`, em 2 a 4 segundos após "Publicando S16...".
- Os stories S11 a S15 levaram 12 a 15 segundos do início ao "Publicado". Isso inclui upload, criação do container e polling.
- Portanto o erro ocorre cedo, antes do polling do container. Ocorre no upload (catbox) ou na criação do container (`POST /media`). O log não diz qual dos dois.
- O arquivo S16.png tem 2,1 MB, dentro da faixa dos demais stories. Não há diferença de tamanho que explique o erro.
- O S16 falha de forma determinística, o que sugere algo específico do conteúdo ou da chamada, e não instabilidade geral.
- **Não confirmado.** Para fechar o diagnóstico é preciso uma tentativa real, que não foi autorizada. Pendente.

Classificação adotada no código: 5xx e 429 são temporários (reenvio com espera, até 3 tentativas), 4xx são definitivos (não reenvia), e falha depois da criação do container é "incerto" (reconciliar antes de reenviar).

## 2. Alterações

Código (`app/agencia/publicacao/`):
- `base.py`: utilitários, escrita atômica de JSON.
- `config.py`: fuso Europe/Zurich, caminhos, usuários autorizados, janela de atraso (30 min), lock.
- `midias.py`: registro persistente com hash e ordem; sem duplicata por conteúdo.
- `ingestao.py`: recebe mídia do Telegram, agrupa em lote (álbum ou janela de 120 s), preserva ordem por `message_id`, ignora usuário não autorizado.
- `aprovacao.py`: aprovação por hash; alterar o arquivo invalida; lote não cobre arquivo novo.
- `comandos.py`: interpreta e executa poste, início relativo, intervalo, pausar, continuar, cancelar próxima, pendentes, publicados, alterar intervalo.
- `fila.py`: fila persistente, sem validade fixa, sem reagendamento duplicado.
- `executor.py`: lock com expiração, recuperação de interrompidos, reconciliação de incertos, marcação de vencidos.
- `publicador.py`: envio com retentativas controladas e estados pendente, enviando, publicado, falhou, incerto, bloqueado.
- `graph.py`: cliente real para Stories, Feed e Reels. Só com `PUBLICACAO_MODO=real`.
- `roteador.py`: ponto único de entrada para cada mensagem do Telegram.
- `cli.py`: `executar` e `estado`.

Outros:
- `app/scripts/publicar-story.py`: fluxo antigo desativado (`FLUXO_DESATIVADO`), preservado para auditoria.
- `app/pacotes/publicacao/usuarios.json`: lista de usuários autorizados.
- `CLAUDE.md`: regras de aprovação (12 regras) e seção de operação.
- `tests/test_publicacao_fluxo.py` (14 testes) e `tests/test_missao_004.py` (30 testes).

## 3. Testes (todos em modo simulado)

- Fluxo completo: 8 mídias (7 fotos e 1 vídeo) recebidas fora de ordem de `message_id`, depois "poste essa sequência", "comece daqui a 15 minutos" e "publique a cada 28 minutos". Resultado: 8 agendados em 06:15 a 09:31, publicados na ordem da fila, um por passada.
- Recebimento: usuário não autorizado não registra mídia nem comanda; mesma mídia não duplica; lote por álbum e por janela de tempo.
- Aprovação: alterar arquivo após aprovação bloqueia; lote não cobre arquivo novo.
- Comandos: pausar, continuar, cancelar próxima, pendentes, publicados, alterar intervalo (reajusta mantendo ordem), comando desconhecido, sem duplicar agendamento.
- Executor: sem duplicata em repetição, lock simultâneo bloqueia, lock abandonado expira, atrasado além de 30 min vira "vencido", atrasado dentro da janela publica.
- Falhas: 5xx antes do container reenvia; 5xx persistente vira falha sem publicar; 4xx não reenvia.
- Recuperação: reinício no meio do envio com publicação já existente na conta vira "publicado (reconciliado)" sem reenvio; sem publicação na conta, volta a pendente; estado persiste entre processos.
- Segurança: fluxo antigo desativado; fuso Zurich.

Bug encontrado pelos testes e corrigido: o executor não recuperava itens interrompidos antes de reconciliar. Corrigido em `executor.rodar`. Também `estado.py` lia o caminho padrão no momento da importação, o que vazaria para o arquivo real em teste. Corrigido.

Bug existente encontrado na suíte completa: `test_publicacao_gate` esperava código 2 para bloqueio. O fluxo antigo retornava 3. Alinhado para 2.

## 4. Funcionalidades operacionais

Integradas em código e testadas em modo simulado:
- Registro de mídias por mensagem do Telegram, com ordem e lote.
- Interpretação de comandos naturais em português.
- Aprovação por hash, com regras do CLAUDE.md.
- Fila persistente com executor, lock e recuperação.
- Reconciliação de envios incertos.

## 5. Impedimentos restantes

1. **Recebimento automático do Telegram:** o plugin entrega mensagens dentro da sessão do Claude Code. Não há processo em segundo plano escutando o bot. Hoje, cada mensagem é encaminhada manualmente a `roteador.processar`. Para ser totalmente automático, precisa de um processo próprio com token de bot, o que conflitaria com o plugin.
2. **Causa do HTTP 500:** não confirmada. Exige uma tentativa real, não autorizada nesta missão.
3. **Cliente real da Meta (Feed e Reels):** implementado, mas não testado contra a API. A hospedagem usa catbox, que também precisa ser validada.
4. **Agendador:** nenhuma tarefa do Windows foi reativada. O executor roda sob demanda (`cli.py executar`). Agendar exige sua decisão.
5. **Publicação real:** nenhuma. Preparada apenas para autorização final.

## 6. Próxima publicação real (para autorização)

Quando você autorizar, eu publico uma única peça de teste controlado pelo caminho real, após a aprovação por hash. Escolha a peça e autorize com "autorizo publicação real".
