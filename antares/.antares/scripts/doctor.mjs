#!/usr/bin/env node
// Diagnóstico da pasta do canal sem depender do npx.
//   node .antares/scripts/doctor.mjs [--online] [--json]
import { parseArgs, raizDoCanal, imprimir } from '../lib/cli.mjs';
import { diagnosticar, formatarRelatorio } from '../lib/doctor.mjs';

const { flags } = parseArgs();
const itens = await diagnosticar(raizDoCanal(flags), { online: !!flags.online });
if (flags.json) imprimir({ ok: !itens.some(i => i.obrigatorio && !i.ok), itens });
else process.stderr.write(formatarRelatorio(itens) + '\n');
process.exitCode = itens.some(i => i.obrigatorio && !i.ok) ? 1 : 0;
