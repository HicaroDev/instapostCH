# Metodologia permanente de direção criativa (InstaPost / NEX)

Vale para toda campanha, não só para a semana de 07/12.

## Diagnóstico de 06/12/2026 (por que a biblioteca não foi usada)
- Os scripts de produção (stories_campanha_0712.py, composicao_quarta_v2.py, conteudo_*.py) referenciavam caminhos fixos das minhas próprias gerações, não a biblioteca aprovada.
- NEX/01-modelos-artes (G1 a G4, aprovados em 03/12) e modelos/padroes (paletas, scrapbook) não estavam ligados ao pipeline.
- A regra de "toda geração nova usa imagem aprovada como referência" (modelos/padroes/nex-origem.md) não estava implementada.
- Resultado: repetição de personagem, cenário e composição.

## Regras
1. Antes de gerar, consultar app/agencia/biblioteca.py e escolher um estilo aprovado (ou registrar por que nenhum serve).
2. Usar o modelo aprovado como referência multimodal, não só o texto do prompt.
3. O Nex entra quando agrega valor à mensagem, não em toda arte. Registrar a justificativa no plano.
4. Diversificar, em cada semana, estilo, tipografia, composição, fotografia, narrativa, formato e objetivo.
5. Reaproveitar peças boas antes de gastar créditos novos.
6. Avaliação visual antes da entrega. Marcar imagens geradas por IA como ilustrativas.
7. Não inventar fatos, acontecimentos pessoais ou dados técnicos. Fatos verificáveis ou explicados como conceito.
8. Modelo padrão de geração: gemini-2.5-flash-image (decisão do Hícaro, 06/12). Pro só com aviso prévio.

## Estilos aprovados disponíveis
- bom-dia-neblina (G1), escritorio-pausa (G2), colagem-fim-de-tarde (G3), grade-dicas (G4).
- Paleta P4 (Nex) aprovada. Paletas P1 a P3, P5 e P6 são propostas.
- Scrapbook (modelos/padroes/scrapbook.md) aguarda aprovação.
