# 002 — Matriz de competências das skills

Data: 2026-12-06. Fonte dos campos descritivos: `app/agencia/conhecimento/skills_criativas.json`. Verificação de execução: código em `app/agencia/agencia.py`, `formatos.py` e `run_piloto.py`; testes em `tests/`; produções em `NEX/11-piloto-automatico/` e `app/pacotes/` (local).

## Critério de classificação

Uma função Python ou um teste **não** basta para "plenamente funcional". Foram usados quatro níveis:

- **Funcional** — código executado de ponta a ponta, produção real registrada e saída verificável.
- **Parcial** — existe código ou script, mas exige passo manual, não está ligado ao pipeline, ou só mede parte do que a skill descreve.
- **Instrução** — existe apenas como texto de conhecimento, sem execução própria.
- **Não implementada** — marcada como não permitida para a NEX ou sem qualquer código.

Resumo: **3 funcionais, 14 parciais, 4 instruções, 4 não implementadas** (total 25).

---

## Funcionais (3)

### swiss_design
- **Objetivo profissional:** composição editorial clara, com grade rigorosa e alinhamento à esquerda.
- **Conhecimento disponível:** princípios e critérios no JSON; tratamento `editorial_suico` em `agencia.py` (`TRATAMENTO_LAYOUT`, layout `swiss`).
- **Ferramentas:** Pillow; Bahnschrift (provisória); auditor local.
- **Capacidade real:** o layout é executado pelo `designer` e medido pelo `auditor` (contraste, área segura, sobreposição, órfão). Testes de validação cobrem a combinação tratamento e layout.
- **Dependências:** `app/pacotes/imagens/I001/art_raw.png` (personagem), paleta P4 (aprovada), tipografia provisória.
- **Exemplos produzidos:** `NEX/11-piloto-automatico/20261205-201818-d4ca16/post-final.png` (conceito A, escolhido pelo pipeline, sem aprovação humana registrada).
- **Lacunas:** a fonte não é definitiva. Não há aprovação visual humana registrada para este estilo.
- **Reaproveitamento:** alto. É o estilo base para carrosséis e stories.

### design_cinematografico
- **Objetivo profissional:** enquadramento de cena, faixas e título como legenda de cena.
- **Conhecimento disponível:** princípios no JSON; tratamento `cinematografico` (layout `centro`).
- **Ferramentas:** Pillow; auditor local.
- **Capacidade real:** executado e medido. Exemplos de conceito C com status PASS: execuções `20261205-201720-05deee` e `20261205-201818-d4ca16` (em ambas o escolhido foi outro conceito: B na 201720 e A na 201818).
- **Dependências:** mesmas do swiss_design.
- **Exemplos produzidos:** `NEX/11-piloto-automatico/20261205-113233-111c94/post-final.png`, que é o conceito C com falhas de espaçamento e CTA apertado (**não aprovado visualmente**, REV-VIS-113233).
- **Lacunas:** **o JSON afirma "aprovado como direção de cena", mas não há registro de aprovação.** O registro REV-VIS-113233 diz explicitamente que não é aprovação visual. A afirmação deve ser corrigida.
- **Reaproveitamento:** alto, depois de corrigir o espaçamento e o CTA.

### infograficos
- **Objetivo profissional:** explicar um processo com diagrama, nós e rótulos.
- **Conhecimento disponível:** princípios no JSON; tratamento `tecnologico_infografico` (layout `infografico`). Teste `Estilos.infografico_exige_diagrama`.
- **Ferramentas:** Pillow (desenho do diagrama); Consola nos rótulos.
- **Capacidade real:** o diagrama de três nós é desenhado e obrigatório pelo validador. Exemplo produzido: conceito B da execução `20261205-201818-d4ca16`.
- **Dependências:** Consola, paleta P4.
- **Exemplos produzidos:** `NEX/11-piloto-automatico/20261205-201818-d4ca16/conceitos/B-tentativa-1.png`.
- **Lacunas:** o conceito B **aguarda aprovação visual**. Não há evidência de aprovação. Há também uma afirmação sem fonte: `auditoria_visual` cita "reprovação do conceito B por emenda visual", mas nenhum registro de aprendizado contém esse fato.
- **Reaproveitamento:** alto, para conteúdo de processo.

---

## Parciais (14)

| Skill | O que existe | O que falta para ser funcional |
|---|---|---|
| direcao_de_arte | `validar_conceitos` checa diversidade de linguagem. As direções são escritas pela sessão. | A criação das direções é manual. Não há gerador automatizado. |
| teoria_das_cores | Contraste WCAG medido pelo auditor. P4 aplicada por código. | A escolha das cores é manual. P1 a P3 não aprovadas. |
| tipografia | Bahnschrift e Consola no layout. Auditor detecta órfão e linha solta. | Fonte definitiva não escolhida. Não há checagem de hierarquia tipográfica. |
| grids_composicao | Área segura de 64/120/150 px medida. Grade no layout infográfico. | Não é uma skill isolada. A grade não é configurável por peça. |
| design_editorial | Carrossel de cinco quadros com kicker numerado (`formatos.py`). Auditado. | Sem aprovação humana registrada. Sem diagramação de revista. |
| scrapbook | Protótipos gerados (`modelos/prototipos/story_scrapbook_*`). Script `gerar-scrapbook-piloto.mjs` (FLUX.2 klein com referência). | Fora do pipeline. Aguardando aprovação de variante e de estilo. |
| minimalismo | Tratamento `minimalista` (layout `lateral`) existe no código. | Sem teste específico. Sem produção registrada com esse tratamento. |
| design_3d | Personagem Nex já é 3D semirrealista. Referência enviada em `cloudflare-nex.mjs` e `gerar-stories.mjs`. | Depende de script manual. Não há validação automática de identidade do personagem. |
| storytelling | Estrutura de carrossel (capa, virada, fechamento) nos textos de `propostas_formatos.json`. | Os textos são escritos pela sessão. Não há validação narrativa automatizada. |
| copywriting | `copywriter` checa acento e promessa proibida (testes existentes). | A escrita dos textos é manual. Só valida regras de forma. |
| motion_design | Reel de 12 s com fades por cena (`formatos.reel`). | Animação simples. Sem movimento de câmera nem transições elaboradas. |
| producao_audiovisual | Cinco Reels MP4 de 12 s, 1080×1920, 24 fps, 288 quadros, H.264 (`NEX/11-piloto-automatico/*formatos-0*/formatos/reel.mp4`). | Sem áudio, sem música, sem legendas. Não integrado ao Hyperframes. |
| roteiro_reels | Roteiro em quatro cenas, em `propostas_formatos.json`, consumido por `formatos.reel`. | O roteiro é escrito pela sessão. Não há geração automatizada nem registro de textos por rodada. |
| auditoria_visual | Nível A (técnico) automatizado. Nível C (estratégico) por regras. | Nível B (visual) depende de inspeção manual pela sessão. Não há modelo multimodal integrado. |

---

## Instrução (4)

| Skill | Situação |
|---|---|
| gestalt | Princípios descritos. Nenhum código verifica agrupamento visual. |
| semiotica | Análise de signos descrita. Não há execução nem registro de análises. |
| mixed_media | Combinação de técnicas descrita. Não há materiais autorizados nem código. |
| fotografia | Descrita como condicional (só fotos autorizadas). Não há fotos autorizadas no projeto. |

---

## Não implementadas (4)

| Skill | Situação |
|---|---|
| brutalismo | Marcada como não permitida para a NEX nesta versão. Sem código. |
| liquid_glass | Marcada como não permitida nesta versão. Sem código. |
| bauhaus | Marcada como não permitida nesta versão (não testada com a P4). Sem código. |
| retrofuturismo | Candidata, não permitida nesta versão. Sem código. |

---

## Lacunas gerais observadas

1. **Duas afirmações sem evidência no JSON:** `design_cinematografico` ("aprovado como direção de cena") e `auditoria_visual` (reprovação do conceito B). Recomenda-se corrigir antes de usar o arquivo como fonte.
2. **Skills de texto dependem da sessão.** Quatro skills (direcao_de_arte, storytelling, copywriting, roteiro_reels) são executadas pela sessão, não pelo código.
3. **Nenhuma skill tem métrica de qualidade estética.** Os testes verificam regras (contraste, área, sobreposição), não qualidade.
4. **Não há registro de textos por rodada de Reels.** Impede auditar qual copy gerou cada vídeo.
