# 003 — Benchmark visual (autorizado, teto US$ 2)

Data: 2026-12-06. Autorização: Telegram 7175 (teto de US$ 2 para o benchmark, dentro do orçamento mensal de US$ 15).

## Resultado por operação

| Operação | Ferramenta | Resultado | Observação |
|---|---|---|---|
| Ambiente original, sem personagem | Gemini 2.5 Flash Image | OK | Cena realista e limpa. Saiu 1024×1024, não 9:16 (sem `imageConfig` na primeira chamada). |
| Outpainting do I006 para 9:16 | Gemini | OK | Melhor que a extensão em Pillow: cena contínua, sem costuras. A composição mudou um pouco. |
| Nova pose, I001 | Gemini | Parcial | Pose correta, mas o design mudou: visor escuro no lugar do olho com anel laranja. Texto parecido com "Omaska" no peito. |
| Nova pose, I010 | Gemini | OK (não inspecionado visualmente) | — |
| Quadro 2 da cena A (consistência) | Gemini | OK (não inspecionado visualmente) | — |
| Edição localizada: remover texto do peito | Gemini (edição por prompt, sem máscara) | Parcial | Reduziu o texto, mas ainda resta uma marca pequena. |
| Qualquer operação | Cloudflare FLUX.2 klein 4B | Não executado | Token com status `expired` (HTTP 401). Precisa de renovação pelo Hícaro. |

## Custo

- Teto: US$ 2,00.
- Reservado no livro-razão (`memoria/nex/custos_visuais.jsonl`): **US$ 0,804** (6 chamadas OK ao Gemini a US$ 0,134 cada, valor conservador).
- Custo real cobrado: **não verificado**. Precisa ser conferido no painel do Google AI.
- Cloudflare: 6 tentativas com 401, sem cobrança. Os registros iniciais foram estornados (US$ 0,0155) porque o adaptador tratava o 401 como falha de rede.
- Restante do teto: US$ 1,196.

## Limitações
- Inpainting com máscara não existe no contrato atual. A edição localizada foi feita por instrução, sem máscara.
- Consistência de personagem não ficou boa na pose do I001. Para consistência real, é preciso referência múltipla e uma checagem visual de identidade.
- Preço oficial do Gemini 2.5 Flash Image não confirmado na página da Google. O valor usado (US$ 0,134) vem de fontes secundárias e é o mais alto citado para imagens de 1K/2K.
- Comparação Gemini × Cloudflare incompleta: o Cloudflare não respondeu.

## Conhecimento adquirido
- A extensão por faixas com Pillow gera transições artificiais (avaliação do ChatGPT, registrada como técnica e estética, sem proibição universal).
- Edição por prompt com Gemini remove parte de um texto indesejado, mas não garante remoção total.
- O Gemini não respeita proporção sem `imageConfig.aspectRatio`.
