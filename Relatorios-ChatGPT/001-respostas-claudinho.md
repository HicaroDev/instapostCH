# AUDITORIA 001 — Respostas do Claudinho

Data da verificação: 2026-12-06. Método: leitura de arquivos, `git ls-files`, `grep` e execução da suíte de testes, tanto no diretório local quanto em um clone limpo do GitHub. Nenhuma funcionalidade foi implementada, nenhuma chamada de API foi feita, nenhuma publicação foi feita e nenhum arquivo do projeto foi alterado. Os únicos arquivos criados são os desta pasta.

Convenções: "rastreado" significa que o arquivo está no repositório GitHub (`HicaroDev/instapostCH`, branch `main`). "Local" significa que o arquivo existe na máquina, mas foi excluído do repositório pelo `.gitignore`. Arquivos de credenciais não foram abertos; apenas os nomes foram listados.

---

## 1. Inventário da pasta `modelos/`

Há duas pastas com nomes parecidos: `modelos/` (raiz do projeto) e `NEX/01-modelos-artes/` (os modelos aprovados). Os dois estão descritos abaixo.

### 1.1 `modelos/` (raiz): 20 arquivos

**Referências visuais (PNG, 16 arquivos):** bom dia 02; Bom dia 03; Bomdia modelo01; Elegante de ouro; esse de hora da pausa seria legal; modelo 01; modelo 02; modelo 03; modelo 04; modelo 05; modelo de esporte e tragetos; modelo ousadia; post_dicas e sugestoes; scrapbook arquivos o multi imagens; Scrapbook momentos; Scrapbook Viagem.

**Documentos (MD, 3 arquivos):** `analise .md` (não li o conteúdo nesta auditoria), `analise-referencias.md` (análise das 16 referências, com estilo, elementos, uso sugerido e observações), `BRIEFING-ferramentas-pagas.md`.

**Arquivo de credenciais (1):** `kaggle.env`. Não foi aberto. Está fora do repositório pela regra `*kaggle*` do `.gitignore`, o que confirmei com `git ls-files`.

### 1.2 `modelos/padroes/`: 6 arquivos
- `nex-aprovados-I001-I015.png`: folha de contato das 15 imagens NEX aprovadas (rastreado).
- `nex-origem.md`: origem da paleta P4 (rastreado).
- `paletas.md`: paletas P1 a P4 (rastreado).
- `paletas.png` e `paletas-p5-p6.png`: imagens das paletas (rastreado).
- `scrapbook.md`: padrão do scrapbook, com status "protótipos gerados, aguardando aprovação".

### 1.3 `modelos/prototipos/`: 44 PNG
- `story_ref01` a `story_ref13`, variantes A e B (26 arquivos), com o nome `_v1` ou `_v1_texto`.
- `story_scrapbook_ref14`, `ref15` e `ref16`, variantes A e B, nas versões `v2` e `v3_texto` (18 arquivos).

### 1.4 Formatos
- **Feeds, catálogos e apresentações:** não há arquivos desses formatos em `modelos/`.
- **Stories:** os 26 arquivos `story_ref*` e os 18 do scrapbook, em `prototipos/`.
- **Carrosséis e Reels:** não estão em `modelos/`. Estão em `NEX/11-piloto-automatico/20261205-formatos-01/formatos/` (carrossel-01 a 05, story.png e reel.mp4). Essa pasta é local e não está no repositório.

### 1.5 Relação com o repositório
- Os 63 PNG de `modelos/` estão rastreados.
- Os 6 arquivos não PNG (MD) de `modelos/` também estão rastreados.

---

## 2. Aprovações, rejeições e correções do Hícaro

Ressalva importante: as mensagens originais do Telegram não estão no repositório. Os registros abaixo vêm de notas em arquivos do projeto, que citam a origem.

### 2.1 Aprovações registradas

| Data | Decisão | Evidência | Arquivo |
|---|---|---|---|
| 02/12 | Versão inicial dos modelos G1 a G4, variante A | Histórico | `NEX/01-modelos-artes/HISTORICO-MODELOS.md` (rastreado) |
| 03/12 | Os modelos G1 a G4 foram aprovados ("Aprovado", via Telegram) | Nota de status | `NEX/01-modelos-artes/README.md` (rastreado) |
| 03/12 | Paleta P4 aprovada ("Isso", via Telegram) | Nota de status | `NEX/04-paletas/paletas.md`, linhas 28 a 30 (rastreado) |
| 03/12 | Paleta P4 registrada como aprovada no índice de conhecimento | Item `marca.paleta_p4` | `app/agencia/conhecimento.py` (rastreado) |
| 04/12 | Versão 2: os quatro modelos aprovados numa só imagem | Histórico | `NEX/01-modelos-artes/MODELOS-UNICA-IMAGEM-2026-12-04.png` (rastreado) |
| 03/12 | Regra "sem texto gerado pela IA" (resposta do Hícaro no Telegram) | Item `marca.texto_por_codigo` | `app/agencia/conhecimento.py` (rastreado) |
| Antes | 15 imagens NEX aprovadas (I001 a I015) | Folha de contato | `modelos/padroes/nex-aprovados-I001-I015.png` (rastreado). Os originais estão em `app/pacotes/imagens/` (local) |

### 2.2 Rejeições e correções registradas
- **REV-VIS-113007** (05/12): "REPROVADO VISUALMENTE", apesar de o status ser `AGUARDANDO_APROVACAO_HUMANA`. Motivo: palavra "é" isolada na linha do título do conceito A; "boa" isolada no conceito C. Ação: regra R-G-006 criada. Run: `20261205-113007-1cf959`. Registro em `app/agencia/memoria/nex/aprendizado.jsonl` (rastreado). O PNG da execução é local.
- **REV-VIS-113233** (05/12): conceito C com subtítulo e CTA apertados, e "você." isolado. Ação: folga mínima entre blocos de texto passou a 22 px. O registro diz explicitamente que "não é aprovação visual". Run: `20261205-113233-111c94`.
- **Regras aprendidas:** `app/agencia/memoria/nex/regras.json` (rastreado) registra regras com origem em "autocorreção do auditor" e em revisão visual humana (ex.: origem "Revisão visual do PNG 20261205-113007-1cf959 (REV-VIS-113007)"). Algumas têm status "aprovado_pelo_fluxo_nao_validado_pelo_humano".

### 2.3 Pendências (sem decisão)
- **Scrapbook** (refs 14, 15 e 16): protótipos gerados, aguardando aprovação de variante e de estilo (`modelos/padroes/scrapbook.md`).
- **Paletas P1 a P3:** "proposta, aguardando aprovação" (`NEX/04-paletas/paletas.md`, linha 11).
- **Tipografia:** provisória (Bahnschrift e Segoe UI). Não aprovada.
- **Marca "Oamoka" no peito do personagem:** decisão pendente (`conhecimento.py`, item `marca.marca_no_personagem`, status "não validado").
- **Conceito B** e run `20261205-201818-d4ca16`: aguardando aprovação visual.

### 2.4 O que não encontrei
Não há registro no repositório de rejeições além das duas listadas. Isso não prova que não houve outras, apenas que não estão registradas aqui.

---

## 3. Por que o sistema usa uma imagem fixa do Nex e composições predefinidas

**Evidência no código:** `app/agencia/agencia.py`, linha 30:
`BASE_NEX = RAIZ / 'app' / 'pacotes' / 'imagens' / 'I001' / 'art_raw.png'`.
Essa constante é usada nas linhas 48, 68 e 572. Toda composição parte dessa única imagem.

**Os modelos G1 a G4 não são lidos por nenhum código.** Eles aparecem apenas em `conhecimento.py`, como itens de índice, e em notas de planejamento (`NEX/09-planejamento/`). Não há função que escolha entre G1, G2, G3 ou G4, nem que gere cena nova a partir deles.

**Composições predefinidas:** `TRATAMENTO_LAYOUT` em `agencia.py` define cinco tratamentos: minimalista, cinematográfico, tipográfico, suíço e infográfico.

**Por que isso acontece:** o pipeline foi construído sobre a imagem I001 aprovada, a paleta P4 e layouts programáticos. Ele não tem mecanismo para selecionar um dos quatro modelos nem para gerar variação de cena.

**Ressalva:** não encontrei nenhum documento que decida limitar a produção a uma única imagem. Portanto, trata-se de uma lacuna de implementação, não de uma decisão registrada. Quem deve confirmar essa interpretação é o Hícaro.

---

## 4. Integração efetiva de Gemini e Cloudflare ao fluxo da agência

**Resposta curta:** nenhum dos dois está integrado ao fluxo da agência. Os dois são scripts manuais, separados do pipeline.

### 4.1 Evidências
- **Pipeline da agência** (`app/agencia/run_piloto.py`, `formatos.py`, `agencia.py`): não importa nem chama nenhum script de geração. Uma busca por `gemini`, `cloudflare` ou `generativelanguage` em `app/agencia/` não retornou chamadas de API.
- **Interface de fornecedores** (`app/agencia/fornecedores.py`): define apenas três fornecedores. Sessão atual, Ollama (desligado) e API paga (bloqueada). Gemini e Cloudflare não estão entre eles.

### 4.2 Gemini
- **Modelo:** `gemini-3-pro-image`, em `app/scripts/gerar-stories.mjs` (linha 9) e `app/assets/nex/generate-nex.mjs`.
- **Endpoint:** `generativelanguage.googleapis.com/v1beta/models/.../generateContent`. A API é a Gemini Developer API. Não há referência a Vertex AI.
- **Configuração:** `aspectRatio` 9:16, `imageSize` 1K, `responseModalities` TEXT e IMAGE.
- **Referência visual:** enviada como `inlineData` (base64), em `gerar-stories.mjs`.
- **Último uso registrado:** lote de 24/11 (`app/pacotes/stories-2026-11-24/resumo.json`, local): 29 OK e 6 falhas com erro 402.
- **Status atual:** bloqueado. A mensagem do erro é "prepayment credits are depleted", ou seja, crédito pré-pago esgotado.
- **Custo por imagem:** não registrado.

### 4.3 Cloudflare (Workers AI)
- **`cloudflare-imagem.mjs`** e **`gerar-fotos-piloto.mjs`** e **`gerar-fotos-modelos.mjs`:** modelo `flux-1-schnell`, sem imagem de referência.
- **`cloudflare-nex.mjs`** e **`gerar-scrapbook-piloto.mjs`:** modelo `flux-2-klein-4b`, com `input_image_N` (referência).
- **Último lote registrado:** `app/pacotes/stories-2026-11-24-cloudflare/resumo.json` (local): 37 OK, 0 falhas.
- **Cota e saldo:** não verificados. Não consultei a conta, por regra.

### 4.4 Demonstração
Não executei chamadas. Não é possível demonstrar o funcionamento atual sem gastar crédito, e a regra desta auditoria proíbe isso. A demonstração disponível é o código e os registros de execução citados acima.

---

## 5. Análise, interpretação e aplicação das referências

**Análise:** `modelos/analise-referencias.md` avalia as 16 referências. Para cada uma, registra estilo, elementos principais, uso sugerido e observação. Por exemplo, a referência 13 ("post dicas") é indicada como base para carrossel de dicas, e a referência 12 é marcada para evitar reutilização de foto de pessoa pública.

**Mapeamento para os modelos aprovados:** `NEX/01-modelos-artes/HISTORICO-MODELOS.md` associa cada modelo a uma inspiração:
- G1 (bom dia) ← ref 01
- G2 (hora da pausa) ← ref 05
- G3 (fim de tarde) ← ref 09
- G4 (dicas) ← ref 13

**Transformação em conhecimento permanente:** `app/agencia/conhecimento.py` inclui:
- Os modelos G1 a G4 como fontes (`modelos.g1_g4`, status aprovado).
- A regra `regra.nao_copiar_referencia`: "Referências são inspiração. Não reproduzir o layout literalmente" (aprovado).
- Os arquivos de referência e os modelos são indexados por hash em `app/agencia/memoria/nex/conhecimento.json`, com regeneração automática quando algum arquivo muda.

**Aplicação às produções:**
- **Scrapbook:** protótipos gerados a partir das refs 14, 15 e 16 (`modelos/prototipos/`), ainda sem aprovação.
- **Stories `story_ref01` a `13`:** protótipos gerados, variantes A e B. Não encontrei o script que os gerou. Por isso, não afirmo a origem.
- **Planejamento:** `NEX/09-planejamento/rascunho-2026-12-05-a-12.md` diz "usar só modelos aprovados (G1 a G4)". Isso é um plano, não um fluxo automatizado.
- **Pipeline da agência:** não usa as referências nem os modelos G1 a G4 (ver seção 3).

**Conclusão:** a análise e o conhecimento estão feitos. A aplicação automatizada às produções não existe hoje.

---

## 6. Personas e skills

Fonte: `app/agencia/conhecimento/personas.json` (8 personas) e `app/agencia/conhecimento/skills_criativas.json` (25 skills).

Critério: "Totalmente funcional" exige código e teste. "Parcialmente" exige código sem teste específico, ou execução manual. "Apenas instrução" exige apenas texto.

### 6.1 Personas

| Persona | Classificação | Evidência |
|---|---|---|
| estrategista | Totalmente funcional | `agencia.py::estrategista` (usada por `run_piloto.py`) |
| diretor_criativo | Totalmente funcional | `agencia.py::diretor_criativo`; teste `Diretor.test_nao_repete_texto_do_historico` |
| designer | Totalmente funcional | `agencia.py::designer`; testes de planejamento e de linha solta |
| auditor | Totalmente funcional | `agencia.py::auditor`; testes de contraste e de sobreposição |
| aprendiz | Totalmente funcional | `agencia.py::aprendiz`; grava em `aprendizado.jsonl` |
| produtor_multiformat | Totalmente funcional | `formatos.py`; testes `Formatos.carrossel` e `Formatos.reel` (passam localmente, falham no clone limpo) |
| copywriter | Parcialmente funcional | `agencia.py::copywriter` checa regras (promessa, acento). Os textos são escritos pela sessão |
| roteirista | Parcialmente funcional | Os roteiros de formatos são escritos pela sessão, em `propostas_formatos.json` |

### 6.2 Skills (25)

**Totalmente funcionais (3):**
- `swiss_design`: tratamento `editorial_suico` e layout `swiss`, com testes de validação.
- `design_cinematografico`: tratamento `cinematografico`.
- `infograficos`: tratamento `tecnologico_infografico`, com teste `Estilos.infografico_exige_diagrama`.

**Parcialmente funcionais (3):**
- `minimalismo`: tratamento `minimalista` existe, sem teste específico.
- `tipografia`: tratamento `tipografico` existe, sem teste específico.
- `grids_composicao`: a grade aparece no layout infográfico, mas não é uma skill isolada.

**Apenas instrução ou documentação (16):** teoria_das_cores, direcao_de_arte, gestalt, semiotica, design_editorial, storytelling, copywriting, motion_design, producao_audiovisual, roteiro_reels, auditoria_visual, scrapbook, fotografia, mixed_media, design_3d, retrofuturismo.

**Não implementadas (3):** brutalismo, liquid_glass e bauhaus. Estão marcadas como não permitidas para a NEX.

Observação: a classificação das skills vem do conteúdo dos arquivos e da correspondência com `TRATAMENTO_LAYOUT`. Não auditei cada skill linha a linha.

---

## 7. Inventário de artes aprovadas, rejeitadas e audiovisuais

| Categoria | Item | Localização | No repositório? |
|---|---|---|---|
| Aprovada | Modelos G1, G2, G3 e G4 | `NEX/01-modelos-artes/MODELO-G1-R01-A-bom-dia.png`, `MODELO-G2-R05-A-hora-da-pausa.png`, `MODELO-G3-R09-A-fim-de-tarde.png`, `MODELO-G4-R13-A-dicas.png` | Sim |
| Aprovada | Imagem única com os quatro modelos (04/12) | `NEX/01-modelos-artes/MODELOS-UNICA-IMAGEM-2026-12-04.png` | Sim |
| Aprovada | 15 imagens NEX (I001 a I015) | Folha de contato: `modelos/padroes/nex-aprovados-I001-I015.png`. Originais: `app/pacotes/imagens/` | Folha: sim. Originais: não |
| Aprovada | Paleta P4 | `NEX/04-paletas/paletas.md` | Sim |
| Em revisão (sem decisão) | 12 artes ART-G1 a G4 (x3 variantes) | `NEX/05-artes-em-revisao/` | Sim |
| Em revisão (sem decisão) | Scrapbook, 18 protótipos | `modelos/prototipos/story_scrapbook_*` | Sim |
| Em revisão (sem decisão) | Protótipos story_ref01 a 13 | `modelos/prototipos/story_ref*` | Sim |
| Rejeitada | Run 113007 (REV-VIS-113007) | `NEX/11-piloto-automatico/20261205-113007-1cf959/` | Não (local) |
| Não aprovada visualmente | Conceito C da run 113233 | `NEX/11-piloto-automatico/20261205-113233-111c94/` | Não (local) |
| Audiovisual | Reel MP4 de 12 s | `NEX/11-piloto-automatico/20261205-formatos-01/formatos/reel.mp4` e `...formatos-05/formatos/reel.mp4` | Não (local) |
| Audiovisual | Carrossel (5 PNG) e story | Mesmas pastas de formatos | Não (local) |
| Audiovisual | Vídeos de teste Hyperframes | `app/hyperframes-*/renders/` | Não (local) |
| Publicada | 15 stories e 2 vídeos (26/11 a 30/11) | Registros em `app/pacotes/stories-publicados.json` e `videos-publicados.json` | Não (local) |

**Onde o ChatGPT pode consultar os originais:**
- Pelo GitHub: modelos aprovados, folha das 15 imagens NEX, paletas, protótipos e artes em revisão.
- Os originais das 15 imagens NEX, dos reels, dos carrosséis, das runs e das publicações **não estão no GitHub**. Para acessá-los, seria preciso um armazenamento privado separado, decisão que cabe ao Hícaro.

---

## 8. Execução a partir de um clone limpo do GitHub

Teste realizado: `git clone https://github.com/HicaroDev/instapostCH.git` em diretório temporário, seguido de `python -I -m unittest discover -s tests`.

**Resultado:** 855 arquivos clonados. Dos 37 testes, **33 passam e 4 falham**.

| Teste | Tipo de falha | Causa |
|---|---|---|
| `test_agencia.Identidade.test_asset_aprovado_existe_e_tem_proporcao_original` | Falha | Depende de `app/pacotes/imagens/I001/art_raw.png`, que não está no repositório |
| `test_missao02.Formatos.test_carrossel_tem_cinco_quadros_dentro_da_area_segura` | Erro | Mesmo arquivo: `FileNotFoundError` |
| `test_missao02.Formatos.test_reel_tem_288_quadros_e_12_segundos` | Erro | Mesmo arquivo: `FileNotFoundError` |
| `test_publicacao_gate.GateVideo.test_sem_aprovacao_bloqueia_e_nao_chama_rede` | Erro | Depende de `app/pacotes/stories-publicados.log`, que não está no repositório |

**Conclusão:** o projeto **não é executável a partir de um clone limpo**. O pipeline da agência (`run_piloto.py`) também depende de `BASE_NEX` e, portanto, não produz artes sem `app/pacotes/imagens/`.

**Caminhos para resolver** (decisão do Hícaro, não implementada):
- Armazenar `app/pacotes/imagens/` em local privado e documentar como restaurá-lo.
- Usar Git LFS para os ativos aprovados.
- Mover `BASE_NEX` para `modelos/padroes/` ou outra pasta versionada.

---

## 9. Classificação dos 37 testes

Por arquivo: `test_agencia.py` (12), `test_missao02.py` (17) e `test_publicacao_gate.py` (8).

| Tipo | Quantidade | Testes |
|---|---|---|
| Técnico (código, dados e segurança) | 20 | Contraste (2); Copywriter, acento (1); Identidade (1); Conhecimento (4); Fornecedor (4); Gate de Story (6); Gate de Vídeo (2) |
| Visual (geometria e tipografia) | 10 | Planejamento (3); LinhaSolta (4); Estilos, infográfico e tratamento (2); ValidacaoConceitos, sobreposição (1) |
| Criativo (regras de conteúdo) | 5 | Copywriter, promessa proibida (1); Diretor, não repetir texto (1); ValidacaoConceitos, propostas diversas (1); ValidacaoConceitos, tratamento fora da marca (1); Estilos, lote de direções (1) |
| Audiovisual | 2 | Formatos, carrossel (1); Formatos, reel (1) |

**Limites:** nenhum teste mede qualidade estética. Os testes "criativos" verificam regras textuais, não a qualidade da criação. Não há teste de regressão visual (comparação de pixels entre versões).

---

## 10. Contradições entre decisões, ficha visual, referências e produção

1. **Paletas aprovadas e não aprovadas.** `NEX/04-paletas/paletas.md` (linha 11) diz que P1 a P3 estão "aguardando aprovação". Mas `conhecimento.py` mapeia G1 para P1, G2 para P1, G3 para P3 e G4 para P2, e o item dos modelos é marcado como aprovado em 03/12. Além disso, `NEX/09-planejamento/rascunho-2026-12-05-a-12.md` (linha 5) diz "paletas aprovadas (P1 a P4)". As paletas P1 a P3 não foram aprovadas, mas são tratadas como aprovadas no planejamento.

2. **Scrapbook com paleta não aprovada.** `modelos/padroes/scrapbook.md` usa verde #143A2C, dourado #D4AF5A e azul-caneta #1E42AA, que são cores de P1 e P3, ainda não aprovadas. Além disso, o documento diz "na paleta do briefing" sem apontar qual paleta é.

3. **P4 aprovada, mas não aplicada aos modelos.** `NEX/01-modelos-artes/README.md` diz "Tipografia e paleta P4 ainda não aplicadas". Já `paletas.md` diz que P4 foi aprovada em 03/12. São decisões de datas próximas que não se encaixam.

4. **Protagonista único e cena sem Nex.** A ficha (`NEX/03-briefs/ficha-visual-nex.md`) diz "Protagonista único e oficial do InstaPost". O padrão do scrapbook diz "sem pessoas e sem Nex nesta primeira rodada". A exceção pode ser intencional, mas não está declarada como tal.

5. **Referência obrigatória não respeitada em parte dos scripts.** A ficha diz: "qualquer geração nova do Nex deve usar imagem real aprovada como referência". Mas `cloudflare-imagem.mjs`, `gerar-fotos-piloto.mjs` e `gerar-fotos-modelos.mjs` usam FLUX sem enviar referência (confirmado por `grep`). Os scripts `cloudflare-nex.mjs` e `gerar-scrapbook-piloto.mjs` enviam referência.

6. **Planejamento e produção divergem.** O planejamento agenda G1 a G4 em datas específicas, mas o pipeline da agência não lê esses modelos (seção 3). A produção real não segue o plano.

7. **Marca "Oamoka".** A ficha diz "não inventar outra marca", e o item `marca.marca_no_personagem` está "não validado", com decisão pendente. A marca aparece nas imagens aprovadas, mas o assunto não foi resolvido.

8. **Versão 2 e aprovação.** O histórico diz que os quatro modelos foram aprovados separadamente em 03/12 e depois combinados numa imagem em 04/12. Não há registro de aprovação específica da versão combinada.

Pontos consistentes: a paleta P4 do personagem coincide com a ficha visual, e a tipografia está corretamente marcada como provisória.

---

## 11. Recursos existentes para produção audiovisual

| Recurso | Onde está | Situação |
|---|---|---|
| **Hyperframes** | `app/hyperframes-i002`, `r001`, `r006` e `test` | Projetos HTML. O `package.json` executa `npx hyperframes@0.9.32` (`dev`, `check`, `render`, `publish`). Não executei, porque exige download via npx. |
| Legendas | `index.html` de Hyperframes (16 ocorrências de `caption`) | Presentes no código. Não verifiquei se renderizam corretamente. |
| Transições | `index.html` de Hyperframes (4 de `Transition`, 2 de `fade`) | Presentes no código. Não verifiquei o resultado. |
| Narração | `voice.mp3` em `r001`, `r006` e `test` | O gerador não foi identificado no repositório. |
| Narração (biblioteca) | `edge-tts` (Python) | Usado em `C:/Users/Ione/.claude/channels/telegram/tts.py` (fora do projeto) e em `antares/.antares/adapters/voz/edge-tts.mjs` |
| Transcrição | `transcribe.py` com faster-whisper (modelo `small`) | Fora do projeto, no canal do Telegram |
| Reels programáticos | `app/agencia/formatos.py::reel` | Pillow gera 288 quadros (24 fps × 12 s). Codificação com `imageio` e `libx264`. Sem áudio. |
| Renderização | `imageio_ffmpeg` (FFmpeg v7.1) | Instalado localmente |
| Animação | Fade no `reel`; animação dos projetos Hyperframes | Básica no `reel` |
| Música | Não há | — |
| Legendas no pipeline da agência | Não há | — |
| antares (render vertical) | `antares/.antares/adapters/render/ffmpeg.mjs` | Formato 1080×1920, `drawtext` para legendas. É do projeto YouTube e não está integrado ao InstaPost |

**Observação:** o `transcript.json` de `hyperframes-r006` tem texto sobre precisão na Suíça, que não parece ser conteúdo da marca NEX. Não investiguei a origem desse projeto.

---

## 12. Recursos reaproveitáveis com orçamento de US$ 15 por mês

**Ressalva:** não verifiquei preços, cotas nem saldos. Não fiz chamadas pagas. As estimativas de custo dependem de consulta às contas, que deve ser feita pelo Hícaro.

Reaproveitamentos possíveis, por ordem de impacto criativo:

1. **Referências aprovadas no FLUX.2 klein (Cloudflare).** `cloudflare-nex.mjs` já envia imagem de referência (`input_image_N`). Usar os modelos G1 a G4 como referência, em vez de só `art_raw.png`, pode dar mais variedade sem novo recurso. Depende da cota atual, ainda não verificada.
2. **Aplicar a regra de referência aos scripts FLUX sem referência.** Isso não custa nada, mas é uma mudança de código, que esta auditoria não faz.
3. **Reels com fundos dos modelos aprovados.** `formatos.reel` já compõe com Pillow e FFmpeg local, sem custo de API. Os modelos G1 a G4 poderiam servir de fundo animado.
4. **Hyperframes** para motion e legendas. Roda localmente após o download pelo `npx`. Custo e licença não verificados.
5. **edge-tts** para narração. Não exige chave nem cobrança conhecida.
6. **Auditoria visual pela sessão.** Já é feita hoje, sem custo extra.
7. **Gemini.** Só vale a pena se o crédito for recarregado. O custo atual não é conhecido.

**Decisão:** a escolha entre essas opções e qualquer gasto cabe ao Hícaro.

---

## Resumo das pendências para o Hícaro

1. Confirmar se a produção deve continuar restrita à imagem I001 ou se os modelos G1 a G4 devem ser usados (seção 3).
2. Definir onde armazenar os ativos que não estão no GitHub, para que o clone funcione (seção 8).
3. Resolver as contradições de paleta: P1 a P3 aprovadas ou não? (seção 10).
4. Confirmar a exceção do scrapbook sem Nex (seção 10, item 4).
5. Decidir sobre a marca "Oamoka".
6. Verificar saldo e cota de Cloudflare e Gemini na conta, antes de qualquer uso (seções 4 e 12).
7. Confirmar se as 17 publicações de 26 a 30/11 foram autorizadas.
8. Rotacionar o token da Cloudflare, já que foi exibido no contexto de uma sessão anterior.
