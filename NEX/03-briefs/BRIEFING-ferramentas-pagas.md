# Briefing para ferramentas pagas de imagem: InstaPost

Objetivo: gerar **fundos e elementos gráficos** de qualidade profissional. O **texto será aplicado depois**, por código, com fontes reais. Por isso, todo prompt pede **imagem sem texto, sem letras e sem números**.

## 1. Regras gerais (valem para todos os modelos)

- **Sem texto na imagem.** Nada de letras, palavras, números, logos ou marcas d'água.
- **Sem marca de outras agências.** Não copiar logos, nomes ou elementos identificáveis de posts de terceiros.
- **Nex (o robô):** só aparece quando indicado. Deve seguir a **referência 1** (branco-azulado, olhos ciano em arco, aros laranja). Não mudar o visual.
- **Bom dia:** sempre com tema **Suíça** (Ticino, Lugano, Alpes, lagos, estações do ano). Sem pessoas de rosto identificável.
- **Estilo:** profissional, limpo, sem exagero. Nada chamativo ou vulgar.
- **Formatos:**
  - Story: 1080 x 1920 (9:16).
  - Feed: 1080 x 1350 (4:5).

## 2. Paleta

- Verde escuro: #143A2C
- Preto: #0E0E0E
- Dourado: #D4AF5A
- Branco e creme: #F2EADA
- Azul-caneta (texto à mão): #1E42AA

## 3. Estilos de referência (16 imagens da pasta `modelos`)

Ordem alfabética, como enviada no lote 1:

| # | Referência | Estilo |
|---|---|---|
| 1 | bom dia 02 | Fotografia de natureza com neblina, tipografia condensada grande, legenda em caixa translúcida |
| 2 | Bom dia 03 | Foto de caminhada, "BOM DIA!" em destaque, texto em caixa escura |
| 3 | Bomdia modelo01 | Cartões de clima e calendário, flores vazadas, tipografia leve |
| 4 | Elegante de ouro | Fundo escuro, moldura e detalhes dourados, tipografia serifada forte |

As demais (5 a 16) serão enviadas no próximo lote, uma por vez.

## 4. Prompts: lote 1 (fundos e elementos, sem texto)

### M1A (bom dia, story)
```
Vertical 9:16 photograph of a misty Alpine forest at dawn in Ticino, Switzerland, pine trees
emerging from fog, soft cool light, cinematic, professional photography, no text, no letters,
no numbers, no logos, no watermark, clean composition with open space in the upper third.
```

### M1B (bom dia, story)
```
Vertical 9:16 photograph of Lake Lugano at sunset, Alpine mountains silhouetted, warm golden
reflections on calm water, professional landscape photography, no text, no logos, no people,
space in the lower third for a dark band.
```

### M2A (bom dia, story)
```
Vertical 9:16 photograph of a hiker on a mountain trail in the Swiss Alps, snow-capped peaks,
soft morning light, professional photography, no text, no logos, open sky in the upper third.
```

### M2B (bom dia, story)
```
Vertical 9:16 photograph of a calm Swiss lake at golden hour with mountains, professional
travel photography, no text, no logos, clean horizon in the middle third.
```

### M3A (bom dia, story, cartões de clima)
```
Vertical 9:16 background of soft gradient sky over a Swiss lake at dusk, muted blue to amber,
minimal and elegant, no text, no logos, no objects, space for floating UI cards.
```

### M3B (bom dia, story, cartão de estação)
```
Vertical 9:16 photograph of Alpine mountains in autumn with golden larches, professional
photography, no text, no logos, soft light, open space in the lower half.
```

### M4A (feed, elegante de ouro)
```
Square-ish 4:5 dark background, black with subtle gold radial light in the top corner,
fine gold paper texture, luxury editorial feel, no text, no logos, no objects.
```

### M4B (feed, elegante de ouro)
```
Square 1:1 photograph of a misty forest in the Swiss Alps, shot from above, professional
photography, no text, no logos, subject centered for a circular crop.
```

## 5. Scrapbook (piloto aprovado em conceito)

Conceito: **mesa de engenheiro com recortes**. Papel antigo cobrindo a folha inteira, grade de engenharia discreta, polaroids, post-its, fita adesiva e recortes de jornal. Caneta azul para o texto, traço vermelho e marca-texto.

Prompt base para o papel:
```
Full-frame flat top-down photograph of aged cream paper filling the entire image edge to edge,
very faint blueprint grid lines, subtle vintage texture, soft even light, no table, no walls,
no text, no logos, no objects.
```

Quando for pedir o Nex no papel (só quando indicado):
```
The robot character must look exactly like reference image 1: white-blue body, glowing cyan arc
eyes, orange rings on ears and joints. Small, about 15 percent of the page, bottom-left corner.
No text, no logos.
```

## 6. O que eu faço depois (não precisa pedir à ferramenta)

- Aplicar o texto com fontes reais (Gill Sans, Georgia, Segoe Script, Bahnschrift).
- Montar recortes de jornal, balões, post-its e legendas à mão.
- Gerar as variações de cada modelo para aprovação.

## 7. Entrega esperada da ferramenta

- Arquivo PNG ou JPG no formato indicado.
- Sem texto, sem marca d'água, sem logo.
- Mesma paleta do item 2.
