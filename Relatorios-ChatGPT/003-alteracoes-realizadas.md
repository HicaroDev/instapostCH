# 003 — Alterações realizadas

Branch: `missao-003-recuperacao-criativa`. Commits, em ordem:

- `767eb52` — correções autorizadas, isolamento dos testes, manifesto, fixtures, famílias criativas e benchmark.
- `2ad34a2` — benchmark marcado como não executado quando o ativo I006 está ausente.
- `6f515c8` — seleção de referências por finalidade.

Diff contra a `main` (commit `46d277c`): 16 arquivos, 1368 inserções, 6 remoções.

## Alterações por arquivo

### Correções
- `app/agencia/conhecimento/skills_criativas.json`
  - `design_cinematografico.aplicabilidade_nex`: "aprovado como direção de cena" → "candidata a direção de cena. Sem aprovação visual registrada: REV-VIS-113233 não aprovou o conceito C."
  - `auditoria_visual.exemplos`: "reprovação do conceito B" → fato registrado em REV-VIS-113007 (reprovação da execução por palavra isolada no título e no conceito C). Essa afirmação tem registro em `Relatorios-ChatGPT/` e no histórico de revisão, mas não em `aprendizado.jsonl`. Vale confirmar com o Hícaro antes de tratá-la como fonte.
- `Relatorios-ChatGPT/002-dossie-visual-indice.md`: MOD-U1 agora consta como `GERADO (sem decisão registrada)`. A aprovação de 03/12 vale para G1 a G4 individualmente.

### Isolamento dos testes
- `tests/test_publicacao_gate.py`: `GateStory.setUp` e `GateVideo.setUp` redirecionam `LOG` para um diretório temporário. Nenhuma asserção foi alterada.

### Aprovações
- `app/pacotes/aprovacoes/LEIA-ME.md` e `.gitkeep`: estrutura vazia com o formato exigido pelo gate. Nenhum registro artificial.
- `.gitignore`: `app/pacotes/*` com exceção para `aprovacoes/`.

### Ativos e manifesto
- `ativos/manifest.json`: 34 entradas (I001 a I015, `art_raw.png` e `art.jpg`, e os 4 modelos G1 a G4). Cada uma com caminho, papel, bytes, SHA256 e dimensões. Sem as imagens.
- `ativos/verificar.py`: `--gerar` recria o manifesto; sem argumento, confere os ativos presentes e sai com código 1 se houver divergência ou ausência.

### Fixtures
- `tests/fixtures.py`: `base_sintetica()` gera um PNG de 864×1184, as mesmas dimensões do original, sem conteúdo da NEX.
- `tests/test_missao02.py`: a classe `Formatos` aponta `agencia.BASE_NEX` para a fixture em `setUp` e restaura em `tearDown`. As verificações de quadros, área segura e 288 quadros não mudaram.
- `tests/test_agencia.py`: a verificação de identidade continua a mesma. Só a mensagem de falha mudou, para dizer como restaurar o ativo.

### Cérebro criativo
- `app/agencia/conhecimento/familias_criativas.json`: oito famílias. Cada uma com princípios, aplicações, limitações, ferramentas, critérios de qualidade e exemplos. Os exemplos apontam para caminhos locais ou para arquivos do repositório, com a origem indicada.

### Benchmark
- `app/agencia/briefing_003.json`: briefing, três direções, referências por finalidade, textos e famílias criativas. Campo `origem_das_decisoes` explica como foram escritas.
- `app/agencia/benchmark_003.py`: renderiza as três peças em 1080×1350. Não altera o pipeline de produção. Mede contraste, área segura e sobreposição, e valida se as famílias citadas existem.
- `app/agencia/referencias.py`: seleção por finalidade. Devolve os candidatos registrados, com SHA256 do manifesto. Não escolhe sozinha.

### Testes novos
- `tests/test_missao03.py`: 7 testes.
  - `Benchmark003` (4 testes): tamanho, contraste ≥ 4,5, sem sobreposição, famílias válidas. Marcados como não executados quando o I006 está ausente.
  - `Briefing003` (3 testes): nenhuma direção depende de I001 para identidade; referências vêm do manifesto; finalidade desconhecida é recusada.

## Arquivos que não entraram no repositório
- As três peças PNG (em `NEX/`, ignorado pelo `.gitignore`).
- Os PDFs do dossiê (no scratchpad).
- Nenhum MP4 foi produzido nesta missão.
