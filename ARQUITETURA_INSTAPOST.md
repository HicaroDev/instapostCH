# InstaPost — Diagnóstico e Plano de Arquitetura

> Auditoria feita em 2026-11-09 antes de qualquer refatoração, conforme solicitado.
> Nada foi apagado, sobrescrito ou alterado no que já existia.

## 1. Diagnóstico do estado atual

`C:\DEV\instaPost` hoje contém apenas:

- `MANUAL_INSTAGRAM_API.md` — manual da API oficial do Instagram (Meta Graph API), já criado.
- `antares/` — instalação completa do framework **Antares** (sandeco), que é um
  pipeline de criação de conteúdo **pensado e implementado só para YouTube**
  (publicação, cota, agendamento nativo do YouTube). Não tem suporte a
  Instagram e não deve ser modificado — ele é um projeto próprio, intacto.

Não existe ainda: repositório git, `package.json` próprio, banco de dados,
`.env`, nem qualquer código específico de Instagram.

### O que é reaproveitável do Antares (como referência/biblioteca, sem tocar no original)

| Peça existente | Caminho | Reaproveitável para InstaPost |
|---|---|---|
| Render de vídeo com FFmpeg (cenas, legendas, concatenação) | `antares/.antares/adapters/render/ffmpeg.mjs` + `lib/midia.mjs` | Sim, quase integralmente — já tem formato `vertical: 1080×1920` pronto (exatamente o spec de Reels pedido) |
| Narração neural | `antares/.antares/adapters/voz/edge-tts.mjs` | Sim — mesmo edge-tts que já configuramos como voz do Claudinho (Antônio) |
| Banco de imagens/vídeos de apoio | `antares/.antares/adapters/broll/pexels.mjs`, `cartela.mjs` | Sim, como adapter de mídia de apoio |
| Esquema de roteiro em cenas (YAML, validação) | `antares/.antares/lib/roteiro.mjs` | Sim, como base — precisa generalizar pra cobrir formato feed (imagem única) |
| Empacotamento (título/legenda/thumbnail por score) | `antares/.antares/lib/pacote.mjs` | Sim, adaptável pra legenda+capa de Instagram |
| Redação de segredos em logs | `antares/.antares/lib/segredos.mjs` | Sim — vou estender os padrões pra tokens da Meta |
| Gate de aprovação humana | `antares/.antares/lib/gate.mjs` | Sim, como padrão de design pro fluxo de aprovação |
| Adapter de publicação (padrão de função) | `antares/.antares/adapters/publicacao/youtube.mjs` | Sim, como modelo pra escrever `instagram.mjs` do zero |
| Schemas JSON (canal, pacote, publicação, fontes) | `antares/.antares/schemas/*.json` | Sim, como referência de estrutura de dados |

### Ferramentas já disponíveis nesta máquina

- **Node.js v26.13.0 + npm 11.20.0** — instalado hoje (portátil, sem admin),
  em `C:\Users\Ione\AppData\Local\nodejs`, no PATH de usuário. *Terminais
  abertos antes da instalação não veem o PATH novo — qualquer sessão nova
  reconhece sem problema.*
- **Python 3.13 + edge-tts** — já instalado e testado.
- **FFmpeg — NÃO instalado.** É dependência direta do render de vídeo.
  Vou instalar a versão portátil (mesmo padrão usado pro Node: zip oficial,
  pasta de usuário, sem precisar de admin).
- **SQLite** — ainda não há driver (`better-sqlite3`) instalado; é uma
  dependência npm simples, sem instalador externo.
- **Gerador de imagens** — nenhum integrado ainda. Preciso decidir o provedor
  (ver seção de custos).
- **Conta/app da Meta** — ainda não criado pelo usuário (depende dos passos
  do `MANUAL_INSTAGRAM_API.md`).

## 2. Estrutura de pastas proposta

```
C:\DEV\instaPost\
├── antares\                     (intacto — projeto YouTube, não tocar)
├── core\                        (lib compartilhada, extraída/adaptada do Antares)
│   ├── erros.mjs
│   ├── segredos.mjs             (+ padrões de token da Meta)
│   ├── schema.mjs
│   └── yaml-io.mjs
├── adapters\
│   ├── render\ffmpeg.mjs        (adaptado do antares, + formato feed 1080x1350)
│   ├── voz\edge-tts.mjs         (reaproveitado quase integral)
│   ├── imagem\<provedor>.mjs    (novo — a definir)
│   └── publicacao\instagram.mjs (novo — segue o manual + padrão do youtube.mjs)
├── app\
│   ├── db\instapost.sqlite
│   ├── db\schema.sql
│   ├── midia\                   (biblioteca de assets)
│   ├── pacotes\                 (itens prontos, aguardando aprovação)
│   └── scripts\                 (criar.mjs, aprovar.mjs, agendar.mjs, publicar.mjs, status.mjs)
├── templates\
│   ├── reels-1080x1920\
│   └── feed-1080x1350\
├── config\
│   ├── identidade.yaml
│   ├── publico.yaml
│   ├── temas.yaml
│   └── editorial.yaml
├── .env.example                 (sem valores reais)
├── MANUAL_INSTAGRAM_API.md      (já existe)
└── ARQUITETURA_INSTAPOST.md     (este documento)
```

## 3. Ferramentas e dependências necessárias

| Item | Status | Custo |
|---|---|---|
| Node.js + npm | ✅ instalado | grátis |
| FFmpeg | ❌ falta instalar (portátil) | grátis |
| better-sqlite3 (npm) | ❌ falta instalar | grátis |
| edge-tts | ✅ instalado | grátis |
| Gerador de imagem | ❌ falta decidir/integrar | grátis a baixo custo (ver abaixo) |
| App Meta + token | ❌ falta o usuário criar (passo a passo no manual) | grátis |
| Hospedagem pública de mídia (exigência da API) | a definir — VPS já existente ou serviço de storage | grátis (reaproveitando o VPS) |

## 4. Arquitetura de módulos

1. **Planejamento e calendário editorial** — novo, tabela `calendario` no SQLite.
2. **Gerador de roteiros** — generaliza `roteiro.mjs` do Antares pra aceitar cena única (feed) ou sequência (Reels).
3. **Integração com geradores de imagem** — adapter plugável, começa com opção gratuita.
4. **Editor de vídeo com FFmpeg** — reaproveita `ffmpeg.mjs` quase sem mudança (formato vertical já é 1080×1920).
5. **Narração e legendas** — reaproveita `edge-tts.mjs` + os filtros `drawtext` que já existem no render.
6. **Biblioteca de mídias** — pasta `app/midia/` + tabela `media` no SQLite.
7. **Gerenciamento de aprovação** — segue o padrão do `gate.mjs`: nada avança de status sem aprovação humana explícita.
8. **Agendamento e publicação (Graph API)** — `adapters/publicacao/instagram.mjs`, novo, seguindo o fluxo documentado no manual (container → publish).
9. **Registro de erros, status e métricas** — reaproveita o padrão de `erros.mjs` e `analytics.mjs`.

## 5. Segurança (etapa 4)

- Tokens da Meta nunca aparecem em log — vou estender `segredos.mjs` com os padrões de token do Facebook/Instagram (`EAAG...`, `Bearer ...`).
- Nenhuma credencial entra no git — `.env.example` só com chaves vazias.
- Primeira versão: **toda publicação exige aprovação humana explícita** antes de ir ao ar.
- Antes de publicar de verdade: validar autenticação (token válido, conta certa) em modo de simulação, sem publicar conteúdo real.

## 6. Plano de implementação por fases

- **Fase 0 (concluída hoje)** — manual da API, Node.js instalado, auditoria do Antares.
- **Fase 1 — Fundação**: instalar FFmpeg portátil, `better-sqlite3`, criar estrutura de pastas, schema do banco, extrair os adapters reaproveitáveis pro `core/`.
- **Fase 2 — Roteiro + Mídia**: módulo tema → roteiro, integração com 1 gerador de imagem gratuito, biblioteca de mídia.
- **Fase 3 — Render**: pipeline de vídeo Reels (reaproveitando `ffmpeg.mjs`) + geração de imagem de feed.
- **Fase 4 — Pacote + Aprovação**: legenda, hashtags, preview, fila de aprovação manual.
- **Fase 5 — Publicação**: adapter Instagram em modo simulação primeiro, depois real (conta própria, modo dev) com agendamento.
- **Fase 6 — Métricas**: status, erros e números básicos de cada publicação.

## 7. Estimativa de custos recorrentes

- Node, FFmpeg, SQLite, edge-tts: **R$ 0** (tudo local/gratuito).
- Geração de imagem: **R$ 0** se usar provedor gratuito (ex.: Pollinations.ai); custo variável (centavos de dólar por imagem) se optar por um gerador pago (DALL-E, Imagen) — a decidir junto com você.
- Meta Graph API: **R$ 0** de uso (só tem o limite de 25 publicações/conta/24h).
- Hospedagem pública de mídia (exigida pela API): **R$ 0** se reaproveitar o VPS que você já paga (EasyPanel); alternativa seria um serviço de storage com camada gratuita.
- **Estimativa total: R$ 0/mês**, a menos que você escolha um gerador de imagem pago.

## 8. Próximo passo proposto (ainda não executado)

Primeiro teste de criação de Reel, em modo totalmente local/simulado (sem publicar):
tema de exemplo → roteiro de 3 cenas → narração com edge-tts → render com o
ffmpeg.mjs reaproveitado → legenda gerada → nada publicado, só o pacote final
pra você olhar.

Aguardando aprovação para começar a Fase 1.
