# 002 — Reprodutibilidade: testes que falham no clone limpo

Data: 2026-12-06. Teste realizado: `git clone https://github.com/HicaroDev/instapostCH.git` em diretório temporário, seguido de `python -I -m unittest discover -s tests -p "test_*.py"`. Resultado: **855 arquivos clonados; 37 testes: 33 passam, 4 falham**. Nenhum código foi alterado para obter esse resultado.

## 1. Os quatro testes que falham

| Teste | Tipo | Causa exata | Ativo que falta |
|---|---|---|---|
| `test_agencia.Identidade.test_asset_aprovado_existe_e_tem_proporcao_original` | Falha | Verifica o original aprovado da NEX | `app/pacotes/imagens/I001/art_raw.png` |
| `test_missao02.Formatos.test_carrossel_tem_cinco_quadros_dentro_da_area_segura` | Erro | `formatos.py` abre `BASE_NEX` (mesmo arquivo) | `app/pacotes/imagens/I001/art_raw.png` |
| `test_missao02.Formatos.test_reel_tem_288_quadros_e_12_segundos` | Erro | Mesmo caminho | `app/pacotes/imagens/I001/art_raw.png` |
| `test_publicacao_gate.GateVideo.test_sem_aprovacao_bloqueia_e_nao_chama_rede` | Erro | `publicar-video-story.py` grava em `LOG` (caminho real) mesmo quando o gate bloqueia | `app/pacotes/stories-publicados.log` (diretório `app/pacotes/` não existe no clone) |

Observação: os três primeiros dependem do **mesmo ativo**. O quarto é um **defeito de isolamento do teste**, não de falta de ativo: o teste de story já redireciona o log (`GateStory` usa `self.m.LOG`), mas o de vídeo não redireciona.

## 2. Separação de ativos

### 2.1 Ativos essenciais de produção (não estão no repositório; precisam de armazenamento próprio)

| Ativo | Tamanho | Uso no código | Observação |
|---|---|---|---|
| `app/pacotes/imagens/I001..I015/art_raw.png` e `art.jpg` | 32 MB no total; I001 `art_raw.png` tem 1,5 MB (sha256 começa com `675388b22eb1f1c8`) | `BASE_NEX` em `agencia.py`; `REF` em `gerar-stories.mjs` (`art.jpg`) | Originais aprovados. Regra da marca: preservar o original. |
| `app/pacotes/aprovacoes/` | Não existe | Gate de publicação (`publicar-*.py`) | **Pasta ausente.** Sem ela, nenhuma publicação é autorizada pelo gate. |
| Registros de publicação (`stories-publicados.json`, `videos-publicados.json`, logs) | Pequenos | Trilha de auditoria | Contêm IDs e URLs. Mantidos fora do repositório. |

**Proposta:** guardar os ativos essenciais em armazenamento privado com um **manifesto versionado** no repositório (`ativos/manifest.json`), contendo nome, tamanho, dimensões e sha256 de cada arquivo, sem as imagens. Com isso, um clone pode **verificar** se a restauração ficou correta.

### 2.2 Fixtures de teste (devem estar no repositório, pequenas, sintéticas)

- Imagem sintética com a mesma proporção do original (ex.: 1080×1350 gerada por código), usada pelos testes de formato e de geometria. **Não** usar imagem real da NEX em fixture versionada.
- Caminho de log redirecionado para um diretório temporário em todos os testes de gate (padrão que já existe em `GateStory`).

### 2.3 Arquivos gerados (nunca no repositório)

- `NEX/11-piloto-automatico/` (runs, relatórios, PNG e MP4).
- `app/pacotes/` (lotes de stories e vídeos).
- `app/hyperframes-*/renders/`, `_frames*/`, `*.mp4`, `*.mp3`.
- `app/db/*.sqlite`.

Já estão excluídos pelo `.gitignore`. **Exceção a decidir:** `app/agencia/memoria/nex/*.json*` (histórico e aprendizado) é estado do conhecimento, não saída descartável. Está versionado hoje e deve continuar assim.

## 3. Solução por teste, sem remover verificações

### 3.1 `Identidade.test_asset_aprovado_existe_e_tem_proporcao_original`
- Manter a verificação. Ela continua exigindo o original.
- Separar em duas partes: (a) o arquivo existe **e** o sha256 bate com `ativos/manifest.json`; (b) a proporção confere. Se o ativo faltar, a falha deve dizer **"ativo essencial ausente: restaurar de ativos/"**, não um `AssertionError` genérico.
- Resultado esperado no clone limpo: **continua falhando, com mensagem clara**, até o ativo ser restaurado. Não é "passou".

### 3.2 `Formatos.carrossel` e `Formatos.reel`
- Tornar o caminho do ativo configurável por variável de ambiente (por exemplo `INSTAPOST_ASSETS`), com o padrão atual.
- Os testes passam a usar a **fixture sintética** descrita na seção 2.2. Assim, a regra de área segura, os 5 quadros e os 288 quadros do reel continuam sendo verificados.
- Acrescentar um teste de integração separado, que usa o ativo real **somente quando ele existe**. Quando ausente, deve aparecer como **"não executado"**, nunca como "passou".
- Resultado esperado: 36 testes passam no clone limpo; 1 aparece como "não executado" até o ativo ser restaurado. Essa contagem precisa ser informada como tal.

### 3.3 `GateVideo.test_sem_aprovacao_bloqueia_e_nao_chama_rede`
- Redirecionar `LOG` para um diretório temporário no `setUp`, como já é feito em `GateStory`.
- A asserção (`RuntimeError` e nenhuma chamada de rede) fica idêntica.
- Resultado esperado: passa no clone limpo.

## 4. Defeito encontrado durante a análise (ação já tomada e a decidir)

**As execuções locais da suíte gravaram no log real de publicação.** `publicar-video-story.py::log()` escreve em `app/pacotes/stories-publicados.log` mesmo quando o gate bloqueia. O teste `GateVideo` chama essa função sem redirecionar o caminho. Consequência verificada: o arquivo `app/pacotes/stories-publicados.log` contém **24 linhas "BLOQUEADO: sem aprovação registrada para V01.mp4. Nada publicado."**: **7 de 06/12/2026** (esta sessão, 14:05 a 14:06) e **17 de 05/12/2026**. A mensagem é a mesma que o teste `GateVideo` produz, então a origem mais provável são execuções da suíte. Não verifiquei o histórico de execuções de 05/12.

- Nenhuma publicação foi feita. As linhas registram apenas bloqueios.
- **Não apaguei essas linhas**, porque o log é trilha de auditoria e a decisão de limpá-lo cabe ao Hícaro.
- A correção do teste (3.3) impede que isso se repita.
- Recomendação: decidir se essas 24 linhas devem ser removidas ou marcadas como "execução de teste".

## 5. Sequência sugerida (decisão do Hícaro, não executada)

1. Decidir onde guardar os ativos essenciais (seção 2.1).
2. Criar `ativos/manifest.json` com sha256 dos ativos (sem as imagens).
3. Corrigir o isolamento do teste de vídeo (3.3), que não depende de ativo.
4. Tornar o caminho do ativo configurável e criar a fixture sintética (3.2).
5. Repetir o clone limpo e comparar com a tabela da seção 1.

## 6. Critério de aceite

- Clone limpo: nenhum teste falha por arquivo ausente. Os que dependem de ativo real aparecem como "não executado" com motivo explícito.
- Com os ativos restaurados e o manifesto conferido: 37 testes passam.
- Nenhum teste de gate escreve no log real.
