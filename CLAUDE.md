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

## Credenciais e segredos

- Chaves ficam em variáveis de ambiente (ex.: `GEMINI_API_KEY`) ou em arquivos ignorados pelo Git (`.env`, `*kaggle*`). Nunca escrever valores de chave em arquivos versionados, commits, relatórios ou mensagens.

## Git

- Branch de trabalho: `missao-003-recuperacao-criativa`. Não integrar à `main` sem pedido.
- A pasta `NEX/11-piloto-automatico/` é ignorada pelo Git (produção local). Peças finais ficam fora do histórico; o histórico registra código e documentos.
