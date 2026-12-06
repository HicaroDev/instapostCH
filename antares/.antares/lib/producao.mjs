// Orquestração da produção de um item: roteiro -> voz -> visual por formato -> render.
// Duas fases: a narração (midia/narracao/ + midia/narracao.json) sobrevive entre rodadas e
// é o que o agente usa para pedir os clipes ao Nimo; o render reaproveita as vozes.
import { existsSync, mkdirSync, rmSync, writeFileSync, readFileSync } from 'node:fs';
import { join, isAbsolute, extname, relative } from 'node:path';
import { caminhos } from './canal.mjs';
import { lerRoteiro, validarRoteiro } from './roteiro.mjs';
import { lerFontes } from './risco.mjs';
import { lerCreditos, registrarCreditos } from './creditos.mjs';
import { carregarAdaptador } from './adaptadores.mjs';
import { info, blocosDeLegenda, paraSegundos } from './midia.mjs';
import { limparAcabamento } from './acabamento.mjs';
import { falhar } from './erros.mjs';
import { aviso } from './cli.mjs';

const IMAGEM = /\.(png|jpe?g|webp)$/i;
const TOLERANCIA_CLIPE_SEG = 0.1;

function resolverNaPasta(pasta, arq) {
  return isAbsolute(arq) ? arq : join(pasta, arq);
}

const relativo = (de, arq) => relative(de, arq).replace(/\\/g, '/');

// Checagens que não gastam nada: roteiro válido, fontes com arquivo, teto e crédito.
export function checarAntes(raiz, id, canal, { fontes: checarFontes = true } = {}) {
  const pasta = caminhos(raiz).item(id);
  const roteiro = lerRoteiro(raiz, id);
  const fontes = lerFontes(raiz, id);
  const erros = validarRoteiro(roteiro, { canal, fontes });
  const teto = erros.find(e => e.codigo === 'trecho_acima_do_teto');
  if (teto) falhar('trecho_acima_do_teto', `Cena ${teto.cena}: ${teto.mensagem} Devolva ao Roteirista para encurtar.`, { cena: teto.cena });
  if (erros.length) falhar('roteiro_invalido', 'O roteiro não passa na validação; rode /antares-roteiro.', erros);
  const porFonte = new Map(((fontes && fontes.fontes) || []).map(f => [f.id, f]));
  if (checarFontes) {
    const creditos = lerCreditos(pasta).creditos;
    for (const c of roteiro.cenas.filter(x => x.tipo_midia === 'fonte')) {
      const f = porFonte.get(c.fonte_ref);
      if (!f.arquivo || !existsSync(resolverNaPasta(pasta, f.arquivo))) falhar('fonte_sem_arquivo', `Cena ${c.id}: a fonte ${f.id} ainda não tem arquivo (obtenção ${f.obtencao || 'pendente'}). Salve o arquivo em midia/fontes/ e registre em fontes.yaml.`, { cena: c.id, fonte: f.id });
      if (!creditos.some(x => x.fonte_ref === f.id)) falhar('credito_ausente', `Cena ${c.id}: a fonte ${f.id} não tem crédito em midia/creditos.yaml. Rode fontes.mjs concluir.`, { cena: c.id, fonte: f.id });
    }
  }
  return { pasta, roteiro, fontes, porFonte };
}

// Gera (ou reaproveita) a voz de cada cena narrada. A voz é refeita só se o texto ou a voz mudarem.
export async function narrar(canal, pasta, roteiro) {
  const ad = canal.producao.adaptadores;
  const dir = join(pasta, 'midia', 'narracao');
  const indice = join(pasta, 'midia', 'narracao.json');
  const anteriores = new Map((existsSync(indice) ? JSON.parse(readFileSync(indice, 'utf8')) : []).map(n => [n.cena, n]));
  const voz = `${ad.voz.provedor}:${ad.voz.voz_id || ''}`;
  let adaptador = null;
  const lista = [];
  for (const c of roteiro.cenas.filter(x => x.tipo_midia !== 'fonte')) {
    const ant = anteriores.get(c.id);
    if (ant && ant.texto === c.narracao && ant.voz === voz && existsSync(join(pasta, ant.arquivo))) { lista.push(ant); continue; }
    adaptador = adaptador || await carregarAdaptador('voz', ad.voz.provedor);
    aviso(`narração ${c.id}`);
    const v = await adaptador.gerar(c.narracao, ad.voz.voz_id || null, canal.identidade.idioma, { dir, nome: c.id });
    lista.push({ cena: c.id, arquivo: relativo(pasta, v.arquivo), duracao_seg: Math.round(v.duracaoSeg * 1000) / 1000, texto: c.narracao, voz });
  }
  mkdirSync(join(pasta, 'midia'), { recursive: true });
  writeFileSync(indice, JSON.stringify(lista, null, 2) + '\n', 'utf8');
  return lista;
}

// Clipe da cena: midia/clipes/<cena>.mp4 (ou o caminho em "clipe") e a variante 9:16 <nome>.vertical.mp4.
function arquivosDoClipe(pasta, c) {
  const principal = resolverNaPasta(pasta, c.clipe || `midia/clipes/${c.id}.mp4`);
  return { principal, vertical: principal.replace(/\.mp4$/i, '') + '.vertical.mp4' };
}

// Clipes que faltam, com o que o agente precisa para pedi-los: duração e áudio da narração.
export function clipesPendentes(raiz, pasta, roteiro, narracao, formatos) {
  const porCena = new Map(narracao.map(n => [n.cena, n]));
  const soVertical = !formatos.includes('horizontal');
  const pendentes = [];
  for (const c of roteiro.cenas.filter(x => x.tipo_midia === 'clipe')) {
    const { principal, vertical } = arquivosDoClipe(pasta, c);
    if (existsSync(principal) || (soVertical && existsSync(vertical))) continue;
    const n = porCena.get(c.id);
    pendentes.push({
      cena: c.id, duracao_seg: n.duracao_seg, formato: soVertical ? '9:16' : '16:9', gerador: c.gerador,
      arquivo: relativo(raiz, soVertical ? vertical : principal), audio: relativo(raiz, join(pasta, n.arquivo)),
      texto: c.narracao, descricao_visual: c.descricao_visual || null,
    });
  }
  return pendentes;
}

// Seções no formato .secoes.json do EDITEX; cenas seguidas com a mesma secao viram uma seção só.
function secoesDoRender(linhaFmt, cenas, video, duracao) {
  const porId = new Map(cenas.map(c => [c.id, c]));
  const secoes = [];
  for (const t of linhaFmt) {
    const tipo = porId.has(t.cena) ? porId.get(t.cena).secao : null;
    if (!tipo) continue;
    const ult = secoes[secoes.length - 1];
    if (ult && ult.tipo === tipo && ult.fim === t.inicio) ult.fim = t.fim;
    else secoes.push({ tipo, nome: t.cena, inicio: t.inicio, fim: t.fim });
  }
  return { video, duracao, secoes, pontos: [] };
}

async function modoDeck(raiz, canal, pasta, roteiro, formatos) {
  const animacao = await carregarAdaptador('animacao', canal.producao.adaptadores.animacao.provedor);
  const render = await carregarAdaptador('render', canal.producao.adaptadores.render.provedor);
  const trab = join(pasta, 'midia', 'cenas');
  mkdirSync(trab, { recursive: true });
  const bruto = await animacao.renderizarDeck(raiz, roteiro.mira_deck, join(trab, 'deck-mira.mp4'));
  const dur = info(bruto).duracao;
  const saidas = {};
  const linha = {};
  mkdirSync(join(pasta, 'render'), { recursive: true });
  for (const f of formatos) {
    saidas[f] = render.reenquadrar(bruto, f, join(pasta, 'render', `${f}.mp4`), { dir: trab });
    linha[f] = [{ cena: 'deck', inicio: 0, fim: dur, tipo_midia: 'mira', risco: null }];
  }
  registrarCreditos(pasta, [{ arquivo: 'midia/cenas/deck-mira.mp4', tipo: 'animacao', titular: 'Mira (mira-history)', origem: roteiro.mira_deck, licenca: 'gerado pelo canal' }]);
  return { saidas, linha, audioTotal: dur, avisos: [] };
}

const ehModoDeck = (canal, roteiro) => canal.producao.motor_video === 'mira' && !!roteiro.mira_deck;

// Fase 1: só as vozes. Devolve a narração e os clipes que ainda faltam.
export async function produzirNarracao(raiz, id, canal) {
  const { pasta, roteiro } = checarAntes(raiz, id, canal, { fontes: false });
  if (ehModoDeck(canal, roteiro)) return { narracao: [], clipes_pendentes: [], mensagem: 'Modo deck do Mira: a narração é do próprio Mira.' };
  const narracao = await narrar(canal, pasta, roteiro);
  return { narracao, clipes_pendentes: clipesPendentes(raiz, pasta, roteiro, narracao, canal.producao.formatos) };
}

export async function produzir(raiz, id, canal) {
  const { pasta, roteiro, porFonte } = checarAntes(raiz, id, canal);
  const formatos = canal.producao.formatos;
  const ad = canal.producao.adaptadores;
  let resultado;
  if (ehModoDeck(canal, roteiro)) {
    limparAcabamento(pasta);
    resultado = await modoDeck(raiz, canal, pasta, roteiro, formatos);
  } else {
    const narracao = await narrar(canal, pasta, roteiro);
    const pendentes = clipesPendentes(raiz, pasta, roteiro, narracao, formatos);
    if (pendentes.length) {
      falhar('clipe_sem_arquivo', `Faltam ${pendentes.length} clipe(s): ${pendentes.map(p => `${p.cena} (${p.duracao_seg}s, ${p.formato}) em ${p.arquivo}`).join('; ')}. Gere cada um com o áudio e a duração indicados e rode a produção de novo.`,
        { ...pendentes[0], pendentes });
    }
    const vozDaCena = new Map(narracao.map(n => [n.cena, n]));
    const broll = await carregarAdaptador('broll', ad.broll.provedor);
    const cartela = await carregarAdaptador('broll', 'cartela');
    const render = await carregarAdaptador('render', ad.render.provedor);
    limparAcabamento(pasta);
    const trab = join(pasta, 'midia', 'cenas');
    rmSync(trab, { recursive: true, force: true });
    mkdirSync(trab, { recursive: true });
    const creditosNovos = [];
    const avisos = [];
    const planos = [];
    let i = 0;
    for (const c of roteiro.cenas) {
      i++;
      aviso(`cena ${i}/${roteiro.cenas.length} (${c.id}, ${c.tipo_midia})`);
      const plano = { cena: c, audio: null, duracao: null, visual: {}, recorteInicio: 0, credito: null, risco: null };
      if (c.tipo_midia === 'fonte') {
        const f = porFonte.get(c.fonte_ref);
        const arq = resolverNaPasta(pasta, f.arquivo);
        const inf = info(arq);
        const durTrecho = f.trecho && f.trecho.duracao_seg;
        plano.duracao = durTrecho || inf.duracao;
        if (durTrecho && inf.duracao > durTrecho + 1 && f.trecho.inicio) plano.recorteInicio = paraSegundos(f.trecho.inicio);
        plano.credito = `Fonte: ${f.titular}${f.url ? ` (${new URL(f.url).host})` : ''}`;
        plano.risco = f.risco;
        for (const fmt of formatos) plano.visual[fmt] = { arquivo: arq, imagem: IMAGEM.test(arq), enquadramento: 'desfocado' };
      } else {
        const v = vozDaCena.get(c.id);
        plano.audio = join(pasta, v.arquivo);
        plano.duracao = v.duracao_seg;
        if (c.tipo_midia === 'clipe') {
          // A narração manda: clipe longo é cortado e clipe curto congela o último quadro (montarCena).
          const { principal, vertical } = arquivosDoClipe(pasta, c);
          const usados = new Set();
          for (const fmt of formatos) {
            const arq = fmt === 'vertical' && existsSync(vertical) ? vertical : existsSync(principal) ? principal : vertical;
            const enquadramento = fmt === 'horizontal' || arq === vertical ? 'corte' : 'desfocado';
            plano.visual[fmt] = { arquivo: arq, imagem: false, enquadramento };
            usados.add(arq);
          }
          for (const arq of usados) {
            const d = info(arq).duracao;
            if (d < plano.duracao - TOLERANCIA_CLIPE_SEG) avisos.push(`clipe_curto: cena ${c.id} tem clipe de ${d.toFixed(2)}s para ${plano.duracao.toFixed(2)}s de narração (${relativo(pasta, arq)}); o último quadro fica congelado.`);
            creditosNovos.push({ arquivo: relativo(pasta, arq), tipo: 'animacao', titular: 'Nimo', origem: `gerador: ${c.gerador}`, licenca: 'gerado pelo canal' });
          }
        } else {
          for (const fmt of formatos) {
            const opts = { dir: trab, nome: `${c.id}-${fmt}-visual`, raiz, fonteLegenda: canal.producao.fonte_legenda };
            if (c.tipo_midia === 'mira') {
              const anim = await carregarAdaptador('animacao', ad.animacao.provedor);
              const r = await anim.gerar(c.descricao_visual, plano.duracao, fmt, { ...opts, deck: roteiro.mira_deck, cenaId: c.id });
              plano.visual[fmt] = { arquivo: r.arquivo, imagem: false, enquadramento: fmt === 'vertical' ? 'desfocado' : 'corte' };
            } else if (c.tipo_midia === 'imagem' && c.descricao_visual && IMAGEM.test(c.descricao_visual) && existsSync(resolverNaPasta(pasta, c.descricao_visual))) {
              plano.visual[fmt] = { arquivo: resolverNaPasta(pasta, c.descricao_visual), imagem: true, enquadramento: 'desfocado' };
            } else {
              const prov = c.tipo_midia === 'broll' ? broll : cartela;
              const r = await prov.buscar(c.descricao_visual || c.narracao, plano.duracao, fmt, { ...opts, texto: c.tipo_midia === 'texto' ? c.descricao_visual : undefined });
              plano.visual[fmt] = { arquivo: r.arquivo, imagem: IMAGEM.test(r.arquivo), enquadramento: 'corte' };
              if (r.licenca !== 'gerado-localmente') creditosNovos.push({ arquivo: `midia/cenas/${r.arquivo.split(/[\\/]/).pop()}`, tipo: 'broll', titular: r.titular || null, origem: r.fonte, licenca: r.licenca });
            }
          }
        }
      }
      planos.push(plano);
    }
    mkdirSync(join(pasta, 'render'), { recursive: true });
    const saidas = {};
    const linha = {};
    for (const fmt of formatos) {
      let t = 0;
      linha[fmt] = [];
      const cenas = planos.map(p => {
        const legendas = fmt === 'vertical' && p.cena.tipo_midia !== 'fonte' ? blocosDeLegenda(p.cena.narracao, p.duracao) : [];
        linha[fmt].push({ cena: p.cena.id, inicio: Math.round(t * 1000) / 1000, fim: Math.round((t + p.duracao) * 1000) / 1000, tipo_midia: p.cena.tipo_midia, risco: p.risco, secao: p.cena.secao || null });
        t += p.duracao;
        return { nome: p.cena.id, visual: p.visual[fmt].arquivo, visualEhImagem: p.visual[fmt].imagem, audio: p.audio, duracao: p.duracao,
          recorteInicio: p.recorteInicio, enquadramento: p.visual[fmt].enquadramento, legendas, credito: p.credito };
      });
      const musica = canal.producao.musica ? resolverNaPasta(raiz, canal.producao.musica) : null;
      const r = await render.montar(cenas, fmt, { dir: trab, saida: join(pasta, 'render', `${fmt}.mp4`), fonteLegenda: canal.producao.fonte_legenda, musica: musica && existsSync(musica) ? musica : null });
      saidas[fmt] = r.arquivo;
    }
    if (creditosNovos.length) registrarCreditos(pasta, creditosNovos);
    if (canal.producao.musica) registrarCreditos(pasta, [{ arquivo: canal.producao.musica, tipo: 'musica', titular: null, origem: canal.producao.musica, licenca: 'informada pelo canal' }]);
    resultado = { saidas, linha, audioTotal: planos.reduce((s, p) => s + p.duracao, 0), avisos };
  }
  writeFileSync(join(pasta, 'render', 'linha-do-tempo.json'), JSON.stringify(resultado.linha, null, 2) + '\n', 'utf8');
  const avisos = [...resultado.avisos];
  const formatosSaida = {};
  for (const [fmt, arq] of Object.entries(resultado.saidas)) {
    const inf = info(arq);
    const duracao = Math.round(inf.duracao * 100) / 100;
    formatosSaida[fmt] = { arquivo: arq, duracao, largura: inf.largura, altura: inf.altura };
    const secoes = secoesDoRender(resultado.linha[fmt], roteiro.cenas || [], `${fmt}.mp4`, duracao);
    writeFileSync(join(pasta, 'render', `${fmt}.secoes.json`), JSON.stringify(secoes, null, 1) + '\n', 'utf8');
    const alvo = canal.producao.duracao_alvo_seg && canal.producao.duracao_alvo_seg[fmt];
    if (alvo && inf.duracao > alvo * 1.1) avisos.push(`audio_acima_do_alvo: ${fmt} tem ${Math.round(inf.duracao)}s para alvo de ${alvo}s. Peça ao Roteirista para encurtar cenas (a voz não é acelerada).`);
  }
  return { formatos: formatosSaida, avisos, extensao: extname(Object.values(resultado.saidas)[0]), acabamento_pendente: !!canal.producao.acabamento };
}
