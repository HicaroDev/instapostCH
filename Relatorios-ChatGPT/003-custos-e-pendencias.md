# 003 — Custos e pendências

Data: 2026-12-06.

## 1. Custos

| Item | Valor |
|---|---|
| Chamadas a Gemini | 0 |
| Chamadas a Cloudflare | 0 |
| Chamadas a qualquer API paga | 0 |
| Instalação de dependências | 0 (Pillow e unittest já estavam disponíveis) |
| Publicações | 0 |
| Consumo de créditos | 0 |
| Tempo de geração | não cronometrado |

Saldo de Cloudflare e Gemini não foi consultado.

## 2. Hyperframes R001 e R006 (investigação, sem execução)

| | R001 | R006 |
|---|---|---|
| Cenas | 5 | 5 |
| Narração (`voice.mp3`) | 25,5 s | 33,8 s |
| Animação | GSAP 3.15 via CDN (jsdelivr) | GSAP 3.15 via CDN (jsdelivr) |
| Renders existentes | 2 MP4 (11/11/2026) | 2 MP4 (11/11/2026) |

**Dependências a apresentar antes de qualquer instalação:**
- `npx hyperframes@0.9.32`: baixa o pacote da internet a cada uso. **Licença e custo: não verificados.**
- GSAP por CDN: dependência de rede no momento do render.
- Origem do `voice.mp3`: não verificada.

Nada foi instalado, renderizado ou publicado. A integração com FFmpeg, legendas e transições continua pendente.

## 3. Registro dos bloqueios no log de publicação

O arquivo `app/pacotes/stories-publicados.log` tem 150 linhas. Não foi alterado. Há 24 linhas "BLOQUEADO: sem aprovação registrada para V01.mp4. Nada publicado.", todas de execuções da suíte de teste.

**Correção ao que eu tinha informado antes:** eu disse "7 de hoje, geradas pelos meus testes". Verificando de novo, a contagem é esta:

- **17 linhas de 05/12/2026**, entre 10:43 e 20:20 (linhas 118–125 e 130–138).
- **7 linhas de 06/12/2026:**
  - 6 entre 14:03 e 14:06 (linhas 145–150), coincidem com as execuções que fiz hoje durante a análise. A mensagem é a mesma que o teste `GateVideo` produz.
  - 1 às 09:27 (linha 142), origem não verificada.

Não consigo comprovar que os sete são de teste, nem que os 17 de 05/12 são. O correto é classificá-los como **origem não confirmada** e deixar a decisão ao Hícaro.

Linha 142 (06/12, 09:27) é a única de hoje que não coincide com as minhas execuções.

Como registro separado, a classificação fica assim:
- **Coincidentes com execuções de teste de 06/12 (provável, não comprovado):** linhas 145, 146, 147, 148, 149, 150.
- **Origem não confirmada:** linhas 118–125, 130–138, 142.

Recomendação: remover ou marcar essas linhas como "execução de teste" só com autorização do Hícaro. O log é trilha de auditoria.

## 4. Pendências que dependem de decisão ou de material

1. **Matriz de 100 pontos.** Não está no contexto desta sessão. A pontuação do benchmark e a separação de validação técnica, estética, estratégica e aprovação humana ficam pendentes até o envio.
2. **Adaptadores de Gemini e Cloudflare.** Não feitos. Exigem definir contrato de entrada e saída e separar geração textual, visual e auditoria multimodal. Qualquer chamada real depende de orçamento aprovado. O limite informado anteriormente é US$ 15 por mês.
3. **Diretor criativo por IA em tempo de execução.** As decisões do benchmark foram escritas nesta sessão. Integrar um modelo de texto ao código exige Ollama em execução ou fornecedor autorizado.
4. **Aprendizado persistente entre sessões.** Não alterado.
5. **Ativos essenciais.** Decidir onde guardar os 34 ativos (armazenamento privado). Sem eles, dois testes de identidade e o benchmark não executam.
6. **Aprovações.** `app/pacotes/aprovacoes/` está vazia. Nenhuma aprovação humana registrada para as peças do benchmark.
7. **Log de publicação.** Decidir sobre as 24 linhas de bloqueio (seção 3).
8. **Afirmação do JSON de skills sobre reprovação do conceito B.** Ainda sem registro em `aprendizado.jsonl`. Confirmar se é fato (REV-VIS-113007) e registrar no arquivo de aprendizado.
9. **Rotação do token da Cloudflare.** Recomendação anterior, ainda não feita.
10. **Paleta oficial e marca "Oamoka".** Decisão do Hícaro.
11. **Fonte definitiva.** Segoe UI e Consola são provisórias.
12. **Mídia.** Nenhum MP4 foi produzido. Para o Reel de A, falta recorte 9:16 do I006.

## 5. Recomendações ao Hícaro
- Aprovar ou recusar a seleção técnica (B para carrossel e Story; A como candidata a Reel).
- Decidir o destino do log de publicação.
- Decidir onde guardar os ativos essenciais.
- Autorizar, ou não, o orçamento para adaptadores de geração.
