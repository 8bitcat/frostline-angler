// Rutorna som ligger ovanpå sjön: fångstkortet, saxarnas fångst, journalen, kiosken, stugan, dagens uppdrag, butiken,
// dagens gåva, vänner, inställningar, fler spel, paus, frågan om notiser och belöningsrutan. Allt ritat i stugans och
// isfiskets eget formspråk (ui.js): journalpapper, plankor, stickat och frostig is.
import { ui, C, text, tw, nine, button, roundButton, panel, bar, stars, dim, para, paraH, wrap, lineH, icon, fit } from './ui.js';
import { gcState, gcShow } from './gamecenter.js';
import { draw, animFrame, spr } from './assets.js';
import { play, isMuted, setMuted, isMusicOff, setMusicOff, harMiljo, isMiljoOff, setMiljoOff } from './sound.js';
import { t, LANG, LANGS, setLang, dayShort } from './i18n.js';
import { save, persist, resetSave } from './state.js';
import { FISKAR, FISK } from './fiskar.js';
import {
  ZONES, ZONE, LAKES, zoneFish, speciesCount, lakeFish, zoneLock, BAITS, DRILLS, REELS, CABIN, nextCabin, buildCabin,
  upgradeInfo, buyUpgrade, sellAll, bucketValue, priceFor, fmtKg, starsFor, smokeStart, smokeReady, smokeValue,
  smokeCollect, rokMax, smaInfo, SMASTEG, SMAMAX, steg, stegTak, stegKrav, kopSteg, dagensGast, quests, questText, claimQuest, bonusReady, bonusValue, claimBonus, nextAurora, auroraNight, dayNo, auroraNow, DAY, HOUR, MIN,
  BOD, nextBod, buildBod, fjordOpen, HATS, PETS, hatOwned, petOwned, buyHat, SAMLINGAR, samlingFish, vader, VADER, manadNu, manadNamn, varNu,
} from './game.js';
import { EVENT_DAYS, EVENT_GIFTS, EVENT_PRIZE, eventDay, eventGiftReady, eventClaimGift, eventChallenge, eventClaimChallenge, isNytt, seenNytt } from './handelse.js';
import { PRODUCTS, ORDER, owns } from './kop.js';
import { bestallning, matcha, betalning, leverera, extra } from './bestallning.js';
import { HJALP } from './foljeslagare.js';
import { buy, restore, priceText, canBuy, moneyFor } from './shop.js';
import { CARDS, gv, giftReady, streakNow, claim, nextMilestone } from './gavor.js';
import { askOnce, declineAsk, notisOn, setNotis, notisAvailable } from './notify.js';
import { V, nameText, addFriend, removeFriend, loadFriends, hello } from './vanner.js';
import { helgNr, helgPagar, helgKvar, helgKanStarta, helgStarta, helgBast, HELG_S, HELG_PRIS } from './helg.js';
import { pass, passNatt, passRedo, passHamta, passNagotRedo, STEG, FRI, BETALD } from './pass.js';
import { fler, laddaFler, flerLista } from './more.js';
import { APP_STORE_ID, VERSION, WEB } from './config.js';
import { fishName, fmtNum } from './lake.js';
import { guide } from './guide.js';
import { GRUPPER, MASTER, reached, taken, claimPres, allGold, masterTaken, presReady, presDone, presTotal, malText } from './prestationer.js';

const openUrl = (u) => { try { window.open(u, '_blank'); } catch { /* ok */ } };
const RAR = ['', 'Vanlig', 'Ovanlig', 'Sällsynt', 'Mycket sällsynt', 'Sägenfisk'];
// mörk silhuett av en fisk som inte är fångad än
const sil = new Map();
function silhouette(ctx, name, x, y) {
  const s = spr(name); if (!s) return false;
  let c = sil.get(name);
  if (!c) { c = document.createElement('canvas'); c.width = s.w; c.height = s.h; const g = c.getContext('2d'); g.drawImage(s.img, 0, 0, s.w, s.h, 0, 0, s.w, s.h); g.globalCompositeOperation = 'source-in'; g.fillStyle = '#3c4c78'; g.fillRect(0, 0, s.w, s.h); sil.set(name, c); }
  ctx.drawImage(c, Math.round(x), Math.round(y)); return true;
}
// fisken förstorad (heltalsskala)
function bigFish(ctx, f, cx, cy, k, frame = 0) {
  const s = spr('fish_' + f.id); if (!s) return;
  ctx.drawImage(s.img, (frame % s.frames) * s.w, 0, s.w, s.h, Math.round(cx - s.w * k / 2), Math.round(cy - s.h * k / 2), s.w * k, s.h * k);
}
// vad som krävs för fler småsteg: nästa zon, eller borren/arterna när zonen redan är öppen med ett köp
function stegText() { const k = stegKrav(); return !k ? t('Fler steg när nästa zon öppnar') : t('Fler steg: {0}', k.drill ? t(DRILLS[k.drill].name) : t('Hitta {0} arter i journalen ({1} nu).', k.art, speciesCount())); }

export const fishScale = (f) => ({ S: 3, M: 2, L: 2, XL: 2 }[f.stl] || 2);

// 1.2: fångstbilden att dela (apprapporten s6): ett kort i spelets egen pixelstil, 4× förstorat utan utjämning
export function fangstBild(r) {
  const f = r.f, W = 148, H = 176, K = 4, cv = document.createElement('canvas');
  cv.width = W * K; cv.height = H * K;
  const c = cv.getContext('2d'); c.imageSmoothingEnabled = false; c.setTransform(K, 0, 0, K, 0, 0);
  c.fillStyle = '#a8e4f0'; c.fillRect(0, 0, W, 70); c.fillStyle = '#fff8ec'; c.fillRect(0, 70, W, 14); c.fillStyle = '#56719a'; c.fillRect(0, 84, W, H - 84);
  nine(c, 'panel_paper', 8, 10, W - 16, H - 20);
  text(c, r.ny ? t('Ny art!') : t('Nytt rekord!'), W / 2, 16, { font: 'big', align: 'center', color: C.terra2 });
  bigFish(c, f, W / 2, 50, Math.min(fishScale(f), 3));
  text(c, fit(fishName(f), W - 24, 'big'), W / 2, 74, { font: 'big', align: 'center', color: C.ink });
  text(c, fmtKg(r.g), W / 2, 90, { align: 'center', color: C.blue2 });
  const st = starsFor(f, r.g); for (let i = 0; i < 3; i++) icon(c, i < st ? 'star' : 'star_empty', W / 2 - 26 + i * 18, 98);
  text(c, t('Slå mig!'), W / 2, 122, { font: 'big', align: 'center', color: C.terra });
  if (V.kod) text(c, t('Min vänkod: {0}', V.kod), W / 2, 140, { font: 'small', align: 'center', color: C.ink });
  text(c, 'Ice Fishing: Cozy Winter Lake', W / 2, H - 20, { font: 'small', align: 'center', color: C.blue2 });
  return cv;
}

export function makeMenus(G) {
  let cur = null, arg = null, t0 = 0, time = 0, msg = null, busy = false;
  const queue = [];
  const M = {
    get open() { return cur; },
    show(name, a = null) {
      if (cur && name === 'reward') { queue.push(a); return; }
      if (cur === 'reward' && arg) queue.unshift(arg);
      cur = name; arg = a; t0 = time; msg = null;
      if (name !== 'catch') play(name === 'journal' ? 'page' : 'open');
      if (name === 'friends' || name === 'helg') refreshFriends();
      if (name === 'shop') G.st8Once?.('butik_oppnad');
      if (name === 'journal') { guide.done('journal'); jz = arg || save.zone; jsel = null; }
      if (name === 'kiosk') { G.st8Once?.('kiosk_oppnad'); G.checkStarter?.(); }
    },
    hide() { cur = null; arg = null; if (queue.length) M.show('reward', queue.shift()); },
    reward(r) { if (cur) queue.push(r); else M.show('reward', r); },
    draw(c, dt) {
      time += dt; if (!cur || !DRAW[cur]) return;
      ui.block();
      // rutorna glider upp 36 px och mörkret tonar in under 0,2 s (fångstkortet har en egen rörelse)
      const el = time - t0;
      if (cur === 'catch' || el >= 0.2) { DRAW[cur](c); return; }
      const e = 1 - Math.pow(1 - el / 0.2, 3);
      ui.dimK = e; c.save(); c.translate(0, Math.round((1 - e) * 36));
      try { DRAW[cur](c); } finally { c.restore(); ui.dimK = 1; }
    },
  };
  const close = () => { play('close'); M.hide(); };
  const center = (w, h) => [Math.round((ui.W - w) / 2), Math.round(ui.safeT + (ui.H - ui.safeT - ui.safeB - h) / 2)];
  const PW = () => Math.min(ui.W - 10, 224);
  const maxH = () => ui.H - ui.safeT - ui.safeB - 24;
  const say = (s) => { msg = { s, t: time }; };
  const msgLine = (c, x, y, w) => { if (msg && time - msg.t < 4) para(c, msg.s, x, y, w, { align: 'center', color: C.terra2, font: 'small' }); };
  const sayBelow = (c, x, y, w) => { if (msg && time - msg.t < 4) { const lw = Math.min(w, tw(msg.s) + 14); nine(c, 'panel_dark', x + ((w - lw) >> 1), y, lw, 16); text(c, fit(msg.s, lw - 8), x + w / 2, y + 5, { align: 'center', color: C.cream }); } };
  let armed = null, jz = 'z1', jsel = null, tsel = null;

  // ---------- vänner ----------
  const fr = { loading: false, err: false, code: '', adding: false };
  async function refreshFriends() { fr.loading = true; fr.err = false; await hello(); const r = await loadFriends(dayNo(), helgNr()); fr.loading = false; fr.err = !r.ok; }

  const DRAW = {
    pause(c) {
      dim(c);
      const w = 160, h = 128, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Paus'), close);
      const b = (i, label, f, o = {}) => button(c, p.x + 4, p.y + 4 + i * 26, p.w - 8, 22, label, f, o);
      b(0, t('Fortsätt'), close, { color: 'yellow' });
      b(1, t('Inställningar'), () => M.show('settings'), { color: 'cream', icon: 'gear' });
      b(2, t('Släpp fisken'), () => { G.scene.cancelFishing?.(); M.hide(); }, { color: 'terra', icon: 'close' });
    },

    // ---------- fångstkortet ----------
    catch(c) {
      const r = arg, f = r.f, el = time - t0, w = PW(), h = 196, [x, y0] = center(w, h), y = y0 + Math.round(Math.max(0, 1 - el * 4) * 40);
      dim(c, Math.min(0.5, el));
      const p = panel(c, x, y, w, h, null, null, 'panel_paper');
      nine(c, 'ribbon', x + 16, y - 8, w - 32, 22, (cc, X, Y, W2, H2) => { cc.fillStyle = C.terra; cc.fillRect(X, Y, W2, H2); });
      text(c, r.ny ? t('Ny art!') : r.rekord ? t('Nytt rekord!') : t('Fångad!'), x + w / 2, y - 4, { font: 'big', align: 'center', color: C.paper, outline: '#5a1c26' });
      // fisken med glitter för sällsynta
      if (f.rar >= 3) for (let i = 0; i < 5; i++) { const a = i * 1.26 + time; draw(c, 'fx_sparkle', x + w / 2 + Math.cos(a) * 60 - 4, y + 44 + Math.sin(a) * 18 - 4, Math.floor(time * 8 + i)); }
      bigFish(c, f, x + w / 2, y + 44, fishScale(f), Math.floor(time * 3));
      text(c, fishName(f), x + w / 2, y + 74, { font: 'big', align: 'center', color: C.ink });
      text(c, `${fmtKg(r.g)} • ${t(RAR[f.rar])}`, x + w / 2, y + 92, { align: 'center', color: C.blue2 });
      const st = starsFor(f, r.g), sx = x + w / 2 - 37;
      for (let i = 0; i < 3; i++) { const on = i < st && el > 0.3 + i * 0.25; if (on && !r['s' + i]) { r['s' + i] = 1; play('star'); } icon(c, 'star_big' + (on ? '' : '_empty'), sx + i * 25, y + 104); }
      let yy = y + 134;
      icon(c, 'coin', p.x + 2, yy - 4);
      text(c, t('Värd {0} mynt i kiosken', priceFor(f, r.g)), p.x + 20, yy + 1, { color: C.ink });
      if (r.bonus) { yy += 13; text(c, t('Journalens belöning: +{0} mynt', r.bonus), p.x + 20, yy + 1, { color: C.green3 }); }
      // 1.2: en ny sällsynt art eller ett rekord kan delas som bild (s6)
      const dela = (r.ny && f.rar >= 3) || r.rekord;
      if (dela) roundButton(c, p.x + p.w - 22, y + 6, 'share', () => G.shareCatch?.(r), { keep: true });
      button(c, p.x + 2, y + h - 34, 38, 24, '', () => { M.hide(); M.show('journal', f.zon); jsel = f.i; }, { color: 'cream', icon: 'book' });
      button(c, p.x + 44, y + h - 34, p.w - 46, 24, t('Fiska igen'), () => { M.hide(); G.afterCatch(r, true); }, { color: 'yellow', icon: 'fish', font: 'big' });
      if (!dela) ui.hit(x, y, w, h - 40, () => {});
      else { ui.hit(x, y, w - 30, h - 40, () => {}); ui.hit(x + w - 30, y + 34, 30, h - 74, () => {}); }
    },

    // ---------- saxarnas fångst ----------
    collect(c) {
      dim(c);
      const list = arg || [], w = PW();
      const groups = []; for (const x of list) { let gq = groups.find((q) => q.f === x.f); if (!gq) groups.push(gq = { f: x.f, n: 0, ny: false }); gq.n++; gq.ny ||= x.ny; }
      const rows = Math.ceil(groups.length / 2), h = Math.min(maxH(), 92 + rows * 24), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Saxarnas fångst'), close, 'panel_knit');
      text(c, list.length === 1 ? t('1 fisk väntade på isen') : t('{0} fiskar väntade på isen', list.length), x + w / 2, p.y + 2, { align: 'center', color: C.paper, outline: C.ink });
      const lh = p.h - 64, sc = ui.scroll('collect', p.x, p.y + 14, p.w, lh, rows * 24);
      ui.clip(c, p.x, p.y + 14, p.w, lh);
      groups.forEach((gq, i) => {
        const cx = p.x + (i % 2) * (p.w >> 1), cy = p.y + 14 + Math.floor(i / 2) * 24 - Math.round(sc.y);
        nine(c, 'panel_paper', cx + 1, cy + 1, (p.w >> 1) - 2, 22);
        const s = spr('fish_' + gq.f.id); draw(c, 'fish_' + gq.f.id, cx + 4, cy + 12 - ((s?.h || 8) >> 1));
        text(c, fit(`${gq.n}× ${fishName(gq.f)}`, (p.w >> 1) - 10 - Math.max(42, (s?.w || 0) + 4), 'small'), cx + 4 + Math.max(42, (s?.w || 0) + 4), cy + 6, { font: 'small', color: C.ink });
        if (gq.ny) text(c, t('NY!'), cx + (p.w >> 1) - 6, cy + 14, { font: 'small', align: 'right', color: C.terra2 });
      });
      ui.unclip(c);
      const v = bucketValue();
      button(c, p.x, p.y + p.h - 46, p.w, 22, t('Sälj allt i hinken: +{0}', fmtNum(v)), () => { const k = sellAll(); if (k) { play('coins'); G.coinFx?.(); guide.done('kiosk'); } M.hide(); }, { color: 'yellow', icon: 'coin' });
      button(c, p.x + 30, p.y + p.h - 20, p.w - 60, 18, t('Behåll i hinken'), close, { color: 'cream', font: 'med' });
    },

    // ---------- journalen ----------
    journal(c) {
      dim(c);
      const w = PW(), h = Math.min(maxH(), 330), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Journalen'), close, 'panel_paper');
      const z = ZONE[jz], fish = zoneFish(jz), lock = zoneLock(jz);
      const lk = z.lake, nL = speciesCount(lakeFish(lk));
      text(c, `${t(LAKES[lk])} ${nL}/${lakeFish(lk).length}   ${t('Alla arter')} ${speciesCount()}/${FISKAR.length}`, x + w / 2, p.y + 1, { font: 'small', align: 'center', color: C.blue2 });
      // zonväljaren
      const zi = ZONES.findIndex((q) => q.id === jz);
      button(c, p.x, p.y + 10, 22, 18, '', () => { jz = ZONES[(zi + ZONES.length - 1) % ZONES.length].id; jsel = null; play('page'); }, { color: 'cream', icon: 'arrow_l', sound: false });
      button(c, p.x + p.w - 22, p.y + 10, 22, 18, '', () => { jz = ZONES[(zi + 1) % ZONES.length].id; jsel = null; play('page'); }, { color: 'cream', icon: 'arrow_r', sound: false });
      text(c, `${t(z.name)}  ${speciesCount(fish)}/${fish.length}`, x + w / 2, p.y + 16, { align: 'center', color: lock ? C.grey : C.ink });
      // korten
      const cols = 3, cw = Math.floor(p.w / cols), chh = 44, top = p.y + 32, lh = p.h - 32 - 44;
      const sc = ui.scroll('journal_' + jz, p.x, top, p.w, lh, Math.ceil(fish.length / cols) * chh);
      ui.clip(c, p.x, top, p.w, lh);
      fish.forEach((f, i) => {
        const cx = p.x + (i % cols) * cw, cy = top + Math.floor(i / cols) * chh - Math.round(sc.y), j = save.journal[f.id], on = jsel === f.i;
        nine(c, on ? 'panel_ice' : 'panel_paper', cx + 1, cy + 1, cw - 2, chh - 2);
        const s = spr('fish_' + f.id), fx = cx + (cw >> 1) - ((s?.w || 16) >> 1), fy = cy + 13 - ((s?.h || 8) >> 1) - ((s?.h || 0) > 23 ? 2 : 0);
        if (j) draw(c, 'fish_' + f.id, fx, fy); else silhouette(c, 'fish_' + f.id, fx, fy);
        text(c, fit(j ? fishName(f) : '???', cw - 6, 'small'), cx + (cw >> 1), cy + 25, { font: 'small', align: 'center', color: j ? C.ink : C.grey });
        if (j) for (let k = 0; k < 3; k++) { if (k >= j.s) c.globalAlpha = 0.25; draw(c, 's_star', cx + (cw >> 1) - 13 + k * 9, cy + 32); c.globalAlpha = 1; }
        else if (f.natt === 'a') draw(c, 's_star', cx + (cw >> 1) - 4, cy + 32);
        else if (f.man) draw(c, 's_crown', cx + (cw >> 1) - 4, cy + 32);
        ui.hit(cx, cy, cw, chh, () => { jsel = on ? null : f.i; play('page'); }, { sound: false });
      });
      ui.unclip(c);
      // detaljen längst ned
      const dy = p.y + p.h - 40;
      nine(c, 'panel_ice', p.x, dy, p.w, 40);
      const f = jsel !== null ? FISKAR[jsel] : null;
      if (!f) para(c, lock ? (lock.drill ? t('Låst: kräver {0}.', t(DRILLS[lock.drill].name)) : t('Låst: hitta {0} arter först.', lock.art)) : t('Tryck på en fisk för att se var och när den nappar.'), p.x + 6, dy + 6, p.w - 12, { font: 'small', color: C.ink, lh: 8 });
      else {
        const j = save.journal[f.id];
        text(c, j ? fishName(f) : '???', p.x + 6, dy + 5, { color: C.ink });
        text(c, t(RAR[f.rar]), p.x + p.w - 6, dy + 5, { align: 'right', font: 'small', color: f.rar >= 4 ? C.terra2 : C.blue2 });
        const bits = [];
        if (!j && f === dagensGast()) bits.push(t('Dagens gäst! Nappar mycket oftare i dag.'));
        if (j) bits.push(t('Fångad {0} gånger, rekord {1}.', j.n, fmtKg(j.g)));
        if (f.bete > 1) bits.push(t('Bete: {0} eller bättre.', t(BAITS[f.bete].name)));
        if (f.man) bits.push(f.man === manadNu() ? t('Månadens sägenfisk! Nappar bara i {0}.', manadNamn(f.man)) : t('Nappar bara i {0}.', manadNamn(f.man)));
        if (f.natt === 'v') bits.push(t('Nappar bara på våren ({0}–{1}).', manadNamn(3), manadNamn(4)));
        if (f.natt === 'a') bits.push(t('Nappar bara när norrskenet brinner.')); else if (f.natt === 'n') bits.push(t('Nappar på kvällen och natten.'));
        if (!j && !bits.length) bits.push(t('Nappar hela dagen här.'));
        para(c, bits.join(' '), p.x + 6, dy + 17, p.w - 12, { font: 'small', color: C.ink, lh: 8 });
      }
    },

    // ---------- kiosken ----------
    kiosk(c) {
      dim(c);
      const w = PW(), h = Math.min(maxH(), 380), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Strandkiosken'), close, 'panel_wood');
      // Inga och hinken
      nine(c, 'panel_paper', p.x, p.y, p.w, 56);
      draw(c, save.bucket.length ? 'inga_happy' : 'inga_neutral', p.x + 4, p.y + 8) || 0;
      const v = bucketValue();
      text(c, save.bucket.length === 1 ? t('1 fisk i hinken') : t('{0} fiskar i hinken', save.bucket.length), p.x + 50, p.y + 7, { color: C.ink });
      icon(c, 'coin', p.x + 48, p.y + 15); text(c, fmtNum(save.coins), p.x + 66, p.y + 20, { color: C.gold });
      if (owns('guldrulle')) { icon(c, 'iap_guldrulle', p.x + p.w - 22, p.y + 12); text(c, 'x2', p.x + p.w - 26, p.y + 20, { align: 'right', color: C.gold }); }
      if (v) guide.kioskHint(c, p.x + 48, p.y + 30, p.w - 52, 22);
      button(c, p.x + 48, p.y + 30, p.w - 52, 22, v ? t('Sälj allt: +{0}', fmtNum(v)) : t('Hinken är tom'), () => { const k = sellAll(); if (k) { play('coins'); G.coinFx?.(); say(t('+{0} mynt!', fmtNum(k))); guide.done('kiosk'); G.st8Once?.('forsta_salj'); } }, { color: 'yellow', icon: 'sell', disabled: !v, sound: v ? 'click' : false });
      let yy = p.y + 60;
      const listTop = yy, listH = p.y + p.h - listTop - 18;
      // listan (rullar): rökeriet, startpaketet, uppgraderingarna
      const rows = [], ord = bestallning();
      if (ord) rows.push('order');   // 1.2: Ingas beställning överst (apprapporten s2)
      if (save.cabin >= 3) rows.push('smoke');
      if (G.starterActive?.()) rows.push('starter');
      if (G.fjordOfferActive?.()) rows.push('fjordoffer');
      if (!owns('guldrulle') && save.sessions >= 2 && G.startVisat?.()) rows.push('guld');   // 1.2: Guldrullen syns där fisken säljs
      for (const u of upgradeInfo()) rows.push(u);
      // småstegen (balansrundan): egna rader sist, med effekten före och efter i siffror
      const sma = smaInfo().sort((a, b) => a.price - b.price), smaVantar = stegTak() > 0 && SMASTEG.some((s) => s.ok() && steg(s.k) < SMAMAX && !sma.some((u) => u.k === 'steg:' + s.k));
      if (sma.length || smaVantar) rows.push('sma', ...sma);
      const RH = 44, sc = ui.scroll('kiosk', p.x, listTop, p.w, listH, (rows.length - (rows.includes('sma') ? 1 : 0)) * RH + 14 + (rows.includes('sma') ? 14 : 0));
      ui.clip(c, p.x, listTop, p.w, listH);
      let ry = listTop - Math.round(sc.y);
      let rubrik = false;
      for (const r of rows) {
        if (!rubrik && r !== 'order') { text(c, t('Uppgraderingar'), p.x + 2, ry + 3, { font: 'small', color: C.paper }); ry += 12; rubrik = true; }
        if (r === 'sma') { text(c, fit(t('Småsteg') + (smaVantar ? ' · ' + stegText() : ''), p.w - 4, 'small'), p.x + 2, ry + 3, { font: 'small', color: C.paper }); ry += 14; continue; }
        if (r === 'order') {
          const o = ord, idx = matcha(o), har = idx.filter((k) => k >= 0).length, v = betalning(o, idx);
          nine(c, 'panel_paper', p.x, ry, p.w, RH - 3);
          c.fillStyle = C.green3; c.fillRect(p.x + 3, ry + 3, 3, RH - 9);
          text(c, fit(o.helg ? t('Ingas helgbeställning') : t('Ingas beställning'), p.w - 76), p.x + 9, ry + 4, { color: C.ink });
          const slot = Math.min(44, Math.floor((p.w - 76) / o.arter.length));
          ui.clip(c, p.x + 7, ry + 12, p.w - 74, RH - 15);
          o.arter.forEach((i, n) => {
            const f = FISKAR[i], s = spr('fish_' + f.id), sw = s?.w || 16, sh = s?.h || 8, fx = p.x + 9 + n * slot + Math.max(0, (slot - sw) >> 1), fy = ry + 26 - (sh >> 1);
            if (idx[n] < 0 && !o.klar) c.globalAlpha = 0.35;
            draw(c, 'fish_' + f.id, fx, fy); c.globalAlpha = 1;
            if (idx[n] >= 0 || o.klar) draw(c, 's_check', p.x + 9 + n * slot + slot - 12, ry + 30);
          });
          ui.unclip(c);
          if (o.klar) text(c, t('Levererad!'), p.x + p.w - 32, ry + 16, { align: 'center', color: C.green3 });
          else if (v) button(c, p.x + p.w - 60, ry + 10, 56, 20, fmtNum(v), () => { const k = leverera(); if (k) { play('coins'); G.coinFx?.(); say(t('Inga tackar! +{0} mynt', fmtNum(k))); G.st8Once?.('bestallning_klar'); } }, { color: 'green', icon: 'coin', font: 'med' });
          else text(c, t('{0}/{1} i hinken', har, o.arter.length), p.x + p.w - 32, ry + 14, { align: 'center', font: 'small', color: C.blue2 });
          if (!o.klar) text(c, t('Dubbelt pris +{0}', extra(o.helg)), p.x + p.w - 4, ry + 32, { align: 'right', font: 'small', color: C.terra });
        } else if (r === 'smoke') {
          nine(c, 'panel_paper', p.x, ry, p.w, RH - 3);
          icon(c, 'smoke', p.x + 4, ry + 4);
          const now = Date.now();
          if (!save.smoker) { text(c, t('Rökeriet'), p.x + 24, ry + 5, { color: C.ink }); para(c, t('Röker de {0} bästa fiskarna i hinken på en timme. Dubbelt pris.', rokMax()), p.x + 24, ry + 16, p.w - 84, { font: 'small', color: C.blue2, lh: 8 }); button(c, p.x + p.w - 56, ry + 12, 52, 20, t('Röka'), () => { const n = smokeStart(); if (n) { play('smoke'); say(t('{0} fiskar i rökeriet.', n)); } else say(t('Hinken är tom.')); }, { color: 'green', font: 'med', disabled: !save.bucket.length }); }
          else if (smokeReady(now)) { text(c, t('Den rökta fisken är klar!'), p.x + 24, ry + 5, { color: C.ink }); button(c, p.x + 24, ry + 17, p.w - 28, 20, t('Sälj rökt fisk: +{0}', fmtNum(smokeValue())), () => { const k = smokeCollect(); if (k) { play('coins'); G.coinFx?.(); say(t('+{0} mynt!', fmtNum(k))); } }, { color: 'yellow', icon: 'coin', font: 'med' }); }
          else { const mins = Math.ceil((save.smoker.klar - now) / MIN); text(c, t('Fisken röks …'), p.x + 24, ry + 5, { color: C.ink }); text(c, t('Klar om {0} min ({1} fiskar)', mins, save.smoker.fisk.length), p.x + 24, ry + 18, { font: 'small', color: C.blue2 }); bar(c, p.x + 24, ry + 28, p.w - 32, 1 - (save.smoker.klar - now) / HOUR); }
        } else if (r === 'fjordoffer') {
          nine(c, 'panel_paper', p.x, ry, p.w, RH - 3);
          c.fillStyle = C.blue2; c.fillRect(p.x + 3, ry + 3, 3, RH - 9);
          icon(c, 'iap_fjordpaket', p.x + 7, ry + 5);
          text(c, fit(t('Fjordpaketet'), p.w - 90), p.x + 26, ry + 5, { color: C.blue2 });
          para(c, t('Isbrytarborren, Sillbiten och 3 000 mynt'), p.x + 26, ry + 16, p.w - 90, { font: 'small', color: C.blue2, lh: 8 });
          button(c, p.x + p.w - 60, ry + 12, 56, 20, priceText('fjordpaket') || t('Visa'), () => M.show('shop', 'fjordpaket'), { color: 'yellow', font: 'med' });
        } else if (r === 'guld') {
          nine(c, 'panel_paper', p.x, ry, p.w, RH - 3);
          c.fillStyle = C.gold; c.fillRect(p.x + 3, ry + 3, 3, RH - 9);
          icon(c, 'iap_guldrulle', p.x + 7, ry + 5);
          text(c, fit(t('Guldrullen'), p.w - 90), p.x + 26, ry + 5, { color: C.ink });
          para(c, t('All fisk säljs för dubbelt i kiosken, för alltid'), p.x + 26, ry + 16, p.w - 90, { font: 'small', color: C.blue2, lh: 8 });
          button(c, p.x + p.w - 60, ry + 12, 56, 20, priceText('guldrulle') || t('Visa'), () => { G.st8Once?.('guldrulle_kiosk'); M.show('shop', 'guldrulle'); }, { color: 'yellow', font: 'med' });
        } else if (r === 'starter') {
          nine(c, 'panel_paper', p.x, ry, p.w, RH - 3);
          c.fillStyle = C.terra; c.fillRect(p.x + 3, ry + 3, 3, RH - 9);
          icon(c, 'polar', p.x + 7, ry + 5);
          text(c, fit(t('Startpaket Polarnatt'), p.w - 90), p.x + 26, ry + 5, { color: C.terra });
          para(c, t('Järnborr, en extra sax och 500 mynt'), p.x + 26, ry + 16, p.w - 90, { font: 'small', color: C.blue2, lh: 8 });
          button(c, p.x + p.w - 60, ry + 12, 56, 20, priceText('polarnatt') || t('Visa'), () => M.show('shop', 'polarnatt'), { color: 'yellow', font: 'med' });
        } else {
          const u = r, can = save.coins >= u.price, kr = moneyFor(u.price);   // kr: vad mynten är värda i pengar
          nine(c, 'panel_paper', p.x, ry, p.w, RH - 3);
          icon(c, u.icon, p.x + 4, ry + 5);
          text(c, fit(t(u.name, u.arg) + (u.n > 0 ? ' ' + u.n : ''), p.w - 90), p.x + 24, ry + 5, { color: C.ink });
          const sm = u.n > 0, tecken = u.k === 'steg:lina' ? '-' : '+', visa = (v) => (v ? tecken : '') + v + (u.enhet ? ' ' + u.enhet : '');
          para(c, t(u.desc, u.arg), p.x + 24, ry + 16, p.w - 86, { font: 'small', color: C.blue2, lh: 8 });
          if (sm) { const fv = visa(u.nu), fx = p.x + 24 + tw(fv, 'small'); text(c, fv, p.x + 24, ry + 32, { font: 'small', color: C.blue2 }); c.fillStyle = C.ink; c.fillRect(fx + 4, ry + 34, 6, 1); c.fillRect(fx + 8, ry + 33, 1, 3); c.fillRect(fx + 7, ry + 32, 1, 5); text(c, visa(u.sen), fx + 14, ry + 32, { font: 'small', color: C.green3 }); }
          button(c, p.x + p.w - 60, ry + (kr ? 7 : 12), 56, 20, fmtNum(u.price), () => {
            const res = u.n > 0 ? kopSteg(u.k) : buyUpgrade(u.k);
            if (res === 'ok') { play('buy'); say(t('{0} köpt!', t(u.name, u.arg))); G.onUpgrade?.(u.k); }
            else if (res === 'pengar') { say(t('Du behöver {0} mynt till.', fmtNum(u.price - save.coins))); if (u.price - save.coins <= 2000 && !owns('mynthink')) G.st8Once?.('nastan_rad'); window.balans8?.valutaSlut(); }
          }, { color: can ? 'green' : 'cream', icon: 'coin', font: 'med' });
          if (kr) text(c, kr, p.x + p.w - 32, ry + 30, { font: 'small', align: 'center', color: C.blue2 });
        }
        ry += RH;
      }
      ui.unclip(c);
      // mynthinken när en uppgradering nästan går att köpa
      const near = upgradeInfo().find((u) => save.coins < u.price && save.coins >= u.price * 0.5);
      if (near && G.startVisat?.()) button(c, p.x + 20, p.y + p.h - 16, p.w - 40, 16, t('Mynthink: 2 000 mynt'), () => M.show('shop', 'mynthink'), { color: 'cream', font: 'small', icon: 's_coin' });
      sayBelow(c, x, y + h + 4, w);
    },

    // ---------- stugan ----------
    cabin(c) {
      dim(c);
      const w = PW(), h = Math.min(maxH(), 364), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Morfars stuga'), close, 'panel_wood');
      nine(c, 'panel_paper', p.x, p.y, p.w, p.h);
      const s = spr('cabin_' + save.cabin);
      if (s) c.drawImage(s.img, 0, 0, s.w, s.h, Math.round(p.x + (p.w - s.w * 2) / 2), p.y + 4, s.w * 2, s.h * 2);
      const cy = p.y + 4 + (s ? s.h * 2 : 80) + 4;
      text(c, t(CABIN[save.cabin].name), x + w / 2, cy, { font: 'big', align: 'center', color: C.ink });
      para(c, t(CABIN[save.cabin].perk), p.x + 6, cy + 16, p.w - 12, { align: 'center', color: C.blue2, font: 'small', lh: 8 });
      // nästa steg
      const n = nextCabin(); let yy = cy + 32;
      // stegen som prickar
      for (let i = 1; i < CABIN.length; i++) { const bx = x + w / 2 - 34 + (i - 1) * 20; c.fillStyle = i <= save.cabin ? C.green : C.cream2; c.fillRect(bx, yy, 14, 6); c.fillStyle = C.ink; c.fillRect(bx, yy + 6, 14, 1); }
      yy += 12;
      if (n) {
        text(c, t('Nästa: {0}', t(n.name)), p.x + 6, yy, { color: C.ink });
        para(c, t(n.perk), p.x + 6, yy + 11, p.w - 12, { font: 'small', color: C.blue2, lh: 8 });
        const art = speciesCount(), okArt = art >= n.art, okC = save.coins >= n.price;
        yy += 30;
        text(c, t('Arter i journalen: {0}/{1}', Math.min(art, n.art), n.art), p.x + 6, yy, { font: 'small', color: okArt ? C.green3 : C.terra2 });
        bar(c, p.x + 6, yy + 8, p.w - 12, Math.min(1, art / Math.max(1, n.art)), 6);
        button(c, p.x + 6, yy + 18, p.w - 12, 24, t('Bygg för {0} mynt', fmtNum(n.price)), () => {
          const r = buildCabin();
          if (r === 'ok') { play('build'); G.onCabin?.(); }
          else if (r === 'art') say(t('Hitta {0} arter till först.', n.art - speciesCount()));
          else if (r === 'pengar') { say(t('Du behöver {0} mynt till.', fmtNum(n.price - save.coins))); window.balans8?.valutaSlut(); }
        }, { color: okArt && okC ? 'yellow' : 'cream', icon: 'hammer' });
        text(c, moneyFor(n.price), p.x + p.w - 6, yy, { font: 'small', align: 'right', color: C.blue2 });
        yy += 46;
      } else { text(c, t('Stugan är klar. Morfar hade varit stolt!'), x + w / 2, yy + 4, { align: 'center', color: C.green3 }); yy += 20; }
      // norrskenet: prognosen från fönstret
      const now = Date.now();
      if (save.cabin >= 2) {
        text(c, t('Norrsken de närmaste kvällarna:'), p.x + 6, yy, { font: 'small', color: C.ink });
        for (let k = 0; k < 7; k++) { const dn = dayNo(now + k * DAY), on = auroraNight(dn), bx = p.x + 6 + k * ((p.w - 12) / 7); if (on) icon(c, 'aurora', bx, yy + 8); else { c.globalAlpha = 0.2; icon(c, 'aurora', bx, yy + 8); c.globalAlpha = 1; } const ik = t('i kväll'), lbl = k === 0 && tw(ik, 'small') <= (p.w - 12) / 7 + 6 ? ik : dayName(now + k * DAY);   // får «i kväll» inte plats visas veckodagen
          text(c, lbl, k === 0 ? Math.max(bx + 8, p.x + 4 + tw(lbl, 'small') / 2) : bx + 8, yy + 26, { font: 'small', align: 'center', color: C.blue2 }); }
      } else {
        const na = nextAurora(now);
        para(c, na ? (na.k === 0 ? t('Norrskenet kommer i kväll kl 19.') : t('Bygg fönstret för att se vilka kvällar norrskenet kommer.')) : '', p.x + 6, yy, p.w - 12, { font: 'small', color: C.blue2, lh: 8 });
      }
      // dagens fiskeväder (1.2), och morgondagens från fönstret
      yy += 34;
      const vi = vader(dayNo(now)), vm = vader(dayNo(now + DAY));
      text(c, t('Väder i dag: {0}', t(VADER[vi].namn)), p.x + 6, yy, { font: 'small', color: C.ink });
      text(c, t(VADER[vi].text), p.x + 6, yy + 9, { font: 'small', color: C.blue2 });
      if (save.cabin >= 2) para(c, t('I morgon: {0}. {1}', t(VADER[vm].namn), t(VADER[vm].text)), p.x + 6, yy + 18, p.w - 12, { font: 'small', color: C.blue2, lh: 8 });
      draw(c, 'torvald', p.x + p.w - 44, p.y + 4);
      // 1.2: troféväggen hänger i stugan
      if (speciesCount()) button(c, p.x + 4, p.y + 4, 64, 20, t('Troféer'), () => { tsel = null; M.show('trofe'); }, { color: 'yellow', icon: 'trophy', font: 'med' });
      sayBelow(c, x, y + h + 4, w);
    },

    // ---------- 1.2: troféväggen i stugan (apprapporten s3): varje arts största fisk på en planka ----------
    trofe(c) {
      dim(c);
      const w = PW(), h = Math.min(maxH(), 380), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Troféväggen'), () => M.show('cabin'), 'panel_wood');
      const list = FISKAR.filter((f) => save.journal[f.id]).sort((a, b) => b.rar - a.rar || save.journal[b.id].g - save.journal[a.id].g);
      text(c, t('{0} av {1} arter', list.length, FISKAR.length), x + w / 2, p.y + 1, { font: 'small', align: 'center', color: C.paper });
      const cols = 2, cw = Math.floor(p.w / cols), chh = 46, top = p.y + 12, lh = p.h - 12 - 30;
      const sc = ui.scroll('trofe', p.x, top, p.w, lh, Math.ceil(list.length / cols) * chh);
      ui.clip(c, p.x, top, p.w, lh);
      list.forEach((f, i) => {
        const j = save.journal[f.id], cx = p.x + (i % cols) * cw, cy = top + Math.floor(i / cols) * chh - Math.round(sc.y), on = tsel === f.i;
        nine(c, 'panel_dark', cx + 2, cy + 2, cw - 4, chh - 4);                                  // plankan
        if (on) { c.fillStyle = '#a26c40'; c.fillRect(cx + 6, cy + 6, cw - 12, chh - 12); }
        const s = spr('fish_' + f.id), fx = cx + (cw >> 1) - ((s?.w || 16) >> 1), fy = cy + 17 - ((s?.h || 8) >> 1) - ((s?.h || 0) > 23 ? 1 : 0);
        draw(c, 'fish_' + f.id, fx, fy);
        text(c, fit(fishName(f), cw - 12, 'small'), cx + (cw >> 1), cy + 28, { font: 'small', align: 'center', color: C.paper });
        text(c, fmtKg(j.g), cx + (cw >> 1), cy + 36, { font: 'small', align: 'center', color: f.rar >= 4 ? C.sun : C.cream2 });
        ui.hit(cx, cy, cw, chh, () => { tsel = on ? null : f.i; play('page'); }, { sound: false });
      });
      ui.unclip(c);
      const dy = p.y + p.h - 26, f = tsel !== null ? FISKAR[tsel] : null;
      if (f) {
        const j = save.journal[f.id], d = j.d ? new Date(j.d) : null;
        text(c, fit(fishName(f), p.w - 76), p.x + 4, dy + 2, { color: C.paper });
        text(c, d ? t('Rekord {0}, {1}/{2}', fmtKg(j.g), d.getDate(), d.getMonth() + 1) : t('Rekord {0}', fmtKg(j.g)), p.x + 4, dy + 13, { font: 'small', color: C.cream2 });
      } else para(c, t('Tryck på en trofé för rekordet.'), p.x + 4, dy + 4, p.w - 76, { font: 'small', color: C.cream2, lh: 8 });
      button(c, p.x + p.w - 66, dy, 66, 22, t('Dela'), () => G.shareTrofe?.(), { color: 'yellow', icon: 'share', font: 'med' });
    },

    // ---------- dagens uppdrag ----------
    quests(c) {
      dim(c);
      const L = quests(), w = PW(), h = 72 + L.length * 40 + 48 + 50 + 24, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Dagens uppdrag'), close, 'panel_paper');
      text(c, t('Nya uppdrag varje dag, samma för alla.'), x + w / 2, p.y + 1, { font: 'small', align: 'center', color: C.blue2 });
      let yy = p.y + 12;
      L.forEach((q, k) => {
        nine(c, 'panel_ice', p.x, yy, p.w, 36);
        icon(c, q.tagen ? 'check' : 'quest', p.x + 3, yy + 3);
        text(c, fit(t(questText(q), q.mal), p.w - 30), p.x + 22, yy + 5, { color: C.ink });
        bar(c, p.x + 22, yy + 17, p.w - 90, q.n / q.mal, 7);
        text(c, `${fmtNum(q.n)}/${fmtNum(q.mal)}`, p.x + 22, yy + 27, { font: 'small', color: C.blue2 });
        if (q.tagen) text(c, t('Klart!'), p.x + p.w - 6, yy + 20, { align: 'right', color: C.green3 });
        else button(c, p.x + p.w - 62, yy + 14, 58, 20, '+' + q.pris, () => { const v = claimQuest(k); if (v) { play('coins'); G.coinFx?.(); say(t('+{0} mynt!', v)); G.st8Once?.('uppdrag_klart'); } }, { color: q.n >= q.mal ? 'yellow' : 'cream', icon: 's_coin', font: 'med', disabled: q.n < q.mal });
        yy += 40;
      });
      // dagens bonus: alla tre klara
      const bonusTagen = L.every((q) => q.tagen) && !bonusReady();
      nine(c, 'panel_ice', p.x, yy, p.w, 22);
      icon(c, bonusTagen ? 'check' : 'gift', p.x + 3, yy + 3);
      text(c, fit(t('Bonus för alla tre'), p.w - 92), p.x + 22, yy + 8, { color: C.ink });
      if (bonusTagen) text(c, t('Klart!'), p.x + p.w - 6, yy + 8, { align: 'right', color: C.green3 });
      else button(c, p.x + p.w - 62, yy + 1, 58, 20, '+' + bonusValue(), () => { const v = claimBonus(); if (v) { play('coins'); G.coinFx?.(); say(t('+{0} mynt!', v)); G.st8Once?.('dagsbonus'); } }, { color: bonusReady() ? 'yellow' : 'cream', icon: 's_coin', font: 'med', disabled: !bonusReady() });
      yy += 26;
      // prestationerna
      const pr = presReady();
      button(c, p.x, yy, p.w, 20, pr ? t('Prestationer: {0} att hämta', pr) : t('Prestationer {0}/{1}', presDone(), presTotal()), () => M.show('pres'), { color: pr ? 'yellow' : 'blue', icon: 'trophy', font: 'med', dot: pr > 0 });
      yy += 24;
      button(c, p.x, yy, p.w, 20, t('Isfiskepasset'), () => M.show('pass'), { color: passNagotRedo() ? 'yellow' : 'green', icon: 'iap_isfiskepass', font: 'med', dot: passNagotRedo() });
      yy += 24;
      // dagens storfisk
      const td = save.today?.dag === dayNo() && save.today.f >= 0 ? save.today : null;
      nine(c, 'panel_dark', p.x, yy + 2, p.w, 30);
      text(c, t('Dagens storfisk'), p.x + 6, yy + 7, { font: 'small', color: C.mint });
      text(c, td ? `${fishName(FISKAR[td.f])} ${fmtKg(td.g)}` : t('Ingen fisk än i dag'), p.x + 6, yy + 18, { color: C.cream });
      button(c, p.x + p.w - 60, yy + 6, 56, 22, t('Vänner'), () => M.show('friends'), { color: 'blue', font: 'med', icon: 'friends' });
      yy += 36;
      if (td) button(c, p.x + 30, yy, p.w - 60, 18, t('Dela dagens fisk'), () => G.shareToday(), { color: 'cream', icon: 'share', font: 'med' });
      sayBelow(c, x, y + h + 4, w);
    },

    // ---------- prestationerna (E5) ----------
    pres(c) {
      dim(c);
      const rows = [...GRUPPER, MASTER], RH = 46;
      const w = PW(), h = Math.min(maxH(), 44 + rows.length * RH + 8), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Prestationer'), () => M.show('quests'), 'panel_paper');
      text(c, t('{0} av {1} klara', presDone(), presTotal()), x + w / 2, p.y + 1, { font: 'small', align: 'center', color: C.blue2 });
      const top = p.y + 12, lh = p.h - 12, sc = ui.scroll('pres', p.x, top, p.w, lh, rows.length * RH);
      ui.clip(c, p.x, top, p.w, lh);
      let yy = top - Math.round(sc.y);
      for (const g of rows) {
        const m = g === MASTER, n = m ? 1 : g.mal.length, tk = m ? (masterTaken() ? 1 : 0) : taken(g), rc = m ? (allGold() ? 1 : 0) : reached(g);
        const k = Math.min(tk, n - 1), klar = tk >= n, kan = rc > tk, dolt = !m && g.dold && rc === 0;
        nine(c, kan ? 'panel_wood' : 'panel_ice', p.x, yy, p.w, RH - 4);
        icon(c, dolt ? 's_lock' : g.icon, p.x + 3, yy + 4);
        text(c, fit(dolt ? '???' : t(m ? g.namn : g.namn[k]), p.w - 92), p.x + 22, yy + 5, { color: kan ? C.paper : C.ink, shadow: kan ? C.warm : null });
        text(c, fit(m ? t(g.text) : dolt ? t('En hemlig prestation') : malText(g, k), p.w - 26), p.x + 22, yy + 16, { font: 'small', color: kan ? C.cream : C.blue2 });
        if (!m) {
          const v = Math.min(g.v(), g.mal[k]), mv = g.mal[k], f = g.kg ? fmtKg : fmtNum;
          bar(c, p.x + 22, yy + 25, p.w - 90, klar ? 1 : v / mv, 7);
          text(c, klar ? t('Klart!') : `${f(v)}/${f(mv)}`, p.x + 22, yy + 34, { font: 'small', color: kan ? C.cream : C.blue2 });
          for (let i = 0; i < n; i++) icon(c, i < tk ? 's_star' : 's_lock', p.x + p.w - 36 + (i - n + 1) * 10 + 20, yy + 3);
        }
        if (klar) icon(c, 'check', p.x + p.w - 22, yy + 20);
        else button(c, p.x + p.w - 62, yy + 20, 58, 18, '+' + fmtNum(m ? g.pris : g.pris[k]), () => { const v = claimPres(g.id); if (v) { play('coins'); G.coinFx?.(); say(t('+{0} mynt!', fmtNum(v))); G.st8Once?.('pres_hamtad'); } }, { color: kan ? 'yellow' : 'cream', icon: 's_coin', font: 'med', disabled: !kan });
        yy += RH;
      }
      ui.unclip(c);
      sayBelow(c, x, y + h + 4, w);
    },

    // ---------- butiken (riktiga pengar) ----------
    shop(c) {
      dim(c);
      if (time > 1.5) seenNytt('butik');
      const w = PW(), RH = 56, h = Math.min(maxH(), 44 + ORDER.length * RH + 44), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Butiken'), close, 'panel_knit');
      const lh = p.h - 44, sc = ui.scroll('shop', p.x, p.y, p.w, lh, ORDER.length * RH);
      ui.clip(c, p.x, p.y, p.w, lh);
      let yy = p.y - Math.round(sc.y);
      for (const k of ORDER) {
        const pr = PRODUCTS[k], own = pr.once && owns(k), hl = arg === k, big = k === 'polarnatt';
        nine(c, big ? 'panel_wood' : 'panel_paper', p.x, yy, p.w, RH - 4);
        if (hl && Math.floor(time * 3) % 2) { c.strokeStyle = C.sun; c.lineWidth = 1; c.strokeRect(p.x + 0.5, yy + 0.5, p.w - 1, RH - 5); }
        icon(c, pr.icon, p.x + 5, yy + 6);
        if (pr.nytt && !own && isNytt('butik')) draw(c, 'badge_new', p.x + 1, yy + 1);
        text(c, fit(t(pr.name), p.w - 30), p.x + 25, yy + 6, { color: big ? C.paper : C.ink, shadow: big ? C.warm : null });
        para(c, t(pr.desc), p.x + 25, yy + 18, p.w - 88, { font: 'small', color: big ? C.cream : C.blue2, lh: 8 });
        if (own) icon(c, 'check', p.x + p.w - 34, yy + RH - 30);
        else button(c, p.x + p.w - 60, yy + RH - 32, 56, 22, canBuy() ? (priceText(k) || t('Köp')) : t('I appen'), async () => {
          if (busy) return; busy = true; const r = await buy(k); busy = false;
          if (r === 'ok') { play('buy'); G.onBought(k); } else if (r === 'web') say(t('Köpen finns i iPhone-appen.')); else if (r === 'pending') say(t('Köpet väntar på godkännande.')); else if (r === 'error') say(t('Köpet gick inte igenom. Försök igen.'));
        }, { color: big ? 'yellow' : 'green', font: 'med' });
        yy += RH;
      }
      ui.unclip(c);
      button(c, p.x + 20, p.y + p.h - 40, p.w - 40, 18, t('Återställ köp'), async () => { const r = await restore(); say(r === 'web' ? t('Köpen finns i iPhone-appen.') : r === 'error' ? t('Det gick inte att nå App Store.') : r > 0 ? t('Dina köp är tillbaka!') : t('Inga köp att återställa.')); if (r > 0) G.onBought(null); }, { color: 'cream', icon: 'restore', font: 'med' });
      para(c, t('Engångsköp – inga prenumerationer. Köpen följer ditt Apple-konto.'), p.x, p.y + p.h - 18, p.w, { font: 'small', align: 'center', color: C.paper, lh: 8 });
      sayBelow(c, x, y + h + 4, w);
    },

    // ---------- dagens gåva och dagarna på isen ----------
    gift(c) {
      dim(c);
      const w = PW(), h = 222, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Dagens gåva'), close, 'panel_knit');
      nine(c, 'panel_paper', p.x, p.y, p.w, p.h);
      const ready = giftReady(), n = ready ? streakNow() : gv.streak;
      icon(c, 'streak', p.x + 3, p.y + 2);
      text(c, n === 1 ? t('1 dag på isen') : t('{0} dagar på isen', n), p.x + 22, p.y + 3, { color: C.ink });
      const nm = nextMilestone(n);
      text(c, nm ? t('Dag {0}: +{1} mynt', nm.n, nm.coins) : t('Du har klarat alla mål!'), p.x + 22, p.y + 13, { font: 'small', color: C.blue2 });
      const cw = 30, gap = Math.floor((p.w - 4 * cw) / 3), ix = gv.ix % 7;
      CARDS.forEach((cd, i) => {
        const row = i < 4 ? 0 : 1, col = i < 4 ? i : i - 4, bx = p.x + (row ? Math.round((p.w - 3 * cw - 2 * gap) / 2) : 0) + col * (cw + gap), by = p.y + 26 + row * 46;
        const taken = ready ? i < ix : i < ix || (ix === 0 && !ready), today = ready && i === ix;
        const lift = today ? Math.round(Math.sin(time * 4) * 1.5) : 0;
        draw(c, taken ? 'card_taken' : today ? 'card_today' : cd.big ? 'card_big' : 'card', bx, by + lift) || (c.fillStyle = taken ? C.cream2 : today ? C.sun : C.cream, c.fillRect(bx, by, cw, 40));
        if (!taken) { icon(c, cd.mystery ? 'gift' : cd.big ? 'coinbag' : 'coin', bx + 7, by + 8 + lift); text(c, cd.mystery ? '?' : '+' + cd.coins, bx + 15, by + 27 + lift, { align: 'center', font: 'small', color: C.ink }); }
        text(c, String(i + 1), bx + 3, by + 3 + lift, { font: 'small', color: taken ? C.grey : C.blue2 });
      });
      const by = p.y + 26 + 92 + 6;
      if (ready) button(c, p.x + 14, by, p.w - 28, 26, t('Ta emot'), () => {
        const r = claim(); if (!r) return;
        play('gift'); say(t('+{0} mynt', r.coins));
        if (r.milestone) M.reward({ icon: 'streak', title: t('{0} dagar på isen!', r.streak), text: t('Inga ger dig {0} extra mynt.', r.milestone.coins) });
        G.st8Once?.('gava_tagen');
      }, { icon: 'gift', color: 'yellow' });
      else text(c, t('Kom tillbaka i morgon för nästa kort!'), p.x + p.w / 2, by + 8, { align: 'center', color: C.blue2 });
      para(c, t('Missar du en dag fortsätter du där du var.'), p.x, by + 30, p.w, { font: 'small', align: 'center', color: C.grey, lh: 8 });
      sayBelow(c, x, y + h + 4, w);
    },

    // ---------- 1.1: sjöboden vid fjorden ----------
    bod(c) {
      dim(c);
      const w = PW(), h = Math.min(maxH(), 300), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Sjöboden'), close, 'panel_wood');
      nine(c, 'panel_paper', p.x, p.y, p.w, p.h);
      const lvl = save.bod, s = spr('boathouse_' + lvl);
      if (s) c.drawImage(s.img, 0, 0, s.w, s.h, Math.round(p.x + (p.w - s.w * 2) / 2), p.y + 4, s.w * 2, s.h * 2);
      draw(c, 'sigge_neutral', p.x + p.w - 44, p.y + 4);
      const cy = p.y + 4 + (s ? s.h * 2 : 70) + 4;
      text(c, lvl ? t(BOD[lvl].name) : t('Sigges tomt vid fjorden'), x + w / 2, cy, { font: 'big', align: 'center', color: C.ink });
      para(c, lvl ? t(BOD[lvl].perk) : t('Sigge har en tomt vid fjorden. Bygg en sjöbod så får du bättre betalt för fjordfisken.'), p.x + 6, cy + 16, p.w - 12, { align: 'center', color: C.blue2, font: 'small', lh: 8 });
      let yy = cy + 40;
      for (let i = 1; i < BOD.length; i++) { const bx = x + w / 2 - 24 + (i - 1) * 18; c.fillStyle = i <= lvl ? C.green : C.cream2; c.fillRect(bx, yy, 14, 6); c.fillStyle = C.ink; c.fillRect(bx, yy + 6, 14, 1); }
      yy += 12;
      const n = nextBod();
      if (n) {
        text(c, t('Nästa: {0}', t(n.name)), p.x + 6, yy, { color: C.ink });
        para(c, t(n.perk), p.x + 6, yy + 11, p.w - 12, { font: 'small', color: C.blue2, lh: 8 });
        const open = fjordOpen(), ok = open && save.coins >= n.price;
        if (!open) text(c, t('Öppna Ishavsfjorden först.'), p.x + 6, yy + 30, { font: 'small', color: C.terra2 });
        button(c, p.x + 6, yy + 40, p.w - 12, 24, t('Bygg för {0} mynt', fmtNum(n.price)), () => {
          const r = buildBod();
          if (r === 'ok') { play('build'); G.onBod?.(); }
          else if (r === 'las') say(t('Öppna Ishavsfjorden först.'));
          else if (r === 'pengar') { say(t('Du behöver {0} mynt till.', fmtNum(n.price - save.coins))); window.balans8?.valutaSlut(); }
        }, { color: ok ? 'yellow' : 'cream', icon: 'hammer' });
        text(c, moneyFor(n.price), p.x + p.w - 6, yy + 30, { font: 'small', align: 'right', color: C.blue2 });
      } else text(c, t('Fyren lyser över fjorden. Sigge är nöjd!'), x + w / 2, yy + 4, { align: 'center', color: C.green3 });
      sayBelow(c, x, y + h + 4, w);
    },

    // ---------- 1.1: garderoben (mössor och följeslagare) ----------
    garderob(c) {
      dim(c);
      seenNytt('garderob');
      const w = PW(), h = Math.min(maxH(), 360), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Garderoben'), close, 'panel_knit');
      nine(c, 'panel_paper', p.x, p.y, p.w, p.h);
      const RH = 30, items = [{ head: t('Mössor') }, ...HATS.map((hh) => ({ hat: hh })), { head: t('Följeslagare') }, { pet: null }, ...PETS.map((pp) => ({ pet: pp }))];
      const total = items.reduce((a, it) => a + (it.head ? 14 : RH), 0);
      const lh = p.h - 26, sc = ui.scroll('garderob', p.x, p.y, p.w, lh, total + 4);
      ui.clip(c, p.x, p.y, p.w, lh);
      let yy = p.y + 2 - Math.round(sc.y);
      for (const it of items) {
        if (it.head) { text(c, it.head, p.x + 4, yy + 3, { font: 'small', color: C.blue2 }); yy += 14; continue; }
        const isHat = 'hat' in it, o = isHat ? it.hat : it.pet;
        const own = isHat ? hatOwned(o) : (o ? petOwned(o) : true), on = isHat ? save.hat === o.id : save.pet === (o?.id || null);
        nine(c, on ? 'panel_ice' : 'panel_paper', p.x + 2, yy, p.w - 4, RH - 3);
        const ic = isHat ? 'hat_' + o.id : o ? 'face_' + o.id : null;
        if (ic) { if (!own) c.globalAlpha = 0.35; icon(c, ic, p.x + 6, yy + 5); c.globalAlpha = 1; }
        text(c, fit(o ? t(o.name) : t('Ingen följeslagare'), p.w - 110), p.x + 30, yy + 5, { color: own ? C.ink : C.grey });
        const how = own ? '' : o.pass ? t('Finns i Isfiskepasset') : o.price ? '' : o.saml ? t('Samling: {0}', t(SAMLINGAR.find((sm) => sm.id === o.saml).name)) : o.art ? t('Hitta {0} arter', o.art) : o.kop ? t('Ingår i Garderoben') : '';
        if (how) text(c, fit(how, p.w - 110), p.x + 30, yy + 15, { font: 'small', color: C.blue2 });
        else if (!isHat && o && HJALP[o.id]) text(c, fit(t(HJALP[o.id]), p.w - 98), p.x + 30, yy + 15, { font: 'small', color: C.green3 });   // 1.2: vad följeslagaren gör (s7)
        if (own) button(c, p.x + p.w - 62, yy + 4, 56, 19, on ? t('Vald') : t('Välj'), () => { if (isHat) save.hat = o.id; else save.pet = o?.id || null; persist(); play('click'); }, { color: on ? 'green' : 'cream', font: 'med', disabled: on });
        else if (isHat && o.price) button(c, p.x + p.w - 62, yy + 4, 56, 19, fmtNum(o.price), () => { const r = buyHat(o.id); if (r === 'ok') { play('buy'); say(t('{0} köpt!', t(o.name))); } else if (r === 'pengar') say(t('Du behöver {0} mynt till.', fmtNum(o.price - save.coins))); }, { color: save.coins >= o.price ? 'green' : 'cream', icon: 'coin', font: 'med' });
        else if (o.kop && !owns(o.kop)) button(c, p.x + p.w - 62, yy + 4, 56, 19, priceText(o.kop) || t('Visa'), () => M.show('shop', o.kop), { color: 'yellow', font: 'med' });
        else if (o.pass) button(c, p.x + p.w - 62, yy + 4, 56, 19, t('Visa'), () => M.show('pass'), { color: 'yellow', font: 'med' });
        yy += RH;
      }
      ui.unclip(c);
      // samlingarna
      const done = SAMLINGAR.filter((sm) => save.samlat[sm.id]).length;
      text(c, t('Samlingar klara: {0}/{1}', done, SAMLINGAR.length), x + w / 2, p.y + p.h - 18, { font: 'small', align: 'center', color: C.blue2 });
      sayBelow(c, x, y + h + 4, w);
    },

    // ---------- 1.1: händelsen «Fjorden öppnar» ----------
    handelse(c) {
      dim(c);
      seenNytt('handelse');
      const d = eventDay(), w = PW(), h = 250, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Fjorden öppnar'), close, 'panel_ice');
      nine(c, 'panel_paper', p.x, p.y, p.w, p.h);
      if (d < 0) { para(c, t('Händelsen är slut. Tack för att du var med!'), p.x + 6, p.y + 10, p.w - 12, { align: 'center', color: C.ink }); return; }
      draw(c, 'sigge_happy', p.x + 4, p.y + 4);
      para(c, t('Isen har lagt sig på Ishavsfjorden! Sju dagar med gåvor och en fjordutmaning varje dag.'), p.x + 50, p.y + 6, p.w - 56, { font: 'small', color: C.ink, lh: 8 });
      text(c, t('Dag {0} av {1}', d + 1, EVENT_DAYS), p.x + 50, p.y + 36, { color: C.blue2 });
      // gåvorna
      const cw = Math.floor((p.w - 8) / EVENT_DAYS);
      for (let i = 0; i < EVENT_DAYS; i++) {
        const bx = p.x + 4 + i * cw, by = p.y + 52, got = save.event.gava[i], today = i === d;
        nine(c, got ? 'panel_ice' : today ? 'btn_yellow' : 'panel_paper', bx, by, cw - 2, 34);
        icon(c, i === EVENT_DAYS - 1 ? 'coinbag' : 's_coin', bx + (cw >> 1) - 5, by + 4);
        text(c, got ? '✓' : String(EVENT_GIFTS[i]), bx + (cw >> 1) - 1, by + 22, { font: 'small', align: 'center', color: got ? C.green3 : C.ink });
      }
      let yy = p.y + 92;
      if (eventGiftReady()) button(c, p.x + 14, yy, p.w - 28, 24, t('Ta emot dagens gåva'), () => { const v = eventClaimGift(); if (v) { play('gift'); say(t('+{0} mynt', v)); } }, { color: 'yellow', icon: 'gift' });
      else text(c, t('Kom tillbaka i morgon för nästa gåva!'), x + w / 2, yy + 8, { align: 'center', color: C.blue2 });
      yy += 34;
      const ch = eventChallenge();
      nine(c, 'panel_ice', p.x, yy, p.w, 44);
      icon(c, 'event_fjord', p.x + 4, yy + 4);
      text(c, fit(ch.fjord ? t('Fånga {0} fiskar i fjorden', ch.mal) : t('Fånga {0} fiskar i dag', ch.mal), p.w - 30), p.x + 24, yy + 5, { color: C.ink });
      bar(c, p.x + 24, yy + 17, p.w - 92, ch.n / ch.mal, 7);
      text(c, `${ch.n}/${ch.mal}`, p.x + 24, yy + 28, { font: 'small', color: C.blue2 });
      if (ch.tagen) text(c, t('Klart!'), p.x + p.w - 6, yy + 20, { align: 'right', color: C.green3 });
      else button(c, p.x + p.w - 62, yy + 14, 58, 18, '+' + EVENT_PRIZE, () => { const v = eventClaimChallenge(); if (v) { play('coins'); G.coinFx?.(); say(t('+{0} mynt!', v)); } }, { color: ch.klar ? 'yellow' : 'cream', icon: 's_coin', font: 'med', disabled: !ch.klar });
      yy += 50;
      if (!fjordOpen()) button(c, p.x + 14, yy, p.w - 28, 22, t('Till sjökortet'), () => { M.hide(); G.goto('map', 'z7'); }, { color: 'cream', icon: 'map', font: 'med' });
      sayBelow(c, x, y + h + 4, w);
    },

    settings(c) {
      dim(c);
      const rows = [
        harMiljo() ? [t('Miljöljud'), !isMiljoOff(), () => setMiljoOff(!isMiljoOff()), 'music']
          : [t('Musik'), !isMusicOff(), () => setMusicOff(!isMusicOff()), 'music'],
        [t('Ljud'), !isMuted(), () => setMuted(!isMuted()), 'sound'],
        ...(notisAvailable() ? [[t('Notiser'), notisOn(), () => setNotis(!notisOn()), 'bell']] : []),
      ];
      const w = PW(), gc = gcState().available, h = 40 + rows.length * 24 + (gc ? 9 : 8) * 24 + 16, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Inställningar'), close, 'panel_paper');
      let yy = p.y + 2;
      for (const [label, on, f, ic] of rows) {
        icon(c, ic, p.x + 2, yy + 2);
        text(c, label, p.x + 22, yy + 7, { color: C.ink });
        button(c, p.x + p.w - 44, yy, 44, 20, on ? t('På') : t('Av'), f, { color: on ? 'green' : 'cream', font: 'med' });
        yy += 24;
      }
      const b = (label, f, o = {}) => { button(c, p.x + 4, yy, p.w - 8, 20, label, f, { color: 'cream', font: 'med', ...o }); yy += 24; };
      b((LANGS.find((l) => l[0] === LANG) || LANGS[0])[1], () => M.show('lang'), { icon: 'globe' });
      b(t('Garderoben'), () => M.show('garderob'), { icon: 'wardrobe' });
      if (gc) b('Game Center', () => gcShow('dashboard'), { icon: 'trophy' });
      b(t('Fler spel från 8bitcat'), () => M.show('more'), { icon: 'more' });
      b(t('Visa guiden igen'), () => { guide.restart(); M.hide(); G.goto('lake'); }, { icon: 'book' });
      b(t('Betygsätt spelet'), () => openUrl(`https://apps.apple.com/app/id${APP_STORE_ID}?action=write-review`), { icon: 'heart' });
      b(t('Återställ köp'), async () => { const r = await restore(); say(r === 'web' ? t('Köpen finns i iPhone-appen.') : r === 'error' ? t('Det gick inte att nå App Store.') : r > 0 ? t('Dina köp är tillbaka!') : t('Inga köp att återställa.')); if (r > 0) G.onBought(null); }, { icon: 'restore' });
      b(t('Integritet och support'), () => openUrl(WEB + 'privacy.html'), { icon: 'info' });
      b(t('Börja om från början'), () => M.show('confirm'), { icon: 'retry' });
      text(c, 'v' + VERSION, p.x + p.w / 2, yy, { font: 'small', align: 'center', color: C.grey });
      sayBelow(c, x, y + h + 4, w);
    },

    // ---------- språken (15) ----------
    lang(c) {
      dim(c);
      const w = PW(), rows = Math.ceil(LANGS.length / 2), h = 40 + rows * 24, [x, y] = center(w, h);
      const p = panel(c, x, y, w, h, t('Språk'), () => M.show('settings'), 'panel_paper');
      LANGS.forEach(([id, namn], i) => {
        const bw = (p.w - 6) >> 1, bx = p.x + (i % 2) * (bw + 6), by = p.y + 4 + Math.floor(i / 2) * 24;
        button(c, bx, by, bw, 20, namn, () => { if (id !== LANG) setLang(id); else M.show('settings'); }, { color: id === LANG ? 'green' : 'cream', font: 'med' });
      });
    },
    confirm(c) {
      dim(c);
      const w = 180, h = 116, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Börja om?'), close, 'panel_paper');
      para(c, t('Journalen, mynten, saxarna och stugan försvinner. Köp och din streak finns kvar.'), p.x, p.y + 2, p.w, { align: 'center', color: C.ink });
      button(c, p.x, p.y + p.h - 24, (p.w - 4) >> 1, 22, t('Nej'), close, {});
      button(c, p.x + ((p.w + 4) >> 1), p.y + p.h - 24, (p.w - 4) >> 1, 22, t('Börja om'), () => { resetSave(); M.hide(); G.goto('lake'); }, { color: 'terra' });
    },

    more(c) {
      dim(c);
      laddaFler();
      const list = flerLista();
      const w = PW(), rowH = 28, vis = Math.min(list.length, Math.floor((ui.H - ui.safeT - ui.safeB - 70) / rowH)), h = 36 + vis * rowH, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Fler spel'), close, 'panel_paper');
      const sc = ui.scroll('more', p.x, p.y, p.w, vis * rowH, list.length * rowH);
      ui.clip(c, p.x, p.y, p.w, vis * rowH);
      list.forEach((m, i) => {
        const yy = p.y + i * rowH - Math.round(sc.y);
        if (yy < p.y - rowH || yy > p.y + vis * rowH) return;
        const im = fler.ikoner[m.id] || G.moreIcons[m.id];
        // Apples ikoner är 512 px: mjuk nedskalning, annars blir de grynigt pixliga
        if (im) { const s = c.imageSmoothingEnabled; c.imageSmoothingEnabled = true; c.drawImage(im, p.x + 2, yy + 2, 24, 24); c.imageSmoothingEnabled = s; } else { c.fillStyle = C.cream2; c.fillRect(p.x + 2, yy + 2, 24, 24); }
        text(c, fit(m.namn, p.w - 52), p.x + 31, yy + 10, { color: C.ink });
        icon(c, 'arrow_r', p.x + p.w - 18, yy + 6);
        c.fillStyle = C.cream2; c.fillRect(p.x + 30, yy + rowH - 1, p.w - 32, 1);
        ui.hit(p.x, yy, p.w, rowH, () => { G.st8Once?.('flerspel_tryck'); openUrl(m.url); });
      });
      ui.unclip(c);
    },

    // ---------- Isfiskepasset (p6) ----------
    pass(c) {
      dim(c);
      const P = pass(), n = passNatt(P.p), nasta = STEG[n], pris = priceText('isfiskepass');
      const w = PW(), h = Math.min(maxH(), 372), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Isfiskepasset'), close, 'panel_ice');
      nine(c, 'panel_paper', p.x, p.y, p.w, p.h);
      text(c, fit(manadNamn(new Date().getMonth() + 1), p.w - 90), p.x + 6, p.y + 4, { color: C.ink });
      text(c, t('{0} passpoäng', P.p), p.x + p.w - 6, p.y + 4, { align: 'right', color: C.terra2 });
      bar(c, p.x + 6, p.y + 16, p.w - 12, nasta ? (P.p - (STEG[n - 1] || 0)) / (nasta - (STEG[n - 1] || 0)) : 1, 6);
      para(c, t('Varje fisk ger passpoäng, de sällsynta fler. Passet börjar om varje månad.'), p.x + 6, p.y + 26, p.w - 12, { font: 'small', color: C.blue2, lh: 8 });
      // rubriker: fria raden och passets rad
      const top = p.y + 46, cw = (p.w - 40) >> 1, fx = p.x + 36, bx = fx + cw + 4, RH = 25;
      text(c, t('Gratis'), fx + cw / 2, top, { font: 'small', align: 'center', color: C.blue2 });
      text(c, t('Passet'), bx + cw / 2, top, { font: 'small', align: 'center', color: P.kopt ? C.green3 : C.terra2 });
      const lh = p.h - 46 - 12 - 60, sc = ui.scroll('pass', p.x, top + 10, p.w, lh, STEG.length * RH);
      ui.clip(c, p.x, top + 10, p.w, lh);
      STEG.forEach((s, i) => {
        const yy = top + 10 + i * RH - Math.round(sc.y), natt = i < n;
        text(c, String(s), p.x + 18, yy + 8, { align: 'center', font: 'small', color: natt ? C.ink : C.grey });
        for (const [rad, cx, v] of [['fri', fx, FRI[i]], ['bet', bx, BETALD[i]]]) {
          const tagen = i < P[rad], last = rad === 'bet' && !P.kopt;
          const redoNu = !tagen && natt && !last;
          nine(c, tagen ? 'panel_ice' : 'panel_paper', cx, yy, cw, RH - 3);
          // går att hämta: gul ram som lyser
          if (redoNu) { c.fillStyle = C.sun; c.fillRect(cx + 1, yy + 1, cw - 2, 2); c.fillRect(cx + 1, yy + RH - 6, cw - 2, 2); c.fillRect(cx + 1, yy + 1, 2, RH - 5); c.fillRect(cx + cw - 3, yy + 1, 2, RH - 5); }
          if (last) c.globalAlpha = 0.45;
          if (typeof v === 'number') { icon(c, 's_coin', cx + 4, yy + 7); text(c, String(v), cx + 15, yy + 7, { font: 'small', color: C.ink }); }
          else { const ic = v.sak === 'hat_pass' ? 'hat_pass' : v.sak === 'pet_fox' ? 'face_fox' : 'sagenbete'; icon(c, ic, cx + 2, yy + 3); text(c, fit(t(v.sak === 'hat_pass' ? 'Passmössan' : v.sak === 'pet_fox' ? 'Polarräven Frost' : 'Sägenbetet'), cw - 34, 'small'), cx + 20, yy + 8, { font: 'small', color: C.ink }); }
          c.globalAlpha = 1;
          if (redoNu) icon(c, 's_star', cx + cw - 11, yy + 7);
          else if (tagen) icon(c, 's_check', cx + cw - 11, yy + 7);
          else if (last) icon(c, 's_lock', cx + cw - 11, yy + 7);
        }
      });
      ui.unclip(c);
      // hämta det som är klart, och köpet
      let by = p.y + p.h - 56;
      const redo = passRedo('fri') + passRedo('bet');
      if (redo) button(c, p.x, by, p.w, 22, t('Hämta ({0})', redo), () => {
        let m = 0; const saker = [];
        for (const rad of ['fri', 'bet']) { let r; while ((r = passHamta(rad))) { if (r.mynt) m += r.mynt; else saker.push(r.sak); } }
        play('coins'); G.coinFx?.(); G.st8Once?.('pass_hamtat');
        say(saker.length ? t('Ny sak i garderoben!') : t('+{0} mynt!', m));
      }, { color: 'yellow', icon: 'gift', font: 'med' });
      else text(c, nasta ? t('Nästa steg vid {0} passpoäng', nasta) : t('Hela passet är klart!'), x + w / 2, by + 7, { align: 'center', color: C.blue2 });
      by += 26;
      if (!P.kopt && (pris || canBuy() && !window.Capacitor?.isNativePlatform?.())) button(c, p.x, by, p.w, 22, t('Lås upp passet') + (pris ? ' · ' + pris : ''), async () => {
        if (busy) return; busy = true; const r = await buy('isfiskepass'); busy = false;
        if (r === 'ok') { play('buy'); G.onBought('isfiskepass'); } else if (r === 'pending') say(t('Köpet väntar på godkännande.')); else if (r === 'error') say(t('Köpet gick inte igenom. Försök igen.'));
      }, { color: 'green', icon: 'iap_isfiskepass', font: 'med' });
      else if (P.kopt) text(c, t('Passet är ditt den här månaden.'), x + w / 2, by + 7, { align: 'center', color: C.green3 });
      sayBelow(c, x, y + h + 4, w);
    },

    // ---------- helgtävlingen (s4) ----------
    helg(c) {
      dim(c);
      const w = PW(), h = Math.min(maxH(), 300), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Helgtävlingen'), close, 'panel_ice');
      nine(c, 'panel_paper', p.x, p.y, p.w, p.h);
      icon(c, 'trophy', p.x + 4, p.y + 4);
      para(c, t('Tre minuter på isen. Den tyngsta fisken du landar räknas. En chans på lördagen och en på söndagen.'), p.x + 24, p.y + 4, p.w - 28, { font: 'small', color: C.ink, lh: 8 });
      let yy = p.y + 40;
      const nr = helgNr(), pg = helgPagar(), best = helgBast();
      if (pg) {
        const k = helgKvar();
        text(c, t('Tävlingen pågår: {0} kvar', `${Math.floor(k / 60)}:${String(k % 60).padStart(2, '0')}`), x + w / 2, yy + 2, { align: 'center', color: C.blue2 });
        button(c, p.x + 14, yy + 14, p.w - 28, 24, t('Fiska!'), () => M.hide(), { color: 'yellow', icon: 'fish' });
      } else if (helgKanStarta()) {
        button(c, p.x + 14, yy, p.w - 28, 26, t('Starta ({0} min)', HELG_S / 60), () => { if (helgStarta()) { G.st8('helg_start'); play('gift'); M.hide(); G.lake?.say?.(t('Kör! Tre minuter, den tyngsta fisken räknas.'), 3); } }, { color: 'yellow', icon: 'play' });
        text(c, t('+{0} mynt för att vara med', HELG_PRIS), x + w / 2, yy + 31, { font: 'small', align: 'center', color: C.blue2 });
      } else {
        const sv = nr === null ? t('Tävlingen öppnar på lördag.') : new Date().getDay() === 6 ? t('Du har tävlat i dag. Kom tillbaka i morgon!') : t('Du har tävlat i dag. Nästa tävling på lördag.');
        para(c, sv, p.x + 6, yy + 4, p.w - 12, { align: 'center', color: C.blue2 });
      }
      yy += 46;
      // listan: jag och vännerna, tyngst först
      nine(c, 'panel_dark', p.x, yy, p.w, 18);
      text(c, t('Din bästa i helgen'), p.x + 6, yy + 5, { color: C.cream });
      text(c, best ? fmtKg(best.g) : '–', p.x + p.w - 6, yy + 5, { align: 'right', color: C.sun2 });
      yy += 22;
      const lista = (V.lista || []).filter((f) => f.helg).sort((a, b) => b.helg.t - a.helg.t), lh = 20, listH = p.y + p.h - 30 - yy;
      if (!lista.length) para(c, fr.loading ? t('Hämtar …') : (V.lista || []).length ? t('Ingen av dina vänner har tävlat än i helgen.') : t('Lägg till vänner med vänkoden, så tävlar ni mot varandra.'), p.x + 6, yy + 6, p.w - 12, { font: 'small', align: 'center', color: C.blue2, lh: 8 });
      const sc = ui.scroll('helg', p.x, yy, p.w, listH, lista.length * lh);
      ui.clip(c, p.x, yy, p.w, listH);
      lista.forEach((f, i) => {
        const ry = yy + i * lh - Math.round(sc.y), ff = FISKAR[f.helg.h];
        text(c, `${i + 1}.`, p.x + 4, ry + 3, { color: C.grey });
        text(c, fit(nameText(f.namn), p.w - 96), p.x + 18, ry + 3, { color: C.ink });
        if (ff) text(c, fit(fishName(ff), p.w - 96, 'small'), p.x + 18, ry + 12, { font: 'small', color: C.blue2 });
        text(c, fmtKg(f.helg.t), p.x + p.w - 6, ry + 6, { align: 'right', color: C.ink });
        c.fillStyle = C.cream2; c.fillRect(p.x + 2, ry + lh - 1, p.w - 4, 1);
      });
      ui.unclip(c);
      const by = p.y + p.h - 24, gc = gcState().available;
      button(c, p.x, by, gc ? (p.w - 4) >> 1 : p.w, 22, t('Vänner'), () => M.show('friends'), { color: 'cream', icon: 'friends', font: 'med' });
      if (gc) button(c, p.x + ((p.w + 4) >> 1), by, (p.w - 4) >> 1, 22, t('Topplistan'), () => gcShow('helg'), { color: 'blue', icon: 'trophy', font: 'med' });
    },

    friends(c) {
      dim(c);
      const w = PW(), h = Math.min(maxH(), 300), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Vänner'), close, 'panel_paper');
      if (fr.adding) return DRAW.friendCode(c, p);
      nine(c, 'panel_dark', p.x, p.y, p.w, 30);
      text(c, V.namn ? nameText(V.namn) : t('Du'), p.x + 6, p.y + 6, { color: C.cream });
      text(c, V.kod ? t('Din vänkod: {0}', V.kod) : t('Ingen kontakt med servern'), p.x + 6, p.y + 18, { font: 'small', color: C.mint });
      const td = save.today?.dag === dayNo() && save.today.f >= 0 ? save.today : null;
      if (td) text(c, fmtKg(td.g), p.x + p.w - 6, p.y + 11, { align: 'right', color: C.sun2 });
      const top = p.y + 36, lh = 22, listH = p.h - 36 - 54;
      const list = V.lista || [];
      text(c, t('Dagens storfisk'), p.x + p.w - 4, top - 3, { font: 'small', align: 'right', color: C.grey });
      if (!list.length) para(c, fr.loading ? t('Hämtar …') : t('Lägg till en vän med vänkoden, så ser ni varandras största fisk i dag.'), p.x + 4, top + 10, p.w - 8, { align: 'center', color: C.blue2 });
      const sc = ui.scroll('friends', p.x, top + 4, p.w, listH, list.length * lh);
      ui.clip(c, p.x, top + 4, p.w, listH);
      list.forEach((f, i) => {
        const yy = top + 4 + i * lh - Math.round(sc.y);
        c.fillStyle = f.inne ? C.green : C.sand; c.fillRect(p.x + 2, yy + 7, 5, 5);
        text(c, fit(nameText(f.namn), p.w - 90), p.x + 11, yy + 3, { color: C.ink });
        text(c, f.svit > 1 ? t('{0} dagar i rad', f.svit) : f.kod, p.x + 11, yy + 13, { font: 'small', color: C.grey });
        if (f.dagens) { text(c, fmtKg(f.dagens.t), p.x + p.w - 20, yy + 3, { align: 'right', color: C.ink }); const ff = FISKAR[f.dagens.h]; if (ff) text(c, fit(fishName(ff), 60, 'small'), p.x + p.w - 20, yy + 13, { font: 'small', align: 'right', color: C.blue2 }); }
        else text(c, '–', p.x + p.w - 22, yy + 6, { align: 'right', color: C.grey });
        ui.hit(p.x + p.w - 18, yy, 20, lh, async () => { if (armed !== f.kod) { armed = f.kod; say(t('Tryck en gång till för att ta bort vännen.')); return; } armed = null; await removeFriend(f.kod); refreshFriends(); });
        icon(c, 'cross', p.x + p.w - 14, yy + 3);
        c.fillStyle = C.cream2; c.fillRect(p.x + 2, yy + lh - 1, p.w - 4, 1);
      });
      ui.unclip(c);
      const by = p.y + p.h - 50;
      button(c, p.x, by, (p.w - 4) >> 1, 22, t('Lägg till'), () => { fr.adding = true; fr.code = ''; msg = null; }, { icon: 'plus', font: 'med' });
      button(c, p.x + ((p.w + 4) >> 1), by, (p.w - 4) >> 1, 22, t('Bjud in'), () => G.shareInvite(), { color: 'blue', icon: 'share', font: 'med', disabled: !V.kod });
      msgLine(c, p.x, by + 27, p.w);
      if (fr.err && !msg) text(c, t('Ingen kontakt med servern just nu.'), p.x + p.w / 2, by + 30, { font: 'small', align: 'center', color: C.grey });
    },
    friendCode(c, p) {
      text(c, t('Skriv din väns kod'), p.x + p.w / 2, p.y + 2, { align: 'center', color: C.ink });
      const bw = 20;
      for (let i = 0; i < 6; i++) { const bx = Math.round(p.x + p.w / 2 - 3 * (bw + 2) + i * (bw + 2)); nine(c, 'panel_dark', bx, p.y + 16, bw, 24); if (fr.code[i]) text(c, fr.code[i], bx + bw / 2, p.y + 22, { font: 'big', align: 'center', color: C.sun2 }); }
      const keys = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', cols = 8, kw = Math.floor(p.w / cols), ky = p.y + 50;
      [...keys].forEach((k, i) => { const kx = p.x + Math.round((p.w - cols * kw) / 2) + (i % cols) * kw, yy = ky + ((i / cols) | 0) * 24; button(c, kx, yy, kw - 1, 22, k, () => { if (fr.code.length < 6) fr.code += k; }, { color: 'cream', font: 'med' }); });
      const by = ky + 4 * 24 + 6;
      button(c, p.x, by, 44, 22, '', () => { fr.code = fr.code.slice(0, -1); }, { color: 'cream', icon: 'arrow_l' });
      button(c, p.x + 48, by, p.w - 96, 22, t('Lägg till'), async () => {
        if (busy) return; busy = true; const r = await addFriend(fr.code); busy = false;
        if (r.ok) { play('gift'); fr.adding = false; say(t('{0} är nu din vän!', nameText(r.van.namn))); refreshFriends(); }
        else say(r.fel === 'okand_kod' ? t('Den koden finns inte.') : r.fel === 'egen_kod' ? t('Det där är din egen kod.') : r.fel === 'for_manga' ? t('Vänlistan är full.') : t('Ingen kontakt med servern just nu.'));
      }, { disabled: fr.code.length !== 6, font: 'med' });
      button(c, p.x + p.w - 44, by, 44, 22, '', () => { fr.adding = false; }, { color: 'terra', icon: 'close' });
      msgLine(c, p.x, by + 28, p.w);
    },

    notis(c) {
      dim(c);
      const w = PW(), s = t('Ska jag säga till när saxarna har fått napp och när norrskenet tänds? Högst två påminnelser om dagen.'), h = 76 + paraH(s, w - 62), [x, y] = center(w, h);
      nine(c, 'bubble', x, y, w, h); ui.block(x, y, w, h);
      draw(c, 'inga_happy', x + 6, y + 8);
      para(c, s, x + 52, y + 10, w - 62, { color: C.ink });
      button(c, x + 8, y + h - 30, (w - 22) >> 1, 22, t('Inte nu'), () => { declineAsk(); M.hide(); }, { color: 'cream', font: 'med' });
      button(c, x + 14 + ((w - 22) >> 1), y + h - 30, (w - 22) >> 1, 22, t('Ja tack'), () => { M.hide(); askOnce(); }, { icon: 'bell', font: 'med', color: 'green' });
    },

    reward(c) {
      dim(c);
      const r = arg, w = 184, h = 136, [x, y] = center(w, h), el = time - t0;
      // säljrutor (r.sell = köpets nyckel) går att stänga: ✕ och «Inte nu», och priset står på knappen
      const nej = () => { G.st8('ruta_nej_' + r.sell); M.hide(); };
      if (r.sell && !r.seen) { r.seen = 1; G.st8('ruta_visad_' + r.sell); }
      const p = panel(c, x, y, w, h, null, null, 'panel_knit');
      nine(c, 'panel_paper', x + 6, y + 6, w - 12, h - 12);
      if (r.sell) roundButton(c, x + w - 19, y - 9, 'close', nej, { sound: 'close' });
      for (let i = 0; i < 6; i++) { const a = i * 1.05 + time * 0.8, rr = 34 + Math.sin(time * 2 + i) * 4; draw(c, 'fx_sparkle', x + w / 2 + Math.cos(a) * rr - 4, y + 34 + Math.sin(a) * 18 - 4, Math.floor(time * 6 + i)); }
      const bob = Math.round(Math.max(0, 1 - el * 3) * -10);
      if (r.fish) bigFish(c, r.fish, x + w / 2, y + 32 + bob, 2, Math.floor(time * 3));
      else icon(c, r.icon || 'gift', x + w / 2 - 8, y + 22 + bob);
      { const tf = tw(r.title, 'big') > w - 16 ? 'med' : 'big'; text(c, fit(r.title, w - 16, tf), x + w / 2, y + (tf === 'big' ? 52 : 55), { font: tf, align: 'center', color: C.ink }); }
      para(c, r.text || '', x + 12, y + 70, w - 24, { align: 'center', color: C.blue2 });
      if (r.sell) {
        const bw = (w - 22) >> 1, pr = priceText(r.sell);
        button(c, x + 8, y + h - 32, bw, 22, t('Inte nu'), nej, { color: 'cream', font: 'med', sound: 'close' });
        button(c, x + 14 + bw, y + h - 32, bw, 22, pr ? t('Visa') + ' · ' + pr : t('Visa'), () => { M.hide(); r.go?.(); }, { font: 'med', color: 'yellow' });
      } else button(c, x + 40, y + h - 32, w - 80, 22, r.go ? t('Visa') : t('Fint!'), () => { M.hide(); r.go?.(); }, { font: 'med', color: 'yellow' });
    },
  };
  M._ = { get arg() { return arg; }, fr };
  return M;
}
function dayName(ms) { return dayShort(new Date(ms).getDay()); }
