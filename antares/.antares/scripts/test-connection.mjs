#!/usr/bin/env node
// Testa a conexão do canal: renova o token e lê o canal autorizado.
//   node .antares/scripts/test-connection.mjs
// Saída: {"ok":true,"canal_nome","canal_id"} ou {"ok":false,"motivo","mensagem"}
import { parseArgs, raizDoCanal, imprimir } from '../lib/cli.mjs';
import { testarConexao } from '../lib/google.mjs';

const { flags } = parseArgs();
const r = await testarConexao(raizDoCanal(flags));
imprimir(r);
process.exitCode = r.ok ? 0 : 1;
