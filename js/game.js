// Spelets regler: zonerna, fångsten (aktivt och med saxar), norrskenet, journalen, kiosken, uppgraderingarna,
// stugan, rökeriet och dagens uppdrag. Ingen grafik här – scenerna och rutorna läser och anropar funktionerna.
import { save, persist } from './state.js';
import { FISKAR, FISK } from './fiskar.js';
import { owns } from './kop.js';
import { DEC, LANG } from './i18n.js';
import { stat, presReady } from './prestationer.js';

export const MIN = 60000, HOUR = 3600000, DAY = 864e5;

// ---------- zonerna ----------
// krav: art = antal arter i journalen, drill = borr som krävs, kop = köpet som öppnar zonen direkt
// fore = kraven före balansrundan [borr, arter]. Den som redan spelade får det lägsta av båda, så att inget öppnat låses.
// Arterna räcker alltid utan nattfiskar och norrsken: 35, 42, 46, 54 och 60 går att nå på dagen före z5, z6, z7, z8 och z9.
export const ZONES = [
  { id: 'z1', lake: 'n', name: 'Grundet', drill: 0, art: 0 },
  { id: 'z2', lake: 'n', name: 'Vassen', drill: 0, art: 5 },
  { id: 'z3', lake: 'n', name: 'Djupet', drill: 1, art: 10 },
  { id: 'z4', lake: 'n', name: 'Silverviken', drill: 2, art: 18 },
  { id: 'z5', lake: 'd', name: 'Kallkällan', drill: 2, art: 32, fore: [3, 26], kop: 'djupsjon' },
  { id: 'z6', lake: 'd', name: 'Avgrunden', drill: 2, art: 38, fore: [3, 30], kop: 'djupsjon' },
  // 1.1: Ishavsfjorden
  { id: 'z7', lake: 'f', name: 'Fjordmynningen', drill: 3, art: 43, fore: [3, 38], kop: 'fjordkort' },
  { id: 'z8', lake: 'f', name: 'Tångskogen', drill: 3, art: 50, fore: [3, 46], kop: 'fjordkort' },
  { id: 'z9', lake: 'f', name: 'Ishavsdjupet', drill: 4, art: 54, kop: 'fjordkort' },
];
export const ZONE = Object.fromEntries(ZONES.map((z) => [z.id, z]));
export const LAKES = { n: 'Norrsjön', d: 'Djupsjön', f: 'Ishavsfjorden' };
export const zoneFish = (z) => FISKAR.filter((f) => f.zon === z);
export const lakeFish = (l) => FISKAR.filter((f) => ZONE[f.zon].lake === l);
export const speciesCount = (list = FISKAR) => list.filter((f) => save.journal[f.id]).length;
// varför en zon är låst → null om den är öppen, annars { drill } / { art }
export function zoneLock(id) {
  const z = ZONE[id];
  return z.kop && owns(z.kop) ? null : zonKrav(z);
}
// kraven utan köp: det spelaren har nått själv med borren och journalen
function zonKrav(z) {
  const g = save.gammal && z.fore, drill = g ? Math.min(z.drill, g[0]) : z.drill, art = g ? Math.min(z.art, g[1]) : z.art;
  if (drillLevel() < drill) return { drill };
  if (speciesCount() < art) return { art };
  return null;
}
export const zoneOpen = (id) => !zoneLock(id);
export function nextZone() { return ZONES.find((z) => !zoneOpen(z.id)) || null; }

// ---------- utrustningen ----------
export const DRILLS = [
  { name: 'Handborr', icon: 'drill_hand', price: 0, secs: 2.2 },
  { name: 'Järnborr', icon: 'drill_iron', price: 400, secs: 1.6 },
  { name: 'Stålborr', icon: 'drill_steel', price: 2400, secs: 1.1 },
  { name: 'Polarborr', icon: 'drill_polar', price: 8000, secs: 0.7 },
  { name: 'Isbrytarborr', icon: 'drill_ice', price: 12000, secs: 0.5 },
];
export const BAITS = [null,
  { name: 'Mask', icon: 'bait_mask', price: 0 },
  { name: 'Räka', icon: 'bait_raka', price: 150 },
  { name: 'Blänke', icon: 'bait_blank', price: 900 },
  { name: 'Glimmerjigg', icon: 'bait_jigg', price: 2600 },
  { name: 'Norrskensfluga', icon: 'bait_fluga', price: 6000 },
  { name: 'Sillbit', icon: 'bait_sill', price: 12000 },
];
export const REELS = [
  { name: 'Trärulle', icon: 'reel_1', price: 0 },
  { name: 'Metallrulle', icon: 'reel_2', price: 500 },
  { name: 'Guldrulle', icon: 'reel_3', price: 3000 },
];
export const LINE_PRICES = [0, 0, 0, 120, 450, 1400];          // sax nr 3, 4, 5 (de två första finns från start)
export const BOXES = [{ cap: 12, price: 0 }, { cap: 30, price: 350 }, { cap: 60, price: 1600 }];
export const MAX_LINES = 5;
export const linesOwned = () => save.lines + (owns('polarnatt') ? 1 : 0) + (save.bod >= 2 ? 1 : 0);
export const lineCap = () => (BOXES[save.box].cap + 2 * steg('hylla')) * (owns('vedkamin') ? 2 : 1);
export const drillLevel = () => Math.max(save.drill, owns('polarnatt') ? 1 : 0, owns('fjordpaket') ? 4 : 0);
// bästa betet man har (fjordpaketet ger Sillbiten, och därmed alla beten under den)
export const baitTop = () => Math.max(save.baitMax, owns('fjordpaket') ? 6 : 0);

// ---------- stugan ----------
export const CABIN = [
  { name: 'Morfars stuga', perk: 'En sliten stuga med kall kamin.', price: 0, art: 0 },
  { name: 'Kaminen', perk: 'Det ryker ur skorstenen. Saxarna fångar 25 % snabbare.', price: 250, art: 4 },
  { name: 'Fönstret', perk: 'Från fönstret ser du vilka kvällar norrskenet kommer.', price: 900, art: 9 },
  { name: 'Rökeriet', perk: 'Rökt fisk säljs för dubbla priset.', price: 2500, art: 16 },
  { name: 'Fiskeläget', perk: 'Bryggan lockar köpare: all fisk säljs för 25 % mer.', price: 7000, art: 26 },
];
export const nextCabin = () => CABIN[save.cabin + 1] || null;

// ---------- småstegen (balansrundan 23 dec) ----------
// Billiga steg på det man redan har. Varje steg ger en effekt som syns i siffror på raden, och nya steg kommer med varje
// ny zon (STEGTAK). del = effekten per steg, max = högsta steget, ok = när raden finns i kiosken.
export const SMASTEG = [
  { k: 'mask', icon: 'bait', name: 'Mäskhinken', desc: 'Fisken nappar fortare', del: 6, enhet: '%', bas: 58, ok: () => baitTop() >= 2 },
  { k: 'vev', icon: 'reel', name: 'Oljad vev', desc: 'Snabbare inrullning', del: 4, enhet: '%', bas: 67, ok: () => save.reel >= 1 },
  { k: 'lina', icon: 's_line', name: 'Flätad lina', desc: 'Fisken drar svagare', del: 2, enhet: '%', bas: 62, ok: () => save.reel >= 1 },
  { k: 'sax', icon: 'line', name: 'Putsade saxar', desc: 'Saxarna fångar fortare', del: 4, enhet: '%', bas: 53, ok: () => save.cabin >= 1 },
  { k: 'hylla', icon: 'bucket', name: 'Hyllor i isboxen', desc: 'Plats för fler fiskar', del: 2, enhet: '', bas: 48, ok: () => save.box >= 1 },
  { k: 'disk', icon: 'sell', name: 'Ingas isdisk', desc: 'All fisk säljs dyrare', del: 2, enhet: '%', bas: 86, ok: () => save.cabin >= 2 },
  { k: 'rok', icon: 'smoke', name: 'Fler rökkrokar', desc: 'Rökeriet rymmer fler fiskar', del: 1, enhet: '', bas: 115, ok: () => save.cabin >= 3 },
];
export const SMAMAX = 30, SMAFART = 1.152;
export const steg = (k) => save.steg?.[k] | 0;
const STEGTAK = [0, 0, 0, 6, 9, 10, 11, 16, 21, SMAMAX];       // högsta steget när 1, 2 … 9 zoner är öppna: inga i början (de stora första köpen ska inte dröja), få före fjorden
// Zoner som öppnats med ett köp räknas först när borren och arterna räcker till dem. Annars kommer alla steg på en gång, och den som
// köpt Fjordkortet lägger mynten på små steg i stället för borr, bete och stuga och blir klar fem dagar senare än utan köpet.
export const stegTak = () => STEGTAK[ZONES.filter((z) => !zonKrav(z)).length];
// kravet för fler steg när nästa zon redan är öppen med ett köp ({ drill } / { art }), annars null: då räcker det att öppna nästa zon
export const stegKrav = () => { const z = ZONES.find(zonKrav); return z && zoneOpen(z.id) ? zonKrav(z) : null; };
export const stegPris = (s, n = steg(s.k)) => Math.round(s.bas * SMAFART ** n / 5) * 5;
// raderna som går att köpa nu: { k: 'steg:<id>', … }
export const smaInfo = () => SMASTEG.filter((s) => s.ok() && steg(s.k) < stegTak()).map((s) => ({ ...s, k: 'steg:' + s.k, n: steg(s.k) + 1, nu: steg(s.k) * s.del, sen: (steg(s.k) + 1) * s.del, price: stegPris(s) }));
export const smaKvar = () => SMASTEG.some((s) => steg(s.k) < SMAMAX);
export function kopSteg(k) {
  const u = smaInfo().find((x) => x.k === k); if (!u) return 'max';
  const r = pay(u.price); if (r !== 'ok') return r;
  (save.steg ||= {})[k.slice(5)] = u.n; questEvent('kop', 1); persist(); return 'ok';
}
export const vevFart = () => 1 + 0.04 * steg('vev');          // inrullningen (lake.js)
export const linDrag = () => 1 - 0.02 * steg('lina');         // fiskens drag (lake.js)
export const nappFart = () => 1 + 0.06 * steg('mask');        // väntan på napp (lake.js)
export const rokMax = () => SMOKE_MAX + steg('rok');

// ---------- tid, kväll och norrsken ----------
const EPOCH = Date.UTC(2026, 11, 1);
export function dayNo(ms = Date.now()) { const d = new Date(ms); return Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - EPOCH) / DAY); }
const hash = (n) => { let h = (n * 2654435761) >>> 0; h ^= h >>> 15; h = Math.imul(h, 2246822519) >>> 0; h ^= h >>> 13; return h >>> 0; };
// fyra kvällar av sju har norrsken (samma för alla, räknat på telefonens datum)
export const auroraNight = (dn = dayNo()) => (hash(dn + 7) % 7) < 4;
// 1.2: dagens fiskeväder (apprapporten s1), samma för alla: klart 50 %, snöyra 30 %, dimma 20 %. Vädret ändrar vilka arter som nappar.
export const VADER = {
  klart: { namn: 'Klart och kallt', text: 'Småfisken är på hugget.' },
  snoyra: { namn: 'Snöyra', text: 'De stora fiskarna nappar oftare.' },
  dimma: { namn: 'Dimma', text: 'De sällsynta arterna vågar sig fram.' },
};
export function vader(dn = dayNo()) { if (window.__fa?.vader) return window.__fa.vader; const h = hash(dn * 31 + 5) % 10; return h < 5 ? 'klart' : h < 8 ? 'snoyra' : 'dimma'; }
export function vaderVikt(f, v = vader()) {
  if (v === 'klart') return f.stl === 'S' || f.stl === 'M' ? 1.4 : 1;
  if (v === 'snoyra') return f.stl === 'L' || f.stl === 'XL' ? 1.8 : 1;
  return f.rar >= 3 ? 1.8 : 1;
}
export const AURORA_FROM = 19, AURORA_TO = 1;         // kl 19–01
export function auroraNow(ms = Date.now()) {
  if (window.__fa?.aurora !== undefined) return window.__fa.aurora;   // proven och skärmbilderna
  const d = new Date(ms), h = d.getHours();
  if (h >= AURORA_FROM) return auroraNight(dayNo(ms));
  if (h < AURORA_TO) return auroraNight(dayNo(ms - DAY));
  return false;
}
export function nightNow(ms = Date.now()) { if (window.__fa?.night !== undefined) return window.__fa.night; const h = new Date(ms).getHours(); return h >= 18 || h < 6; }
export function skyNow(ms = Date.now()) {
  if (window.__fa?.sky) return window.__fa.sky;
  const h = new Date(ms).getHours();
  return h >= 8 && h < 15 ? 'day' : h >= 15 && h < 18 ? 'eve' : 'night';
}
// nästa norrskenskväll från och med i dag → { dn, ms (start) }
export function nextAurora(now = Date.now()) {
  for (let k = 0; k < 8; k++) {
    const d = new Date(now); d.setDate(d.getDate() + k); d.setHours(AURORA_FROM, 0, 0, 0);
    if (auroraNight(dayNo(d.getTime())) && d.getTime() + 6 * HOUR > now) return { dn: dayNo(d.getTime()), ms: d.getTime(), k };
  }
  return null;
}
// när kan arten fångas: '' alltid, 'n' kväll/natt, 'a' norrsken
// 1.2 (s5): månadens sägenfisk nappar bara under sin månad (window.__fa.manad styr proven)
export const manadNu = (ms = Date.now()) => window.__fa?.manad || new Date(ms).getMonth() + 1;
export const manadensFisk = (ms = Date.now()) => FISKAR.find((f) => f.man && f.man === manadNu(ms)) || null;
export const manadNamn = (m) => { try { return new Intl.DateTimeFormat(LANG, { month: 'long' }).format(new Date(2027, m - 1, 15)); } catch { return String(m); } };
// 1.2 (s8): våren = mars och april. Isen smälter vid stranden och vårarterna (natt = 'v') nappar (window.__fa.var styr proven)
export const varNu = (ms = Date.now()) => window.__fa?.var ?? [3, 4].includes(new Date(ms).getMonth() + 1);
export const fishAvailable = (f, ms = Date.now()) => (f.man && f.man !== manadNu(ms) ? false : f.natt === 'v' ? varNu(ms) : f.natt === 'a' ? auroraNow(ms) : f.natt === 'n' ? nightNow(ms) || auroraNow(ms) : true);

// ---------- vikten, stjärnorna och priset ----------
const BASE = [0, 6, 18, 60, 180, 900];
export const grams = (f, w) => Math.round((f.kmin + (f.kmax - f.kmin) * w) * 1000);
export const wnorm = (f, g) => Math.max(0, Math.min(1, (g / 1000 - f.kmin) / Math.max(0.001, f.kmax - f.kmin)));
export const starsFor = (f, g) => { const w = wnorm(f, g); return w < 0.4 ? 1 : w < 0.8 ? 2 : 3; };
// 1.2: Guldrullen (köp) säljer all fisk för dubbelt. Veckans topplista räknar utan den, så att den inte går att köpa.
export const guldFaktor = () => (owns('guldrulle') ? 2 : 1);
export const priceFor = (f, g, smoked = false) => Math.max(1, Math.round(BASE[f.rar] * (0.6 + 0.8 * wnorm(f, g)) * (smoked ? 2 : 1) * (save.cabin >= 4 ? 1.25 : 1) * (1 + 0.02 * steg('disk')) * (save.bod >= 1 && ZONE[f.zon].lake === 'f' ? 1.1 : 1) * (save.pet === 'dog' ? 1.1 : 1) * guldFaktor()));   // hunden Lajka drar hinken (1.2, s7)
export const fmtKg = (g) => (g >= 1000 ? (g / 1000).toFixed(g >= 10000 ? 1 : 2).replace('.', DEC) + ' kg' : g + ' g');

// dagens gäst (balansrundan 23 dec): en art som saknas i journalen nappar mycket oftare i dag, så att det finns något
// nytt att hitta varje dag. Den går alltid att få i dag (norrskensarter bara på norrskenskvällar), och gästen är hungrig:
// den tar också betet ett steg under sitt eget. Är allt fångat i de öppna zonerna kommer den på besök från nästa zon.
export function dagensGast(ms = Date.now()) {
  const dn = dayNo(ms);
  if (save.gast?.dag === dn) return FISK[save.gast.id] || null;
  if (speciesCount() < 20) return null;                        // de första arterna kommer av sig själva
  const nasta = nextZone(), oppna = ZONES.filter((z) => zoneOpen(z.id)), kan = (zon) => FISKAR.filter((f) => !save.journal[f.id] && !f.man && f.rar <= 4 && f.bete <= baitTop() + 1 && zon(f) && (f.natt === 'v' ? varNu(ms) : f.natt !== 'a' || auroraNight(dn)));
  let l = kan((f) => zoneOpen(f.zon)); const besok = !l.length && !!nasta;
  if (besok) l = kan((f) => f.zon === nasta.id);
  const topp = Math.max(0, ...l.map((f) => f.rar)); l = besok ? l : l.filter((f) => f.rar === topp);
  const g = l[hash(dn * 7 + 3) % (l.length || 1)];
  if (!g) return null;                                         // inget att bjuda på just nu: prova igen när en zon eller ett bete kommit till
  save.gast = { dag: dn, id: g.id, z: besok ? oppna[oppna.length - 1].id : g.zon }; persist();
  return g;
}
export const gastZon = () => save.gast?.z || '';               // zonen där gästen nappar

// ---------- vilken fisk nappar ----------
const RAR_W = [0, 60, 28, 9, 3, 0.7];
// aktivt fiske: alla arter i zonen som betet räcker till och som är vakna nu; arter som saknas i journalen lockas lite oftare
export function pool(zone, bait = save.bait, ms = Date.now(), passive = false) {
  const aur = auroraNow(ms), v = vader(dayNo(ms)), gast = dagensGast(ms), lock = save.gammal || speciesCount() < 20 ? 1.6 : 1;
  const lista = gast && gast.zon !== zone && gastZon() === zone ? [...zoneFish(zone), gast] : zoneFish(zone).filter((f) => f !== gast || gastZon() === zone);
  return lista.filter((f) => (f.bete <= bait || (f === gast && f.bete <= bait + 1)) && fishAvailable(f, ms) && (!passive || f.rar <= 2)).map((f) => {
    let w = RAR_W[f.rar] * (aur && f.rar >= 3 ? 2 : 1) * vaderVikt(f, v);
    if (!save.journal[f.id]) w = f === gast ? Math.max(120, w * 1.6) : w * lock;
    if (f.man) w *= 1.5 * (save.passAgt?.sagenbete ? 2 : 1);   // Sägenbetet (Isfiskepasset) dubblar chansen   // månadens sägenfisk ska gå att få under månaden (ungefär 1 på 80 napp)
    if (f.bete === bait && bait > 1) w *= 1.8;   // betet passar arten särskilt
    if (save.bod >= 3 && f.rar >= 3 && ZONE[f.zon].lake === 'f') w *= 1.5;   // fyren lockar
    return [f, w];
  });
}
export function pickFish(zone, bait, rnd = Math.random, ms = Date.now(), passive = false) {
  const p = pool(zone, bait, ms, passive);
  const tot = p.reduce((a, [, w]) => a + w, 0);
  let r = rnd() * tot;
  for (const [f, w] of p) { r -= w; if (r <= 0) return f; }
  return p[p.length - 1]?.[0] || FISKAR[0];
}
// vikten: oftast liten, ibland stor (rullen ger lite större fisk)
export function rollWeight(f, rnd = Math.random) { const w = Math.min(1, Math.pow(rnd(), 1.6) * (1 + save.reel * 0.08) + rnd() * 0.08); return grams(f, w); }

// ---------- journalen och hinken ----------
// → { ny, rekord, stars }
export function addCatch(f, g) {
  const j = save.journal[f.id], st = starsFor(f, g);
  const out = { ny: !j, rekord: !!j && g > j.g, stars: st, nyStjarna: !!j && st > (j.s | 0) };
  save.journal[f.id] = { n: (j?.n | 0) + 1, g: Math.max(j?.g | 0, g), s: Math.max(j?.s | 0, st), d: g > (j?.g | 0) ? Date.now() : j?.d };   // d = rekordets dag (1.2, troféväggen)
  save.bucket.push([f.i, g]);
  const dn = dayNo();
  if (!save.today || save.today.dag !== dn) save.today = { dag: dn, g: 0, f: -1 };
  if (g > save.today.g) { save.today.g = g; save.today.f = f.i; out.dagens = true; }
  questEvent('fisk', 1, f);
  if (g >= 2000) questEvent('stor', 1, f);
  if (f.rar >= 2) questEvent('ovanlig', 1, f);
  if (st >= 3) questEvent('stjarna', 1, f);
  questEvent('art', 1, f);
  if (ZONE[f.zon]?.lake === 'f') { questEvent('fjord', 1, f); questEvent('fjordart', 1, f); if (g >= 3000) questEvent('fjordstor', 1, f); }
  persist();
  return out;
}
// journalens belöning för en ny art
export const newSpeciesBonus = (f) => [0, 10, 25, 60, 150, 500][f.rar];
export const bucketValue = (list = save.bucket) => list.reduce((a, [i, g]) => a + priceFor(FISKAR[i], g), 0);
// 1.1: mynt från försäljning den här veckan (Game Center-topplistan «Veckans fångst», veckan börjar måndag)
export const veckaNr = (ms = Date.now()) => { const d = new Date(ms); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() - ((d.getDay() + 6) % 7)); return dayNo(d.getTime()); };
export function veckaSalj(v) { const w = veckaNr(); if (save.vecka?.v !== w) save.vecka = { v: w, n: 0 }; save.vecka.n += v; }
export const veckaMynt = () => (save.vecka?.v === veckaNr() ? save.vecka.n : 0);
export function sellAll() {
  const v = bucketValue(); if (!v) return 0;
  save.coins += v; save.bucket = []; veckaSalj(Math.round(v / guldFaktor())); questEvent('salj', v); stat('salt', v); persist();
  return v;
}

// ---------- rökeriet (stugans steg 3): upp till 10 fiskar, klara efter en timme, dubbelt pris ----------
export const SMOKE_MAX = 10, SMOKE_TIME = HOUR;
export function smokeStart(now = Date.now()) {
  if (save.cabin < 3 || save.smoker || !save.bucket.length) return false;
  const best = save.bucket.map((x, k) => [k, priceFor(FISKAR[x[0]], x[1])]).sort((a, b) => b[1] - a[1]).slice(0, rokMax()).map(([k]) => k);
  const fisk = best.map((k) => save.bucket[k]);
  save.bucket = save.bucket.filter((_, k) => !best.includes(k));
  save.smoker = { klar: now + SMOKE_TIME, fisk }; questEvent('rok', fisk.length); persist();
  return fisk.length;
}
export const smokeReady = (now = Date.now()) => !!save.smoker && now >= save.smoker.klar;
export const smokeValue = () => (save.smoker ? save.smoker.fisk.reduce((a, [i, g]) => a + priceFor(FISKAR[i], g, true), 0) : 0);
export function smokeCollect(now = Date.now()) { if (!smokeReady(now)) return 0; const v = smokeValue(); save.coins += v; save.smoker = null; veckaSalj(Math.round(v / guldFaktor())); questEvent('salj', v); stat('salt', v); persist(); return v; }

// ---------- hålen och saxarna ----------
export const SLOTS = 5;
export function holes(z = save.zone) { const h = (save.holes[z] ||= [0, 0, 0, 0, 0]); while (h.length < SLOTS) h.push(0); return h; }
export const linesOut = () => Object.values(save.holes).reduce((a, h) => a + h.filter((x) => x && typeof x === 'object').length, 0);
export const linesFree = () => linesOwned() - linesOut();
export const linePeriod = () => (save.cabin >= 1 ? 20 : 25) * MIN / (1 + 0.04 * steg('sax'));
export function allLines() { const out = []; for (const [z, h] of Object.entries(save.holes)) h.forEach((x, k) => { if (x && typeof x === 'object') out.push({ z, k, x }); }); return out; }
// fisk som väntar på saxarna just nu → { n, cap, full, perLine: [{z,k,n}] }
export function waiting(now = Date.now()) {
  const P = linePeriod(), cap = lineCap(), per = allLines().map((l) => ({ z: l.z, k: l.k, n: Math.max(0, Math.floor((now - l.x.t) / P)) }));
  let n = per.reduce((a, l) => a + l.n, 0);
  const full = n >= cap; n = Math.min(n, cap);
  return { n, cap, full, perLine: per };
}
// när taket nås (för notisen)
export function fullAt(now = Date.now()) {
  const L = allLines(); if (!L.length) return null;
  const P = linePeriod(), cap = lineCap();
  let lo = now, hi = now + 14 * DAY;
  if (waiting(now).full) return now;
  for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (waiting(m).full) hi = m; else lo = m; }
  return hi > now + 13 * DAY ? null : Math.ceil(hi);
}
// de två första saxarna får napp efter en och tio minuter, så att spelaren ser hur de fungerar redan i första passet
function saxStart(now) { const n = save.saxN | 0; if (n > 1) return now; save.saxN = n + 1; return now - linePeriod() + [1, 10][n] * MIN; }
export function setLine(z, k, now = Date.now()) { const h = holes(z); if (h[k] !== 1 || linesFree() <= 0) return false; h[k] = { t: saxStart(now) }; persist(); return true; }
export function drillHole(z, k) { const h = holes(z); if (h[k]) return false; h[k] = 1; questEvent('borra', 1); persist(); return true; }
export function removeLine(z, k) { const h = holes(z); if (!h[k] || typeof h[k] !== 'object') return false; h[k] = 1; persist(); return true; }
// tar in allt saxarna fångat → [{ f, g, ny, … }]
export function collectLines(now = Date.now(), rnd = Math.random) {
  const w = waiting(now); if (!w.n) return [];
  // fördela taket på linorna efter hur mycket var och en fångat
  const tot = w.perLine.reduce((a, l) => a + l.n, 0), out = [];
  let left = w.n;
  for (const l of w.perLine) {
    let n = Math.min(left, Math.round(l.n * w.n / Math.max(1, tot)));
    if (l === w.perLine[w.perLine.length - 1]) n = left;
    for (let i = 0; i < n; i++) {
      // saxarna fångar med det sämre av betet och räkan, och mest vanliga arter
      const f = pickFish(l.z, Math.min(save.bait, 2), rnd, now, true), g = grams(f, Math.pow(rnd(), 2) * 0.7);
      out.push({ f, g, ...addCatch(f, g) });
    }
    left -= n;
    save.holes[l.z][l.k] = { t: w.full ? now : Math.min(now, save.holes[l.z][l.k].t + l.n * linePeriod()) };   // påbörjad väntan går inte förlorad
  }
  questEvent('saxar', 1);
  persist();
  return out;
}

// ---------- köp i kiosken ----------
// → 'ok' | 'pengar' | 'max'
function pay(p) { if (save.coins < p) return 'pengar'; save.coins -= p; return 'ok'; }
export function upgradeInfo() {
  return [
    save.lines < MAX_LINES ? { k: 'line', icon: 'line', name: 'Sax nr {0}', arg: save.lines + 1, desc: 'En sax till som fiskar medan du är borta.', price: LINE_PRICES[save.lines + 1] } : null,
    BOXES[save.box + 1] ? { k: 'box', icon: 'bucket', name: 'Större isbox', desc: 'Saxarna får fånga {0} fiskar innan fångsten står still.', arg: (BOXES[save.box + 1].cap + 2 * steg('hylla')) * (owns('vedkamin') ? 2 : 1), price: BOXES[save.box + 1].price } : null,
    DRILLS[drillLevel() + 1] ? { k: 'drill', icon: DRILLS[drillLevel() + 1].icon, name: DRILLS[drillLevel() + 1].name, desc: 'Tar sig genom tjockare is: nya zoner och snabbare borrning.', price: DRILLS[drillLevel() + 1].price } : null,
    BAITS[baitTop() + 1] ? { k: 'bait', icon: BAITS[baitTop() + 1].icon, name: BAITS[baitTop() + 1].name, desc: 'Nytt bete: nya och större arter nappar.', price: BAITS[baitTop() + 1].price } : null,
    REELS[save.reel + 1] ? { k: 'reel', icon: REELS[save.reel + 1].icon, name: REELS[save.reel + 1].name, desc: 'Starkare lina och snabbare inrullning.', price: REELS[save.reel + 1].price } : null,
  ].filter(Boolean);
}
export function buyUpgrade(k) {
  const u = upgradeInfo().find((x) => x.k === k); if (!u) return 'max';
  const r = pay(u.price); if (r !== 'ok') return r;
  if (k === 'line') save.lines++;
  else if (k === 'box') save.box++;
  else if (k === 'drill') save.drill = drillLevel() + 1;
  else if (k === 'bait') { save.baitMax = baitTop() + 1; save.bait = save.baitMax; }
  else if (k === 'reel') save.reel++;
  questEvent('kop', 1);
  persist();
  return 'ok';
}
export function buildCabin() {
  const n = nextCabin(); if (!n) return 'max';
  if (speciesCount() < n.art) return 'art';
  const r = pay(n.price); if (r !== 'ok') return r;
  save.cabin++; persist(); return 'ok';
}

// ---------- 1.1: sjöboden vid fjorden (tre steg) ----------
export const BOD = [
  { name: 'Ingen sjöbod', perk: '', price: 0 },
  { name: 'Sjöboden', perk: 'Fjordfisk säljs för 10 % mer.', price: 5000 },
  { name: 'Nätlagret', perk: 'En sax till, för alltid.', price: 12000 },
  { name: 'Fyren', perk: 'Fyren lyser: de sällsynta fjordarterna nappar oftare.', price: 25000 },
];
export const nextBod = () => BOD[save.bod + 1] || null;
export const fjordOpen = () => zoneOpen('z7');
export function buildBod() {
  const n = nextBod(); if (!n) return 'max';
  if (!fjordOpen()) return 'las';
  const r = pay(n.price); if (r !== 'ok') return r;
  save.bod++; questEvent('kop', 1); persist(); return 'ok';
}

// ---------- 1.1: garderoben (mössor och följeslagare) och samlingarna ----------
// mössor: price = köps för mynt i garderoben, saml = fås när samlingen är komplett, kop = ingår i köpet
export const HATS = [
  { id: 'red', name: 'Röd tofsmössa', price: 0 },
  { id: 'blue', name: 'Blå mössa', price: 1500, kop: 'garderob' },
  { id: 'fur', name: 'Pälsmössa', price: 4000, kop: 'garderob' },
  { id: 'light', name: 'Fyrmössa', saml: 'n', kop: 'garderob' },
  { id: 'deep', name: 'Djuphavsmössa', saml: 'd', kop: 'garderob' },
  { id: 'gold', name: 'Guldmössa', saml: 'alla' },
  { id: 'pass', name: 'Passmössan', pass: 'hat_pass' },   // 1.2: Isfiskepasset
];
export const PETS = [
  { id: 'cat', name: 'Katten Morris', art: 40 },
  { id: 'dog', name: 'Hunden Lajka', saml: 'f' },
  { id: 'seal', name: 'Sälungen Pricken', kop: 'garderob' },
  { id: 'fox', name: 'Polarräven Frost', pass: 'pet_fox' },   // 1.2: Isfiskepasset
];
// samlingarna: en hel sjö (eller alla arter) ger en sak och mynt, en gång
export const SAMLINGAR = [
  { id: 'n', name: 'Norrsjön', coins: 1000, hat: 'light' },
  { id: 'd', name: 'Djupsjön', coins: 2000, hat: 'deep' },
  { id: 'f', name: 'Ishavsfjorden', coins: 3000, pet: 'dog' },
  { id: 'alla', name: 'Alla arter', coins: 5000, hat: 'gold' },
];
// säsongsfiskarna (månadens sägenfisk, 1.2) räknas inte i samlingarna: annars fick nya spelare vänta på rätt månad
export const sasongsFisk = (f) => !!f.man || f.natt === 'v';
export const samlingFish = (id) => (id === 'alla' ? FISKAR : lakeFish(id)).filter((f) => !sasongsFisk(f));
export const samlingDone = (id) => speciesCount(samlingFish(id)) >= samlingFish(id).length;
// samlingar som är kompletta men inte har gett sin belöning än
export const samlingarNya = () => SAMLINGAR.filter((s) => samlingDone(s.id) && !save.samlat[s.id]);
export function claimSamling(id) {
  const s = SAMLINGAR.find((x) => x.id === id);
  if (!s || save.samlat[id] || !samlingDone(id)) return null;
  save.samlat[id] = 1; save.coins += s.coins; persist();
  return s;
}
export const hatOwned = (h) => h.pass ? !!save.passAgt?.[h.pass] : !h.price && !h.saml ? true : !!(save.hatsKopt[h.id] || (h.saml && save.samlat[h.saml]) || (h.kop && owns(h.kop)));
export const petOwned = (p) => !!((p.pass && save.passAgt?.[p.pass]) || (p.art && speciesCount() >= p.art) || (p.saml && save.samlat[p.saml]) || (p.kop && owns(p.kop)));
export function buyHat(id) {
  const h = HATS.find((x) => x.id === id); if (!h || !h.price || hatOwned(h)) return 'max';
  const r = pay(h.price); if (r !== 'ok') return r;
  save.hatsKopt[id] = 1; save.hat = id; questEvent('kop', 1); persist(); return 'ok';
}
// ---------- dagens fångstuppdrag (samma för alla: dagnumret avgör) ----------
// Fyra svårighetssteg efter hur många fiskar man landat (0–40, 41–150, 151–400, över 400). Klarar man alla tre
// uppdragen får man dagens bonus. ok: uppdraget kan bara komma när spelaren kan klara det.
const QTYPES = [
  { typ: 'fisk', mal: [5, 8, 12, 18], text: 'Landa {0} fiskar', pris: [40, 70, 110, 160] },
  { typ: 'ovanlig', mal: [2, 3, 4, 6], text: 'Fånga {0} ovanliga fiskar', pris: [60, 90, 130, 190] },
  { typ: 'stor', mal: [1, 1, 1, 2], text: 'Fånga {0} fisk över 2 kg', pris: [90, 110, 140, 220] },
  { typ: 'salj', mal: [100, 250, 500, 1000], text: 'Sälj fisk för {0} mynt', pris: [40, 70, 110, 160] },
  { typ: 'saxar', mal: [2, 2, 3, 4], text: 'Ta in saxarnas fångst {0} gånger', pris: [40, 60, 60, 90] },
  { typ: 'borra', mal: [2, 2, 3, 4], text: 'Borra {0} nya hål', pris: [30, 50, 70, 90] },
  { typ: 'art', mal: [3, 4, 5, 6], text: 'Fånga {0} olika arter', pris: [50, 80, 110, 160] },
  { typ: 'perfekt', mal: [2, 3, 5, 8], text: 'Landa {0} fiskar i det gröna', pris: [50, 80, 120, 170] },
  { typ: 'stjarna', mal: [1, 1, 2, 3], text: 'Fånga {0} fisk med tre stjärnor', pris: [80, 100, 140, 200], ok: () => save.caught >= 10 },
  { typ: 'rok', mal: [3, 5, 8, 10], text: 'Lägg {0} fiskar i rökeriet', pris: [40, 60, 90, 120], ok: () => save.cabin >= 3 },
  // Ishavsfjorden: när fjorden är öppen är första uppdraget alltid ett fjorduppdrag
  { typ: 'fjord', fjord: true, mal: [3, 5, 8, 12], text: 'Fånga {0} fiskar i Ishavsfjorden', pris: [70, 110, 160, 220], ok: () => fjordUppdrag() },
  { typ: 'fjordart', fjord: true, mal: [2, 3, 4, 5], text: 'Fånga {0} olika arter i Ishavsfjorden', pris: [80, 120, 170, 240], ok: () => fjordUppdrag() },
  { typ: 'fjordstor', fjord: true, mal: [1, 1, 2, 3], text: 'Fånga {0} fjordfisk över 3 kg', pris: [100, 140, 200, 280], ok: () => fjordUppdrag() },
];
const fjordUppdrag = () => ZONES.some((z) => ZONE[z.id].lake === 'f' && zoneOpen(z.id));   // fjorduppdragen: någon fjordzon öppen
export const DAILY_BONUS = [40, 70, 110, 160];
export const questLevel = () => Math.min(3, (save.caught > 40 ? 1 : 0) + (save.caught > 150 ? 1 : 0) + (save.caught > 400 ? 1 : 0));
export function quests(dn = dayNo()) {
  if (save.quests?.dag === dn) return save.quests.lista;
  const h = hash(dn * 13 + 5), used = new Set(), lista = [], lv = questLevel();
  const free = (x) => !used.has(x.typ) && (!x.ok || x.ok());
  const fj = QTYPES.filter((x) => x.fjord && free(x));
  if (fj.length) { const q = fj[h % fj.length]; used.add(q.typ); lista.push({ typ: q.typ, mal: q.mal[lv], pris: q.pris[lv], n: 0, tagen: false }); }
  for (let i = 0; lista.length < 3 && i < 12; i++) {
    let q = QTYPES[(h >>> (i * 3)) % QTYPES.length]; if (!free(q)) q = QTYPES.find(free);
    if (!q) break;
    used.add(q.typ);
    lista.push({ typ: q.typ, mal: q.mal[lv], pris: q.pris[lv], n: 0, tagen: false });
  }
  save.quests = { dag: dn, lista, lv, bonus: false }; persist();
  return lista;
}
export const questText = (q) => QTYPES.find((x) => x.typ === q.typ)?.text || '';
export function questEvent(typ, n = 1, f) {
  const L = quests();
  for (const q of L) {
    if (q.typ !== typ || q.tagen) continue;
    if (typ === 'art' || typ === 'fjordart') { const ids = (q.ids ||= []); if (!f || ids.includes(f.id)) continue; ids.push(f.id); }
    q.n = Math.min(q.mal, q.n + n);
  }
}
// dagens bonus: alla tre uppdragen hämtade
export const bonusValue = () => DAILY_BONUS[save.quests?.lv ?? questLevel()] || DAILY_BONUS[0];
export const bonusReady = () => { const L = quests(); return L.length > 0 && L.every((q) => q.tagen) && !save.quests.bonus; };
export function claimBonus() { if (!bonusReady()) return 0; save.quests.bonus = true; const v = bonusValue(); save.coins += v; persist(); return v; }
// pricken på uppdragsknappen: uppdrag, dagens bonus och prestationer att hämta
export const questsReady = () => quests().filter((q) => q.n >= q.mal && !q.tagen).length + (bonusReady() ? 1 : 0) + presReady();
export function claimQuest(k) { const q = quests()[k]; if (!q || q.tagen || q.n < q.mal) return 0; q.tagen = true; save.coins += q.pris; stat('uppdrag'); persist(); return q.pris; }

// ---------- spänningsspelet: hur fisken drar ----------
// typ → { pull: grunddrag, spike: ryckens storlek, freq: hur ofta, speed: svängningens fart }
export const BEHAVIOR = {
  lugn: { pull: 0.10, spike: 0.12, freq: 0.5, speed: 1.2 },
  ryck: { pull: 0.12, spike: 0.45, freq: 1.0, speed: 2.0 },
  tung: { pull: 0.26, spike: 0.18, freq: 0.6, speed: 0.8 },
  snabb: { pull: 0.12, spike: 0.25, freq: 2.2, speed: 4.0 },
  vild: { pull: 0.18, spike: 0.55, freq: 1.4, speed: 2.6 },
};
