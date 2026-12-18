// Isfiskepasset (1.2, rapporten p6): en stege per månad (samma månad som månadens sägenfisk). Varje landad fisk ger
// passpoäng, och varje steg ger något på den fria raden. Den som köper passet (förbrukningsköpet isfiskepass, gäller
// månaden det köps) får också den betalda raden: Passmössan, Sägenbetet och Polarräven Frost, som man behåller för
// alltid, och mer mynt. Inget i passet låser något i spelet.
import { save, persist } from './state.js';

export const STEG = [10, 30, 60, 100, 150, 210, 280, 360];
export const FRI = [100, 150, 200, 250, 300, 400, 500, 800];
// betalda raden: mynt, eller en sak man behåller (hat_pass, sagenbete, pet_fox)
export const BETALD = [{ sak: 'hat_pass' }, 300, { sak: 'sagenbete' }, 500, 600, { sak: 'pet_fox' }, 800, 1500];

export const passManad = (ms = Date.now()) => { const d = new Date(ms); return `${d.getFullYear()}-${d.getMonth() + 1}`; };
export function pass(ms = Date.now()) {
  const k = passManad(ms);
  if (!save.pass || save.pass.k !== k) { save.pass = { k, p: 0, fri: 0, bet: 0, kopt: false }; persist(); }
  return save.pass;
}
export const passAgt = (sak) => !!save.passAgt?.[sak];
// passpoäng för en landad fisk: 1, och mer för de sällsynta
export const passPoang = (f) => 1 + (f.rar >= 3 ? 1 : 0) + (f.rar >= 4 ? 2 : 0) + (f.rar >= 5 ? 4 : 0);
// → antal nya steg som nåddes
export function passFangst(f, ms = Date.now()) {
  const P = pass(ms), fore = passNatt(P.p);
  P.p += passPoang(f) + (save.pet === 'fox' ? 1 : 0); persist();
  return passNatt(P.p) - fore;
}
export const passNatt = (p) => STEG.filter((s) => p >= s).length;
// steg som går att hämta på raden ('fri' eller 'bet')
export function passRedo(rad, ms = Date.now()) {
  const P = pass(ms), n = passNatt(P.p);
  if (rad === 'bet' && !P.kopt) return 0;
  return Math.max(0, n - P[rad]);
}
export const passNagotRedo = (ms = Date.now()) => passRedo('fri', ms) + passRedo('bet', ms) > 0;
// hämtar nästa steg på raden → { mynt } eller { sak } eller null
export function passHamta(rad, ms = Date.now()) {
  if (!passRedo(rad, ms)) return null;
  const P = pass(ms), i = P[rad], v = rad === 'fri' ? FRI[i] : BETALD[i];
  P[rad] = i + 1;
  let ut;
  if (typeof v === 'number') { save.coins += v; ut = { mynt: v }; }
  else { (save.passAgt ||= {})[v.sak] = 1; ut = { sak: v.sak }; }
  persist();
  return ut;
}
// köpet: passet gäller den här månaden (anropas av grantProduct)
export function passKopt(ms = Date.now()) { const P = pass(ms); P.kopt = true; persist(); }
