// Sjökartan (progressionen): morfars sjökort med Norrsjöns fyra zoner och Djupsjöns två. Varje zon visar hur många
// arter som är hittade; låsta zoner står med låset och vad som krävs (borr eller antal arter, eller sjökortet).
import { ui, C, text, tw, nine, button, roundButton, bar, icon, fit, para, panel } from './ui.js';
import { assets, draw, drawFoot, spr } from './assets.js';
import { play, music } from './sound.js';
import { t } from './i18n.js';
import { save, persist } from './state.js';
import { ZONES, ZONE, LAKES, zoneLock, zoneFish, speciesCount, DRILLS, lakeFish, skyNow } from './game.js';
import { owns } from './kop.js';
import { isNytt, seenNytt } from './handelse.js';

// reservplatser om kartan saknar koordinater (andel av bilden)
const FALLBACK = { z1: [0.35, 0.36], z2: [0.18, 0.2], z3: [0.55, 0.22], z4: [0.72, 0.1], z5: [0.4, 0.74], z6: [0.66, 0.86], z7: [0.5, 0.82], z8: [0.4, 0.5], z9: [0.6, 0.2] };
// sidorna: Norrsjön och Djupsjön på morfars karta, Ishavsfjorden på en egen (1.1)
const PAGE = (z) => (ZONE[z].lake === 'f' ? 'f' : 'nd');

export function makeMap(G, focus) {
  let time = 0, sel = focus || save.zone, page = PAGE(sel);
  seenNytt('karta');
  return {
    name: 'map',
    draw(ctx, dt) {
      time += dt;
      music('meny', { sky: skyNow() });
      ctx.fillStyle = '#3c4c78'; ctx.fillRect(0, 0, ui.W, ui.H);
      const bgN = page === 'f' && spr('map_bg_f') ? 'map_bg_f' : 'map_bg';
      const mb = spr(bgN), mw = mb?.w || 232, mh = mb?.h || 320;
      const top = ui.safeT + 30, mx = Math.round((ui.W - mw) / 2), my = top;
      if (!draw(ctx, bgN, mx, my)) { nine(ctx, 'panel_paper', mx, my, mw, mh); }
      text(ctx, page === 'f' ? t('Ishavsfjorden') : t('Sjökortet'), ui.W >> 1, ui.safeT + 9, { font: 'big', align: 'center', color: C.paper, outline: C.ink });
      roundButton(ctx, 6, ui.safeT + 3, 'back', () => G.goto('lake'), { sound: 'close' });
      // byt sida: fjorden ↔ sjöarna
      roundButton(ctx, ui.W - 30, ui.safeT + 3, page === 'f' ? 'arrow_l' : 'arrow_r', () => { page = page === 'f' ? 'nd' : 'f'; sel = page === 'f' ? 'z7' : (ZONE[save.zone].lake === 'f' ? 'z1' : save.zone); if (page === 'f') seenNytt('fjord'); play('page'); }, { sound: false });
      if (page !== 'f' && isNytt('fjord')) draw(ctx, 'badge_new', ui.W - 14, ui.safeT);
      // sjöarnas räkning
      const nN = speciesCount(lakeFish('n')), nD = speciesCount(lakeFish('d'));
      for (const z of ZONES) {
        if (PAGE(z.id) !== page) continue;
        const p = (page === 'f' ? assets.zones_f?.[z.id] : null) || assets.zones?.[z.id], [px, py] = p ? [mx + p[0], my + p[1]] : [mx + FALLBACK[z.id][0] * mw, my + FALLBACK[z.id][1] * mh];
        const lock = zoneLock(z.id), on = sel === z.id;
        drawFoot(ctx, 'map_pin', px, py + (on ? -Math.round(Math.abs(Math.sin(time * 4)) * 2) : 0), on ? 1 : 0) || (ctx.fillStyle = on ? C.sun : C.terra, ctx.fillRect(px - 4, py - 12, 8, 12));
        if (lock) draw(ctx, 'map_lock', px - 7, py - 10) || icon(ctx, 's_lock', px - 4, py - 8);
        const lbl = t(z.name), lw = tw(lbl, 'small') + 6;
        { const X = Math.round(px - lw / 2) - 1, Y = py + 2, B = (c, a, b, w, h) => { ctx.fillStyle = c; ctx.fillRect(a, b, w, h); }; B('#3a2018', X + 1, Y, lw, 11); B('#3a2018', X, Y + 1, lw + 2, 9); B('#7a4a2c', X + 1, Y + 1, lw, 9); B('#a26c40', X + 1, Y + 1, lw, 1); B('#54301e', X + 1, Y + 9, lw, 1); }   // liten träskylt utan spikar
        text(ctx, lbl, px, py + 5, { font: 'small', align: 'center', color: lock ? C.grey : C.cream });
        ui.hit(px - 18, py - 22, 36, 36, () => { sel = z.id; play('page'); });
        if (save.zone === z.id) icon(ctx, 's_fish', px + 6, py - 20);
      }
      // den valda zonen
      const z = ZONE[sel], lock = zoneLock(sel), fish = zoneFish(sel), n = speciesCount(fish);
      const ph = 92, py0 = Math.min(ui.H - ui.safeB - ph - 6, my + mh + 6), w = Math.min(ui.W - 12, 232), x = (ui.W - w) >> 1;
      nine(ctx, 'panel_paper', x, py0, w, ph);
      // zonens namn och sjön till vänster, antalet arter till höger; räcker inte bredden tas sjöns namn bort (står i rubriken)
      const arter = t('{0}/{1} arter', n, fish.length), plats = w - 20 - tw(arter) - 6;
      const namn = tw(`${t(z.name)} • ${t(LAKES[z.lake])}`) <= plats ? `${t(z.name)} • ${t(LAKES[z.lake])}` : fit(t(z.name), plats);
      text(ctx, namn, x + 10, py0 + 9, { color: C.ink });
      text(ctx, arter, x + w - 10, py0 + 9, { align: 'right', color: C.green3 });
      bar(ctx, x + 10, py0 + 22, w - 20, n / fish.length);
      if (lock) {
        icon(ctx, 'lock', x + 8, py0 + 36);
        const why = lock.drill ? t('Isen är för tjock. Kräver {0}.', t(DRILLS[lock.drill].name)) : t('Hitta {0} arter i journalen ({1} nu).', lock.art, speciesCount());
        para(ctx, why, x + 28, py0 + 37, w - 38, { color: C.ink, font: 'med' });
        if (z.kop && !owns(z.kop)) button(ctx, x + 10, py0 + ph - 28, w - 20, 22, t(z.kop === 'fjordkort' ? 'Sjökort: Ishavsfjorden' : 'Sjökort: Djupsjön'), () => G.menus.show('shop', z.kop), { color: 'yellow', icon: z.kop === 'fjordkort' ? 'iap_fjord' : 'chart' });
        else button(ctx, x + 10, py0 + ph - 28, w - 20, 22, t('Till kiosken'), () => { G.goto('lake'); G.menus.show('kiosk'); }, { color: 'cream', icon: 'kiosk' });
      } else {
        para(ctx, t(DESC[sel]), x + 10, py0 + 36, w - 20, { color: C.ink, font: 'small', lh: 8 });
        button(ctx, x + 10, py0 + ph - 28, w - 20, 22, save.zone === sel ? t('Tillbaka till isen') : t('Fiska här'), () => {
          if (save.zone !== sel) { save.zone = sel; persist(); G.st8Once('zon_' + sel); }
          G.goto('lake');
        }, { color: 'yellow', icon: 'fish' });
      }
    },
  };
}
const DESC = {
  z1: 'Grunt vatten med sand och sten nära stugan. Abborre och mört nappar gärna.',
  z2: 'Vassen i viken: gädda, braxen och lake gömmer sig bland stråna.',
  z3: 'Mitt i sjön är det djupt och mörkt. Gös, sik och röding, och stora lakar på kvällen.',
  z4: 'Viken i norr glittrar. När norrskenet brinner vaknar de sällsynta arterna, och Silvergäddan.',
  z5: 'Djupsjöns kalla källa: klart blått vatten och fiskar som glittrar som is.',
  z6: 'Avgrunden. Ingen har sett botten. Djupkungen lever här, säger de.',
  z7: 'Där fjorden möter havet: sill, torsk och flundror under havsisen. Sigge har sin bod här.',
  z8: 'Tångskogen vajar under isen. Kolja, sej och havskatt jagar mellan stjälkarna.',
  z9: 'Ishavsdjupet är svart och kallt. Hälleflundran vilar här, och när norrskenet brinner stiger Ishavshajen.',
};
