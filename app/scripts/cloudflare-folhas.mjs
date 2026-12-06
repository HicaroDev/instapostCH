import { gerarNex } from './cloudflare-nex.mjs';

const BASE = 'Personagem Nex (mascote do InstaPost), idêntico às imagens de referência: cabeça robótica com capacete oval, olhos em arco ciano, disco lateral com anel laranja, antena fina, orbe laranja no peito, corpo chibi branco e cinza. Fundo neutro cinza-claro, iluminação de estúdio uniforme, exatamente dois braços e duas pernas, sem nenhum texto, letra ou número na imagem.';

const FOLHAS = [
  ['angulos', `Folha de modelo de personagem: o mesmo Nex em 5 vistas lado a lado, em uma linha: frontal, perfil esquerdo, perfil direito, traseira e 3/4. ${BASE}`],
  ['emocoes', `Folha de expressões: o mesmo Nex, cabeça e busto, em uma grade de 2 linhas por 4 colunas, 8 expressões: curioso, animado, pensativo, confiante, surpreso, piscando, orgulhoso, sério. ${BASE}`],
  ['acessorios', `Folha de acessórios: o mesmo Nex ao lado de 5 acessórios, cada um em um cenário pequeno: capacete de obra, óculos de realidade aumentada, escudo de energia laranja, tablet com luz ciano, prancheta com régua a laser. ${BASE}`],
];

for (const [nome, prompt] of FOLHAS) {
  const r = await gerarNex(prompt, `app/pacotes/folhas-nex/${nome}.png`, 1344, 768);
  console.log(JSON.stringify({ nome, ...r }));
}
