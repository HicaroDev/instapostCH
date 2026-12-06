// Datas no fuso do canal com Intl (sem dependência), inclusive horário de verão.
const cache = new Map();

function partes(instante, fuso) {
  let f = cache.get(fuso);
  if (!f) {
    f = new Intl.DateTimeFormat('en-US', { timeZone: fuso, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' });
    cache.set(fuso, f);
  }
  const p = Object.fromEntries(f.formatToParts(instante).filter(x => x.type !== 'literal').map(x => [x.type, Number(x.value)]));
  return p;
}

// Deslocamento do fuso em minutos no instante (ex.: -180 para America/Sao_Paulo).
export function deslocamentoMin(instante, fuso) {
  const p = partes(instante, fuso);
  const comoUtc = Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute, p.second);
  return Math.round((comoUtc - Math.floor(instante.getTime() / 1000) * 1000) / 60000);
}

// Instante correspondente a data (AAAA-MM-DD) e hora (HH:MM) locais no fuso.
export function instanteLocal(data, hora, fuso) {
  const [y, m, d] = data.split('-').map(Number);
  const [hh, mm] = hora.split(':').map(Number);
  const ingenuo = Date.UTC(y, m - 1, d, hh, mm);
  let t = ingenuo - deslocamentoMin(new Date(ingenuo), fuso) * 60000;
  t = ingenuo - deslocamentoMin(new Date(t), fuso) * 60000;
  return new Date(t);
}

const dois = n => String(Math.abs(n)).padStart(2, '0');

export function dataNoFuso(instante, fuso) {
  const p = partes(instante, fuso);
  return `${p.year}-${dois(p.month)}-${dois(p.day)}`;
}

// ISO 8601 com o deslocamento do fuso: 2026-10-03T11:00:00-03:00
export function isoNoFuso(instante, fuso) {
  const p = partes(instante, fuso);
  const off = deslocamentoMin(instante, fuso);
  const sinal = off < 0 ? '-' : '+';
  return `${p.year}-${dois(p.month)}-${dois(p.day)}T${dois(p.hour)}:${dois(p.minute)}:${dois(p.second)}${sinal}${dois(Math.trunc(off / 60))}:${dois(off % 60)}`;
}

export function somarDias(data, n) {
  const [y, m, d] = data.split('-').map(Number);
  const t = new Date(Date.UTC(y, m - 1, d + n));
  return `${t.getUTCFullYear()}-${dois(t.getUTCMonth() + 1)}-${dois(t.getUTCDate())}`;
}

export const FUSO_COTA = 'America/Los_Angeles';

export function diaPacifico(instante = new Date()) {
  return dataNoFuso(instante, FUSO_COTA);
}

// Próxima meia-noite do Pacífico (reset da cota do YouTube).
export function proximoResetCota(instante = new Date()) {
  return instanteLocal(somarDias(diaPacifico(instante), 1), '00:00', FUSO_COTA);
}
