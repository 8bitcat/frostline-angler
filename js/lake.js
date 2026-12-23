// Sjön – spelets huvudskärm. Uppifrån: himmel (dag, skymning, natt med norrsken), stranden med stugan och kiosken,
// isen med ditt pimpelhål och fem platser för saxar, isflakets kant, vattnet med fiskarna och botten för zonen.
// Längst ned: knappraden. Pimpelhålet ger spänningsspelet: sänk linan, napp, håll RULLA IN och håll nålen i det gröna.
import { ui, C, text, tw, nine, button, roundButton, bar, icon, fit, para, paraH, wrap } from './ui.js';
import { assets, draw, drawFoot, animFrame, spr } from './assets.js';
import { play, loop, music } from './sound.js';
import { t, LANG, fishLang, TUS } from './i18n.js';
import { save, persist } from './state.js';
import { FISKAR } from './fiskar.js';
import {
  ZONE, LAKES, zoneFish, speciesCount, lakeFish, BAITS, DRILLS, drillLevel, holes, SLOTS, waiting, linesFree, setLine,
  drillHole, removeLine, linePeriod, pickFish, rollWeight, wnorm, BEHAVIOR, auroraNow, skyNow, nightNow, fishAvailable,
  questsReady, nextCabin, upgradeInfo, smokeReady, fmtKg, starsFor, baitTop, nextBod, BOD, vader, varNu, vevFart, linDrag, nappFart,
} from './game.js';
import { eventActive, eventSomething, isNytt } from './handelse.js';
import { helgNr, helgPagar, helgKvar, helgKanStarta } from './helg.js';
import { passNagotRedo } from './pass.js';
import { giftReady, streakNow } from './gavor.js';
import { owns } from './kop.js';
import { guide, arrow } from './guide.js';

const name = (f) => fishLang(f);
export const fishName = name;

// ---------- layout (räknas om varje bildruta) ----------
export function layout() {
  const top = ui.safeT, HZ = top + 112, BOT = ui.H - ui.safeB - 74;   // knappraden har text under de runda knapparna
  const ax = 54, holeY = HZ + 27;
  const x0 = 80, x1 = ui.W - 16, step = (x1 - x0) / (SLOTS - 1);
  const slots = Array.from({ length: SLOTS }, (_, k) => Math.round(x0 + k * step));
  return { top, HZ, ICE: HZ, EDGE: HZ + 46, WATER: HZ + 58, BOT, ax, holeY, slots };
}

// toppfärgen ur en himmelsbild (fyller ovanför bilden)
const topCol = new Map();
function skyTop(name) {
  if (topCol.has(name)) return topCol.get(name);
  const s = spr(name); let c = '#2a1c1e';
  if (s) { try { const cv = document.createElement('canvas'); cv.width = 1; cv.height = 1; const x = cv.getContext('2d'); x.drawImage(s.img, 0, 0, 1, 1, 0, 0, 1, 1); const d = x.getImageData(0, 0, 1, 1).data; c = `rgb(${d[0]},${d[1]},${d[2]})`; } catch { /* ok */ } topCol.set(name, c); }
  return c;
}
function tileX(ctx, name, y, off = 0, frame = 0) {
  const s = spr(name); if (!s) return false;
  const o = ((Math.round(off) % s.w) + s.w) % s.w;
  for (let x = -o; x < ui.W; x += s.w) draw(ctx, name, x, y, frame);
  return true;
}
function tileY(ctx, name, x0, y0, y1) {   // en lodrät övergång kaklad i sidled mellan y0 och y1
  const s = spr(name); if (!s) return false;
  ctx.save(); ctx.beginPath(); ctx.rect(0, y0, ui.W, y1 - y0); ctx.clip();
  for (let x = 0; x < ui.W; x += s.w) draw(ctx, name, x, y0);
  if (y0 + s.h < y1) { ctx.fillStyle = skyBottom(name, s); ctx.fillRect(0, y0 + s.h, ui.W, y1 - y0 - s.h); }
  ctx.restore();
  return true;
}
const botCol = new Map();
function skyBottom(name, s) {
  if (botCol.has(name)) return botCol.get(name);
  let c = '#1c1a30';
  try { const cv = document.createElement('canvas'); cv.width = 1; cv.height = 1; const x = cv.getContext('2d'); x.drawImage(s.img, 0, s.h - 1, 1, 1, 0, 0, 1, 1); const d = x.getImageData(0, 0, 1, 1).data; c = `rgb(${d[0]},${d[1]},${d[2]})`; } catch { /* ok */ }
  botCol.set(name, c); return c;
}

export function makeLake(G) {
  let time = 0;
  const flakes = Array.from({ length: 26 }, () => ({ x: Math.random() * 300, y: Math.random() * 300, v: 6 + Math.random() * 10, f: (Math.random() * 3) | 0, s: Math.random() * 6 }));
  const storm = Array.from({ length: 110 }, () => ({ x: Math.random() * 300, y: Math.random() * 300, v: 24 + Math.random() * 18, f: (Math.random() * 3) | 0 }));   // 1.2: snöyra
  // fiskarna som simmar under isen (bara utseende)
  let swim = [], swimZone = null;
  function fillSwim(L) {
    const z = save.zone, list = zoneFish(z).filter((f) => fishAvailable(f) && f.rar <= 3);
    swim = Array.from({ length: 5 }, (_, i) => {
      const f = list[(Math.random() * list.length) | 0] || FISKAR[0];
      return { f, x: Math.random() * ui.W, y: 0, d: 0.25 + 0.65 * Math.random(), v: (6 + Math.random() * 10) * (Math.random() < 0.5 ? -1 : 1), ph: Math.random() * 6 };
    });
    swimZone = z;
  }
  const fx = [];                                   // engångseffekter { name, x, y, t0, fps, frames }
  const addFx = (n, x, y) => { const s = spr(n); fx.push({ n, x, y, t0: time, len: s ? s.frames / (s.fps || 10) : 0.5 }); };
  let drilling = null;                             // { k, t0, secs }
  let armed = null;                                // sax som ett första tryck pekat ut (andra trycket tar upp den)
  const skyFx = { sky: null, prev: null, f: 1, aur: 0 };
  let fly = null;                                  // saxarnas fångst på väg till hinken
  let build = null;                                // { t0, from } stugan eller sjöboden byggs
  // isborren i hålet som borras: skaftet sjunker, veven går runt och isflisor sprutar (ritad i kod, ljus uppifrån vänster)
  function auger(ctx, x, y, el, k) {
    const sink = Math.round(Math.min(1, k) * 6), top = y - 22 + sink, a = el * 9, R = (c, X, Y, W, H) => { ctx.fillStyle = c; ctx.fillRect(X, Y, W, H); };
    R('#383a48', x - 1, top, 4, 22 - sink); R('#d4d2ce', x, top, 1, 22 - sink); R('#868890', x + 1, top, 1, 22 - sink);        // skaftet
    for (let q = y - 1, n = 0; q > top + 9; q--, n++) {                      // spiralen snurrar
      const p = (n + Math.floor(el * 14)) % 3; R('#383a48', x - 3 + p, q, 6, 1); R(p ? '#aeaeb0' : '#f2f0ea', x - 2 + p, q, 3, 1);
    }
    const hx = Math.round(Math.cos(a) * 6), dp = Math.sin(a) > 0, vx = Math.min(x, x + hx);   // veven: armen svänger runt skaftet
    R('#383a48', vx - 1, top + 3, Math.abs(hx) + 4, 3); R('#d4d2ce', vx, top + 4, Math.abs(hx) + 2, 1);
    R('#4e1a22', x + hx - 1, top - 1, 4, 5); R(dp ? '#ae3038' : '#d84a40', x + hx, top, 2, 3); R(dp ? '#d84a40' : '#ff9a84', x + hx, top, 1, 1);
    R('#46281c', x - 4, top - 3, 10, 4); R('#c88c50', x - 3, top - 2, 8, 2); R('#f6d8a4', x - 3, top - 2, 6, 1);                // T-handtaget
    for (let i = 0; i < 4; i++) {                                             // isflisor
      const t = (el * 2.4 + i * 0.25) % 1, dir = i % 2 ? 1 : -1;
      ctx.fillStyle = i % 3 ? '#fff8ec' : '#cfe6f2';
      ctx.fillRect(Math.round(x + dir * (3 + t * 10)), Math.round(y - 2 - Math.sin(t * Math.PI) * 7), 1 + (i === 0), 1);
    }
  }
  // dammoln runt foten: platta gräddvita moln i pixlar som växer och tunnas ut (inga gradienter)
  function dust(ctx, cx, by, el, w) {
    const k = Math.min(1, el / 1.5), n = 7;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI + Math.PI, r = 4 + k * 10 + (i % 2) * 3;
      const x = Math.round(cx + Math.cos(a) * (w / 2 + k * 8) * (i % 2 ? 0.8 : 1)), y = Math.round(by + Math.sin(a) * 6 - k * 6);
      if (k > 0.75 && (i + Math.floor(el * 20)) % 2) continue;     // tunnas ut på slutet
      ctx.fillStyle = i % 3 ? '#fff8ec' : '#e6d8c0';
      for (let dy = -r; dy <= r; dy++) { const hw = Math.round(Math.sqrt(r * r - dy * dy)); ctx.fillRect(x - hw, y + dy, hw * 2, 1); }
      ctx.fillStyle = '#cddce6'; for (let dy = r >> 1; dy <= r; dy++) { const hw = Math.round(Math.sqrt(r * r - dy * dy)); ctx.fillRect(x - hw + 2, y + dy, Math.max(0, hw * 2 - 2), 1); }   // skugga nedtill
    }
    if (el < 0.95 && Math.floor(el * 6) !== Math.floor((el - 1 / 60) * 6)) addFx('fx_sparkle', cx - 4 + (Math.floor(el * 6) % 3 - 1) * 12, by - 30);
  }   // övertoning av himlen och norrskenet
  let msg = null;                                  // { s, t }
  // vibration i iPhone-appen (Capacitor Haptics, finns från appbygget efter 1.1); tyst annars
  const buzz = (k) => { try { const H = window.Capacitor?.Plugins?.Haptics; if (!H) return; if (k === 'ok') H.notification?.({ type: 'SUCCESS' }); else H.impact?.({ style: k }); } catch { /* ingen vibration */ } };
  const say = (s, d = 2.6, onTap = null) => { msg = { s, t: time, d, onTap }; };   // onTap: lappen går att trycka på

  // ---------- pimpelfisket ----------
  let F = null;                                    // { ph, t0, f, g, T, P, hold, slack, spike, … }
  const holding = { on: false };
  function startFishing() {
    if (F || drilling) return;
    const L = layout();
    const tut = !save.caught;
    const f = tut ? FISKAR.find((x) => x.id === 'mort') : pickFish(save.zone, save.bait);
    const g = tut ? 180 : rollWeight(f);
    const depth = L.WATER + 30 + (L.BOT - L.WATER - 70) * (0.35 + 0.5 * Math.random());
    const side = Math.random() < 0.5 ? -1 : 1;     // -1 = fisken kommer från vänster (tittar åt höger)
    F = { ph: 'sink', t0: time, f, g, T: 0.25, P: 0, slack: 0, spike: 0, depth, ly: L.holeY, wait: tut ? 1.2 : (1.2 + Math.random() * 3.2) / nappFart(), tut,
      side, fx: tut ? L.ax + 1 + side * 34 : side < 0 ? -60 : ui.W + 60, fy: depth + (Math.random() * 30 - 15), dir: 1, arr: null };   // i guiden kommer fisken nära
    play('sink');
    G.st8Once('forsta_kast');
    guide.done('fiska');
  }
  function endFishing() { F = null; holding.on = false; }
  const hookX = (L) => L.ax + 1;                   // krokens spets längst ned på pimpeln (lure 5×9)
  const hookY = () => Math.round(F.ly) + 7;
  const BITE_SECS = 4;                             // så länge fisken sitter kvar om ingen håller inne (inte i guiden)
  // fisken i väntan och napp: F.fx/F.fy är munnen, bilden vänds så att munnen pekar mot kroken
  function drawHookedFish(ctx) {
    const n = 'fish_' + F.f.id, s = spr(n), w = s?.w || 24, h = s?.h || 10;
    const x = F.side < 0 ? Math.round(F.fx) - w + 1 : Math.round(F.fx), y = Math.round(F.fy) - (h >> 1);
    draw(ctx, n, x, y, Math.floor(time * (F.ph === 'bite' ? 12 : 4)), F.side > 0) || (ctx.fillStyle = '#948a7c', ctx.fillRect(x, y, w, h));
  }
  function stepFishing(dt) {
    if (!F) return;
    const L = layout(), el = time - F.t0, beh = BEHAVIOR[F.f.typ] || BEHAVIOR.lugn;
    if (F.ph === 'sink') {
      F.ly = L.holeY + (F.depth - L.holeY) * Math.min(1, el / 0.8);
      if (el >= 0.8) { F.ph = 'wait'; F.t0 = time; }
    } else if (F.ph === 'wait') {
      // fisken simmar fram med munnen mot kroken (F.fx/F.fy = munnen), nafsar ett par gånger och biter sedan
      const hx = hookX(L), hy = hookY();
      const gap = F.arr == null ? 7 : 3 + Math.round(3 * Math.abs(Math.sin((time - F.arr) * 5)));
      const tx = hx + F.side * gap;
      F.fx += Math.sign(tx - F.fx) * Math.min(Math.abs(tx - F.fx), dt * (F.arr == null ? 50 * nappFart() : 80));
      F.fy += (hy - F.fy) * Math.min(1, dt * 3);
      if (F.arr == null && Math.abs(tx - F.fx) < 2) F.arr = time;
      if (el >= F.wait && F.arr != null && time - F.arr > 0.9) {
        F.ph = 'bite'; F.t0 = time; F.fx = hx; F.fy = hy + 3; F.ly += 3; holding.on = false;
        play('bite'); buzz('MEDIUM'); addFx('fx_ripple', L.ax - 10, L.holeY - 3);
      }
    } else if (F.ph === 'bite') {
      // fisken sitter på kroken: spelaren måste hålla inne för att börja rulla in
      F.fx = hookX(L) + (Math.floor(time * 16) % 2 ? 1 : -1);
      if (holding.on && el > 0.15) {
        // över till kampen: F.fx/F.fy blir bildens övre vänstra hörn, munnen kvar på kroken
        const s = spr('fish_' + F.f.id), w = s?.w || 24, h = s?.h || 10;
        F.dir = F.side < 0 ? 1 : -1;
        F.fx = F.side < 0 ? F.fx - w + 1 : F.fx; F.fy -= h >> 1; F.depth = F.fy;
        F.ph = 'fight'; F.t0 = time;
      } else if (!F.tut && el > BITE_SECS) { F.from = 'bite'; F.ph = 'lost'; F.t0 = time; F.why = t('Fisken smet!'); play('fel'); }
    } else if (F.ph === 'fight') {
      const wn = wnorm(F.f, F.g), sf = 1 + wn * 0.6 + (F.f.rar - 1) * 0.25, rk = (1 - 0.18 * save.reel) * linDrag();
      if (Math.random() < beh.freq * dt * (F.tut ? 0.3 : 1)) F.spike = Math.max(F.spike, beh.spike * (0.6 + Math.random() * 0.6));
      F.spike *= Math.exp(-3 * dt);
      const pull = (beh.pull * (0.8 + 0.4 * wn) + F.spike + Math.sin(el * beh.speed) * 0.05) * rk * (F.tut ? 0.5 : 1);
      const hold = holding.on;
      F.T += (hold ? 0.42 + pull * 1.6 : -0.55 + pull * 0.6) * dt;
      F.T = Math.max(0, F.T);
      if (F.T > 0.85 && !F.red) { F.red = 1; buzz('LIGHT'); } else if (F.T < 0.78) F.red = 0;   // en lätt knack när nålen går in i det röda
      // små fiskar landas fort (6–10 s), tunga och sällsynta får ta tid; lite framsteg även strax under det gröna
      const quick = 1.9 - 0.9 * Math.max(0, Math.min(1, Math.log(F.g / 300) / Math.log(2000 / 300))) - 0.15 * (F.f.rar - 1);   // under 300 g: snabbast, 2 kg och uppåt: som förut
      if (hold && F.T >= 0.15 && F.T < 0.85) F.P += (0.22 + 0.05 * save.reel) * vevFart() * quick / sf * dt * (F.T < 0.3 ? 0.5 : F.T < 0.78 ? 1 : 0.5);
      else if (!hold) F.P = Math.max(0, F.P - 0.03 * dt);
      if (hold && Math.random() < dt * 8) play('reel');
      F.slack = F.T < 0.12 ? F.slack + dt : 0;
      // fisken drar åt sidorna och stiger mot hålet när den rullas in
      F.fx += F.dir * (10 + pull * 40) * dt; if (F.fx < 16 || F.fx > ui.W - 40) F.dir *= -1; if (Math.random() < dt * 0.8) F.dir *= -1;
      F.fy = F.depth + (L.holeY + 14 - F.depth) * F.P;
      F.ly = F.fy;
      if (F.T >= 1) { F.from = 'fight'; F.ph = 'lost'; F.t0 = time; F.why = t('Linan brast!'); play('snap'); buzz('HEAVY'); addFx('fx_snap', F.fx, F.fy - 8); G.st8Once('forsta_brast'); }
      else if (F.slack > 3) { F.from = 'fight'; F.ph = 'lost'; F.t0 = time; F.why = t('Fisken slet sig.'); play('fel'); }
      else if (F.P >= 1) { F.ph = 'landed'; F.t0 = time; play('splash'); buzz('ok'); addFx('fx_splash', L.ax - 12, L.holeY - 14); setTimeout(() => play('flop'), 450); }
    } else if (F.ph === 'landed') {
      if (el > 1.1) { const c = F; endFishing(); G.landed(c.f, c.g); }
    } else if (F.ph === 'lost') {
      if (el > 1.6) endFishing();
    }
  }

  // ---------- hålen ----------
  const saxMin = () => Math.round(linePeriod() / 60000);
  // första saxen: säg hur ofta den fångar (en gång)
  function saxTip() { if (save.saxTip) return; save.saxTip = 1; persist(); say(t('Saxen fångar en fisk var {0}:e minut, också när appen är stängd.', saxMin()), 4.5); }
  function tapSlot(k) {
    if (F) return;
    const z = save.zone, h = holes(z), s = h[k];
    if (drilling) return;
    if (!s) {
      if (linesFree() <= 0) { say(t('Alla saxar är ute. Köp fler i kiosken.')); play('fel'); return; }
      drilling = { k, t0: time, secs: DRILLS[drillLevel()].secs }; play('drill');
      return;
    }
    if (s === 1) {
      if (setLine(z, k)) { play('sink'); guide.done('sax'); G.st8Once('forsta_sax'); saxTip(); }
      else { say(t('Alla saxar är ute. Köp fler i kiosken.')); play('fel'); }
      return;
    }
    // en sax: har den fångst tas allt in, annars visar första trycket läget och andra tar upp den
    const w = waiting();
    if (w.n > 0) { G.collect(); return; }
    if (armed === k) { armed = null; removeLine(z, k); play('collect'); say(t('Du tog upp saxen.')); return; }
    armed = k; setTimeout(() => { if (armed === k) armed = null; }, 2500);
    const next = Math.max(1, Math.ceil(((s.t + linePeriod()) - Date.now()) / 60000));
    say(t('Saxen fiskar. Nästa fisk om ca {0} min. Tryck igen för att ta upp den.', next), 3);
  }

  const S = {
    name: 'lake',
    get fishing() { return !!F; },
    startFishing,
    pointerDown(x, y) {
      const L = layout();
      if (F?.ph === 'fight' || F?.ph === 'bite') { holding.on = true; return; }   // hela skärmen är RULLA IN under kampen
    },
    pointerUp() { holding.on = false; },
    key(down) { if (F) holding.on = down; },
    draw(ctx, dt) {
      const frozen = !!F && !!G.menus.open;          // pausen (och inställningarna i den) fryser kampen
      if (frozen) holding.on = false; else time += dt;
      const L = layout(), sky = skyNow(), aur = auroraNow(), night = sky === 'night';
      if (swimZone !== save.zone) fillSwim(L);
      music(aur ? 'natt' : 'sjo', { sjo: ZONE[save.zone].lake, sky });   // miljöslingan väljs efter sjö och tid (sound.js)
      // ---------- himlen ----------
      // himlen och norrskenet tonar över i steg om en fjärdedel (pixelkänsla) i stället för att byta på en bildruta
      if (skyFx.sky == null) { skyFx.sky = sky; skyFx.prev = sky; skyFx.f = 1; skyFx.aur = aur ? 1 : 0; }
      if (sky !== skyFx.sky) { skyFx.prev = skyFx.sky; skyFx.sky = sky; skyFx.f = 0; }
      skyFx.f = Math.min(1, skyFx.f + dt / 3);
      skyFx.aur = Math.max(0, Math.min(1, skyFx.aur + (aur ? dt : -dt) / 3.5));
      const step4 = (v) => Math.round(v * 4) / 4;
      const drawSky = (sk) => {
        const n = 'sky_' + sk;
        ctx.fillStyle = skyTop(n); ctx.fillRect(0, 0, ui.W, L.HZ);
        tileX(ctx, n, L.HZ + 10 - (spr(n)?.h || 160));
        if (sk !== 'day') tileX(ctx, 'stars', L.HZ - 150, 0, Math.floor(time * 1.3) % 2) && sk === 'night' && tileX(ctx, 'stars', L.HZ - 214, 0, Math.floor(time * 1.3 + 1) % 2);
      };
      const sf = step4(skyFx.f);
      if (sf < 1) { drawSky(skyFx.prev); ctx.globalAlpha = sf; }
      if (sf > 0) drawSky(sky);
      ctx.globalAlpha = 1;
      const af = step4(skyFx.aur);
      if (af > 0) { ctx.globalAlpha = af; tileX(ctx, 'env_aurora', L.HZ - 118, time * 4, Math.floor(time * 2.5) % 6); ctx.globalAlpha = 1; }
      const fjord = ZONE[save.zone].lake === 'f';
      // fjorden: klipporna och fyren täcker kullarna (bildens nederkant hamnar på HZ + 2, som sjöns strand)
      if (!(fjord && tileX(ctx, night ? 'shore_f_night' : 'shore_f', L.HZ + 2 - (spr('shore_f')?.h || 80), 0))) { const nn = night ? '_night' : ''; tileX(ctx, 'hills' + nn, L.HZ - 2 - (spr('hills')?.h || 44), 0); tileX(ctx, 'shore' + nn, L.HZ + 2 - (spr('shore')?.h || 44), 0); }
      // stugan (vid fjorden: sjöboden) och kiosken
      // bygget (S.buildFx): den gamla stugan skakar i dammoln och hammarslag, sedan hoppar den nya fram
      const bel = build ? time - build.t0 : 9, gammal = build && bel < 0.95;
      const lvl = fjord ? (gammal ? build.from : save.bod) : (gammal ? build.from : save.cabin);
      const cabN = fjord ? (night ? 'boathouse_n' : 'boathouse_') + lvl : (night ? 'cabin_n' : 'cabin_') + lvl, cs = spr(cabN);
      if (cs) skugga(ctx, 46, L.HZ + 4, (cs.w >> 1) - 2, 3);
      const shake = gammal ? (Math.floor(bel * 14) % 2 ? 1 : -1) : 0, hop = build && !gammal && bel < 1.35 ? -Math.round(Math.sin((bel - 0.95) / 0.4 * Math.PI) * 5) : 0;
      drawFoot(ctx, cabN, 46 + shake, L.HZ + 4 + hop);
      if (build) {
        if (bel < 1.5) dust(ctx, 46, L.HZ + 2, bel, cs ? cs.w : 40);
        else build = null;
      }
      if (fjord && save.bod >= 1 && cs) {
        const bx0 = 46 - (cs.w >> 1), by0 = L.HZ + 4 - cs.h, P = assets.points || {};
        if (P.boathouse) draw(ctx, 'env_smoke', bx0 + P.boathouse[0] - 6, by0 + P.boathouse[1] - 28, Math.floor(time * 6));
        // fyrens ljus blinkar i mörkret
        if (save.bod >= 3 && night && P.lighthouse_lamp && Math.floor(time * 1.2) % 3 === 0) { ctx.fillStyle = 'rgba(255,236,150,0.55)'; ctx.fillRect(bx0 + P.lighthouse_lamp[0] - 3, by0 + P.lighthouse_lamp[1] - 3, 7, 7); }
      }
      // röken: fotpunkten på skorstenens topp (manifest-a points, räknat från stugbildens övre vänstra hörn)
      if (!fjord && save.cabin >= 1 && cs) {
        const cx0 = 46 - (cs.w >> 1), cy0 = L.HZ + 4 - cs.h, P = assets.points || {};
        const [cx, cy] = P.chimney || CHIMNEY; draw(ctx, 'env_smoke', cx0 + cx - 6, cy0 + cy - 28, Math.floor(time * 6));
        if (save.cabin >= 3 && (save.smoker || save.cabin >= 4) && P.smokehouse) draw(ctx, 'env_smoke', cx0 + P.smokehouse[0] - 6, cy0 + P.smokehouse[1] - 28, Math.floor(time * 6 + 3));
      }
      skugga(ctx, ui.W - 34, L.HZ + 4, ((spr('env_kiosk')?.w || 48) >> 1) - 2, 3);
      drawFoot(ctx, night ? 'env_kiosk_n' : 'env_kiosk', ui.W - 34, L.HZ + 4);
      ui.hit(8, L.HZ - 58, 76, 60, () => G.menus.show(fjord ? 'bod' : 'cabin'), { sound: 'open' });
      ui.hit(ui.W - 62, L.HZ - 50, 56, 52, () => G.menus.show('kiosk'), { sound: 'open' });
      if (save.bucket.length) dotAt(ctx, ui.W - 16, L.HZ - 44);
      if (fjord ? !!(nextBod() && save.coins >= nextBod().price) : !!(nextCabin() && save.coins >= nextCabin().price && speciesCount() >= nextCabin().art)) dotAt(ctx, 84, L.HZ - 38);
      // snö (inte på våren, då flyger fåglarna i stället)
      const vaar = varNu();
      if (vaar) varStrand(ctx, L, night);
      if (!vaar) for (const s of flakes) { s.y += s.v * dt; s.x += Math.sin(time + s.s) * 4 * dt; if (s.y > L.EDGE) { s.y = -4; s.x = Math.random() * ui.W; } draw(ctx, 'env_snow', Math.round(s.x % ui.W), Math.round(s.y), s.f); }
      // dagens väder (1.2): snöyran blåser snö snett över stranden, dimman ligger i bankar över horisonten
      const vd = vader();
      if (vd === 'snoyra') { ctx.globalAlpha = 0.16; ctx.fillStyle = '#fff8ec'; ctx.fillRect(0, 0, ui.W, L.EDGE); ctx.globalAlpha = 1; }
      if (vd === 'snoyra') for (const s of storm) { s.y += s.v * dt; s.x += 22 * dt; if (s.y > L.EDGE) { s.y = -4; s.x = Math.random() * ui.W; } draw(ctx, 'env_snow', Math.round(s.x % ui.W), Math.round(s.y), s.f); }
      else if (vd === 'dimma') {
        ctx.fillStyle = '#fff8ec';
        for (let x = 0; x < ui.W; x += 4) {
          const a = Math.round(6 + 5 * Math.sin(x * 0.045 + time * 0.25) + 3 * Math.sin(x * 0.11 - time * 0.4));
          ctx.globalAlpha = 0.5; ctx.fillRect(x, L.HZ - 40 - a, 4, 26 + 2 * a);
          ctx.globalAlpha = 0.35; ctx.fillRect(x, L.HZ - 60 - (a >> 1), 4, 14 + a); ctx.fillRect(x, L.ICE + 4 - (a >> 1), 4, 12 + a);
        }
        ctx.globalAlpha = 1;
      }
      // ---------- vattnet ----------
      const z = save.zone;
      tileY(ctx, 'water_' + z, 0, L.EDGE, L.BOT) || (ctx.fillStyle = '#1e4c84', ctx.fillRect(0, L.EDGE, ui.W, L.BOT - L.EDGE));
      const fl = spr('floor_' + z); if (fl) tileX(ctx, 'floor_' + z, L.BOT - fl.h, 0);
      if (F) { ctx.globalAlpha = 0.5; draw(ctx, 'rays', L.ax - ((spr('rays')?.w || 64) >> 1), L.EDGE); ctx.globalAlpha = 1; }
      // fiskarna under isen
      for (const s of swim) {
        if (F && F.ph !== 'sink' && s === swim[0]) continue;
        s.x += s.v * dt; const sp = spr('fish_' + s.f.id), w = sp?.w || 24;
        if (s.x > ui.W + 30) s.x = -w - 20; if (s.x < -w - 30) s.x = ui.W + 20;
        s.y = L.WATER + 16 + (L.BOT - L.WATER - 60) * s.d + Math.sin(time * 1.2 + s.ph) * 2;
        draw(ctx, 'fish_' + s.f.id, s.x, s.y, Math.floor(time * 4 + s.ph), s.v < 0) || (ctx.fillStyle = '#948a7c', ctx.fillRect(s.x, s.y, 12, 5));
      }
      for (let i = 0; i < 3; i++) { const bx = (i * 83 + 30) % ui.W, by = L.BOT - 20 - ((time * 12 + i * 47) % (L.BOT - L.WATER - 20)); draw(ctx, 'fx_bubble', bx, by, Math.floor(time * 6 + i)); }
      // ---------- isen ----------
      tileX(ctx, 'ice_top', L.ICE, 0) || (ctx.fillStyle = C.cream, ctx.fillRect(0, L.ICE, ui.W, 46));
      tileX(ctx, 'ice_edge', L.EDGE, 0) || (ctx.fillStyle = '#a8e4f0', ctx.fillRect(0, L.EDGE, ui.W, 12));
      if (vaar) varIs(ctx, L, night);
      // ditt pimpelhål och fiskaren
      draw(ctx, 'hole', L.ax - 13, L.holeY - 5, Math.floor(time * 3) % 3);
      const ang = spr('angler'), A = assets.anchors?.angler || { tip: [30, 10], feet: [16, 35] };
      const anim = !F ? 'idle' : F.ph === 'fight' && holding.on ? 'reel' : F.ph === 'landed' ? 'cheer' : F.ph === 'lost' ? 'idle' : 'jig';
      const axp = L.ax - 20 - A.feet[0], ayp = L.holeY + 4 - A.feet[1];
      const afr = drilling && !F ? animFrame('angler', 'reel', time) : animFrame('angler', anim, time);   // vevar med när ett hål borras
      if (save.pet) drawPet(ctx, axp, ayp, A);
      skugga(ctx, axp + A.feet[0] + 1, L.holeY + 4, 10);
      draw(ctx, save.hat && save.hat !== 'red' && spr('angler_hat_' + save.hat) ? 'angler_hat_' + save.hat : 'angler', axp, ayp, afr) ||   // varje mössa har en egen hel figur
        (ctx.fillStyle = C.red, ctx.fillRect(axp + 8, ayp + 8, 16, 24));
      // linan
      const tipX = axp + A.tip[0], tipY = ayp + A.tip[1] + (anim === 'jig' ? Math.round(Math.sin(time * 9)) : 0);
      ctx.fillStyle = 'rgba(232,241,247,0.85)';
      line(ctx, tipX, tipY, L.ax, L.holeY);
      if (F && F.ph !== 'landed') {
        const lx = F.ph === 'fight' ? F.fx + (F.dir > 0 ? (spr('fish_' + F.f.id)?.w || 24) - 2 : 2) : L.ax, ly = F.ph === 'fight' ? F.fy + 4 : F.ly;
        line(ctx, L.ax, L.holeY, lx, ly);
        // pimpeln: rycker till när fisken nafsar och sitter nedryckt när den har bitit
        const nib = F.ph === 'wait' && F.arr != null && Math.abs(F.fx - hookX(L)) <= 3 ? 1 : 0;
        const jerk = F.ph === 'bite' ? (Math.floor(time * 16) % 2) : 0;
        if (F.ph !== 'fight') draw(ctx, 'lure', L.ax - 2 + jerk, F.ly + nib, Math.floor(time * 4));
        if (F.ph === 'wait' || F.ph === 'bite') drawHookedFish(ctx);
        else if (F.ph === 'fight') draw(ctx, 'fish_' + F.f.id, F.fx, F.fy, Math.floor(time * 10), F.dir < 0);
        else if (F.ph === 'lost' && F.from) {
          // fisken som kom loss simmar snabbt iväg ur bild, med några bubblor där den var
          const el = time - F.t0, n = 'fish_' + F.f.id, s = spr(n), w = s?.w || 24, h = s?.h || 10;
          const dir = F.from === 'fight' ? (F.dir || 1) : (F.side || 1), go = 70 * el + 160 * el * el;
          const x0 = F.from === 'fight' ? F.fx : F.fx - (w >> 1), y0 = F.from === 'fight' ? F.fy : F.fy - (h >> 1);
          draw(ctx, n, Math.round(x0 + dir * go), Math.round(y0 + Math.sin(el * 14) * 1.5), Math.floor(time * 16), dir < 0);
          if (!F.bubbled) { F.bubbled = 1; for (let i = 0; i < 3; i++) addFx('fx_bubble', x0 + (w >> 1) + i * 4 - 4, y0 - i * 3); }
        }
      } else line(ctx, L.ax, L.holeY, L.ax, L.holeY + 8);
      if (F?.ph === 'landed') { const el = time - F.t0, s = spr('fish_' + F.f.id); draw(ctx, 'fish_' + F.f.id, axp + 6, ayp - 10 - Math.round(Math.sin(Math.min(1, el * 2) * Math.PI) * 20), Math.floor(time * 10)); }
      ui.hit(0, L.holeY - 30, 70, 40, () => { if (!F) startFishing(); }, { sound: false });
      // saxarna
      const h = holes(z), w = waiting();
      const perLine = new Map(w.perLine.filter((l) => l.z === z).map((l) => [l.k, l.n]));
      L.slots.forEach((x, k) => {
        const s = h[k];
        if (drilling?.k === k) { const el = time - drilling.t0; draw(ctx, 'hole_new', x - 13, L.holeY - 9, Math.min(4, Math.floor(el / drilling.secs * 5))); auger(ctx, x, L.holeY - 2, el, el / drilling.secs); if (el >= drilling.secs) { drillHole(z, k); drilling = null; play('hole'); if (setLine(z, k)) { guide.done('sax'); saxTip(); } G.st8Once('forsta_hal'); } }
        else if (!s) { draw(ctx, 'hole_mark', x - 13, L.holeY - 5); if (k === h.findIndex((q) => !q)) icon(ctx, 'plus', x - 8, L.holeY - 22); }
        else {
          draw(ctx, 'hole', x - 13, L.holeY - 5, Math.floor(time * 3 + k) % 3);
          if (typeof s === 'object') {
            const n = perLine.get(k) || 0;
            skugga(ctx, x, L.holeY + 5, 6);
            if (w.full && n) draw(ctx, 'tipup_frozen', x - 9, L.holeY + 5 - 26);
            else draw(ctx, 'tipup', x - 9, L.holeY + 5 - 26, n ? 1 + Math.floor(time * 5) % 3 : 0);
            if (armed === k) { ctx.strokeStyle = C.sun; ctx.strokeRect(x - 12.5, L.holeY - 24.5, 25, 31); }
            if (!w.full) { const per = linePeriod(), ms = ((s.t + per - Date.now()) % per + per) % per; text(ctx, t('{0} min', Math.max(1, Math.ceil(ms / 60000))), x, L.holeY + 8, { font: 'small', align: 'center', color: C.cream, outline: C.ink }); }   // nedräkning till nästa fisk
          }
        }
        ui.hit(x - 15, L.holeY - 26, 30, 36, () => tapSlot(k), { sound: false });
      });
      // saxarnas fångst hoppar upp ur hålen och flyger till fiskarens hink (S.flyFish)
      if (fly) {
        let alive = false;
        for (const q of fly.items) {
          const k = (time - fly.t0 - q.d) / 0.6; if (k < 0) { alive = true; continue; } if (k >= 1) continue; alive = true;
          if (!q.splash) { q.splash = 1; addFx('fx_ripple', q.x - 10, L.holeY - 3); }
          const e = k * k * (3 - 2 * k), tx = L.ax - 14, ty = L.holeY - 2;
          const x = q.x + (tx - q.x) * e, y = L.holeY - 8 + (ty - L.holeY + 8) * e - Math.sin(k * Math.PI) * 34;
          draw(ctx, q.n, Math.round(x) - 8, Math.round(y) - 4, Math.floor(time * 12), tx < q.x);
        }
        if (!alive) fly = null;
        else ui.block();                                 // inga tryck medan fångsten flyger (rutan kommer strax)
      }
      // natten: isen, hålen, saxarna och vattnet har ingen egen nattbild – de mörknar med strandens nattblå (n5 / n4)
      if (night) {
        ctx.globalCompositeOperation = 'multiply';
        ctx.fillStyle = '#7896b4'; ctx.fillRect(0, L.ICE, ui.W, L.EDGE + 12 - L.ICE);
        ctx.fillStyle = '#a4bed4'; ctx.fillRect(0, L.EDGE + 12, ui.W, L.BOT - L.EDGE - 12 + 80);
        ctx.globalCompositeOperation = 'source-over';
      }
      // effekter
      for (let i = fx.length - 1; i >= 0; i--) { const e = fx[i], el = time - e.t0; if (el > e.len) { fx.splice(i, 1); continue; } const s = spr(e.n); draw(ctx, e.n, e.x, e.y, Math.floor(el * (s?.fps || 10))); }
      // ---------- spänningsspelet ----------
      if (!frozen) stepFishing(dt);
      if (F) drawFight(ctx, L);
      // ---------- HUD ----------
      drawHud(ctx, L, w, aur);
      drawHelg(ctx, L);
      if (!F) drawBar(ctx, L, w);
      if (msg && time - msg.t < msg.d) { const mw = Math.min(ui.W - 20, tw(msg.s) + 16), lines = wrap(msg.s, mw - 12); const mh = lines.length * 10 + 8; nine(ctx, 'panel_dark', (ui.W - mw) >> 1, L.EDGE + 16, mw, mh); lines.forEach((l, i) => text(ctx, l, ui.W >> 1, L.EDGE + 21 + i * 10, { align: 'center', color: C.cream })); if (msg.onTap && !F) { const f = msg.onTap; ui.hit((ui.W - mw) >> 1, L.EDGE + 12, mw, mh + 8, () => { msg = null; f(); }, { sound: 'open' }); } }
      guide.draw(ctx, L, S, G);
    },
  };

  function line(ctx, x0, y0, x1, y1) {   // pixellinje 1 px
    const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)) | 0;
    for (let i = 0; i <= n; i++) ctx.fillRect(Math.round(x0 + (x1 - x0) * i / Math.max(1, n)), Math.round(y0 + (y1 - y0) * i / Math.max(1, n)), 1, 1);
  }
  function dotAt(ctx, x, y) { draw(ctx, 'dot', x, y) || (ctx.fillStyle = C.red, ctx.fillRect(x, y, 6, 6)); }

  function drawFight(ctx, L) {
    const el = time - F.t0;
    if (F.ph === 'wait' || F.ph === 'sink') text(ctx, t('Väntar på napp …'), ui.W >> 1, L.BOT - 20, { align: 'center', font: 'big', color: C.cream, outline: C.ink });
    if (F.ph === 'bite') {
      // NAPP! – fisken sitter på kroken. En stor knapp som «trycks» av sig själv visar att man ska hålla inne.
      text(ctx, t('NAPP!'), L.ax + 30, L.holeY - 34 - Math.round(Math.abs(Math.sin(time * 12)) * 3), { font: 'big', color: C.sun, outline: C.ink });
      const bw = 64, bx = (ui.W - bw) >> 1, by = L.BOT + 6, down = Math.floor(time * 2.5) % 2 === 1;
      if (Math.floor(time * 5) % 2) { ctx.fillStyle = C.sun; ctx.fillRect(bx - 3, by - 3, bw + 6, 46); ctx.fillStyle = '#1c1a30'; ctx.fillRect(bx - 1, by - 1, bw + 2, 42); }
      draw(ctx, down ? 'reel_btn_down' : 'reel_btn', bx, by) || nine(ctx, down ? 'btn_yellow_down' : 'btn_yellow', bx, by, bw, 40);
      text(ctx, t('HÅLL INNE!'), ui.W >> 1, by + 46, { align: 'center', font: 'big', color: C.sun, outline: C.ink });
      const s = t('Fisken har nappat! Håll fingret på skärmen för att rulla in.'), mw = Math.min(ui.W - 20, 230), lines = wrap(s, mw - 12);
      const mh = lines.length * 10 + 8, my = L.BOT - mh - 30;
      nine(ctx, 'panel_dark', (ui.W - mw) >> 1, my, mw, mh);
      lines.forEach((l, i) => text(ctx, l, ui.W >> 1, my + 5 + i * 10, { align: 'center', color: C.cream }));
      if (!F.tut) bar(ctx, (ui.W - 80) >> 1, my + mh + 4, 80, 1 - el / BITE_SECS, 6);
      arrow(ctx, ui.W >> 1, by - 4 - Math.round(Math.abs(Math.sin(time * 6)) * 4));
    }
    if (F.ph === 'fight') {
      // mätaren bredvid RULLA IN, där tummen är: nålen (spänningen), det gröna fältet och det röda
      const bw = 64, bx = (ui.W - bw) >> 1, by = L.BOT + 6;
      const mx = bx + bw + 8, my = L.BOT + 2, mh = Math.max(48, ui.H - ui.safeB - L.BOT - 6);
      nine(ctx, 'panel_dark', mx, my, 20, mh);
      const ix = mx + 6, iw = 8, iy = my + 6, ih = mh - 12;
      const yOf = (v) => iy + ih - Math.round(ih * Math.min(1, v));
      ctx.fillStyle = '#2a5a94'; ctx.fillRect(ix, iy, iw, ih);
      ctx.fillStyle = '#82be48'; ctx.fillRect(ix, yOf(0.78), iw, yOf(0.3) - yOf(0.78));
      ctx.fillStyle = '#c2ec7c'; ctx.fillRect(ix, yOf(0.78), iw, 1);
      ctx.fillStyle = '#c23e3a'; ctx.fillRect(ix, iy, iw, yOf(0.9) - iy);
      ctx.fillStyle = 'rgba(255,248,236,.28)'; ctx.fillRect(ix + 1, iy, 2, ih); ctx.fillStyle = 'rgba(42,28,30,.28)'; ctx.fillRect(ix + iw - 2, iy, 2, ih);   // glasröret: blänk och skugga
      const ny = yOf(F.T); ctx.fillStyle = F.T > 0.85 && Math.floor(time * 10) % 2 ? '#e8604c' : '#fff6cc'; ctx.fillRect(ix - 3, ny - 1, iw + 6, 3);
      ctx.fillStyle = C.ink; ctx.fillRect(ix - 3, ny - 2, iw + 6, 1); ctx.fillRect(ix - 3, ny + 2, iw + 6, 1);
      // avståndet kvar (fisken upp till hålet)
      text(ctx, t('Fisken mot hålet'), 12, L.WATER - 3, { font: 'small', color: C.cream, outline: C.ink });
      bar(ctx, 12, L.WATER + 6, ui.W - 34, F.P, 8);
      icon(ctx, 'fish', ui.W - 32, L.WATER + 2);
      // RULLA IN-knappen (håll)
      draw(ctx, holding.on ? 'reel_btn_down' : 'reel_btn', bx, by) || (nine(ctx, holding.on ? 'btn_yellow_down' : 'btn_yellow', bx, by, bw, 40));
      text(ctx, t('HÅLL: RULLA IN'), ui.W >> 1, by + 46, { align: 'center', font: 'small', color: C.cream, outline: C.ink });
      if (F.T > 0.85) text(ctx, t('Släpp!'), mx + 10, my - 9, { align: 'center', color: C.red, outline: C.ink });
      else {   // ovanför mätaren, som «Släpp!», så att texten får plats på alla språk och skärmar
        const s = t('Släpp i rött'), w = tw(s, 'small');
        text(ctx, s, Math.min(mx + 10 - (w >> 1), ui.W - w - 4), my - 8, { font: 'small', color: C.cream, outline: C.ink });
      }
      if (F.tut && el < 6) guide.fightHint(ctx, L, bx, by, bw);
    }
    if (F.ph === 'lost') { const wd = tw(F.why, 'big'); text(ctx, F.why, ui.W >> 1, L.EDGE + 40, { font: 'big', align: 'center', color: C.cream, outline: C.ink }); }
    // pausknappen under fisket
    if (F.ph === 'fight' || F.ph === 'wait' || F.ph === 'bite') { roundButton(ctx, 6, L.top + 4, 'pause', () => { holding.on = false; G.menus.show('pause'); }, { keep: true }); btnLabel(ctx, t('Paus'), 18, L.top + 29); }
  }

  function drawHud(ctx, L, w, aur) {
    if (F && F.ph !== 'landed') return;
    const y = L.top + 4;
    // mynt
    nine(ctx, 'panel_dark', 4, y, 70, 20);
    icon(ctx, 'coin', 6, y + 2);
    text(ctx, fmtNum(save.coins), 24, y + 7, { color: C.sun2 });
    ui.hit(4, y - 3, 70, 25, () => G.menus.show('kiosk'), { sound: 'open' });   // träffytan ~44 punkter hög
    // journalen
    const nj = speciesCount(), lake = ZONE[save.zone].lake, tot = lakeFish(lake).length, nl = speciesCount(lakeFish(lake));
    const hx = helgNr() !== null || helgPagar() ? ui.W - (eventActive() ? 112 : 84) : 0;   // helgtävlingens knapp (s4)
    const jw = Math.min(62, ui.W - (hx ? ui.W - hx : eventActive() ? 84 : 56) - 82);   // smal skärm: krocka inte med knapparna till höger
    nine(ctx, 'panel_dark', 78, y, jw, 20);
    icon(ctx, 'book', 80, y + 2);
    text(ctx, `${nl}/${tot}`, 98, y + 7, { color: C.cream });
    ui.hit(78, y - 3, jw, 25, () => G.menus.show('journal'), { sound: 'page' });
    // gåvan och inställningarna
    roundButton(ctx, ui.W - 56, y - 2, 'gift', () => G.menus.show('gift'), { dot: giftReady(), badge: streakNow() > 1 ? streakNow() : null, badgeColor: C.terra2 });
    roundButton(ctx, ui.W - 28, y - 2, 'gear', () => G.menus.show('settings'));
    btnLabel(ctx, t('Gåva'), ui.W - 44, y + 23); btnLabel(ctx, t('Meny'), ui.W - 16, y + 23);
    if (eventActive()) { roundButton(ctx, ui.W - 84, y - 2, 'event_fjord', () => G.menus.show('handelse'), { dot: eventSomething() }); if (isNytt('handelse')) draw(ctx, 'badge_new', ui.W - 66, y - 4); btnLabel(ctx, fit(t('Fjorden'), 28, 'small'), ui.W - 72, y + 23); }
    if (hx) { roundButton(ctx, hx, y - 2, 'trophy', () => G.menus.show('helg'), { dot: helgKanStarta() }); btnLabel(ctx, fit(t('Tävling'), 28, 'small'), hx + 12, y + 23); }
    // zonen och kvällen
    const zn = t(ZONE[save.zone].name), sub = aur ? t('Norrskenet brinner!') : nightNow() ? t('Kväll på isen') : '';
    const zw = Math.max(70, tw(zn) + 36);
    nine(ctx, 'panel_dark', 4, y + 24, zw, 18);
    icon(ctx, 'map', 5, y + 25);
    text(ctx, zn, 22, y + 30, { color: C.cream });
    { const ax0 = 4 + zw - 9, ay0 = y + 29; ctx.fillStyle = C.sun2; for (let i = 0; i < 3; i++) ctx.fillRect(ax0 + i, ay0 + i, 1, 7 - 2 * i); }   // pilen visar att skylten öppnar sjökortet
    ui.hit(4, y + 22, zw, 24, () => G.goto('map'), { sound: 'page' });
    if (sub) { text(ctx, sub, ui.W - 6, y + 34, { align: 'right', color: aur ? C.mint : C.cream, outline: C.ink }); }
  }

  // ---------- vårisen (1.2, s8): mars och april ----------
  // platta ytor i spelets varma palett, inga gradienter (Drömgården-stilen); ljuset uppifrån vänster
  const VAR = { vatten: '#5ba4c8', vattenM: '#3f7fa8', glimt: '#d8f2f8', blot: '#9cc8dc', jord: '#8a6448', jordM: '#6a4a36', gras: '#a8d65a', grasM: '#67a63e', fagel: '#3e3935' };
  function pol(ctx, x, y, w, h, c, c2) {   // en pöl med rundade hörn och en ljus glimt uppe till vänster
    ctx.fillStyle = c; ctx.fillRect(x + 2, y, w - 4, 1); ctx.fillRect(x, y + 1, w, h - 2); ctx.fillRect(x + 2, y + h - 1, w - 4, 1);
    ctx.fillStyle = '#3f7fa8'; ctx.fillRect(x + 2, y, w - 4, 1); ctx.fillRect(x, y + 1, 1, h - 2);
    ctx.fillStyle = c2; ctx.fillRect(x + 3, y + 2, Math.max(3, w >> 2), 1); ctx.fillRect(x + w - 6, y + h - 2, 2, 1);
  }
  function varStrand(ctx, L, night) {
    // barfläckar med grästuvor på stranden mellan stugan och kiosken
    const y = L.HZ - 4;
    for (const [f, w] of [[0.33, 22], [0.5, 14], [0.63, 18]]) {
      const x = Math.round(ui.W * f);
      ctx.fillStyle = VAR.jord; ctx.fillRect(x + 2, y, w - 4, 1); ctx.fillRect(x, y + 1, w, 2);
      ctx.fillStyle = VAR.jordM; ctx.fillRect(x + 2, y + 3, w - 4, 1);
      for (let k = 3; k < w - 2; k += 5) {
        ctx.fillStyle = night ? VAR.grasM : VAR.gras; ctx.fillRect(x + k, y - 2, 1, 3); ctx.fillRect(x + k + 1, y - 3, 1, 4);
        ctx.fillStyle = VAR.grasM; ctx.fillRect(x + k + 2, y - 1, 1, 2);
      }
    }
    // fåglarna är tillbaka: tre V som drar över himlen och slår med vingarna
    if (night) return;
    ctx.fillStyle = VAR.fagel;
    for (let i = 0; i < 3; i++) {
      const bx = Math.round(((time * (9 + i * 2) + i * 70) % (ui.W + 40)) - 20), by = L.top + 50 + i * 10 + Math.round(Math.sin(time * 1.5 + i) * 2), up = Math.floor(time * 4 + i) % 2;
      if (up) { ctx.fillRect(bx, by, 1, 1); ctx.fillRect(bx + 1, by + 1, 2, 1); ctx.fillRect(bx + 3, by + 2, 1, 1); ctx.fillRect(bx + 4, by + 1, 2, 1); ctx.fillRect(bx + 6, by, 1, 1); }
      else { ctx.fillRect(bx, by + 2, 3, 1); ctx.fillRect(bx + 3, by + 2, 1, 1); ctx.fillRect(bx + 4, by + 2, 3, 1); ctx.fillRect(bx + 3, by + 1, 1, 1); }
    }
  }
  function varIs(ctx, L, night) {
    // blöt, grå vårris: en platt ton över isen
    ctx.globalAlpha = 0.22; ctx.fillStyle = VAR.blot; ctx.fillRect(0, L.ICE + 4, ui.W, L.EDGE - L.ICE - 4); ctx.globalAlpha = 1;
    // öppet vatten längs stranden (isen har släppt)
    const c = night ? VAR.vattenM : VAR.vatten, x0 = 84, x1 = ui.W - 66;
    for (const [a, b] of [[x0, x0 + Math.round((x1 - x0) * 0.44)], [x0 + Math.round((x1 - x0) * 0.56), x1]]) {
      ctx.fillStyle = c; ctx.fillRect(a + 3, L.ICE, b - a - 6, 1); ctx.fillRect(a, L.ICE + 1, b - a, 3); ctx.fillRect(a + 3, L.ICE + 4, b - a - 6, 1);
      ctx.fillStyle = VAR.glimt; const g = Math.floor(time * 2) % 3; ctx.fillRect(a + 6 + g * 9, L.ICE + 1, 3, 1); ctx.fillRect(b - 16 - g * 5, L.ICE + 3, 2, 1);
    }
    // smältvattenpölar
    for (const [f, dy, w] of [[0.42, 10, 22], [0.7, 36, 26], [0.88, 12, 16], [0.56, 39, 14]]) pol(ctx, Math.round(ui.W * f), L.ICE + dy, w, 5, c, VAR.glimt);
  }

  // helgtävlingens klocka och tyngsta fisk (s4): syns hela tiden medan tävlingen pågår, också under fighten
  function drawHelg(ctx, L) {
    const p = helgPagar(); if (!p) return;
    const k = helgKvar(), s = `${Math.floor(k / 60)}:${String(k % 60).padStart(2, '0')}`, kg = p.g ? fmtKg(p.g) : '–';
    const bw = 104, bx = (ui.W - bw) >> 1, by = L.top + 50;
    nine(ctx, 'panel_dark', bx, by, bw, 18);
    draw(ctx, 's_clock', bx + 5, by + 5);
    text(ctx, s, bx + 16, by + 5, { color: k <= 30 ? C.terra2 : C.cream });
    draw(ctx, 's_fish', bx + 52, by + 5);
    text(ctx, kg, bx + 63, by + 5, { color: C.sun2 });
  }

  // text under en rund knapp: liten, gräddvit med mörk kontur
  function btnLabel(ctx, s, x, y, align = 'center') { text(ctx, s, x, y, { font: 'small', align, color: C.cream, outline: C.ink }); }

  // markskugga (Drömgården-stilen): en platt, varm ellips under fötterna, ritad före figuren. cx,y = fotpunkten
  function skugga(ctx, cx, y, rx, ry = 2) {
    ctx.fillStyle = 'rgba(30,26,20,.26)';
    for (let dy = -ry + 1; dy < ry; dy++) {
      const hw = Math.round(rx * Math.sqrt(1 - (dy * dy) / (ry * ry)));
      if (hw > 0) ctx.fillRect(Math.round(cx) - hw, Math.round(y) + dy, hw * 2, 1);
    }
  }

  // följeslagaren sitter på isen bakom fiskaren (manifest-b anchors.pet, räknat från fiskarens fötter)
  function drawPet(ctx, axp, ayp, A) {
    const n = 'pet_' + save.pet, s = spr(n); if (!s) return;
    const P = assets.anchors?.angler?.pet || [-7, 36];   // fotpunkten, räknat från fiskarbildens övre vänstra hörn
    skugga(ctx, axp + P[0], ayp + P[1], (s.w >> 1) - 1);
    // följeslagaren hoppar till två gånger när fisken landas
    const hop = F?.ph === 'landed' ? -Math.round(Math.abs(Math.sin((time - F.t0) * Math.PI * 2.2)) * 5) : time - petHopT < 0.9 ? -Math.round(Math.abs(Math.sin((time - petHopT) * Math.PI * 2.2)) * 5) : 0;
    drawFoot(ctx, n, axp + P[0], ayp + P[1] + hop, animFrame(n, 'idle', time));
  }

  function drawBar(ctx, L, w) {
    // isbandet ned till knapparna
    const y0 = L.BOT;
    ctx.fillStyle = '#1c1a30'; ctx.fillRect(0, y0, ui.W, ui.H - y0);
    nine(ctx, 'panel_wood', -4, y0, ui.W + 8, ui.H - y0 + 8);
    // betet, FISKA och fångsten
    const by = y0 + 6, bh = 26;
    const bait = BAITS[save.bait];
    btnLabel(ctx, fit(t(bait.name), 60, 'small'), 6, by - 8, 'left');   // betesknappen säger vilket bete som sitter på
    button(ctx, 6, by, 30, bh, '', () => { if (baitTop() > 1) { save.bait = save.bait % baitTop() + 1; persist(); say(t('Bete: {0}', t(BAITS[save.bait].name)), 1.6); } else say(t('Fler beten finns i kiosken.'), 1.8); }, { color: 'cream', icon: bait.icon });
    const cw = w.n ? 52 : 0, fw = ui.W - 6 - 30 - 4 - 6 - (cw ? cw + 4 : 0);
    button(ctx, 40, by, fw, bh, t('FISKA'), () => startFishing(), { color: 'yellow', icon: 'fish', font: 'big' });
    if (cw) button(ctx, ui.W - 6 - cw, by, cw, bh, String(w.n), () => G.collect(), { color: w.full ? 'terra' : 'green', icon: 'bucket', font: 'med', dot: w.full });
    // runda knappar
    const fj = ZONE[save.zone].lake === 'f', qr = questsReady() + (passNagotRedo() ? 1 : 0);   // Isfiskepasset räknas med (p6)
    const B = [
      ['map', () => G.goto('map'), false, t('Karta')],
      ['book', () => G.menus.show('journal'), false, t('Journal')],
      ['kiosk', () => G.menus.show('kiosk'), save.bucket.length > 0 || smokeReady(), t('Kiosk')],
      fj ? ['boathouse', () => G.menus.show('bod'), !!(nextBod() && save.coins >= nextBod().price), t('Sjöbod')] : ['home', () => G.menus.show('cabin'), !!(nextCabin() && save.coins >= nextCabin().price && speciesCount() >= nextCabin().art), t('Stuga')],
      ['quest', () => G.menus.show('quests'), false, t('Uppdrag'), qr > 0 ? qr : null],
      ['shop', () => G.menus.show('shop'), false, t('Butik')],
      ['friends', () => G.menus.show('friends'), false, t('Vänner')],
    ];
    const gap = (ui.W - B.length * 24) / (B.length + 1);
    B.forEach(([ic, f, d, lab, badge], i) => {
      roundButton(ctx, gap + i * (24 + gap), by + bh + 5, ic, f, { dot: d, badge, badgeColor: C.terra2, sound: ic === 'book' || ic === 'map' ? 'page' : 'open' });
      btnLabel(ctx, fit(lab, 2 * gap + 22, 'small'), gap + i * (24 + gap) + 12, by + bh + 31);
      if ((ic === 'map' && isNytt('karta')) || (ic === 'shop' && isNytt('butik'))) draw(ctx, 'badge_new', gap + i * (24 + gap) + 15, by + bh + 2);
    });
  }
  S.say = say;
  let petHopT = -9;
  S.hopPet = () => { petHopT = time; };   // 1.2: följeslagaren hoppar när den hjälper till (s7)
  S._end = endFishing; S.cancelFishing = endFishing;
  S.addFx = addFx;
  S.buildFx = (from) => { build = { t0: time, from }; return 1.5; };   // → hur länge bygget visas (s)
  // per = [{ k, n }] saxarnas fångst i den här zonen, fish = fiskarna i samma ordning → hur länge flygningen tar (s)
  S.flyFish = (per, fish) => {
    const L = layout(), items = []; let i = 0;
    for (const l of per) for (let j = 0; j < l.n && i < fish.length && items.length < 12; j++, i++) items.push({ x: L.slots[l.k], n: 'fish_' + fish[i].f.id, d: items.length * 0.06 });
    if (!items.length) return 0;
    fly = { t0: time, items };
    return items[items.length - 1].d + 0.6;
  };
  window.__fa = window.__fa || {}; window.__fa.lake = S; window.__fa.holding = holding;
  Object.defineProperty(window.__fa, 'F', { get: () => F, configurable: true });
  return S;
}
// skorstenens topp i stugbilden (x, y från bildens övre vänstra hörn) per steg – justeras efter grafiken
export const CHIMNEY = [56, 9];   // reserv om manifestet saknar points.chimney
export const fmtNum = (n) => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, TUS);
