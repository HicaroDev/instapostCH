// Voz padrão: edge-tts (vozes neurais gratuitas, mesmo motor do Mira).
import { join } from 'node:path';
import { mkdirSync, writeFileSync, existsSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { duracao } from '../../core/midia.mjs';
import { falhar } from '../../core/erros.mjs';

const VOZ_POR_IDIOMA = {
  'pt-BR': 'pt-BR-ThalitaMultilingualNeural',
  'en-US': 'en-US-AndrewMultilingualNeural',
  'es-ES': 'es-ES-XimenaMultilingualNeural',
  'fr-FR': 'fr-FR-VivienneMultilingualNeural',
  'de-DE': 'de-DE-SeraphinaMultilingualNeural',
};

export function vozPadrao(idioma) {
  return VOZ_POR_IDIOMA[idioma] || null;
}

function rodar(args) {
  for (const [cmd, pre] of [['edge-tts', []], ['python', ['-m', 'edge_tts']], ['python3', ['-m', 'edge_tts']]]) {
    const r = spawnSync(cmd, [...pre, ...args], { encoding: 'utf8', timeout: 180000 });
    if (r.error && r.error.code === 'ENOENT') continue;
    if (r.status === 0) return;
    if (/No module named/.test(r.stderr || '')) continue;
    falhar('voz_indisponivel', `edge-tts falhou: ${(r.stderr || '').trim().split('\n').pop()}`);
  }
  falhar('voz_indisponivel', 'edge-tts não está instalado. Instale com: pip install edge-tts (ou troque o provedor de voz no canal.yaml).');
}

export async function gerar(texto, voz, idioma, { dir, nome = 'voz' }) {
  const v = voz || vozPadrao(idioma);
  if (!v) falhar('voz_nao_configurada', `Sem voz padrão para o idioma ${idioma}. Defina producao.adaptadores.voz.voz_id no canal.yaml.`);
  mkdirSync(dir, { recursive: true });
  const txt = join(dir, `${nome}.txt`);
  const arquivo = join(dir, `${nome}.mp3`);
  writeFileSync(txt, String(texto), 'utf8');
  rodar(['--voice', v, '--file', txt, '--write-media', arquivo]);
  if (!existsSync(arquivo)) falhar('voz_indisponivel', 'edge-tts não gerou o áudio.');
  return { arquivo, duracaoSeg: duracao(arquivo) };
}
