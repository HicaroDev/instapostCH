// Gate de risco usado na transição empacotado -> agendado, pela Fila e pelo Publicador.
// Vale sempre que o item tiver fontes.yaml; sem fontes reais, nada bloqueia.
import { lerFontes, verificarGate } from './risco.mjs';

export function gateDoCanal(raiz, canal) {
  return item => {
    if (!canal || !canal.fontes) return { bloqueado: false, motivos: [] };
    return verificarGate(item, lerFontes(raiz, item.id), canal);
  };
}
