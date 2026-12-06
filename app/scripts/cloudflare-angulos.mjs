import { gerarNex } from './cloudflare-nex.mjs';
import { existsSync } from 'node:fs';

const BASE = 'Personagem Nex (mascote do InstaPost), idêntico às imagens de referência em todos os detalhes: capacete oval branco com visor escuro e olhos em arco ciano, antena fina no topo, disco lateral com anel laranja em cada lado, placa laranja no topo do capacete, corpo chibi branco e cinza com juntas cinza-escuro, orbe laranja brilhante no peito, exatamente dois braços e duas pernas, sem membros extras, sem nenhum texto, letra ou número, sem painéis holográficos, sem telas, sem objetos ao redor. Fundo cinza neutro uniforme, iluminação de estúdio, corpo inteiro visível, de pé.';

const VISTAS = [
  ['01-frontal', 'vista frontal, de frente para a câmera'],
  ['02-frontal-3-4-esquerda', 'vista 3/4 frontal, girado 45 graus para a esquerda'],
  ['03-perfil-esquerdo', 'vista de perfil esquerdo, 90 graus, mostrando a antena e o disco lateral'],
  ['04-costas-3-4-esquerda', 'vista 3/4 traseira, girado 135 graus para a esquerda, de costas'],
  ['05-costas', 'vista traseira, de costas para a câmera, mostrando a antena e a nuca'],
  ['06-costas-3-4-direita', 'vista 3/4 traseira, girado 225 graus, de costas para a direita'],
  ['07-perfil-direito', 'vista de perfil direito, 270 graus, mostrando a antena e o disco lateral'],
  ['08-frontal-3-4-direita', 'vista 3/4 frontal, girado 315 graus para a direita'],
  ['09-plongee', 'vista de cima, câmera alta olhando para baixo, 3/4 frontal'],
  ['10-contra-plongee', 'vista de baixo, câmera baixa olhando para cima, 3/4 frontal'],
  ['11-close-cabeca', 'close-up da cabeça e busto, de frente, mostrando o visor, os olhos e a antena com nitidez'],
  ['12-close-cabeca-perfil', 'close-up da cabeça e busto, perfil lateral, mostrando o disco lateral e a antena'],
];

for (const [nome, vista] of VISTAS) {
  const dest = `app/pacotes/folhas-nex/angulos-12/${nome}.png`;
  if (existsSync(dest)) continue;
  const r = await gerarNex(`${vista}. ${BASE}`, dest, 768, 768);
  console.log(JSON.stringify({ nome, status: r.status, erros: r.erros }));
}
