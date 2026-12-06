import { mkdirSync, writeFileSync } from 'node:fs';

const key = process.env.GEMINI_API_KEY;
if (!key) throw new Error('GEMINI_API_KEY ausente');

const prompt = `Generate a single full-body frontal hero portrait of Nex, the original InstaPost mascot. Semi-realistic 3D anime mini hero, large expressive eyes, compact confident body, smooth lightweight technological armor, navy blue base #0B1F33, orange glow accents #FF7A00, cyan holographic accents #00C8FF, light neutral highlights #E7EAF0. Nex is friendly, curious, intelligent and approachable, not threatening. Add a small floating cyan neural-network hologram near the head and a subtle glowing tablet, representing AI and automation. Cinematic high-contrast lighting, dark navy studio background, orange and cyan rim lights, centered composition, clean silhouette, no text, no logo, no watermark except the model's required watermark. Full character visible from head to feet, front view, consistent character-sheet quality.`;

const response = await fetch('https://generativelanguage.googleapis.com/v1beta/models/gemini-3-pro-image:generateContent', {
  method: 'POST',
  headers: { 'content-type': 'application/json', 'x-goog-api-key': key },
  body: JSON.stringify({
    contents: [{ parts: [{ text: prompt }] }],
    generationConfig: {
      responseModalities: ['TEXT', 'IMAGE'],
      imageConfig: { aspectRatio: '9:16', imageSize: '1K' }
    }
  })
});
const body = await response.json();
if (!response.ok) throw new Error(JSON.stringify(body));
const parts = body.candidates?.[0]?.content?.parts || [];
const image = parts.find(p => p.inlineData?.data);
if (!image) throw new Error('Resposta sem imagem: ' + JSON.stringify(body));
const dir = 'app/assets/nex';
mkdirSync(dir, { recursive: true });
const ext = image.inlineData.mimeType === 'image/png' ? 'png' : 'jpg';
const file = `${dir}/nex-front-hero.${ext}`;
writeFileSync(file, Buffer.from(image.inlineData.data, 'base64'));
console.log(JSON.stringify({ file, mimeType: image.inlineData.mimeType, bytes: Buffer.byteLength(image.inlineData.data, 'base64') }));
