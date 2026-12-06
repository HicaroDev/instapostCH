# Inventário funcional e classificação (05/12/2026, somente leitura)

Escopo: C:\DEV\instaPost, sem node_modules, .venv-fundo e antares/. Nenhum arquivo de chave ou .env foi aberto. Nada foi alterado.

## Classificação das funcionalidades

| Categoria | Itens |
|---|---|
| Funcional e validada | Publicação de stories no Instagram via `publicar-story.py` (15 registros em `stories-publicados.json`); publicação de 2 vídeos de story (`publicar-video-story.py`, 28/11); composição local de modelos e scrapbooks (`compor-*.py`, PIL) |
| Funcional, mas dependente de intervenção humana | Aprovação de cada arte antes de publicar; geração de stories (Cloudflare com cota diária, Gemini com créditos); render de Reels; escolha de tipografia e paletas P1 a P3 |
| Parcialmente funcional | Geração via Gemini (erros 402 em 24/11); folhas de personagem via Cloudflare (cota 4006); Reel R001 com MP4 final, R002 a R006 só com cenas, voz e legenda; memória de produção (só JSON, banco vazio) |
| Implementada, mas não validada | Modelos aprovados em `NEX/01` (registro manual); lote de modelos `modelos-aprovacao/lote-1` (02/12); scrapbooks de 01/12 a 02/12; carrosseis v1 e v2; `capture-nex-*.mjs` |
| Inexistente | Camadas de memória Brand, Creative, Learning, Performance como sistema; banco SQLite em uso; personas executáveis; skills com execução; publicação de feed, carrossel e Reel; métricas de performance; testes automatizados; `status.mjs` (referenciado e ausente); adapters `imagem/` e `publicacao/` (vazios); arte em `NEX/05-artes-aprovadas` (0 arquivos) |
| Obsoleta ou redundante | Briefing duplicado (`NEX/03-briefs` e `modelos/`); `comfy-teste.py` (teste com SD 1.5); `mira-mapa-revela-direcao.mp4` (outro projeto, fora do escopo); skill `social-media-designer` (só texto de orientação) |

## Pontos de atenção

- `publicar-story.py` tem data de corte em código (01/12/2026). Mesmo assim, o log mostra execução até 05/12 10:10. Não encontrei o agendador que o dispara. Isso precisa ser confirmado antes de qualquer nova publicação.
- Chaves em URL: `app/scripts/gerar-stories.mjs` (linha 67), `app/assets/nex/generate-nex.mjs` (linha 8) e os scripts de publicação. Correção pendente, bloqueada por permissão de edição.
- Memória e aprendizado são manuais: não há aprendizado automático.
- Não há testes automatizados (`tests/` vazia; `npm test` é placeholder).

## Próxima etapa

1. Confirmar se existe agendador externo para `publicar-story.py`.
2. Estimar custo do piloto (1 post, 1 carrossel, 1 Story, 1 Reel).
3. Liberar Edit e Bash em `C:\DEV\instaPost` para executar a Fase 0.
