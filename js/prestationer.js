// Prestationerna (E5): långsiktiga mål i grupper med upp till tre steg (brons, silver, guld). Varje steg ger mynt när
// man hämtar det under uppdragen. Värdet räknas ur sparningen, så gamla spelare får det de redan gjort.
// Räknarna som inte finns någon annanstans ligger i save.st:
//   saxar    saxfångster som tagits in        salt     mynt från kiosken och rökeriet
//   norrsken fiskar landade under norrskenet  perfekt  fiskar landade i det gröna (nålen nådde aldrig det röda)
//   uppdrag  hämtade dagsuppdrag
//
// PRESTATIONER är tabellen för Game Center: en rad per steg,
//   { id, namn, text, poang, dold, mal: (save) => andel 0..1, grupp, steg }
// där id blir 'frostline.<id>' i App Store Connect, namn och text är svenska nycklar (t() ger språket), text har målet
// ifyllt och poang summeras till högst 1000. Ett steg som nås rapporteras en gång: statistiken (pres_<id>) och
// window.gameCenter?.achieve?.(id, procent) om appen har Game Center.
import { save, persist } from './state.js';
import { FISKAR } from './fiskar.js';
import { speciesCount, ZONE, ZONES, zoneOpen, fmtKg } from './game.js';
import { t } from './i18n.js';

const st = () => (save.st ||= { saxar: 0, salt: 0, norrsken: 0, perfekt: 0, uppdrag: 0 });
export const stat = (k, n = 1) => { const s = st(); s[k] = (s[k] | 0) + n; persist(); };

const maxG = () => Object.values(save.journal || {}).reduce((a, j) => Math.max(a, j.g | 0), 0);
const treStj = () => FISKAR.filter((f) => (save.journal[f.id]?.s | 0) >= 3).length;
const sagen = () => FISKAR.filter((f) => f.rar === 5 && !f.man && save.journal[f.id]).length;   // månadens sägenfiskar räknas inte (1.2)
const fjordArter = () => FISKAR.filter((f) => ZONE[f.zon]?.lake === 'f' && save.journal[f.id]).length;
const zoner = () => ZONES.filter((z) => zoneOpen(z.id)).length;

// grupperna: text med {0} = målet (kg: visas i kg), namn per steg, mynt per steg, Game Center-poäng per steg
export const GRUPPER = [
  { id: 'fangst', icon: 'fish', text: 'Landa {0} fiskar', mal: [10, 100, 500], pris: [50, 200, 600], poang: [10, 20, 35],
    namn: ['Första hugget', 'Van pimplare', 'Isens veteran'], v: () => save.caught | 0 },
  { id: 'arter', icon: 'book', text: 'Hitta {0} arter', mal: [10, 30, 60], pris: [100, 300, 1000], poang: [10, 25, 45],
    namn: ['Samlaren', 'Naturkännaren', 'Den levande journalen'], v: () => speciesCount() },
  { id: 'stor', icon: 'scale', text: 'Fånga en fisk på {0}', kg: true, mal: [2000, 5000, 10000], pris: [80, 200, 500], poang: [10, 20, 35],
    namn: ['Stor fisk', 'Jättefisk', 'Monstret'], v: maxG },
  { id: 'stjarnor', icon: 'star', text: 'Tre stjärnor på {0} arter', mal: [3, 10, 25], pris: [100, 250, 600], poang: [10, 20, 35],
    namn: ['Stjärnfiskaren', 'Stjärnjägaren', 'Stjärnhimlen'], v: treStj },
  { id: 'perfekt', icon: 'reel', text: 'Landa {0} fiskar i det gröna', mal: [5, 25, 100], pris: [60, 180, 500], poang: [10, 20, 35],
    namn: ['Lugn hand', 'Mjuk lina', 'Linans mästare'], v: () => st().perfekt | 0 },
  { id: 'saxar', icon: 'line', text: 'Ta in saxarnas fångst {0} gånger', mal: [5, 25, 100], pris: [60, 150, 400], poang: [10, 20, 30],
    namn: ['Saxlärling', 'Saxkungen', 'Saxlegenden'], v: () => st().saxar | 0 },
  { id: 'salt', icon: 'sell', text: 'Sälj fisk för {0} mynt', mal: [1000, 10000, 50000], pris: [50, 250, 800], poang: [10, 20, 30],
    namn: ['Kioskens vän', 'Fiskhandlaren', 'Fiskbaronen'], v: () => st().salt | 0 },
  { id: 'norrsken', icon: 'polar', text: 'Landa {0} fiskar under norrskenet', mal: [3, 10, 30], pris: [100, 250, 600], poang: [10, 20, 30],
    namn: ['Norrskensfångst', 'Nattfiskaren', 'Norrskensjägaren'], v: () => st().norrsken | 0 },
  { id: 'zoner', icon: 'map', text: 'Öppna {0} zoner', mal: [3, 6, 9], pris: [50, 200, 600], poang: [10, 20, 35],
    namn: ['Upptäckaren', 'Kartritaren', 'Isens resenär'], v: zoner },
  { id: 'stuga', icon: 'home', text: 'Bygg ut stugan till steg {0}', mal: [1, 3, 4], pris: [50, 200, 500], poang: [10, 20, 30],
    namn: ['Varm stuga', 'Rökaren', 'Byggmästaren'], v: () => save.cabin | 0 },
  { id: 'uppdrag', icon: 'quest', text: 'Klara {0} dagsuppdrag', mal: [5, 30, 100], pris: [50, 200, 600], poang: [10, 20, 30],
    namn: ['Flitig', 'Pålitlig', 'Outtröttlig'], v: () => st().uppdrag | 0 },
  { id: 'dagar', icon: 'clock', text: 'Fiska {0} olika dagar', mal: [3, 7, 30], pris: [50, 150, 500], poang: [10, 15, 30],
    namn: ['Återkommaren', 'En vecka på isen', 'Isens trogna'], v: () => (save.days || []).length },
  { id: 'fjord', icon: 'chart', text: 'Hitta {0} arter i Ishavsfjorden', mal: [5, 12, 20], pris: [150, 400, 1000], poang: [10, 20, 35],
    namn: ['Fjordens gäst', 'Fjordfiskaren', 'Fjordens herre'], v: fjordArter },
  { id: 'sagen', icon: 'crown', text: 'Sägenfiskar i journalen: {0}', mal: [1, 2, 3], pris: [500, 1500, 3000], poang: [25, 40, 60], dold: true,
    namn: ['Sägnen', 'Två sägner', 'Alla sägner'], v: sagen },
];
// den sista: alla andra steg hämtade
export const MASTER = { id: 'mastare', icon: 'trophy', namn: 'Mästerfiskaren', text: 'Alla prestationer på guld', pris: 2000, poang: 50 };

export const malText = (g, k) => t(g.text, g.kg ? fmtKg(g.mal[k]) : g.mal[k]);
const pr = () => (save.pres ||= { tagen: {}, sedd: {} });
export const reached = (g) => g.mal.filter((m) => g.v() >= m).length;     // antal steg som är nådda
export const taken = (g) => pr().tagen[g.id] | 0;                          // antal steg som är hämtade
export const allGold = () => GRUPPER.every((g) => taken(g) >= g.mal.length);
export const masterTaken = () => !!pr().tagen[MASTER.id];

// Game Center-tabellen: en rad per steg
export const PRESTATIONER = [
  ...GRUPPER.flatMap((g) => g.mal.map((m, k) => ({
    id: `${g.id}_${k + 1}`, grupp: g.id, steg: k + 1, namn: g.namn[k], text: g.text, malVarde: m, kg: !!g.kg,
    poang: g.poang[k], dold: !!g.dold, mal: () => Math.max(0, Math.min(1, g.v() / m)),
  }))),
  { id: MASTER.id, grupp: MASTER.id, steg: 1, namn: MASTER.namn, text: MASTER.text, malVarde: null, kg: false, poang: MASTER.poang, dold: false,
    mal: () => GRUPPER.reduce((a, g) => a + Math.min(taken(g), g.mal.length), 0) / GRUPPER.reduce((a, g) => a + g.mal.length, 0) },
];

export const presReady = () => GRUPPER.reduce((a, g) => a + (reached(g) > taken(g) ? 1 : 0), 0) + (allGold() && !masterTaken() ? 1 : 0);
export const presDone = () => GRUPPER.reduce((a, g) => a + taken(g), 0) + (masterTaken() ? 1 : 0);
export const presTotal = () => PRESTATIONER.length;

// hämta nästa steg → mynten (0 om inget att hämta)
export function claimPres(id) {
  if (id === MASTER.id) { if (!allGold() || masterTaken()) return 0; pr().tagen[id] = 1; save.coins += MASTER.pris; persist(); return MASTER.pris; }
  const g = GRUPPER.find((x) => x.id === id); if (!g) return 0;
  const k = taken(g); if (k >= reached(g)) return 0;
  pr().tagen[id] = k + 1; save.coins += g.pris[k]; persist();
  return g.pris[k];
}
// nya steg sedan förra gången → [{ g, steg }]. Varje steg rapporteras en gång (statistiken och Game Center).
export function newlyReached() {
  const s = pr().sedd, out = [];
  for (const g of GRUPPER) {
    const r = reached(g), was = s[g.id] | 0;
    if (r > was) { for (let k = was + 1; k <= r; k++) report(`${g.id}_${k}`); s[g.id] = r; out.push({ g, steg: r }); }
  }
  if (allGold() && !s[MASTER.id]) { s[MASTER.id] = 1; report(MASTER.id); out.push({ g: MASTER, steg: 1 }); }
  if (out.length) persist();
  return out;
}
function report(id) {
  try { window.stats8?.h?.('pres_' + id); } catch { /* ok */ }
  try { window.gameCenter?.achieve?.(id, 100); } catch { /* ok */ }
}
// Första gången: det man redan gjort räknas som sett, så att en gammal spelare inte får en hel ström av meddelanden.
// Mynten för det kan man ändå hämta. Game Center får hela läget på en gång (gameCenter.sync).
export function presInit() {
  if (save.pres) return;
  const p = pr(); for (const g of GRUPPER) p.sedd[g.id] = reached(g);
  persist();
  try { window.gameCenter?.sync?.(PRESTATIONER.map((x) => [x.id, Math.round(x.mal() * 100)])); } catch { /* ok */ }
}
