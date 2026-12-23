// Sparningen (localStorage 'frostline.save'): mynt, journalen, hinken, hålen och saxarna, uppgraderingarna, stugan,
// rökeriet och dagens uppdrag. Köp, notiser, sviten och betygsfrågan sparas för sig, så att «Börja om» aldrig tar
// bort dem.
const KEY = 'frostline.save';
export const fresh = () => ({
  v: 1,
  bal: 1,            // balansrundan (23 dec): nya zonkrav. En sparning utan bal får gammal: 1 och det lägsta av gamla och nya krav
  coins: 40,
  zone: 'z1',
  drill: 0,          // 0 handborr, 1 järnborr, 2 stålborr, 3 polarborr, 4 isbrytarborr
  reel: 0,           // 0 trärulle, 1 metallrulle, 2 guldrulle
  bait: 1,           // valt bete (1 mask … 6 sillbit)
  baitMax: 1,        // bästa bete man äger
  lines: 2,          // saxar man äger (köps i kiosken)
  box: 0,            // isboxen: hur mycket saxarna får fånga medan man är borta (0 → 12, 1 → 20, 2 → 32)
  cabin: 0,          // stugan: 0 sliten, 1 kaminen, 2 fönstret, 3 rökeriet, 4 fiskeläget
  holes: {},         // zon → [5 platser]: 0 orört, 1 borrat, { t } sax (t = när den senast tömdes)
  bucket: [],        // fångad fisk som inte är såld: [fiskens index, gram]
  journal: {},       // art-id → { n: antal, g: största i gram, s: stjärnor }
  smoker: null,      // { klar: ms, fisk: [[index, gram], …] }
  quests: null,      // { dag, lista: [{ typ, mal, n, klar, tagen }] }
  today: null,       // { dag, g, f } dagens största fisk (vännerna)
  caught: 0,         // landade fiskar (aktivt)
  sessions: 0,
  days: [],          // speldagar (betygsfrågan)
  tut: {},           // guidens steg som är klara
  offered: {},       // erbjudanden som visats
  sent: {},          // statistikens engångssteg
  firstAt: 0,
  // 1.1
  bod: 0,            // sjöboden vid fjorden: 0 ingen, 1 boden, 2 nätlagret, 3 fyren
  hat: 'red',        // vald mössa (game.js HATS)
  pet: null,         // vald följeslagare (game.js PETS) eller null
  hatsKopt: {},      // mössor köpta för mynt
  samlat: {},        // samlingar vars belöning är hämtad (n, d, f, alla)
  nytt: {},          // «Nytt»-märken som spelaren har sett (karta, fjord, garderob, butik)
  event: null,       // { start, dagar: { dn: 1 } } händelsen «Fjorden öppnar»
});
function read() { try { const s = JSON.parse(localStorage.getItem(KEY) || 'null'); return s && s.v === 1 ? { ...fresh(), ...(s.bal ? {} : { gammal: 1 }), ...s } : fresh(); } catch { return fresh(); } }
export const save = read();
export const isNew = !localStorage.getItem?.(KEY);
export function persist() { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* full eller privat */ } }
export function resetSave() {
  const f = fresh(); f.sent = save.sent || {}; f.sessions = save.sessions; f.days = save.days; f.firstAt = save.firstAt;
  for (const k of Object.keys(save)) delete save[k]; Object.assign(save, f); persist();
}
