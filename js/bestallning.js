// Ingas beställningar (apprapporten s2): varje dag vill Inga köpa tre arter extra dyrt, på helgen fyra och svårare.
// Beställningen är samma hela dagen och väljs bland arter som spelaren redan har fångat, i öppna zoner och som nappar
// på dagen (inte natt- eller norrskensarter), så att den alltid går att klara. Fisken lämnas från hinken i kiosken.
import { save, persist } from './state.js';
import { FISKAR } from './fiskar.js';
import { dayNo, priceFor, zoneOpen } from './game.js';

export const helg = (ms = Date.now()) => { const d = new Date(ms).getDay(); return d === 0 || d === 6; };
function rng(seed) { let s = (seed >>> 0) || 1; return () => (s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296; }
export const extra = (h) => (h ? 150 : 50);

// → { dn, helg, arter: [fiskens index …], klar } eller null (för få arter i journalen än)
export function bestallning(ms = Date.now()) {
  const dn = dayNo(ms), h = helg(ms);
  const kand = FISKAR.filter((f) => save.journal[f.id] && zoneOpen(f.zon) && !f.natt && f.rar <= (h ? 4 : 3));
  if (kand.length < 5) return null;
  const r = rng(dn * 7919 + 13);
  const blandat = kand.map((f) => [r(), f]).sort((a, b) => a[0] - b[0]).map((x) => x[1]);
  const n = h ? 4 : 3;
  let arter = blandat.slice(0, n);
  // helgen: minst en sällsynt art om spelaren har någon
  if (h && !arter.some((f) => f.rar >= 3)) { const s = blandat.find((f) => f.rar >= 3); if (s) arter = [...arter.slice(0, n - 1), s]; }
  return { dn, helg: h, arter: arter.map((f) => f.i), klar: save.order?.dn === dn && !!save.order.klar };
}

// hinkens index för varje art i beställningen (-1 = saknas); tar den billigaste fisken av arten, så att de fina blir kvar
export function matcha(o, list = save.bucket) {
  const tagna = new Set();
  return o.arter.map((i) => {
    let bast = -1, pris = Infinity;
    list.forEach(([fi, g], k) => { if (fi === i && !tagna.has(k)) { const p = priceFor(FISKAR[fi], g); if (p < pris) { pris = p; bast = k; } } });
    if (bast >= 0) tagna.add(bast);
    return bast;
  });
}

// vad Inga betalar för fiskarna: dubbelt kioskpris och en fast summa extra
export function betalning(o, idx = matcha(o)) {
  if (idx.includes(-1)) return 0;
  return 2 * idx.reduce((a, k) => a + priceFor(FISKAR[save.bucket[k][0]], save.bucket[k][1]), 0) + extra(o.helg);
}

// lämna fisken → mynten (0 om något saknas eller beställningen redan är klar)
export function leverera(ms = Date.now()) {
  const o = bestallning(ms); if (!o || o.klar) return 0;
  const idx = matcha(o); if (idx.includes(-1)) return 0;
  const v = betalning(o, idx);
  save.bucket = save.bucket.filter((_, k) => !idx.includes(k));
  save.coins += v; save.order = { dn: o.dn, klar: 1 }; save.orderN = (save.orderN || 0) + 1;
  persist();
  return v;
}

// en art som just fångades och står i dagens beställning (för en lapp en gång per art och dag)
export function iBestallning(f, ms = Date.now()) {
  const o = bestallning(ms); if (!o || o.klar || !o.arter.includes(f.i)) return false;
  if (save.order?.dn !== o.dn) save.order = { dn: o.dn, sagt: [] };
  save.order.sagt ||= [];
  if (save.order.sagt.includes(f.i)) return false;
  save.order.sagt.push(f.i); persist();
  return true;
}
