// Redator de segredos: toda saída dos scripts passa por aqui (RN-01 da feature 002).
const SUBSTITUICOES = [
  [/ya29\.[A-Za-z0-9._-]+/g, '***'],                         // access token do Google
  [/1\/\/[A-Za-z0-9._-]+/g, '***'],                          // refresh token do Google
  [/GOCSPX-[A-Za-z0-9_-]+/g, '***'],                         // client secret de app desktop
  [/upload_id=[A-Za-z0-9._-]+/g, 'upload_id=***'],           // URI de sessão de upload resumível
  [/("(?:client_secret|refresh_token|access_token|api_key|chave)"\s*:\s*")[^"]*(")/g, '$1***$2'],
  [/(Bearer\s+)[A-Za-z0-9._-]+/g, '$1***'],
];

const valores = new Set();

// Registra um valor lido do disco (ex.: chave de provedor) para ser mascarado também.
export function registrarSegredo(valor) {
  if (typeof valor === 'string' && valor.length >= 6) valores.add(valor);
}

export function redigir(texto) {
  let t = String(texto);
  for (const v of valores) t = t.split(v).join('***');
  for (const [padrao, troca] of SUBSTITUICOES) t = t.replace(padrao, troca);
  return t;
}
