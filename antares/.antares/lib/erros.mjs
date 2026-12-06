// Erro com código estável, para os agentes decidirem o próximo passo pela saída JSON.
export class ErroAntares extends Error {
  constructor(codigo, mensagem, detalhes) {
    super(mensagem);
    this.codigo = codigo;
    if (detalhes !== undefined) this.detalhes = detalhes;
  }
}

export function falhar(codigo, mensagem, detalhes) {
  throw new ErroAntares(codigo, mensagem, detalhes);
}
