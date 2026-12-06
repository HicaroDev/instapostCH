import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { gerarNex } from './cloudflare-nex.mjs';

const OUT = 'app/pacotes/stories-2026-11-25-corrigidas';

const STYLE = `Personagem Nex, mascote do InstaPost. Mantenha exatamente a identidade das imagens de referência: cabeça robótica com capacete oval, olhos em arco ciano, disco lateral com anel laranja, antena fina, orbe laranja no peito, corpo chibi branco e cinza. Cenário do mundo real (não fundo de estúdio escuro), iluminação cinematográfica, sem nenhum texto, letra ou número na imagem, sem logo, sem rosto humano. Exatamente dois braços e duas pernas, sem membros extras. Formato vertical 9:16.`;

const ITEMS = [
  ['S01', 'Ferramenta da semana: Nex apresenta uma IA útil segurando um tablet com luz ciano, em um escritório moderno'],
  ['S02', 'Erro comum de quem começa em programação: Nex olha um código com um bug destacado em laranja, em uma mesa de trabalho'],
  ['S03', 'Enquete: IA vai substituir engenheiro? Nex com dois holopainéis, um verde e um vermelho, em um canteiro de obra'],
  ['S04', 'Bastidor: Nex montando um holograma de rede neural numa oficina'],
  ['S05', 'Frase motivacional com exemplo técnico: Nex observando uma planta 3D holográfica num canteiro ao entardecer'],
  ['S06', 'Você sabia? Nex apontando para um modelo BIM 3D de prédio flutuando, numa obra'],
  ['S07', 'Dica de cibersegurança: Nex com escudo de energia laranja e cadeado luminoso, numa sala de servidores'],
  ['S08', 'Mito ou verdade: Nex com uma interrogação holográfica sobre IA, numa rua da cidade à noite'],
  ['S09', 'Antes e depois de uma planta 3D: Nex entre duas plantas, uma cinza e uma colorida, num escritório'],
  ['S10', 'Pergunta para a audiência: Nex com balão de fala holográfico, numa praça da cidade'],
  ['S11', 'Mini tutorial de prompt: Nex digitando em um teclado holográfico, numa mesa de café'],
  ['S12', 'Frase de impacto sobre construir o futuro: Nex de pé num horizonte ao nascer do sol, num terreno de obra'],
  ['S13', 'Quiz: a imagem é IA ou foto real? Nex com lupa holográfica, numa biblioteca'],
  ['S14', 'Ferramenta gratuita para revisar projeto: Nex com prancheta e régua laser, numa obra'],
  ['S15', 'Por que a programação mudou: Nex olhando linhas de código subindo como linha do tempo, num laboratório'],
  ['S16', 'Checklist de segurança digital de fim de semana: Nex com lista holográfica, numa sala de estar'],
  ['S17', 'Resposta a uma dúvida da audiência: Nex com um livro holográfico aberto, numa biblioteca'],
  ['S18', 'Motivação de segunda-feira: Nex plantando uma muda de árvore num terreno de obra ao amanhecer'],
  ['S19', 'Comparativo de duas ferramentas: Nex entre dois painéis holográficos lado a lado, numa sala de reunião'],
  ['S20', 'Convite para mandar dúvida: Nex acenando com balão de fala holográfico, numa rua de cidade'],
  ['S21', 'Dia a dia de quem trabalha com tecnologia e obra: Nex com capacete de proteção e tablet, num canteiro'],
  ['C01-1', 'Carrossel 5 apps de IA para obra e projeto, slide 1: Nex, num canteiro'],
  ['C01-2', 'Carrossel 5 apps de IA para obra e projeto, slide 2: Nex com um app de medição holográfico, num canteiro'],
  ['C01-3', 'Carrossel 5 apps de IA para obra e projeto, slide 3: Nex com um app de cronograma holográfico, num canteiro'],
  ['C01-4', 'Carrossel 5 apps de IA para obra e projeto, slide 4: Nex convidando a seguir a página, num canteiro'],
  ['C02-1', 'Passo a passo abrir um IFC no navegador, slide 1: Nex com um arquivo IFC holográfico, num escritório'],
  ['C02-2', 'Passo a passo abrir um IFC no navegador, slide 2: Nex arrastando o arquivo para uma tela, num escritório'],
  ['C02-3', 'Passo a passo abrir um IFC no navegador, slide 3: Nex girando um modelo 3D de prédio, num escritório'],
  ['C02-4', 'Passo a passo abrir um IFC no navegador, slide 4: Nex com polegar para cima, num escritório'],
  ['C03-1', 'Carrossel 4 erros de iniciante em obras, slide 1: Nex de capacete, num canteiro'],
  ['C03-2', 'Carrossel 4 erros de iniciante em obras, slide 2: Nex apontando uma planta com erro em laranja, num canteiro'],
  ['C03-3', 'Carrossel 4 erros de iniciante em obras, slide 3: Nex com lista de verificação holográfica, num canteiro'],
  ['C03-4', 'Carrossel 4 erros de iniciante em obras, slide 4: Nex satisfeito com a obra concluída, ao entardecer'],
  ['C04-1', 'Carrossel 3 formas de usar IA no dia a dia, slide 1: Nex, numa cidade'],
  ['C04-2', 'Carrossel 3 formas de usar IA no dia a dia, slide 2: Nex com ícone de e-mail holográfico, numa cidade'],
  ['C04-3', 'Carrossel 3 formas de usar IA no dia a dia, slide 3: Nex com ícone de agenda holográfica, numa cidade'],
  ['C04-4', 'Carrossel 3 formas de usar IA no dia a dia, slide 4: Nex convidando a salvar o post, numa cidade'],
];

mkdirSync(OUT, { recursive: true });
const resultados = [];
const FILTRO = process.argv[2] ? process.argv[2].split(',') : null;
for (const [id, cena] of ITEMS.filter(([id]) => !FILTRO || FILTRO.includes(id))) {
  const dest = join(OUT, `${id}.png`);
  if (existsSync(dest)) {
    resultados.push({ id, status: 'já existe' });
    continue;
  }
  const r = await gerarNex(`${STYLE}\n\nCena: ${cena}.`, dest);
  resultados.push({ id, ...r });
  console.log(JSON.stringify({ id, status: r.status, erros: r.erros }));
}
writeFileSync(join(OUT, 'resumo.json'), JSON.stringify(resultados, null, 2));
