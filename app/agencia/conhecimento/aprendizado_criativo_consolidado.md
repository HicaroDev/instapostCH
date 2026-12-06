# Aprendizado criativo consolidado (NEX, Missão 003)

Fonte: avaliações do Hícaro e do ChatGPT (Telegram 7187 a 7212) e testes do adaptador. Estes são aprendizados de contexto, não regras universais.

## Método
- Gerar a arte completa pelo Gemini: tipografia, composição, elementos gráficos e acabamento. Pillow só quando agregar qualidade, não como etapa obrigatória.
- Usar referências originais da biblioteca como entrada multimodal (imagens, não só descrições). Referências usadas: I001 (identidade), I007 (maquetes), I008 (aponta para circuito), I009 (revisão de projeto), I010 (painel).
- Desenvolver conceito antes de gerar: ideia, mensagem, direção e referências, registrados em CONCEITOS.md.
- Avaliar visualmente cada arte antes de entregar; descartar qualquer uma com texto inventado ou acabamento amador.
- Não apresentar imagem gerada por IA como fotografia ou acontecimento real. Marcar como ilustrativa quando necessário.

## Modelos e custos (confirmados em 06/12/2026, com ressalva)
- gemini-3-pro-image-preview (Nano Banana Pro): reserva conservadora de US$ 0,24 por imagem (preço de 4K). Os preços de imagem da tabela oficial não foram lidos verbatim; o valor vem de resumo não verificado.
- gemini-3.1-flash-image-preview (Nano Banana 2): reserva de US$ 0,151 por imagem (preço de 4K, conservador).
- gemini-2.5-flash-image: descontinuado (encerramento previsto em 15/03/2027). Não usar em produção nova.
- Teto acumulado do benchmark: US$ 5,00 (autorizado pelo Hícaro em 06/12/2026). Reserva por modelo em app/agencia/fornecedor_visual.py.

## Comparação de modelos (mesmo prompt, scrapbook)
- Pro: composição mais limpa e sem texto extra, mas com layout rígido, parecido com slide. Custo maior.
- Nano Banana 2: colagem mais densa e convincente, robô recortado como adesivo. Rabiscos sem palavras. Custo menor.
- Decisão: Nano Banana 2 para composições com colagem e acabamento de papel; Pro para render 3D e infografia técnica, onde o detalhe e o texto precisam estar mais limpos.

## Regras práticas de prompt
- Fixar todo texto da arte entre aspas, com a instrução "the only text in the image is...".
- Proibir texto extra explicitamente ("no other text", "notes must contain no words").
- Descrever o painel ou a tela com formas abstratas, sem símbolos, para evitar pontos de interrogação e letras inventadas.
- Gerar em 9:16. A saída veio em 768×1344, abaixo de 1080×1920: avaliar ampliação antes de publicar.

## Diversidade editorial
- Não concentrar a semana em revisão de texto da IA, produtividade ou BIM.
- Temas a explorar: tecnologia, novidades, ferramentas, engenharia, arquitetura, curiosidades, humor, experiências, inovação e cotidiano.

## Limites
- Gemini escreve bem o texto pedido, mas inventa textos secundários se não for proibido.
- Pro e Nano Banana 2 produzem qualidade diferente por tipo de peça; não há modelo melhor em tudo.
- Publicação exige autorização do Hícaro. Nada publicado até aqui.

## Decisão do Hícaro (06/12/2026, Telegram 7243)
- Não usar Nano Banana 2 nem Pro por padrão. Modelo padrão de geração: gemini-2.5-flash-image (US$ 0,039 por imagem).
- Motivo: na comparação com a Q2, o Hícaro considerou as duas versões equivalentes.
- Ressalva técnica: o modelo 2.5 está descontinuado (encerramento previsto em 15/03/2027). Revisar antes desta data.
- Ressalva de acabamento: a cor de destaque apareceu em "o?" no título da Q2 (2.5). Verificar em cada arte.
