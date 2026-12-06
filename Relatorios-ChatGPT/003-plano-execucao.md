# 003 — Plano de execução

Data: 2026-12-06. Branch: `missao-003-recuperacao-criativa` (não integrada à `main`, conforme a missão).

## Escopo recebido (Telegram 7161 e 7162)

Recuperação criativa e integração funcional, sem reconstruir o projeto do zero. Correções autorizadas, cérebro criativo, diretor criativo, fornecedores, audiovisual, benchmark NEX, auditoria, critérios de aceite e entrega.

## Estado por item

| # | Item da missão | Estado | Onde está |
|---|---|---|---|
| 2 | Corrigir afirmações sem evidência no conhecimento | Feito | `app/agencia/conhecimento/skills_criativas.json` |
| 2 | Corrigir classificação de MOD-U1 | Feito | `Relatorios-ChatGPT/002-dossie-visual-indice.md` (gerador: scratchpad) |
| 2 | Preservar o log original de publicação | Feito e verificado | hash `d1234d2a2f108e39` antes e depois de cada suíte |
| 2 | Registrar separadamente os eventos de teste e os de origem não confirmada | Feito como registro | `003-custos-e-pendencias.md` (seção 3) |
| 2 | Isolar os testes de publicação | Feito | `tests/test_publicacao_gate.py` (LOG temporário em GateStory e GateVideo) |
| 2 | Estrutura vazia de aprovações, sem registros artificiais | Feito | `app/pacotes/aprovacoes/LEIA-ME.md` e `.gitkeep` |
| 2 | Manifesto dos ativos com SHA256 | Feito | `ativos/manifest.json` (34 ativos) e `ativos/verificar.py` |
| 2 | Separar fixtures sintéticas dos ativos reais | Feito | `tests/fixtures.py`; testes de formato usam a fixture |
| 2 | Preservar as verificações dos 37 testes | Feito | nenhuma asserção removida (ver `003-resultados-testes.md`) |
| 3 | Cérebro criativo: oito famílias | Feito | `app/agencia/conhecimento/familias_criativas.json` |
| 3 | Separar conhecimento global e identidade do cliente | Feito | famílias são globais; identidade NEX fica em `briefing_003.json` |
| 3 | Não transformar referências em templates | Feito | famílias trazem princípios, não layouts fixos |
| 4 | Diretor criativo decidido por IA | **Parcial** | decisões escritas nesta sessão (`briefing_003.json`); `diretor_criativo` do código não foi alterado |
| 5 | Adaptadores de Gemini e Cloudflare, separando texto, visual e auditoria | **Não feito** | ver pendências |
| 5 | Seleção de referências por finalidade | Feito | `app/agencia/referencias.py` |
| 5 | Preservar a composição tipográfica por código | Feito | `benchmark_003.py` aplica todo o texto com Pillow |
| 5 | Não limitar a produção à I001 | Feito | direção A usa I006; B e C não usam personagem |
| 5 | Sem chamadas pagas | Feito | nenhuma chamada a fornecedor |
| 6 | Investigar Hyperframes R001 e R006 | **Parcial** | leitura dos projetos; nada renderizado nem instalado (`003-custos-e-pendencias.md`) |
| 7 | Benchmark NEX, três direções | Feito | `NEX/11-piloto-automatico/20261206-benchmark-003/` (local, fora do repositório) |
| 8 | Auditoria com matriz de 100 pontos | **Não feito** | a matriz não está no contexto desta sessão; ver pendências |
| 9 | Aprendizado persistente entre sessões | **Não feito** | não alterado |

## Decisões tomadas sem aprovação prévia (ponto de revisão)

- **Ollama não estava em execução.** Não houve modelo de texto local. As decisões criativas foram escritas nesta sessão e registradas como tal em `briefing_003.json`, com o campo `origem_das_decisoes`. Não se apresentam como saída de um modelo.
- **Referência da direção A:** `I006` (amanhecer). Escolhida pela folha de contato dos 15 originais, não pela proximidade com a I001.
- **Fonte:** Segoe UI e Consola (já instaladas). A fonte definitiva continua pendente.
- **Pasta `app/pacotes/aprovacoes`:** o `.gitignore` de `app/pacotes/` foi ajustado para permitir só essa pasta. Imagens e logs continuam fora do repositório.

## Ordem de execução

1. Correções autorizadas (skills, dossiê, isolamento, aprovações, manifesto, fixtures).
2. Cérebro criativo (famílias).
3. Benchmark (briefing, renderização, medição).
4. Referências por finalidade e testes novos.
5. Commit na branch, clone limpo, relatórios, envio.
