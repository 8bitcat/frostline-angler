// DAGENS GÅVA och dagarna på isen. Sju kort, ett per kalenderdag man öppnar spelet. En missad dag tar aldrig bort
// något: både kortserien och dagarna fortsätter där man var (balansrundan 23 dec, förut nollades de). 3, 7, 14 och 30
// dagar firas med extra mynt. Dagen räknas på telefonens lokala datum.
// Läget sparas för sig (frostline.gavor), så att «Börja om» inte tar bort sviten.
import { save, persist } from './state.js';
const KEY = 'frostline.gavor';
// coins = mynt; dag 5 är en mysterielåda, dag 7 det största
export const CARDS = [
  { coins: 30 }, { coins: 50 }, { coins: 40 }, { coins: 80 }, { mystery: true }, { coins: 100 }, { coins: 250, big: true },
];
export const MILESTONES = [{ n: 3, coins: 60 }, { n: 7, coins: 200 }, { n: 14, coins: 400 }, { n: 30, coins: 1000 }];
function read() { try { return { ix: 0, last: '', streak: 0, freeze: 1, best: 0, weeks: 0, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch { return { ix: 0, last: '', streak: 0, freeze: 1, best: 0, weeks: 0 }; } }
export const gv = read();
function persistG() { try { localStorage.setItem(KEY, JSON.stringify(gv)); } catch { /* ingen lagring */ } }

export const dayKey = (ms = Date.now()) => { const d = new Date(ms); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };

export const giftReady = (now = Date.now()) => gv.last !== dayKey(now);
// antal dagar man har tagit gåvan (innan dagens kort tas)
export const streakNow = () => gv.streak;
export const nextMilestone = (n = streakNow()) => MILESTONES.find((m) => m.n > n) || null;

// tar emot dagens kort → { card, ix, coins, streak, milestone } eller null om redan taget
export function claim(now = Date.now()) {
  if (!giftReady(now)) return null;
  const today = dayKey(now);
  gv.streak += 1;
  gv.last = today; gv.best = Math.max(gv.best, gv.streak);
  const ix = gv.ix % 7, card = CARDS[ix];
  const out = { card, ix, coins: card.coins || 0, streak: gv.streak, milestone: null };
  if (card.mystery) {
    let h = 0; for (const c of today) h = (h * 31 + c.charCodeAt(0)) >>> 0;
    out.coins = [60, 90, 150][h % 3];
  }
  if (ix === 6) gv.weeks += 1;
  gv.ix = (gv.ix + 1) % 7;
  const ms = MILESTONES.find((m) => m.n === gv.streak);
  if (ms) { out.milestone = ms; out.coins += ms.coins || 0; }
  save.coins += out.coins;
  persistG(); persist();
  return out;
}
export const _gavor = { gv, persistG };
