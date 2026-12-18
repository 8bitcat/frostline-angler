// Helgtävlingen (1.2, rapporten s4): tre minuter på isen på lördagar och söndagar. Den tyngsta fisken räknas, mot
// vännerna (servern, /helg) och i veckans helgtopplista i Game Center (frostline.helg). En chans om dagen, alltså två
// per helg, och den bästa gäller. Klockan är telefonens: stänger man appen går tiden ändå.
import { save, persist } from './state.js';
import { dayNo } from './game.js';

export const HELG_S = 180, HELG_PRIS = 100;

// helgens nummer = dagnumret för lördagen, eller null en vardag (window.__fa.helg = true/false styr proven)
export function helgNr(ms = Date.now()) {
  const o = window.__fa?.helg, wd = new Date(ms).getDay();
  if (o === false || (o !== true && wd !== 6 && wd !== 0)) return null;
  return dayNo(ms) - (wd === 0 ? 1 : 0);
}
function st(ms = Date.now()) {
  const nr = helgNr(ms);
  if (!save.helg || (nr !== null && save.helg.nr !== nr && !save.helg.pagar)) save.helg = { nr, best: null, forsok: {}, pagar: null };
  return save.helg;
}
export const helgPagar = (ms = Date.now()) => { const h = save.helg?.pagar; return h && ms < h.slut ? h : null; };
export const helgKvar = (ms = Date.now()) => { const h = helgPagar(ms); return h ? Math.max(0, Math.ceil((h.slut - ms) / 1000)) : 0; };
export function helgKanStarta(ms = Date.now()) {
  if (helgNr(ms) === null) return false;
  const h = st(ms);
  return !h.pagar && !h.forsok[dayNo(ms)];
}
export const helgBast = (ms = Date.now()) => (helgNr(ms) !== null && save.helg?.nr === helgNr(ms) ? save.helg.best : null);
export function helgStarta(ms = Date.now()) {
  if (!helgKanStarta(ms)) return false;
  const h = st(ms);
  h.forsok[dayNo(ms)] = 1; h.pagar = { slut: ms + HELG_S * 1000, g: 0, h: -1 };
  persist();
  return true;
}
// varje landad fisk: → true när den är tävlingens tyngsta hittills
export function helgFangst(f, g, ms = Date.now()) {
  const p = helgPagar(ms); if (!p || g <= p.g) return false;
  p.g = g; p.h = f.i; persist();
  return true;
}
// när tiden är slut: → { nr, g, h, rekord, pris } en gång, annars null
export function helgTick(ms = Date.now()) {
  const h = save.helg, p = h?.pagar;
  if (!p || ms < p.slut) return null;
  h.pagar = null;
  const res = { nr: h.nr, g: p.g, h: p.h, rekord: false, pris: HELG_PRIS };
  if (p.g > 0 && (!h.best || p.g > h.best.g)) { h.best = { g: p.g, h: p.h }; res.rekord = true; }
  save.coins += HELG_PRIS;
  persist();
  return res;
}
