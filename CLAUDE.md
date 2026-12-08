# InstaPost / NEX — instruções operacionais permanentes

Leia antes de qualquer tarefa nesta sessão:
1. `CHECKPOINT.md` (estado atual, decisões, saldo, próxima tarefa).
2. `app/agencia/conhecimento/metodologia-direcao-criativa.md` (regras de direção criativa).
3. `app/agencia/conhecimento/aprendizado_criativo_consolidado.md` (aprendizados e erros a não repetir).

## Regras de operação

- **Idioma:** responder sempre em português do Brasil, com acentuação correta.
- **Canal Telegram:** respostas ao Hícaro só chegam pela ferramenta `reply` com o `chat_id` da mensagem recebida. Texto solto no terminal não chega.
- **Nada é publicado sem aprovação explícita** do Hícaro, por chat.
- **Orçamento:** teto acumulado de US$ 5,00. Antes de cada geração, conferir `app/agencia/memoria/nex/custos_visuais.jsonl` (o adaptador `fornecedor_visual.py` já recusa gerações que estourem o teto). Pedir confirmação antes de usar modelo pago fora do padrão.
- **Modelo padrão:** `gemini-2.5-flash-image`. Não usar Nano Banana 2 (`gemini-3.1-flash-image-preview`) nem Pro (`gemini-3-pro-image-preview`) sem pedido explícito.
- **Biblioteca obrigatória:** antes de gerar, consultar `app/agencia/biblioteca.py` (`referencia(estilo)`) e usar imagem aprovada como referência. Registrar no conteúdo quando nenhum estilo serve.
- **Nex só quando agrega valor.** Diversificar direção, linguagem visual, tipografia, composição e formato.
- **Texto:** não pedir texto ao Gemini. Gerar a imagem sem texto e aplicar a tipografia por código (Pillow). Revisar cada peça visualmente antes de entregar.
- **Conteúdo com IA:** marcar como ilustrativo quando for imagem gerada. Não inventar fatos, números ou nomes.
- **Registro:** todo gasto vai para `custos_visuais.jsonl`; todo aprendizado criativo vai para `aprendizado_criativo.jsonl` e para a metodologia.

- **Escopo de imagens:** o Hícaro autorizou trabalhar com imagens somente dentro do `instaPost` (07/12/2026). Não mexer em imagens de outros projetos de `C:\DEV`.

## Skills do projeto

Instaladas em `.claude/skills/` (escopo deste projeto):
- `anti-ui-slop` — origem `github/awesome-copilot`, MIT. Usar ao revisar peças visuais e layouts, para evitar aparência genérica de IA.
- `content-strategy` — origem `coreyhaines31/marketingskills`. Usar ao planejar temas e calendário de conteúdo.
- `social-media-designer` — já existente no projeto.

Não instaladas, por decisão de segurança: `video-lens` (scripts, rede e envio de relatório a serviço de terceiros) e `grill-me` (arquivo oficial é só um atalho). Ao considerar nova skill, revisar o `SKILL.md` e os scripts antes de instalar.

## Aprovação de publicação (regras permanentes, registradas em 08/12/2026 por pedido do Hícaro)

- A aprovação explícita do usuário continua obrigatória. O hash é só identificação técnica, não autorização.
- A autorização pode ser individual ou por lote.
- Comandos naturais como "pode postar", "confirmo a publicação" ou "publique essa sequência" são autorizações explícitas, desde que o contexto identifique inequivocamente os arquivos.
- O sistema registra automaticamente o hash de cada arquivo aprovado (`app/agencia/publicacao/aprovacao.py`).
- O Hícaro não precisa informar hashes, nomes, numeração ou horários que o sistema consegue recuperar ou calcular.
- Qualquer alteração no conteúdo aprovado invalida a autorização daquele arquivo.
- A autorização de um lote não se estende a arquivos novos.
- Não pedir confirmações redundantes.
- A ordem de recebimento das mídias pelo Telegram é preservada (`app/agencia/publicacao/midias.py`).
- Horários relativos e intervalos ("em 15 minutos", "a cada 28 minutos") são interpretados automaticamente.
- Impedimentos técnicos são resolvidos autonomamente dentro das permissões concedidas.
- Nenhuma despesa adicional, contratação ou API paga foi autorizada.
- Testes não publicam conteúdo real (modo seco obrigatório nos testes).

## Operação de publicação (Missão 004, 08/12/2026)

- Entrada única: `app/agencia/publicacao/roteador.py` (`processar(msg)`). Mídia vai para o registro e o lote; texto vai para `comandos.py`.
- Fila persistente: `app/pacotes/publicacao/fila.json`. Executor: `executor.py` (lock, reconciliação de incertos, janela de atraso de 30 min). Fuso: Europe/Zurich.
- Modo padrão é simulado. Publicação real só com `PUBLICACAO_MODO=real`, e só após autorização final do Hícaro para o item.
- Fluxo antigo com data fixa (`app/scripts/publicar-story.py`) está desativado (`FLUXO_DESATIVADO`), preservado para auditoria. Tarefas do Windows antigas não são reativadas.
- Usuários autorizados: `app/pacotes/publicacao/usuarios.json`. Só eles aprovam, agendam ou pausam.
- Testes: `python -m unittest discover -s tests -p "test_*.py"` (97 testes, todos em modo simulado).

## Credenciais e segredos

- Chaves ficam em variáveis de ambiente (ex.: `GEMINI_API_KEY`) ou em arquivos ignorados pelo Git (`.env`, `*kaggle*`). Nunca escrever valores de chave em arquivos versionados, commits, relatórios ou mensagens.

## Git

- Branch de trabalho: `missao-003-recuperacao-criativa`. Não integrar à `main` sem pedido.
- A pasta `NEX/11-piloto-automatico/` é ignorada pelo Git (produção local). Peças finais ficam fora do histórico; o histórico registra código e documentos.
