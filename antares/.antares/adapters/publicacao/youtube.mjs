// Adaptador de publicação do YouTube. Outras plataformas (fora do escopo da v1)
// implementariam a mesma função publicar().
import { subirFormato, operacoesPendentes } from '../../lib/upload.mjs';

export const plataforma = 'youtube';

export async function publicar(raiz, id, formato, opcoes) {
  return subirFormato(raiz, id, formato, opcoes);
}

export { operacoesPendentes };
