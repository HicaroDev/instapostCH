// Caminhos da pasta do canal e leitura do canal.yaml com valores padrão.
import { join } from 'node:path';
import { existsSync } from 'node:fs';
import { lerYaml } from './yaml-io.mjs';
import { validarComo, formatarErros } from './schema.mjs';
import { falhar } from './erros.mjs';

export function caminhos(raiz) {
  const dados = join(raiz, '_antares');
  return {
    raiz,
    dados,
    canal: join(dados, 'canal.yaml'),
    backlog: join(dados, 'backlog.yaml'),
    producao: join(dados, 'producao'),
    analise: join(dados, 'analise'),
    conexao: join(dados, 'conexao'),
    clientSecret: join(dados, 'conexao', 'client_secret.json'),
    token: join(dados, 'conexao', 'token.json'),
    provedores: join(dados, 'conexao', 'provedores.json'),
    cota: join(dados, 'cota.yaml'),
    instalacao: join(dados, 'instalacao.yaml'),
    titulares: join(dados, 'titulares-problematicos.yaml'),
    runtime: join(raiz, '.antares'),
    item: id => join(dados, 'producao', id),
  };
}

const PADROES = {
  producao: { fonte_conteudo: 'roteirista', musica: null, uso_nimo: 'nenhum', acabamento: null },
  publicacao: { defasagem_vertical_h: 0, categoria_id: '24' },
  fontes: { adaptadores: [] },
  youtube: { cota_uploads_dia: 100, projeto_gcp: null },
};

function mesclar(base, extra) {
  const r = { ...base };
  for (const [k, v] of Object.entries(extra || {})) {
    r[k] = v && typeof v === 'object' && !Array.isArray(v) && base[k] && typeof base[k] === 'object' ? mesclar(base[k], v) : v;
  }
  return r;
}

export function lerCanalBruto(raiz) {
  return lerYaml(caminhos(raiz).canal, null);
}

// Lê e valida o canal.yaml. Erro com código canal_ausente ou canal_invalido.
export function lerCanal(raiz) {
  const bruto = lerCanalBruto(raiz);
  if (!bruto) falhar('canal_ausente', 'Canal sem identidade: _antares/canal.yaml não existe. Rode /antares-estrategia.');
  const erros = validarComo('canal', bruto);
  if (erros.length) falhar('canal_invalido', 'canal.yaml inválido. Rode /antares-estrategia ou corrija os campos.', formatarErros(erros));
  const c = mesclar(PADROES, bruto);
  c.producao.adaptadores = mesclar({ broll: { provedor: 'cartela' }, animacao: { provedor: 'mira' }, render: { provedor: 'ffmpeg' } }, c.producao.adaptadores);
  return c;
}

export function estadoCanal(raiz) {
  const cam = caminhos(raiz);
  const bruto = lerYaml(cam.canal, null);
  const erros = bruto ? validarComo('canal', bruto) : ['ausente'];
  return { existe: !!bruto, valido: erros.length === 0, erros: bruto ? formatarErros(erros) : [] };
}

export function temConexao(raiz) {
  return existsSync(caminhos(raiz).token);
}
