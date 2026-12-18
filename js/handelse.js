// Händelsen «Fjorden öppnar» (1.1): sju dagar från första gången spelaren startar 1.1. Varje dag finns en gåva och en
// fjordutmaning (tre fiskar i fjorden, eller var som helst så länge fjorden är låst). App Store-händelsen
// (In-App Event, app/tools/asc-event.mjs) pekar hit.
import { save, persist } from './state.js';
import { dayNo, ZONE, fjordOpen } from './game.js';

export const EVENT_DAYS = 7;
export const EVENT_GIFTS = [150, 200, 250, 300, 400, 500, 1000];
export const EVENT_GOAL = 3, EVENT_PRIZE = 150;

// startar händelsen första gången (anropas vid start)
export function eventInit(now = Date.now()) {
  if (save.event) return;
  save.event = { start: dayNo(now), gava: {}, utm: {}, fangst: null };
  persist();
}
// dagen i händelsen (0–6), eller -1 när den inte pågår
export function eventDay(now = Date.now()) {
  const e = save.event; if (!e) return -1;
  const d = dayNo(now) - e.start;
  return d >= 0 && d < EVENT_DAYS ? d : -1;
}
export const eventActive = (now = Date.now()) => eventDay(now) >= 0;
export const eventGiftReady = (now = Date.now()) => eventActive(now) && !save.event.gava[eventDay(now)];
export function eventClaimGift(now = Date.now()) {
  const d = eventDay(now); if (d < 0 || save.event.gava[d]) return 0;
  save.event.gava[d] = 1; save.coins += EVENT_GIFTS[d]; persist();
  return EVENT_GIFTS[d];
}
// dagens utmaning: { n, mal, klar, tagen, fjord }
export function eventChallenge(now = Date.now()) {
  const d = eventDay(now); if (d < 0) return null;
  const e = save.event, dn = dayNo(now);
  const n = e.fangst?.dag === dn ? e.fangst.n : 0;
  return { n: Math.min(n, EVENT_GOAL), mal: EVENT_GOAL, klar: n >= EVENT_GOAL, tagen: !!e.utm[d], fjord: fjordOpen() };
}
// en landad fisk (pimpel eller sax) räknas i fjorden, eller var som helst så länge fjorden är låst
export function eventCatch(f, now = Date.now()) {
  if (!eventActive(now)) return;
  if (fjordOpen() && ZONE[f.zon].lake !== 'f') return;
  const e = save.event, dn = dayNo(now);
  if (e.fangst?.dag !== dn) e.fangst = { dag: dn, n: 0 };
  e.fangst.n++; persist();
}
export function eventClaimChallenge(now = Date.now()) {
  const c = eventChallenge(now); if (!c || !c.klar || c.tagen) return 0;
  save.event.utm[eventDay(now)] = 1; save.coins += EVENT_PRIZE; persist();
  return EVENT_PRIZE;
}
// något att hämta i händelsen (pricken på knappen)
export const eventSomething = (now = Date.now()) => eventGiftReady(now) || !!(eventChallenge(now)?.klar && !eventChallenge(now)?.tagen);

// «Nytt»-märkena (E6): visas tills spelaren har öppnat saken
export const NYTT = ['karta', 'fjord', 'garderob', 'butik', 'handelse'];
export const isNytt = (k) => !save.nytt?.[k];
export function seenNytt(k) { if (save.nytt?.[k]) return; (save.nytt ||= {})[k] = 1; persist(); }
