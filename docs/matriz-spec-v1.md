# Matriz requisito × estado × evidência × lacuna (SPEC V1.0, Fase 1)

Data: 04/12/2026. Inspeção somente leitura de `C:\DEV\instaPost` (app, core, config, adapters, templates, tests e .md da raiz). Ignorados: node_modules, antares/, .venv-fundo. Nenhum arquivo do código foi alterado.

Observação: o PDF da SPEC não está nesta pasta. A lista de requisitos veio da mensagem.
Valores de segredos não foram exibidos.

| # | Requisito | Estado | Evidência (arquivo:linha) | Lacuna |
|---|---|---|---|---|
| 1 | Cadastro multicliente com isolamento por client_id | AUSENTE | Nenhum campo client_id nos dados. Só como parâmetro OAuth em MANUAL_INSTAGRAM_API.md:57. app/db/schema.sql:3-46 não tem coluna de cliente. | Sem tabela Client, sem escopo por cliente. |
| 2 | Brand DNA versionado | AUSENTE | config/identidade.yaml:2-3 vazio; config/publico.yaml:2, editorial.yaml:2, temas.yaml:2 "preencher na Fase 2". Paleta só da personagem Nex (MINI_CLAUDE_FICHA_VISUAL.md:25-31). | Sem brand_version, fontes, CTAs, canais, ativos autorizados. |
| 3 | Ficha de referência (reference_id, direitos, classificação) | AUSENTE (parcial em provenance) | core/schemas/asset-provenance.schema.json:4-40 tem asset_path, source_type, license_or_terms, approved_by. Nenhum código usa. | Sem reference_id e sem classificação obrigatório/flexível/proibido. |
| 4 | Memória por cliente | AUSENTE | Busca sem resultado relevante. | Nada implementado. |
| 5 | Estados do fluxo (DRAFT … MEASURED e alternativos) | AUSENTE | Só status soltos sem CHECK: schema.sql:7 ('planejado'), :32 ('rascunho'), :41 ('simulacao'). | Sem máquina de estados nem transições. |
| 6 | Skills S01–S11 com contrato | AUSENTE | S01–S11 só como IDs em app/pacotes/posts-prontos/LEGENDAS.md:7-47. | Nenhum contrato de skill. |
| 7 | Gates G01–G10 e pontuação ponderada | AUSENTE | Só regra textual em ARQUITETURA_INSTAPOST.md:104, :112. | Sem gates, pesos ou regra de corte. |
| 8 | Aprovação humana vinculada a hash/versão | AUSENTE | schema.sql:33 é só timestamp. Nenhum uso de sha256/hashlib. publicar-story.py:83-115 publica sem checar aprovação. | Sem hash e sem invalidação. |
| 9 | Entidades persistidas (13) | PARCIAL (4 de 13) | schema.sql:3-46 (calendario, media, pacotes, publicacoes). app/db/instapost.sqlite com 0 bytes. | Faltam Client, BrandVersion, Reference, Concept, Render, QAReport, Approval, MetricSnapshot, AuditEvent. |
| 10 | Rastreabilidade | PARCIAL | Recibos com quando e post_id: publicar-story.py:112; publicar-video-story.py:81-82. Modelo fixo em gerar-stories.mjs:9. | Sem versão de prompt, custo, hash de arquivo nem AuditEvent. |
| 11 | Publicação idempotente com recibo real; sem publicar sem aprovação | PARCIAL | Recibos reais: app/pacotes/stories-publicados.json (15) e videos-publicados.json (2). publicar-story.py:40-52, :99-114 publica sem chave de idempotência nem checagem de aprovação. Data de corte fixa em publicar-story.py:37 (2026-12-01, vencida). | Sem idempotência real e sem gate de aprovação. |
| 12 | Segredos fora de prompts e logs | PARCIAL, CRÍTICO | (a) modelos/kaggle.env:9 com chave em texto puro. (b) .env com valores reais (nomes: CLOUDFLARE_API_TOKEN, INSTAGRAM_ACCESS_TOKEN, platform.openai e outros). Não há .gitignore na raiz. (c) app/scripts/gerar-stories.mjs:67 manda a chave Gemini na query string. (d) publicar-story.py:73, :77 e publicar-video-story.py:54 mandam o token Meta na URL. (e) core/segredos.mjs existe, mas nenhum arquivo o importa. | Rotacionar a chave do Kaggle. Criar .gitignore. Ligar a redação aos scripts. Tirar chaves das URLs. |
| 13 | Calendário, fila, export 1080x1350 e 1080x1920 | PARCIAL | schema.sql:3-11 e :6 (CHECK de formato), sem código usando. Fila por pasta: publicar-story.py:12, :15. Export ad hoc: compor-modelos-lote1.py:11-12. templates/feed-1080x1350 e reels-1080x1920 vazios. | Sem agenda operacional. Export de feed só em script avulso. |
| 14 | Testes de aceitação T01–T14 | AUSENTE | tests/ vazia. package.json:11-12: "test" só falha. | Nenhum teste de aceitação. |

## O que falta para a Fase 1 (fundação)

1. Modelo de dados com client_id e as 13 entidades. Hoje o schema tem 4 tabelas e o banco está vazio.
2. Segredos: rotacionar a chave em modelos/kaggle.env, criar .gitignore, tirar a chave Gemini da URL, aplicar core/segredos.mjs nos scripts.
3. Brand DNA versionado: preencher config/identidade.yaml e criar a pasta schemas/.
4. Máquina de estados e gate de aprovação com hash. Hoje publicar-story.py publica sem checar aprovação.
5. Contratos das skills S01–S11, pontuação G01–G10 e testes T01–T14.
