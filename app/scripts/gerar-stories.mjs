import { mkdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';

const key = process.env.GEMINI_API_KEY;
if (!key) throw new Error('GEMINI_API_KEY ausente');

const REF = 'app/pacotes/imagens/I001/art.jpg';
const OUT = 'app/pacotes/stories-2026-11-24';
const MODEL = 'gemini-3-pro-image';
const only = process.argv[2] ? process.argv[2].split(',') : null;

const STYLE = `Personagem Nex (mascote do InstaPost): mantenha exatamente a identidade da imagem de referência — cabeça robótica com capacete oval fechado, olhos em arco brilhantes, disco lateral com anel laranja, antena fina, corpo chibi branco/cinza-claro com juntas cinza-escuro e orbe laranja no peito. Paleta: #E7EAF0 branco, #182431 cinza-escuro, #FF7A00 laranja, #00C8FF ciano, #0B1F33 azul-marinho de fundo. Iluminação cinematográfica, contraste alto, sem texto legível, sem logo, sem rosto humano. Formato vertical 9:16 para story.`;

const ITEMS = [
  ['S01', 'Ferramenta da semana: Nex apresenta uma IA útil segurando um tablet com luz ciano'],
  ['S02', 'Erro comum de quem começa em programação: Nex olha um código com um bug destacado em laranja'],
  ['S03', 'Enquete: IA vai substituir engenheiro? Nex com dois holopainéis, um verde e um vermelho'],
  ['S04', 'Bastidor: Nex montando um holograma de rede neural na oficina'],
  ['S05', 'Frase motivacional com exemplo técnico: Nex sentado observando uma planta 3D holográfica, pose pensativa'],
  ['S06', 'Você sabia? Nex apontando para um modelo BIM 3D de prédio flutuando'],
  ['S07', 'Dica de cibersegurança: Nex com escudo de energia laranja e cadeado luminoso'],
  ['S08', 'Mito ou verdade: Nex com uma interrogação holográfica sobre IA'],
  ['S09', 'Antes e depois de uma planta 3D: Nex entre duas plantas, uma cinza e uma colorida'],
  ['S10', 'Pergunta para a audiência: Nex com balão de fala holográfico com um ponto de interrogação'],
  ['S11', 'Mini tutorial de prompt: Nex digitando em um teclado holográfico com linhas de texto ciano'],
  ['S12', 'Frase de impacto sobre construir o futuro: Nex de pé num horizonte ao nascer do sol, pose de destaque'],
  ['S13', 'Quiz: a imagem é IA ou foto real? Nex com lupa holográfica'],
  ['S14', 'Ferramenta gratuita para revisar projeto: Nex com prancheta e régua laser'],
  ['S15', 'Por que a programação mudou: Nex olhando linhas de código subindo como uma linha do tempo'],
  ['S16', 'Checklist de segurança digital de fim de semana: Nex com uma lista holográfica de checagem'],
  ['S17', 'Resposta a uma dúvida da audiência: Nex com um livro holográfico aberto'],
  ['S18', 'Motivação de segunda-feira: Nex plantando uma pequena muda de árvore em uma base tecnológica'],
  ['S19', 'Comparativo de duas ferramentas: Nex entre dois painéis holográficos lado a lado'],
  ['S20', 'Convite para mandar dúvida: Nex acenando com balão de fala holográfico'],
  ['S21', 'Dia a dia de quem trabalha com tecnologia e obra: Nex com capacete de proteção e tablet'],
  ['C01-1', 'Carrossel 5 apps de IA para obra e projeto, slide 1 de 4: capa com Nex e título holográfico'],
  ['C01-2', 'Carrossel 5 apps de IA para obra e projeto, slide 2 de 4: Nex com um app de medição holográfico'],
  ['C01-3', 'Carrossel 5 apps de IA para obra e projeto, slide 3 de 4: Nex com um app de cronograma holográfico'],
  ['C01-4', 'Carrossel 5 apps de IA para obra e projeto, slide 4 de 4: Nex convidando a seguir a página'],
  ['C02-1', 'Carrossel passo a passo: abrir um IFC no navegador, slide 1 de 4: Nex com um arquivo IFC holográfico'],
  ['C02-2', 'Carrossel passo a passo: abrir um IFC no navegador, slide 2 de 4: Nex arrastando o arquivo para a tela'],
  ['C02-3', 'Carrossel passo a passo: abrir um IFC no navegador, slide 3 de 4: Nex girando um modelo 3D do prédio'],
  ['C02-4', 'Carrossel passo a passo: abrir um IFC no navegador, slide 4 de 4: Nex com polegar para cima'],
  ['C03-1', 'Carrossel 4 erros de iniciante em obras, slide 1 de 4: Nex com capacete e título de erro comum'],
  ['C03-2', 'Carrossel 4 erros de iniciante em obras, slide 2 de 4: Nex apontando uma planta com erro em laranja'],
  ['C03-3', 'Carrossel 4 erros de iniciante em obras, slide 3 de 4: Nex com lista de verificação holográfica'],
  ['C03-4', 'Carrossel 4 erros de iniciante em obras, slide 4 de 4: Nex satisfeito com a obra concluída'],
  ['C04-1', 'Carrossel 3 formas de usar IA no dia a dia, slide 1 de 4: capa com Nex e título'],
  ['C04-2', 'Carrossel 3 formas de usar IA no dia a dia, slide 2 de 4: Nex com ícone de e-mail holográfico'],
  ['C04-3', 'Carrossel 3 formas de usar IA no dia a dia, slide 3 de 4: Nex com ícone de agenda holográfica'],
  ['C04-4', 'Carrossel 3 formas de usar IA no dia a dia, slide 4 de 4: Nex convidando a salvar o post'],
];

const refB64 = readFileSync(REF).toString('base64');
const refMime = REF.toLowerCase().endsWith('.png') ? 'image/png' : 'image/jpeg';
mkdirSync(OUT, { recursive: true });

async function gerar(id, cena) {
  const dest = join(OUT, `${id}.png`);
  if (existsSync(dest)) return { id, status: 'já existe' };
  const prompt = `${STYLE}\n\nCena: ${cena}.`;
  const body = {
    contents: [{ parts: [{ inlineData: { mimeType: refMime, data: refB64 } }, { text: prompt }] }],
    generationConfig: { responseModalities: ['TEXT', 'IMAGE'], imageConfig: { aspectRatio: '9:16', imageSize: '1K' } },
  };
  for (let tentativa = 1; tentativa <= 2; tentativa++) {
    const res = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${MODEL}:generateContent`, {
      method: 'POST',
      headers: { 'content-type': 'application/json', 'x-goog-api-key': key },
      body: JSON.stringify(body),
    });
    const json = await res.json();
    if (res.ok) {
      const img = (json.candidates?.[0]?.content?.parts || []).find((p) => p.inlineData?.data);
      if (img) {
        writeFileSync(dest, Buffer.from(img.inlineData.data, 'base64'));
        return { id, status: 'ok' };
      }
    }
    if (tentativa === 2) return { id, status: 'falhou', erro: JSON.stringify(json).slice(0, 300) };
  }
}

const lista = ITEMS.filter(([id]) => !only || only.includes(id));
const resultados = [];
for (const [id, cena] of lista) {
  const r = await gerar(id, cena);
  resultados.push(r);
  console.log(JSON.stringify(r));
}
writeFileSync(join(OUT, 'resumo.json'), JSON.stringify(resultados, null, 2));
