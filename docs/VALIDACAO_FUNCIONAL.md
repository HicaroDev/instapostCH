# InstaPost: validação funcional e produtiva (rascunho para aprovação)

Data: 05/12/2026. Status: proposta. Nenhum item abaixo está implementado. Cada critério precisa de teste e evidência antes de ser considerado concluído.

## 1. Objetivo

A agência deve reduzir o trabalho do usuário. Ele atua no direcionamento estratégico e na aprovação final, não na supervisão de cada etapa. O diferencial é aprender com a marca e com as correções, e não apenas gerar imagens.

## 2. Funcionalidades a validar

| Funcionalidade | Resultado esperado |
|---|---|
| Aprendizado da marca | Ensinar uma vez e reutilizar de forma permanente. |
| Memória de correções | Não repetir erros já corrigidos. |
| Referências visuais | Interpretar o estilo sem copiar o layout. |
| Criatividade | Conceitos e composições originais. |
| Planejamento | Campanhas e calendários coerentes. |
| Copywriting | Textos profissionais e contextualizados. |
| Design | Artes prontas para publicação. |
| Reels | Roteiro, cenas, áudio, legendas e vídeo, conforme as ferramentas disponíveis. |
| Autocorreção | Erros identificados e corrigidos antes da entrega. |
| Produção em escala | Lote de 30 conteúdos sem orientação individual. |
| Consistência | Mesmo padrão do primeiro ao último conteúdo. |
| Aprendizado contínuo | Aprovações, rejeições e feedbacks incorporados. |

## 3. Fluxo de produção

1. Solicitação do usuário (ex.: "produza 30 conteúdos para a NEX").
2. Consulta à memória permanente: marca, referências, preferências, correções e histórico.
3. Planejamento estratégico e editorial: temas, objetivos e formatos.
4. Produção: diretor criativo, copywriter, designer e produtor audiovisual.
5. Auditoria automática sobre os arquivos efetivamente produzidos (não sobre o prompt).
6. Autocorreção dentro de limites definidos.
7. Entrega final: conteúdos prontos para aprovação.
8. Registro de decisões e feedbacks na memória de aprendizado.

## 4. Memórias necessárias

Todas devem ser persistentes, versionadas e recuperadas automaticamente, inclusive em nova sessão ou com outro modelo de IA. Não podem depender da memória de uma conversa.

- **Brand Memory:** logotipo, cores, tipografias, posicionamento, público, tom de voz e restrições.
- **Creative Memory:** estilos aprovados, referências, técnicas de composição e preferências estéticas.
- **Learning Memory:** correções, erros recorrentes, motivos de rejeição e regras aprendidas.
- **Production Memory:** histórico de artes, roteiros, campanhas, layouts e conteúdos publicados.
- **Performance Memory:** engajamento, alcance, conversões e desempenho dos conceitos.

## 5. Testes de validação funcional (VF)

| Teste | Critério de aprovação |
|---|---|
| VF-01 Persistência | Reiniciar o sistema sem perder o aprendizado. |
| VF-02 Originalidade | 10 artes distintas com a mesma identidade visual. |
| VF-03 Aprendizado | Corrigir um erro e não repeti-lo em produções equivalentes. |
| VF-04 Autonomia | Produzir um lote sem pedir dados já cadastrados. |
| VF-05 Consistência | 30 conteúdos mantendo o padrão da marca. |
| VF-06 Autocorreção | Erros detectados e corrigidos automaticamente. |
| VF-07 Reels | Vídeo reproduzível, e não apenas o roteiro. |
| VF-08 Design | Arte renderizada validada visualmente, e não só o prompt. |
| VF-09 Multiclientes | Nenhuma informação de uma marca aparece em outra. |
| VF-10 Continuidade | Retomar uma produção interrompida sem começar do zero. |
| VF-11 Regressão | Atualizações não removem funcionalidades aprovadas. |
| VF-12 Eficiência | Tempo, custo e intervenções humanas por conteúdo medidos. |

## 6. Indicadores iniciais (sujeitos a calibração com dados reais)

- Aprovação na primeira entrega: ≥ 90%.
- Demais indicadores: pendentes (a mensagem recebida foi interrompida nesse ponto).

## 7. Pendências

- Confirmar se a lista de indicadores tem outros itens além do primeiro.
- As edições de código em `C:\DEV\instaPost` seguem bloqueadas pelo classificador de permissões. Sem liberação, os testes VF-01 a VF-12 não podem ser executados contra o código.
