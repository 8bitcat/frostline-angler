// Köpen i appen: vilka produkter som finns och vad som är köpt (betalplanen i KONCEPT.md).
// Det köpta sparas för sig (frostline.kop), inte i sparfilen, så att «Börja om» aldrig tar bort ett köp.
// Inget köp låser något för gott: varje fisk och varje sjö går att nå genom att spela, och köpen förkortar bara väntan.
import { save, persist } from './state.js';
export const KOP_KEY = 'frostline.kop';

// usd = reservpriset som visas tills StoreKit har svarat (StoreKit visar spelarens egen valuta)
export const PRODUCTS = {
  polarnatt: { once: true, usd: '2.99 USD', coins: 500, name: 'Startpaket Polarnatt', desc: 'Järnborr, en extra sax och 500 mynt', icon: 'polar' },
  vedkamin: { once: true, usd: '4.99 USD', name: 'Vedkaminen', desc: 'Saxarna får fånga dubbelt så mycket medan du är borta, för alltid', icon: 'wood' },
  djupsjon: { once: true, usd: '3.99 USD', name: 'Sjökort: Djupsjön', desc: 'Öppnar Djupsjön direkt med 15 nya arter', icon: 'chart' },
  mynthink: { usd: '1.99 USD', coins: 2000, name: 'Mynthink', desc: '2 000 mynt till bättre borr, bete och stugan', icon: 'coinbag' },
};
export const ORDER = ['polarnatt', 'vedkamin', 'djupsjon', 'mynthink'];

function read() { try { const k = JSON.parse(localStorage.getItem(KOP_KEY) || '{}'); return { own: k.own || {}, tx: k.tx || [] }; } catch { return { own: {}, tx: [] }; } }
export const kop = read();
export function persistKop() { try { localStorage.setItem(KOP_KEY, JSON.stringify(kop)); } catch { /* ingen lagring */ } }
export const owns = (k) => !!kop.own[k];

// ger köpet; → true om något nytt gavs
export function grantProduct(k) {
  const p = PRODUCTS[k];
  if (!p) return false;
  if (p.once && kop.own[k]) return false;
  if (p.once) kop.own[k] = true;
  if (p.coins) save.coins += p.coins;
  if (k === 'polarnatt' && save.drill < 1) save.drill = 1;
  persist(); persistKop();
  return true;
}
