// Hjälpsamma följeslagare (apprapporten s7): följeslagaren gör något för spelaren, inte bara sitter på isen.
//   katten Morris  kommer med en fisk från isen var 8:e minut man spelar (inte mitt i en kamp)
//   hunden Lajka   drar hinken till kiosken: +10 % på allt som säljs (game.js priceFor)
//   sälungen Pricken hittar mynt på isen en gång om dagen
import { save, persist } from './state.js';
import { pickFish, rollWeight, addCatch, dayNo } from './game.js';

export const HJALP = {
  cat: 'En fisk var 8:e minut',
  dog: '+10 % i kiosken',
  seal: 'Hittar mynt varje dag',
  fox: '+1 passpoäng per fisk',   // Polarräven Frost (1.2, Isfiskepasset): js/pass.js
};
export const KATT_S = 8 * 60;
let katt = 0;

// anropas en gång i sekunden när man står på sjön utan öppen ruta → en händelse att visa, eller null
export function foljeslagareTick(dt, fiskar) {
  if (save.pet === 'cat') {
    katt += dt;
    if (katt >= KATT_S && !fiskar) {
      katt = 0;
      const f = pickFish(save.zone, save.bait, Math.random, Date.now(), true), g = rollWeight(f), r = addCatch(f, g);
      return { typ: 'katt', f, g, ny: r.ny };
    }
  }
  if (save.pet === 'seal' && save.salDag !== dayNo()) {
    save.salDag = dayNo();
    const n = 30 + Math.floor(Math.random() * 41);
    save.coins += n; persist();
    return { typ: 'sal', n };
  }
  return null;
}
