import { gerarNex } from './cloudflare-nex.mjs';
import { existsSync } from 'node:fs';

const BASE = 'Personagem Nex (mascote do InstaPost), idêntico às imagens de referência em todos os detalhes: capacete oval branco com visor escuro, olhos ciano, antena fina no topo, disco lateral com anel laranja em cada lado, placa laranja no topo do capacete, corpo chibi branco e cinza com juntas cinza-escuro, orbe laranja no peito, exatamente dois braços e duas pernas, sem membros extras, sem nenhum texto, letra ou número, sem painéis holográficos nem telas ao redor. Fundo cinza neutro uniforme, iluminação de estúdio, corpo inteiro visível, de pé.';

const EMOCOES = [
  ['01-feliz', 'expressão feliz, olhos sorrindo em arco'],
  ['02-curioso', 'expressão curiosa, olhos levemente arqueados, cabeça inclinada'],
  ['03-animado', 'expressão animada, olhos bem abertos e brilhantes, braços levemente erguidos'],
  ['04-pensativo', 'expressão pensativa, olhos semicerrados, mão perto do queixo'],
  ['05-confiante', 'expressão confiante, olhos em arco firme, postura ereta'],
  ['06-surpreso', 'expressão surpresa, olhos arregalados e redondos'],
  ['07-piscando', 'expressão brincalhona, um olho piscando, sorriso leve'],
  ['08-orgulhoso', 'expressão orgulhosa, peito estufado, luz do orbe mais forte'],
  ['09-serio', 'expressão séria e focada, olhos retos e concentrados'],
  ['10-triste', 'expressão triste, olhos caídos, postura encolhida'],
  ['11-bravo', 'expressão brava, sobrancelhas angulosas, olhos apertados'],
  ['12-cansado', 'expressão cansada, olhos semifechados, postura relaxada'],
];

const ACESSORIOS = [
  ['01-capacete-de-obra', 'usando um capacete de obra amarelo'],
  ['02-oculos-ar', 'usando óculos de realidade aumentada com lentes ciano'],
  ['03-escudo-energia', 'segurando um escudo de energia laranja'],
  ['04-tablet', 'segurando um tablet com luz ciano'],
  ['05-prancheta-regua', 'segurando uma prancheta com régua a laser'],
  ['06-mala-viagem', 'puxando uma mala de viagem pequena'],
  ['07-passaporte-aviao', 'segurando um passaporte e um aviãozinho de papel'],
  ['08-globo-terrestre', 'segurando um globo terrestre pequeno'],
  ['09-camera-fotografica', 'segurando uma câmera fotográfica com lente grande'],
  ['10-chip-ia', 'com um chip de IA brilhante flutuando sobre a mão'],
];

for (const [pasta, lista, pre] of [['emocoes-12', EMOCOES, 'Expressão facial'], ['acessorios-10', ACESSORIOS, 'Acessório']]) {
  for (const [nome, desc] of lista) {
    const dest = `app/pacotes/folhas-nex/${pasta}/${nome}.png`;
    if (existsSync(dest)) continue;
    const r = await gerarNex(`${pre}: ${desc}. ${BASE}`, dest, 768, 768);
    console.log(JSON.stringify({ pasta, nome, status: r.status, erros: r.erros }));
  }
}
