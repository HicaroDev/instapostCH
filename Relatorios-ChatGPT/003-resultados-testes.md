# 003 — Resultados dos testes

Data: 2026-12-06. Comando: `python -I -m unittest discover -s tests -p "test_*.py"`.

## Local (com os ativos)

| Resultado | Quantidade |
|---|---|
| Executados e aprovados | 44 |
| Falhas | 0 |

Composição: 37 originais (todos aprovados) + 4 do benchmark + 3 de briefing e referências.

## Clone limpo da branch (sem os ativos, sem `app/pacotes/imagens`)

Clonado de `https://github.com/HicaroDev/instapostCH.git`, branch `missao-003-recuperacao-criativa`.

| Resultado | Teste | Motivo |
|---|---|---|
| Passa | 39 | — |
| Falha | `test_agencia.Identidade.test_asset_aprovado_existe_e_tem_proporcao_original` | Esperado. O original I001 não está no repositório. A mensagem diz: "ativo essencial ausente: restaurar app/pacotes/imagens/I001/art_raw.png do armazenamento privado e conferir com: python -I ativos/verificar.py". |
| Não executado | 4 de `Benchmark003` | Esperado. Precisa do ativo I006. A classe é pulada com o motivo explícito. |

Antes da missão, o clone tinha 33 passando e 4 falhando. Agora são 39 passando, 1 falhando por ausência de ativo (com mensagem clara) e 4 não executados por ausência de ativo. Nenhum teste aparece como aprovado sem ter executado.

## Verificação de não regressão

- As 37 asserções originais continuam no código. Mudou só o que o teste aponta como ativo (fixture), a mensagem de falha da identidade e o `LOG` temporário dos gates.
- O log real de publicação (`app/pacotes/stories-publicados.log`) tem 150 linhas e hash `d1234d2a2f108e39` antes e depois de cada execução da suíte. Nenhuma linha nova foi gravada.

## Verificação do manifesto

- `python -I ativos/verificar.py` no ambiente local: 34 de 34 ativos conferem, 0 divergentes, 0 ausentes.
- No clone limpo: 34 ausentes, o que é o esperado. O verificador não tenta restaurar nada.

## Limitações
- O teste de identidade continua falhando em clone limpo. Isso é intencional: o original tem que ser restaurado, não substituído por uma fixture.
- Não há teste de qualidade estética. Os testes medem regras (contraste, área, sobreposição, existência das famílias).
