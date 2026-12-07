# CHECKPOINT — InstaPost / NEX

Data do checkpoint: 07/12/2026 (segunda-feira).
Branch: `missao-003-recuperacao-criativa` (sincronizada com `origin`).

## 1. Estado atual do projeto

- Campanha NEX de 07 a 13/12/2026, em produção local. Nada publicado.
- Segunda 07/12: Story 01 (avaliação 82), Story 02 v2 (anterior 61, reformulado), Story 03 v2 (anterior 78, BIM com texto do Hícaro), Story 04 reservado para registro real. Reel 01 v1 (15 s, narração pt-BR) para revisão.
- Terça 08/12: T1 a T4 produzidos antes do dia. T3 usa robô gerado pelo Gemini, não o I006 original.
- Quarta 09/12: Q1 a Q4 reprovadas (35/40/45/52). Refeita com W1 a W4 (composição sobre fotos Gemini), mas o Hícaro ainda não aprovou.
- Quinta 10/12 e sexta 11/12: cronograma em `NEX/11-piloto-automatico/operacao/plano-quinta-sexta-v4.md`. Peças geradas, com substituições pendentes de decisão.
- Sábado 12/12 e domingo 13/12: não produzidos.
- Revisão de diversidade da semana 07/12: R1 a R6 corrigidas e enviadas ao Hícaro (Telegram 7246 a 7253). Aguardam aprovação.
  - Pendências visuais: resíduo escuro no canto inferior esquerdo da R2 (marca da referência) e área levemente escura na base da R5.

## 2. Últimas decisões aprovadas pelo Hícaro

- Modelo padrão: `gemini-2.5-flash-image`. Não usar Nano Banana 2 nem Pro por padrão (Telegram 7243).
- Teto de US$ 5,00 acumulado. Autonomia para testar e comparar, com confirmação de custos antes de usar (7212).
- Não publicar sem aprovação explícita por chat.
- Nex só quando agregar valor. Diversificar direção criativa e linguagem visual (7202, 7208, 7245).
- Q1 de quinta rejeitada; demais peças da quinta aceitas como direção criativa (7229).
- Entrega com horário, objetivo, interativo e estilo musical, sem títulos específicos de música sem confirmação.
- Jarvis NEX: aguardar o endereço correto. Não criar plataforma paralela.

## 3. Objetivos da agência

- Produzir conteúdo profissional de engenharia e arquitetura para Instagram (Stories e um Reel semanal), com qualidade acima de quantidade.
- Diversificar direção artística, tipografia, composição, fotografia, narrativa e formatos.
- Usar a biblioteca aprovada como fonte obrigatória de referência.
- Respeitar orçamento e registrar o aprendizado de forma permanente.

## 4. Tarefas concluídas

- Biblioteca criativa `app/agencia/biblioteca.py` e metodologia permanente (commit 866b64f).
- Adaptador de visual com teto e reserva por modelo (commits 0021c88, b69012d).
- Campanha de segunda, terça, quarta v2 e quinta/sexta v4 (commits cff0ea0 a 971fc48; quinta/sexta sem commit, pois ficam em pasta ignorada).
- Revisão de diversidade R1 a R6 (script `app/agencia/composicao_revisao_0712.py`, ainda sem commit antes deste checkpoint).
- Tarefas Windows `InstaPost_Story_1` a `_8` desativadas, estado anterior Ready. Backup do XML em `NEX/11-piloto-automatico/operacao/tarefas-agendadas-backup`.

## 5. Tarefas pendentes

1. Aguardar a avaliação do Hícaro sobre R1 a R6 e decidir o que substitui o quê.
2. Resolver os resíduos visuais da R2 e da R5, se aprovadas.
3. Definir a situação de Q2, Q3, S1, S2, S4, W1 e W3 (preservar) e de Q4, S3, Q1-v2, T3, F1 e C2 (substituir), conforme avaliação visual.
4. Produzir sábado e domingo, sem depender do Nex, com modelos de `modelos/` e padrões de `modelos/padroes/`.
5. Resolução: as bases do Gemini saem em 768×1376. Avaliar ampliação antes de publicar.
6. Jarvis NEX: obter o endereço correto do Hícaro.
7. Token Cloudflare (FLUX.2 klein) expirado: pedir renovação ao Hícaro, se for usar.

## 6. Problemas identificados e soluções

- **Biblioteca não usada:** scripts apontavam para gerações próprias. Solução: `biblioteca.py` com `referencia(estilo)` e regra de consulta obrigatória.
- **Gemini 2.5 errava texto na imagem** (ex.: "corisões", "tabbém", "executtar") e inseria rótulos da referência ("R05-A"). Solução: gerar sem texto e aplicar tipografia por código.
- **Erro de ordem no `gerar_gemini`:** variável `reserva` usada antes de definição. Corrigido.
- **Testes do adaptador** dependiam de valores antigos de teto e reserva. Ajustados para as constantes atuais.
- **Discrepância de gasto:** o ledger real prevaleceu sobre cálculo mental.
- **Subagente de preços:** linhas da tabela não foram lidas verbatim e o resultado foi apresentado como não verificado.
- **Gemini 2.5 será descontinuado em 15/03/2027.** Monitorar antes do próximo ciclo.

## 7. Aprendizados criativos e erros a não repetir

Detalhes completos em `app/agencia/conhecimento/metodologia-direcao-criativa.md` e `aprendizado_criativo_consolidado.md`. Resumo:

- Não confundir cor, fonte e posição com criatividade. Trocar só isso não diversifica.
- Não usar gerações próprias como referência; usar `biblioteca.py`.
- Não pedir texto ao Gemini para ser publicado.
- Não usar Nex como personagem por padrão. Usar só quando agregar.
- Fotografia bonita não é design profissional. Revisar cada peça com olhar crítico antes de entregar.
- Não apresentar imagem de IA como registro real. Marcar como ilustrativa.
- Não inventar fatos, números ou nomes.
- Não enviar relatórios extensos. Respostas curtas e objetivas.

## 8. Localização de referências, skills, personas e memórias

- Biblioteca aprovada: `app/agencia/biblioteca.py`.
- Referências aprovadas: `modelos/` (inclui `modelos/padroes/`) e `NEX/01-modelos-artes/` (G1 a G4, `nex-origem.md`, `paletas.md`).
- Conhecimento: `app/agencia/conhecimento/` (`metodologia-direcao-criativa.md`, `aprendizado_criativo_consolidado.md`, `personas.json`, `skills_criativas.json`, `familias_criativas.json`, `matriz_qualidade.json`, `niveis.json`, `profissional_global.json`).
- Memórias de produção: `app/agencia/memoria/` (`fornecedor.json`, `nex/custos_visuais.jsonl`, `nex/aprendizado_criativo.jsonl`).
- Peças da campanha: `NEX/11-piloto-automatico/` (ignorada pelo Git).
- Memória de sessão do Claude Code: `C:\Users\Ione\.claude\projects\C--DEV\memory\`.

## 9. APIs, modelos e custos

| Recurso | Uso | Custo por imagem |
|---|---|---|
| `gemini-2.5-flash-image` | **Padrão** | US$ 0,039 |
| `gemini-3.1-flash-image-preview` (Nano Banana 2) | Reserva, não usar por padrão | US$ 0,151 |
| `gemini-3-pro-image-preview` (Nano Banana Pro) | Reserva, não usar por padrão | US$ 0,24 |
| Cloudflare FLUX.2 klein 4B | Token expirado, sem uso | — |

Chave do Gemini em variável de ambiente `GEMINI_API_KEY`. Valores não são registrados neste arquivo.

## 10. Orçamento

- Autorizado: US$ 5,00 (acumulado).
- Consumido: US$ 4,969 (47 registros contabilizados em `custos_visuais.jsonl`, conferidos em 07/12).
- Saldo: US$ 0,031. Abaixo do custo de uma geração no 2.5 (US$ 0,039). **Sem geração possível neste ciclo** sem nova autorização.

## 11. Último commit e branch

- Branch: `missao-003-recuperacao-criativa`.
- Último commit antes deste checkpoint: `866b64f`.
- O commit do checkpoint é o último da branch após esta operação (hash informado na resposta).

## 12. Próxima tarefa prioritária

Aguardar a aprovação ou os ajustes do Hícaro sobre R1 a R6 (Telegram 7246 a 7253). Em seguida: decidir substituições da semana, corrigir resíduos da R2 e da R5 e produzir sábado e domingo, sem gastar créditos antes de definir quais peças são substituíveis.

## 13. Como retomar em uma nova sessão

1. Ler este arquivo e `CLAUDE.md`.
2. Conferir `git status` e o último commit.
3. Conferir o saldo em `app/agencia/memoria/nex/custos_visuais.jsonl` antes de qualquer geração.
4. Não publicar nada sem aprovação explícita do Hícaro.
