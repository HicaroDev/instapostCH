# 002 — Proposta técnica de integração (não implementada)

Data: 2026-12-06. Este documento é uma proposta. Nada foi instalado, alterado ou executado para escrevê-lo. Cada alternativa tem custo e risco a serem decididos pelo Hícaro.

## 1. Diagnóstico do que existe hoje

| Componente | Estado real | Evidência |
|---|---|---|
| Memória e referências criativas | Existe. Índice com hash das fontes, regras e histórico. | `app/agencia/conhecimento.py`, `app/agencia/memoria/nex/*.json*` |
| Diretor criativo | Existe. Organiza o lote e exige textos inéditos. Os textos são escritos pela sessão. | `agencia.py::diretor_criativo`, `propostas_conceitos.json` |
| Gemini | Integrado só por script manual. Bloqueado por crédito (402). | `app/scripts/gerar-stories.mjs`, `app/assets/nex/generate-nex.mjs` |
| Cloudflare FLUX | Integrado só por script manual. Aceita referência só no FLUX.2 klein. | `app/scripts/cloudflare-*.mjs`, `gerar-fotos-*.mjs` |
| Composição tipográfica | Existe e é o núcleo do pipeline. Pillow, com auditoria. | `agencia.py::designer`, `formatos.py` |
| Hyperframes | Projetos existem. Renderização testada. Não integrado à agência. | `app/hyperframes-*/` |
| FFmpeg | Disponível via `imageio-ffmpeg`. Usado pelo `reel`. | `formatos.py::reel` |
| Narração e legendas | Narração com edge-tts (fora do projeto). Legendas só no Hyperframes e no antares. | canal do Telegram, `antares/.antares/adapters/` |
| Auditoria multimodal | Não automatizada. Inspeção visual pela sessão. | Relatórios de revisão visual |
| Aprendizado permanente | Existe. Registros append-only, regras e ajustes. | `aprendizado.jsonl`, `regras.json`, `ajustes_aprendidos.json` |

Principal ponto: **o pipeline de composição não consome os modelos de imagem, e os modelos de imagem não alimentam o pipeline.** Essa separação é o que impede uma arte com imagem nova em cada peça.

## 2. Arquitetura proposta em camadas

```
Conhecimento (memória, referências, regras, skills)
        │
        ▼
Diretor criativo ── produz conceitos com referência explícita
        │
        ▼
Fornecedor de imagem (Gemini | Cloudflare FLUX | sem imagem)   ← interface já existe: fornecedores.py
        │
        ▼
Composição (Pillow: texto por código, área segura, tipografia)  ← núcleo preservado
        │
        ▼
Vídeo (formatos.reel ou Hyperframes) + narração + legendas
        │
        ▼
Auditoria (técnica automática; visual multimodal; estratégica)
        │
        ▼
Aprendizado (registro, regra, ajuste) ──► Conhecimento
```

## 3. Alternativas de integração

### 3.1 Fornecedor de imagem como fundo (recomendada)
- **O que faz:** o fornecedor gera apenas o fundo ou a cena, com a imagem aprovada como referência. O texto continua sendo aplicado por código.
- **Por que:** preserva a regra "sem texto gerado pela IA" e a legibilidade medida pelo auditor.
- **Fornecedores:** Cloudflare FLUX.2 klein (já aceita referência, sem cobrança conhecida além da cota, não verificada); Gemini (só se o crédito for recarregado).
- **Custo:** depende de cota e preço, não verificados. Não executar sem orçamento aprovado.
- **Risco:** variação de identidade do personagem. Mitigação: usar os modelos G1 a G4 como referência, não só `art_raw.png`, e auditar a identidade visualmente.

### 3.2 Hyperframes como motor de vídeo
- **O que faz:** renderiza o Reel a partir de HTML, com legendas e transições nativas.
- **Substituiria:** `formatos.reel` (Pillow quadro a quadro).
- **Vantagem:** legendas e transições mais ricas.
- **Risco:** depende de `npx hyperframes@0.9.32` (download pela internet, não verificado quanto a custo e licença) e exige um gerador de voz para o áudio.
- **Recomendação:** testar em paralelo, sem trocar o `reel` atual, até haver uma peça aprovada.

### 3.3 Narração e legendas
- **Narração:** edge-tts (gratuito, sem chave). Já existe no ecossistema do canal.
- **Legendas com tempo:** faster-whisper gera o texto e os tempos a partir da narração. A legenda entra no vídeo pelo Hyperframes (3.2) ou por `drawtext` do FFmpeg.
- **Risco:** a legenda pode ser auditada pelo auditor técnico só depois de existir como texto com tempo.

### 3.4 Auditoria multimodal
Três opções, em ordem de custo:
1. **Manter a inspeção pela sessão** (custo zero, não automatizada). Já é o padrão.
2. **Auditoria visual automatizada por modelo multimodal via API paga.** Exige autorização de orçamento e pode consumir a cota de US$ 15 por mês.
3. **Auditoria local com modelo multimodal instalado.** Exige GPU adequada. A GPU atual (4 GB VRAM, sem CUDA) não é suficiente para isso.

**Recomendação:** opção 1 até existir uma métrica de qualidade acordada com o Hícaro.

### 3.5 Aprendizado permanente
- **O que faz:** transforma cada revisão humana em registro, regra e ajuste, e devolve isso ao conhecimento.
- **Já existe.** Ponto a corrigir: as revisões visuais humanas precisam sair do Telegram e entrar no arquivo `aprendizado.jsonl`, com origem e data. Hoje isso é feito manualmente pela sessão.

## 4. Componentes preservados

Não substituir:
- `app/agencia/agencia.py` (designer, auditor, validação de conceitos, nível C).
- `app/agencia/conhecimento.py` e `app/agencia/memoria/` (conhecimento, regras, histórico).
- `app/agencia/fornecedores.py` (interface que separa o fornecedor do conhecimento).
- `app/agencia/formatos.py` (carrossel, story e reel, com auditoria por quadro).
- `app/agencia/run_piloto.py` (orquestração ponta a ponta).
- Os testes em `tests/` (37 testes).
- O gate de aprovação em `app/scripts/publicar-*.py`.

Substituir ou ampliar apenas o que foi decidido nas seções 3.1 a 3.5.

## 5. Ordem sugerida (para decisão, não execução)

1. Corrigir as duas afirmações sem evidência no `skills_criativas.json` (ver matriz).
2. Resolver a reprodutibilidade do repositório (ver `002-reprodutibilidade.md`).
3. Decidir o fornecedor de imagem e o orçamento.
4. Testar um fundo gerado com referência, em uma peça só, sem publicação.
5. Só então decidir sobre o motor de vídeo (3.2).

## 6. Custos e limites

- Não há custo registrado por imagem, vídeo ou texto no projeto.
- Não consultei saldo nem cota de Cloudflare ou Gemini.
- Qualquer chamada paga depende de autorização explícita do Hícaro.
- Orçamento adicional máximo informado: US$ 15 por mês.

## 7. O que esta proposta não resolve

- Qualidade estética: não há métrica acordada.
- Escolha de fonte definitiva e decisão sobre a marca "Oamoka".
- Aprovação visual do conceito B e das variantes do scrapbook.
