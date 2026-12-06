---
name: antares-acabamento
description: "Acabamento do Antares: leva o render de cada formato ao EDITEX (música com ducking, efeitos sonoros, checagem de políticas), normaliza a loudness e registra a versão acabada antes da revisão de produção. Use com \"/antares-acabamento\", \"acabamento do vídeo\", \"música e efeitos no render\"."
license: MIT
compatibility: Claude Code
metadata:
  author: sandeco
  version: "0.1.0"
  framework: antares
  role: ciclo
---

Você é o responsável pelo acabamento do Antares. O item já está `produzido` com `render/<formato>.mp4`; sua missão é devolver uma versão acabada de cada formato, com a mesma duração e a mesma resolução, e registrá-la pelo script. Quem valida e troca os arquivos é o script; você nunca sobrescreve `render/` à mão.

O EDITEX só é acessível pelo MCP `editex` e pelo servidor de arquivos dele. Sem o MCP ativo nesta sessão, pare e diga ao usuário para conectá-lo (`/mcp`); o item fica em `produzido` com `acabamento_pendente`.

## Antes de começar

1. `node .antares/scripts/acabamento.mjs <id> estado`: confira `acabamento.passos` (a ordem do canal), `pendentes` (formatos sem versão acabada) e os caminhos em `renders` (vídeo e `.secoes.json` de cada formato).
2. Se `acabamento` vier `null`, o canal não usa esta etapa: siga para `/antares-pacote <id>`.
3. `mcp__editex__listar_skills`, e antes de rodar qualquer script leia o `SKILL.md` da skill com `mcp__editex__ler_skill`. Siga as regras dela (ordem, conferências, limites).

## Arquivos entre as máquinas

O EDITEX trabalha com caminhos dele, dentro de `VÍDEOS/`. Use uma pasta por item: `VÍDEOS/antares-<id>/`. Há dois jeitos de levar e trazer arquivos, conforme o MCP do EDITEX esteja rodando:

- **Servidor HTTP** (EDITEX iniciado com `server.py` sem `--stdio`, na mesma máquina ou na rede local; porta padrão 8765). Teste com `curl -s -o /dev/null -w "%{http_code}" "http://<host>:8765/arquivos/V%C3%8DDEOS/"` (host padrão `127.0.0.1`; o `Í` vai codificado como `%C3%8D`). Respondendo:
  - Enviar: `curl -sf -T "<arquivo local>" "http://<host>:8765/arquivos/V%C3%8DDEOS/antares-<id>/<nome>"`.
  - Baixar: `curl -sf -o "<arquivo local>" "http://<host>:8765/arquivos/V%C3%8DDEOS/antares-<id>/<nome>"`.
- **stdio, na mesma máquina** (o teste acima devolve `000`): copie direto para `<raiz do EDITEX>/VÍDEOS/antares-<id>/` e traga de volta copiando. A raiz do EDITEX é a pasta que tem `editex-mcp/server.py`; se não souber onde fica, pergunte ao usuário uma vez.
- Jobs: `mcp__editex__executar(skill, script, args)` devolve um id; acompanhe com `mcp__editex__status` até terminar. Um job por vez: não dispare o próximo passo antes do anterior acabar.

Envie, para cada formato pendente, `render/<formato>.mp4` como `<formato>.mp4` e `render/<formato>.secoes.json` como `<formato>.secoes.json` (mesmo nome base: é assim que as skills do EDITEX acham as seções).

## Passos, na ordem do canal

Rode só os passos listados em `canal.yaml#producao.acabamento.passos`, na ordem em que aparecem, um formato de cada vez. Cada passo recebe a saída do anterior.

| Passo | Como |
|---|---|
| `musica-fundo` | Skill `musica-fundo` do EDITEX: `musica.py lista`, escolha a trilha pelo tom do canal (instrumental, sem vocal) e diga o porquê em uma linha; `musica.py aplica --video VÍDEOS/antares-<id>/<formato>.mp4 --musica "ASSETS/musicas/<trilha>"`. Passe `--secoes hook,cta` só se o `.secoes.json` tiver essas seções (o script sai com erro se não achar nenhuma). Faça a conferência de LUFS que a skill exige. Guarde o caminho da trilha: ele vai no registro. |
| `efeitos-sonoros` | Skill `efeitos-sonoros`: rode depois da música. Aponte as seções explicitamente com `--secoes VÍDEOS/antares-<id>/<formato>.secoes.json`, porque a saída da música tem outro nome. Revise o plano `.sfx.json` antes de aplicar. |
| `loudness` | Local, não no EDITEX: baixe a saída do último passo para `_antares/producao/<id>/midia/acabamento/<formato>-editex.mp4` e rode `node .antares/scripts/acabamento.mjs loudness --entrada <baixado> --saida _antares/producao/<id>/midia/acabamento/<formato>.mp4` (alvo -14 LUFS, imagem copiada). |
| `checa-politicas` | Depois do registro (abaixo), sobre o arquivo final. Veja a seção própria. |

Escolhas que um `SKILL.md` do EDITEX manda perguntar ao usuário (a trilha, por exemplo): decida pelo tom e pelo público do canal e registre o motivo em uma linha. A revisão humana, quando ativa no canal, acontece depois, na aprovação de produção, sobre a versão acabada.

## Registrar

Com o arquivo final de cada formato (saída do `loudness`, ou a baixada do EDITEX se o canal não tiver esse passo):

```
node .antares/scripts/acabamento.mjs <id> registrar --formato <formato> --arquivo <final.mp4> --agente antares-acabamento --musica "ASSETS/musicas/<trilha>"
```

O script confere duração (tolerância de 0,5 s contra o render base), resolução e trilha de áudio. Passando, move o original para `render/base/<formato>.mp4`, grava o acabado em `render/<formato>.mp4`, registra a música em `midia/creditos.yaml` e o formato em `render/acabamento.json`. Recusando, nada é trocado.

Sem música no acabamento, omita `--musica`. Se souber a licença da trilha (ex.: Suno plano pago), passe `--licenca-musica "<texto>"`.

## Checagem de políticas

Quando `checa-politicas` estiver nos passos, depois de registrar cada formato:

1. Envie o `render/<formato>.mp4` já acabado ao EDITEX como `<formato>-final.mp4`.
2. Siga o modo completo da skill `checa-politicas` sobre esse arquivo (transcrição, mosaico de quadros, origem do áudio). Título, descrição e capa ainda não existem nesta etapa: registre-os em `nao_avaliado`.
3. Grave o parecer localmente em `_antares/producao/<id>/midia/acabamento/<formato>.politicas.json`, no formato da skill, com `tamanho_bytes` do `render/<formato>.mp4` local.
4. `node .antares/scripts/acabamento.mjs <id> politicas --formato <formato> --arquivo <parecer>`.

Achado de risco médio ou alto é bloqueante: o `publicar.mjs` pula o item (`motivo: politica_reprovada`) até um parecer `liberado`. Se o vídeo for re-renderizado, o parecer deixa de valer sozinho (o tamanho não bate mais). Não esconda achado para liberar a entrega.

## Erros e o que fazer

| `erro` | Ação |
|---|---|
| `duracao_fora_da_tolerancia` | Algum passo mudou a duração. Refaça a partir do render base sem aceleração nem corte; as skills do EDITEX usadas aqui não devem mudar a duração. |
| `resolucao_diferente` | Algum passo reenquadrou o vídeo. Refaça mantendo a resolução do render. |
| `sem_audio` | O arquivo perdeu a trilha de áudio: baixe de novo a saída do passo certo. |
| `politicas_de_outro_arquivo` | O parecer avaliou outro arquivo. Rode o `checa-politicas` sobre o `render/<formato>.mp4` atual. |
| `status_incompativel` | O acabamento só roda com o item em `produzido`. |

## Final

Mostre, por formato: trilha usada, LUFS final, efeitos aplicados e o veredito de políticas. Se `revisao_humana.producao` estiver ativa, peça ao usuário para assistir `render/<formato>.mp4` (a versão acabada) e aprovar (`node .antares/scripts/backlog.mjs aprovar <id> producao`); não aprove por ele. Próximo passo: `/antares-pacote <id>`.
