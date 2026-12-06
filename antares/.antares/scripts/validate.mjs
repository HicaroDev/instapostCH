#!/usr/bin/env node
// Valida um arquivo do canal contra o schema correspondente.
//   node .antares/scripts/validate.mjs <arquivo> [--schema canal|backlog|pacote|publicacao|fontes]
import { resolve } from 'node:path';
import { executar } from '../lib/cli.mjs';
import { lerArquivoDados } from '../lib/yaml-io.mjs';
import { validarComo, schemaPorArquivo, formatarErros } from '../lib/schema.mjs';
import { falhar } from '../lib/erros.mjs';

executar(({ pos, flags }) => {
  const arquivo = pos[0];
  if (!arquivo) falhar('uso', 'Uso: validate.mjs <arquivo> [--schema nome]');
  const nome = flags.schema || schemaPorArquivo(arquivo);
  if (!nome) falhar('schema_desconhecido', `Não sei qual schema usar para ${arquivo}. Passe --schema.`);
  const dados = lerArquivoDados(resolve(arquivo));
  const erros = validarComo(nome, dados);
  if (erros.length) falhar('invalido', `${arquivo} não segue o schema ${nome}.`, formatarErros(erros));
  return { ok: true, arquivo, schema: nome };
});
