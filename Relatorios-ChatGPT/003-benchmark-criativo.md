# 003 — Benchmark criativo (cliente NEX)

Briefing: *"Como a inteligência artificial pode liberar tempo para o trabalho que exige julgamento humano?"*

Arquivos locais (fora do repositório, pasta gerada): `NEX/11-piloto-automatico/20261206-benchmark-003/benchmark-A.png`, `benchmark-B.png`, `benchmark-C.png` e `medicao.json`. Os três PNG foram enviados ao Hícaro pelo Telegram para avaliação independente.

## Origem das decisões criativas

As decisões foram escritas nesta sessão do Claude Code. O Ollama local não estava em execução e nenhum fornecedor de texto ou imagem foi chamado. Por isso, não há registro de geração por modelo. Isso está declarado em `briefing_003.json`.

## As três direções

### A. Cinematográfica
- **Conceito:** amanhecer. A personagem pequena diante de uma cidade que começa o dia.
- **Referência:** `I006` (identidade, ambiente e iluminação). Não usa I001.
- **Texto:** "A máquina cuida do repetitivo. Você decide o que importa." / apoio e CTA.
- **Tratamento:** faixas de cena (70 px) e sombra alta para o título.
- **Famílias do cérebro criativo:** fotografia cinematográfica; storytelling audiovisual.
- **Medição:** contraste mínimo 5,26; 0 sobreposições; 0 caixas fora da área segura.

### B. Editorial educativa
- **Conceito:** processo em três etapas (triar, rascunhar, julgar), com a decisão final destacada.
- **Referência:** nenhuma imagem. Paleta P4 e tipografia de grade.
- **Texto:** kicker "PROCESSO · 3 ETAPAS", título "A IA acelera a etapa. O critério continua seu." e três passos.
- **Famílias:** design editorial; infografia tecnológica.
- **Medição:** contraste mínimo 7,18; 0 sobreposições; 0 caixas fora da área segura.

### C. Conceitual
- **Conceito:** régua de 24 blocos de tempo. Sete estão acesos (o que pede julgamento); os demais são tarefas absorvidas pela IA.
- **Referência:** nenhuma imagem.
- **Texto:** "Tempo liberado é espaço para pensar." e CTA.
- **Famílias:** nenhuma das oito cobre metáfora abstrata. Lacuna registrada.
- **Medição:** contraste mínimo 5,03; 0 sobreposições; 0 caixas fora da área segura.

## Atende aos critérios de distinção
- Três direções diferentes em suporte: fotografia com personagem (A), tipografia sem imagem (B), gráfico abstrato (C).
- Nenhuma é variação de cor, posição ou frase de uma mesma peça.

## Limitação que a avaliação precisa considerar
- **C se parece com um gráfico de barras.** A metáfora está na lógica (acesos versus apagados), mas a leitura imediata é de dado. Se a avaliação achar isso, a direção C fica como a mais fraca das três.

## Seleção técnica para adaptação

**Recomendação técnica: B** para carrossel e Story.
- Estrutura nativa: três passos viram três quadros, mais capa e fechamento.
- Não depende de imagem. Não há risco de variação de personagem.
- Contraste mais alto (7,18) e texto curto.

**Reel: A tem o melhor potencial, mas precisa de trabalho antes.** O original I006 tem 864×1184 (proporção 0,73). Um Reel 9:16 (1080×1920) exige recorte ou extensão do fundo, o que ainda não foi feito.

**Ressalva:** a escolha é técnica. Quanto à qualidade visual, A é a mais forte e a que mais se aproxima do tom de novembro. A decisão final é humana.

## O que não foi feito
- **Matriz de 100 pontos.** A matriz proposta pelo ChatGPT não está no contexto desta sessão. Não criei uma matriz própria para não apresentar um número que pareça oficial. A pontuação fica pendente até a matriz ser enviada.
- **Custo e tempo por peça.** Custo zero em chamadas pagas. O tempo de geração não foi cronometrado.
- **Intervenções humanas.** Esta sessão escreveu o briefing e revisou as peças visualmente. Não houve aprovação humana registrada.

## Ferramentas usadas
Python 3.13, Pillow, fontes do Windows (Segoe UI, Consola), ativos locais I006 e os originais da NEX, paleta P4 (`NEX/04-paletas/`), `familias_criativas.json`.
