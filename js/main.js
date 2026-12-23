// Frostline Angler – start. En canvas i enhetens egna pixlar; allt ritas i spelpixlar med HELTALSSKALA
// (aldrig bråkskala, aldrig suddigt). Stående skärm: ca 206–264 spelpixlar bred och minst 330 hög.
// På breda skärmar (dator, liggande) ritas spelet i en mittkolumn.
// Scenerna: sjön (huvudskärmen, lake.js) och sjökartan (map.js). Ovanpå ligger rutorna i menus.js.
import { ui, C, text, tw, nine, icon } from './ui.js';
import { loadAssets } from './assets.js';
import { unlockAudio, play, loop } from './sound.js';
import { t, LANG } from './i18n.js';
import { save, persist, isNew } from './state.js';
import { FISKAR } from './fiskar.js';
import {
  addCatch, newSpeciesBonus, collectLines, waiting, ZONES, zoneOpen, ZONE, speciesCount, lakeFish, dayNo, fmtKg,
  auroraNow, starsFor, CABIN, upgradeInfo, smaKvar, dagensGast, gastZon, nextCabin, nextBod, BOD, samlingarNya, claimSamling, HATS, PETS, vader, VADER, manadensFisk, manadNamn, varNu,
} from './game.js';
import { eventInit, eventCatch } from './handelse.js';
import { GC, gcLogin, gcScore, gcAchieve } from './gamecenter.js';
import { veckaMynt } from './game.js';
import { makeLake, fishName, fmtNum } from './lake.js';
import { makeMap } from './map.js';
import { makeMenus, fangstBild } from './menus.js';
import { guide } from './guide.js';
import { VERSION, STATS_APP, APP_STORE_ID } from './config.js';
import { startaAppuppdatering } from './appupdate.js';
import { happyMoment } from './rate.js';
import { startShop } from './shop.js';
import { startNotify, canAsk } from './notify.js';
import { sendDaily, sendHelg, V } from './vanner.js';
import { helgFangst, helgTick, helgKanStarta, helgBast } from './helg.js';
import { passFangst, passForra } from './pass.js';
import { MORE } from './more.js';
import { owns } from './kop.js';
import { iBestallning } from './bestallning.js';
import { foljeslagareTick } from './foljeslagare.js';
import { stat, newlyReached, presInit } from './prestationer.js';
import { questEvent } from './game.js';

startaAppuppdatering();   // tidigt: Capgo vill ha notifyAppReady inom 15 s
if (save.gammal) window.balans8 = null;   // den som spelade före balansrundan har ingen speltid att räkna från, så händelserna skulle bli fel

const canvas = document.getElementById('game');
const ctx = canvas.getContext('2d', { alpha: false });
let S = 4, dpr = 1, OX = 0;
const probe = document.createElement('div');
probe.style.cssText = 'position:fixed;left:0;top:0;width:0;height:0;visibility:hidden;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)';
document.body.appendChild(probe);
let lastSafe = '';
function safe() {
  const cs = getComputedStyle(probe);
  let top = parseFloat(cs.paddingTop) || 0, bot = parseFloat(cs.paddingBottom) || 0;
  // WKWebView ger ibland 0 de första bildrutorna: på en hög, smal iPhone i appen antas kameraön och hemstrecket
  const native = !!window.Capacitor?.isNativePlatform?.();
  if (native && !top && window.innerHeight / window.innerWidth > 1.9) { top = 50; bot = 30; }
  try { const q = new URLSearchParams(location.search); if (q.has('safe')) { top = 59; bot = 34; } } catch { /* ok */ }
  return [top, bot];
}
function resize() {
  dpr = window.devicePixelRatio || 1;
  const cw = Math.round(window.innerWidth * dpr), ch = Math.round(window.innerHeight * dpr);
  canvas.width = cw; canvas.height = ch;
  canvas.style.width = window.innerWidth + 'px'; canvas.style.height = window.innerHeight + 'px';
  S = Math.max(1, Math.floor(Math.min(cw / 206, ch / 380)));
  ui.S = S; ui.H = Math.ceil(ch / S);
  const fullW = Math.floor(cw / S);
  ui.W = Math.min(fullW, 264);
  OX = Math.floor((cw - ui.W * S) / 2);
  const [st, sb] = safe();
  lastSafe = st + '/' + sb;
  ui.safeT = Math.ceil(st * dpr / S); ui.safeB = Math.ceil(sb * dpr / S);
}
setInterval(() => { const [a, b] = safe(); if (a + '/' + b !== lastSafe) resize(); }, 500);

const st8 = (h) => { try { window.stats8?.h(h); } catch { /* ingen statistik */ } };
const G = {
  scene: null, menus: null, sceneName: null, moreIcons: {},
  st8,
  // statistikhändelser som bara ska räknas en gång per installation
  st8Once(h) { const f = (save.sent ||= {}); if (f[h]) return; f[h] = 1; persist(); st8(h); },
  goto(name, arg) {
    if (G.menus?.open && G.menus.open !== 'reward') G.menus.hide();
    if (G.sceneName && G.sceneName !== name) sceneWipe = 0.32;   // ränder som öppnar sig över den nya bilden
    G.sceneName = name;
    if (name === 'map') G.scene = makeMap(G, arg);
    else G.scene = lake;
    window.__fa.scene = name;
  },
  // en fisk är landad med pimpelspöt
  landed(f, g) {
    save.caught++;
    if (fightMax < 0.9) { stat('perfekt'); questEvent('perfekt', 1); }   // nålen nådde aldrig det röda
    fightRef = null; fightMax = 0;
    if (auroraNow()) stat('norrsken');
    const r = addCatch(f, g);
    eventCatch(f);
    if (helgFangst(f, g)) r.helgBast = true;   // helgtävlingen (s4): tävlingens tyngsta hittills
    if (passFangst(f) > 0) r.passSteg = true;   // Isfiskepasset (p6): ett nytt steg
    const bonus = r.ny ? newSpeciesBonus(f) : 0;
    if (bonus) save.coins += bonus;
    persist();
    guide.done('rulla');
    if (save.caught === 1) st8('forsta_vinst');
    if (save.caught === 5) G.st8Once('fem_fiskar');
    if (save.caught === 25) G.st8Once('tjugofem_fiskar');
    if (r.ny) { play('newfish', { delay: 0.2 }); const n = speciesCount(); if (n === 5 || n === 10 || n === 20) G.st8Once('arter_' + n); }
    if (r.dagens) sendDaily(dayNo(), g, f.i, starsFor(f, g));
    G.menus.show('catch', { f, g, ...r, bonus });
    G.checkUnlocks();
  },
  // efter fångstkortet: notisfrågan (efter andra fisken), betygsfrågan i ett glatt ögonblick, och fiska igen
  afterCatch(r, again) {
    if (save.caught >= 2 && canAsk()) { G.menus.show('notis'); return; }
    const stor = (r.ny && (r.f.rar >= 3 || r.stars === 3)) || (r.rekord && r.f.rar >= 3);
    if (stor) happyMoment('fisk', save.days.length);
    if (r.f && iBestallning(r.f)) lake.say?.(t('Inga vill ha {0} i dag! Lämna den i kiosken.', fishName(r.f)), 3.5);
    else if (r.passSteg) lake.say?.(t('Isfiskepasset: nytt steg! Tryck här för att hämta.'), 3.5, () => G.menus.show('pass'));
    // en gång: efter en stor fångst, när spelaren är som gladast, visas Startpaketet (om det gäller) eller Mynthinken
    // (startpaketet först, sedan ett köp för alltid, sist mynt)
    if (stor && save.sessions >= 2 && !save.offered.storfangst) {
      const k = !G.startVisat() ? 'polarnatt' : !owns('guldrulle') ? 'guldrulle' : 'mynthink';
      if (G.saljruta(k === 'polarnatt'
        ? { icon: 'polar', title: t('Vilken fångst!'), text: t('Startpaketet ger dig Järnborren, en extra sax och 500 mynt.'), go: () => G.menus.show('shop', 'polarnatt'), sell: 'polarnatt' }
        : k === 'guldrulle' ? { icon: 'iap_guldrulle', title: t('Vilken fångst!'), text: t('All fisk säljs för dubbelt i kiosken, för alltid'), go: () => G.menus.show('shop', 'guldrulle'), sell: 'guldrulle' }
        : { icon: 'coinbag', title: t('Vilken fångst!'), text: t('Mynthinken ger 2 000 mynt till bättre borr, bete och stugan.'), go: () => G.menus.show('shop', 'mynthink'), sell: 'mynthink' })) {
        save.offered.storfangst = 1; if (k === 'polarnatt') save.offered.starterAt = Date.now(); persist();
        G.st8Once('erbjudande_stor_fangst');
        return;                                          // ingen ny kamp bakom rutan
      }
    }
    if (again) lake.startFishing();
  },
  // spelet visar högst en säljruta per spelpass, och startpaketet alltid först → true om rutan visades
  saljruta(r) {
    if (save.offered.pass === save.sessions || (r.sell !== 'polarnatt' && !G.startVisat())) return false;
    save.offered.pass = save.sessions; persist(); G.menus.reward(r); return true;
  },
  startVisat: () => owns('polarnatt') || !!save.offered.starterAt,
  // saxarnas fångst
  collect() {
    const w = waiting(); if (!w.n) return;
    const list = collectLines();
    for (const x of list) eventCatch(x.f);
    stat('saxar');
    let bonus = 0; for (const x of list) if (x.ny) bonus += newSpeciesBonus(x.f);
    if (bonus) { save.coins += bonus; persist(); }
    play('collect'); setTimeout(() => play('flop'), 300);
    G.st8Once('forsta_saxfangst');
    // fiskarna hoppar först upp ur hålen och flyger till hinken, sedan kommer rutan
    const here = G.sceneName === 'lake' ? w.perLine.filter((l) => l.z === save.zone && l.n > 0) : [];
    const dur = here.length ? lake.flyFish?.(here, list) || 0 : 0;
    const visa = () => {
      G.menus.show('collect', list);
      if (list.some((x) => x.ny)) play('newfish', { delay: 0.4 });
      // Vedkaminen erbjuds när fångsten har stått still vid taket
      if (w.full && !owns('vedkamin') && !save.offered.vedkamin && save.sessions >= 2 && G.saljruta({ icon: 'wood', title: t('Isboxen blev full'), text: t('Med Vedkaminen får saxarna fånga dubbelt så mycket medan du är borta.'), go: () => G.menus.show('shop', 'vedkamin'), sell: 'vedkamin' })) { save.offered.vedkamin = 1; persist(); }
      G.checkUnlocks();
    };
    if (dur > 0) setTimeout(visa, dur * 1000 + 150); else visa();
  },
  // nya zoner som öppnats (arter eller borr) och Djupsjöns erbjudande
  checkUnlocks() {
    const op = (save.offered.zones ||= { z1: 1 });
    for (const z of ZONES) if (zoneOpen(z.id) && !op[z.id]) { op[z.id] = 1; persist(); play('zone', { delay: 0.8 }); G.menus.reward({ icon: 'map', title: t('Ny zon: {0}', t(z.name)), text: t('{0} nya arter väntar under isen.', FISKAR.filter((f) => f.zon === z.id).length), go: () => G.goto('map', z.id) }); G.st8Once('zon_oppen_' + z.id); happyMoment('zon', save.days.length); }
    const nN = speciesCount(lakeFish('n')), tot = lakeFish('n').length;
    // 1.1: samlingarna (en hel sjö, eller alla arter) ger en sak och mynt
    for (const sm of samlingarNya()) {
      const r = claimSamling(sm.id); if (!r) continue;
      const sak = r.hat ? t(HATS.find((h) => h.id === r.hat).name) : r.pet ? t(PETS.find((p) => p.id === r.pet).name) : '';
      play('zone', { delay: 0.6 });
      G.menus.reward({ icon: 'trophy', title: t('Samlingen klar: {0}', t(r.name)), text: t('+{0} mynt och {1}. Den finns i garderoben.', r.coins, sak), go: () => G.menus.show('garderob') });
      G.st8Once('samling_' + sm.id); happyMoment('samling', save.days.length);
    }
    // 1.1: Ishavsfjorden lockar när Djupsjön är nästan full, och fjordpaketet när Djupsjön är nådd
    const nD = speciesCount(lakeFish('d')), totD = lakeFish('d').length;
    if (nD >= Math.ceil(totD * 0.6) && !owns('fjordkort') && !zoneOpen('z7') && !save.offered.fjordkort && G.saljruta({ icon: 'iap_fjord', title: t('Ishavsfjorden lockar'), text: t('Sjökortet öppnar Ishavsfjorden direkt: 20 nya arter i havsisen.'), go: () => G.menus.show('shop', 'fjordkort'), sell: 'fjordkort' })) { save.offered.fjordkort = 1; persist(); }
    if (zoneOpen('z5') && !owns('fjordpaket') && !save.offered.fjordAt && save.sessions >= 3) { save.offered.fjordAt = Date.now(); persist(); G.st8Once('fjordpaket_visat'); }
    if (nN >= Math.ceil(tot * 0.75) && !owns('djupsjon') && !zoneOpen('z5') && !save.offered.djupsjon && G.saljruta({ icon: 'chart', title: t('Djupsjön lockar'), text: t('Norrsjöns journal är nästan full. Sjökortet öppnar Djupsjön direkt.'), go: () => G.menus.show('shop', 'djupsjon'), sell: 'djupsjon' })) { save.offered.djupsjon = 1; persist(); }
    // balansagentens händelser: öppna zoner, och när inget finns kvar att köpa
    window.balans8?.niva(ZONES.filter((z) => zoneOpen(z.id)).length);
    if (!upgradeInfo().length && !smaKvar() && !nextCabin() && !nextBod()) window.balans8?.ingetAttKopa();
  },
  onBought(k) {
    if (k === 'isfiskepass') G.menus.reward({ icon: 'iap_isfiskepass', title: t('Tack!'), text: t('Passets rad är öppen den här månaden. Hämta det du redan har nått.'), go: () => G.menus.show('pass') });
    if (k === 'polarnatt') G.menus.reward({ icon: 'polar', title: t('Tack!'), text: t('Järnborren, en extra sax och 500 mynt är dina.') });
    else if (k === 'vedkamin') G.menus.reward({ icon: 'wood', title: t('Tack!'), text: t('Kaminen värmer isboxen: saxarna fångar dubbelt så mycket medan du är borta.') });
    else if (k === 'djupsjon') G.menus.reward({ icon: 'chart', title: t('Tack!'), text: t('Djupsjön är öppen: 15 nya arter.'), go: () => G.goto('map', 'z5') });
    else if (k === 'mynthink') G.menus.reward({ icon: 'coinbag', title: t('Tack!'), text: t('2 000 mynt till stugan och kiosken.') });
    else if (k === 'fjordkort') G.menus.reward({ icon: 'iap_fjord', title: t('Tack!'), text: t('Ishavsfjorden är öppen: 20 nya arter.'), go: () => G.goto('map', 'z7') });
    else if (k === 'fjordpaket') G.menus.reward({ icon: 'iap_fjordpaket', title: t('Tack!'), text: t('Isbrytarborren, Sillbiten och 3 000 mynt är dina.') });
    else if (k === 'garderob') G.menus.reward({ icon: 'iap_garderob', title: t('Tack!'), text: t('Fyra mössor och Sälungen Pricken väntar i garderoben.'), go: () => G.menus.show('garderob') });
    else if (k === 'guldrulle') G.menus.reward({ icon: 'iap_guldrulle', title: t('Tack!'), text: t('Guldrullen är din: all fisk säljs nu för dubbelt i kiosken.') });
    if (k) G.checkUnlocks();
  },
  onBod() {
    G.st8Once('bod_' + save.bod);
    G.menus.hide();
    const d = G.sceneName === 'lake' ? lake.buildFx?.(save.bod - 1) || 0 : 0;
    if (d) { setTimeout(() => G.onBodKlar(), d * 1000); return; }
    G.onBodKlar();
  },
  onBodKlar() {
    G.menus.reward({ icon: 'boathouse', title: t('Sjöboden växer'), text: t('Nytt vid fjorden: {0}.', t(BOD[save.bod].name)) });
    happyMoment('stuga', save.days.length);
  },
  // Fjordpaketet: i kiosken från det att Djupsjön är nådd (ingen nedräkning, det ligger alltid kvar i butiken)
  fjordOfferActive: () => !owns('fjordpaket') && !!save.offered.fjordAt,
  onUpgrade(k) { if (k === 'drill') G.checkUnlocks(); if (k === 'line') G.st8Once('forsta_sax_kopt'); },
  onCabin() {
    G.st8Once('stuga_' + save.cabin);
    G.menus.hide();
    // stugan byggs på stranden först (lake.buildFx), sedan kommer rutan
    const d = G.sceneName === 'lake' ? lake.buildFx?.(save.cabin - 1) || 0 : 0;
    if (d) { setTimeout(() => G.onCabinKlar(), d * 1000); return; }
    G.onCabinKlar();
  },
  onCabinKlar() {
    G.menus.reward({ icon: 'home', title: t('Stugan växer'), text: t('Nytt i stugan: {0}.', t(CABIN[save.cabin].name)) });
    happyMoment('stuga', save.days.length);
  },
  // Startpaketet Polarnatt: tidigast i andra sessionen, i kiosken tills det är köpt (ingen nedräkning)
  starterActive: () => !owns('polarnatt') && !!save.offered.starterAt,
  checkStarter() {
    if (owns('polarnatt') || save.offered.starterAt || save.sessions < 2) return;
    if (!G.saljruta({ icon: 'polar', title: t('Startpaket Polarnatt'), text: t('Järnborr, en extra sax och 500 mynt'), go: () => G.menus.show('shop', 'polarnatt'), sell: 'polarnatt' })) return;
    save.offered.starterAt = Date.now(); persist();
    G.st8Once('startpaket_visat');
  },
  // mynt flyger från fingret (eller (x, y)) till myntrutan uppe till vänster, som räknar upp och studsar
  coinFx(x, y, n = 8) {
    const [tx, ty] = ui.lastTap || [ui.W >> 1, ui.H >> 1];
    x ??= tx; y ??= ty;
    coinFrom = coinShown ?? coinSeen; coinTo = save.coins; coinN = coinsFx.length + n; coinGot = 0;
    for (let i = 0; i < n; i++) coinsFx.push({ x: x + (Math.random() * 16 - 8), y: y + (Math.random() * 10 - 5), t: -i * 0.045, arc: 20 + Math.random() * 24 });
  },
  shareToday() {
    const td = save.today; if (!td || td.f < 0) return;
    const f = FISKAR[td.f];
    G.share(t('Dagens storfisk i Frostline Angler: {0} på {1}! Slå mig?', fishName(f), fmtKg(td.g)) + `\n${'🐟'.repeat(starsFor(f, td.g))}` + (V.kod ? '\n' + t('Min vänkod: {0}', V.kod) : ''));
    G.st8Once('dagens_delad');
  },
  // 1.2: fångstbilden (s6): bilden via navigator.share där telefonen tar emot filer, annars texten som förut
  async shareCatch(r) {
    const f = r.f, textS = t('{0} på {1} i Ice Fishing! Slå mig?', fishName(f), fmtKg(r.g)) + (V.kod ? '\n' + t('Min vänkod: {0}', V.kod) : '');
    G.st8Once('fangstbild_delad');
    try {
      const cv = fangstBild(r), blob = await new Promise((res) => cv.toBlob(res, 'image/png'));
      const file = blob && new File([blob], 'ice-fishing.png', { type: 'image/png' });
      window.__fa.bild = cv.toDataURL('image/png');
      if (file && navigator.canShare?.({ files: [file] })) { await navigator.share({ files: [file], text: `${textS} https://apps.apple.com/app/id${APP_STORE_ID}` }); return; }
    } catch (e) { if (e?.name === 'AbortError') return; }
    G.share(textS);
  },
  shareTrofe() {
    const list = FISKAR.filter((f) => save.journal[f.id]).sort((a, b) => save.journal[b.id].g - save.journal[a.id].g);
    const topp = list.slice(0, 3).map((f) => `🏆 ${fishName(f)} ${fmtKg(save.journal[f.id].g)}`).join('\n');
    G.share(t('Min trofévägg i Ice Fishing: {0} arter', list.length) + '\n' + topp + (V.kod ? '\n' + t('Min vänkod: {0}', V.kod) : ''));
    G.st8Once('trofe_delad');
  },
  shareInvite() { G.share(t('Isfiska med mig i Frostline Angler! Min vänkod: {0}', V.kod)); G.st8Once('van_inbjudan'); },
  async share(textS) {
    // alltid den riktiga App Store-länken (flerspel8.dela: Capacitor Share → navigator.share → kopiera), tornet 2026-12-15
    const url = `https://apps.apple.com/app/id${APP_STORE_ID}`;
    window.__fa.shared = `${textS} ${url}`;
    const r = window.flerspel8 ? await window.flerspel8.dela({ id: APP_STORE_ID, text: textS, titel: 'Frostline Angler' }) : 'avbruten';
    if (r === 'kopierad') G.flash = { s: t('Kopierat!'), life: 2 };
  },
  deepLink(o) {
    G.goto('lake');
    if (o === 'gava') G.menus.show('gift');
    else if (o === 'vanner') G.menus.show('friends');
    else if (o === 'rok') G.menus.show('kiosk');
    else if (o === 'norrsken') { if (zoneOpen('z4')) { save.zone = 'z4'; persist(); } }
    else if (o === 'saxar') G.collect();
  },
};
window.__fa = Object.assign(window.__fa || {}, { G, scene: null, save, ui, guide });
G.menus = makeMenus(G);
const lake = makeLake(G);
G.lake = lake;   // menyerna visar lappar på sjön (helgtävlingen)
resize();
window.addEventListener('resize', resize);
window.addEventListener('orientationchange', () => setTimeout(resize, 200));

// ---------- rita ----------
let last = performance.now(), ambT = 14, aurWas = null, presT = 2;
// flygande mynt (G.coinFx): coinSeen = saldot förra bildrutan, coinShown = det myntrutan visar medan mynten flyger
let sceneWipe = 0;
const coinsFx = []; let coinSeen = save.coins, coinShown = null, coinFrom = 0, coinTo = 0, coinPop = 0, coinN = 0, coinGot = 0;
function drawCoins(ctx, dt) {
  if (!coinsFx.length && coinShown == null) { coinSeen = save.coins; return; }
  const tx = 12, ty = ui.safeT + 8;
  let landed = 0;
  for (let i = coinsFx.length - 1; i >= 0; i--) {
    const c = coinsFx[i]; c.t += dt;
    if (c.t < 0) continue;
    const k = Math.min(1, c.t / 0.55), e = k * k * (3 - 2 * k);
    const x = c.x + (tx - c.x) * e, y = c.y + (ty - c.y) * e - Math.sin(k * Math.PI) * c.arc;
    icon(ctx, 's_coin', Math.round(x) - 4, Math.round(y) - 4);
    if (k >= 1) { coinsFx.splice(i, 1); landed++; coinPop = 0.25; }
  }
  coinGot += landed;
  const left = coinsFx.length;
  coinShown = left ? Math.round(coinFrom + (coinTo - coinFrom) * coinGot / Math.max(1, coinN)) : coinTo;
  coinPop = Math.max(0, coinPop - dt);
  // myntrutan ovanpå mörkret medan mynten flyger
  const bob = coinPop > 0 ? -Math.round(Math.sin(coinPop / 0.25 * Math.PI) * 2) : 0;
  nine(ctx, 'panel_dark', 4, ui.safeT + 4 + bob, 70, 20);
  icon(ctx, 'coin', 6, ui.safeT + 6 + bob);
  text(ctx, fmtNum(coinShown), 24, ui.safeT + 11 + bob, { color: C.sun2 });
  if (!left && coinPop <= 0) { coinShown = null; }
  coinSeen = save.coins;
}
// högsta spänningen i pågående kamp (lake.js visar sin kamp i window.__fa.F) → «utan att nålen når det röda»
let fightRef = null, fightMax = 0;
presInit();
function frame(now) {
  const dt = Math.min(0.1, (now - last) / 1000); last = now;
  window.balans8?.tick(dt);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = '#1c1a30'; ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.setTransform(S, 0, 0, S, OX, 0);
  ctx.imageSmoothingEnabled = false;
  ctx.save(); ctx.beginPath(); ctx.rect(0, 0, ui.W, ui.H); ctx.clip();
  ui.ctx = ctx; ui.begin(); ui.markScrolls();
  // kampen känns: bilden skakar en pixel när nålen är nära det röda
  const Fs = window.__fa?.F, shk = Fs?.ph === 'fight' && Fs.T > 0.8 && !G.menus.open ? (Math.floor(now / 45) % 2 ? 1 : -1) : 0;
  if (shk) ctx.translate(shk, 0);
  G.scene?.draw(ctx, dt);
  if (shk) ctx.translate(-shk, 0);
  const Fk = window.__fa?.F; if (Fk?.ph === 'fight') { if (Fk !== fightRef) { fightRef = Fk; fightMax = 0; } fightMax = Math.max(fightMax, Fk.T); }
  if (sceneWipe > 0) {   // sjön ⇄ sjökortet: 8 px höga ränder i nattblått som krymper till ingenting
    const k = sceneWipe / 0.32, hh = Math.ceil(8 * k * k);
    ctx.fillStyle = '#1c1a30'; for (let y = 0; y < ui.H; y += 8) ctx.fillRect(0, y + ((8 - hh) >> 1), ui.W, hh);
    sceneWipe -= dt;
  }
  G.menus.draw(ctx, dt);
  drawCoins(ctx, dt);
  if (G.flash) {
    G.flash.life -= dt;
    if (G.flash.life <= 0) G.flash = null;
    else { const w0 = tw(G.flash.s) + 16; nine(ctx, 'panel_dark', (ui.W - w0) >> 1, ui.H - ui.safeB - 26, w0, 17); text(ctx, G.flash.s, ui.W >> 1, ui.H - ui.safeB - 21, { align: 'center', color: C.cream }); }
  }
  ctx.restore();
  // isen knarrar då och då, och norrskenet hörs när det tänds
  ambT -= dt; if (ambT <= 0) { ambT = 18 + Math.random() * 25; play('creak'); }
  const aur = auroraNow();
  if (aurWas === false && aur) { play('aurora'); lake.say?.(t('Norrskenet tänds! Nu nappar de sällsynta arterna.'), 4); G.st8Once('norrsken_sett'); }
  aurWas = aur;
  // nya prestationer: en gång i sekunden, när ingen ruta är öppen och man inte fiskar
  presT -= dt;
  if (presT <= 0) {
    presT = 1;
    if (G.sceneName === 'lake' && !G.menus.open && !lake.fishing) {
      const nya = newlyReached();
      // dagens väder: en lapp första gången man står på sjön varje dag (efter guiden)
      // följeslagaren hjälper till (s7): katten kommer med en fisk, sälungen hittar mynt
      const hj = !nya.length && save.tut?.kiosk ? foljeslagareTick(1, lake.fishing) : null;
      if (hj?.typ === 'katt') { lake.hopPet?.(); play('flop'); lake.say?.(hj.ny ? t('Morris kom med en ny art: {0}!', fishName(hj.f)) : t('Morris kom med {0} från isen!', fishName(hj.f)), 3.5, () => G.menus.show('kiosk')); }
      else if (hj?.typ === 'sal') { lake.hopPet?.(); play('coins'); G.coinFx?.(); lake.say?.(t('Pricken hittade {0} mynt på isen!', hj.n), 3.5); }
      // helgtävlingen (s4): resultatet när tiden är slut, och en ruta första gången på sjön varje helgdag
      const hr = !nya.length ? helgTick() : null;
      if (hr) {
        play('coins'); G.st8('helg_klar');
        if (hr.g > 0) { sendHelg(hr.nr, hr.g, hr.h); gcRapport(); }
        G.menus.reward({ icon: 'trophy', title: hr.rekord ? t('Helgens tyngsta fisk!') : t('Tiden är slut!'),
          text: (hr.g > 0 ? t('Din tyngsta fisk: {0}, {1}.', fishName(FISKAR[hr.h]), fmtKg(hr.g)) + ' ' : t('Ingen fisk den här gången.') + ' ') + t('+{0} mynt', hr.pris), go: () => G.menus.show('helg') });
      }
      else if (!nya.length && save.tut?.kiosk && helgKanStarta() && save.helgSagt !== dayNo()) { save.helgSagt = dayNo(); persist(); G.st8('helg_visad'); G.menus.reward({ icon: 'trophy', title: t('Helgtävlingen'), text: t('Tre minuter på isen. Den tyngsta fisken räknas mot dina vänner.'), go: () => G.menus.show('helg') }); }
      // vårisen (s8): en ruta första gången på sjön varje vår
      else if (!nya.length && save.tut?.kiosk && varNu() && save.varSagt !== new Date().getFullYear()) { save.varSagt = new Date().getFullYear(); persist(); G.st8('var_visad'); G.menus.reward({ fish: FISKAR.find((f) => f.natt === 'v'), title: t('Våren är här!'), text: t('Isen smälter vid stranden. Fyra vårarter nappar till och med april.'), go: () => G.menus.show('journal', 'z1') }); }
      // Isfiskepasset: det som inte hann hämtas förra månaden är utdelat, och spelaren får veta det en gång
      const fp = !nya.length && !G.menus.open ? passForra() : null;
      if (fp) { play('coins'); G.coinFx?.(); G.menus.reward({ icon: 'iap_isfiskepass', title: t('Förra månadens pass'), text: (fp.saker.length ? '' : t('Steg du hade nått men inte hämtat är nu dina:') + ' ') + [...(fp.mynt ? [t('+{0} mynt', fmtNum(fp.mynt))] : []), ...fp.saker.map((s) => t({ hat_pass: 'Passmössan', sagenbete: 'Sägenbetet', pet_fox: 'Polarräven Frost' }[s]))].join(', ') }); }
      // månadens sägenfisk (s5): en ruta första gången man står på sjön varje månad
      const mf = !nya.length && !fp && save.tut?.kiosk ? manadensFisk() : null, mk = mf && new Date().getFullYear() + '-' + mf.man;
      if (mf && save.manSagt !== mk) { save.manSagt = mk; persist(); G.st8('manadens_fisk_visad'); G.menus.reward({ fish: mf, title: t('Månadens sägenfisk'), text: t('{0} har synts i {1}. Den nappar bara i {2}.', fishName(mf), t(ZONE[mf.zon].name), manadNamn(mf.man)), go: () => G.goto('map', mf.zon) }); }
      else if (!nya.length && !fp && save.tut?.kiosk && save.vaderSagt !== dayNo()) { save.vaderSagt = dayNo(); persist(); const v = vader(), ga = dagensGast(); lake.say?.(t('Väder i dag: {0}', t(VADER[v].namn)) + '. ' + (ga && !save.journal[ga.id] ? t('Dagens gäst: {0} i {1}.', fishName(ga), t(ZONE[gastZon()].name)) : t(VADER[v].text)), ga ? 6.5 : 4.5, ga ? () => G.goto('map', gastZon()) : null); }
      if (nya.length) { play('coins'); lake.say?.(nya.length > 1 ? t('{0} nya prestationer! Tryck här för att hämta mynten.', nya.length) : t('Ny prestation! Tryck här för att hämta mynten.'), 5, () => G.menus.show('pres')); }
    }
  }
  requestAnimationFrame(frame);
}

// ---------- inmatning ----------
const pts = new Map();
const toUi = (e) => [Math.floor((e.clientX * dpr - OX) / S), Math.floor(e.clientY * dpr / S)];
canvas.addEventListener('pointerdown', (e) => {
  unlockAudio(); loop('amb', 1);
  canvas.setPointerCapture?.(e.pointerId);
  const [x, y] = toUi(e);
  const p = { x, y, sx: x, sy: y };
  pts.set(e.pointerId, p);
  if (pts.size > 1) return;
  // under fisket: hela isen och vattnet är RULLA IN (håll), utom pausknappen
  if (G.sceneName === 'lake' && lake.fishing && !G.menus.open) { const r = ui.find(x, y); if (!r || !r.opt.keep) { lake.pointerDown(x, y); p.hold = true; return; } }
  const r = ui.pointerDown(x, y);
  p.ui = !!r;
  p.scroll = ui.scrollAt(x, y);
  if (p.scroll) p.sy0 = p.scroll.y;
  if (!r && !G.menus.open) G.scene?.pointerDown?.(x, y);
});
canvas.addEventListener('pointermove', (e) => {
  const p = pts.get(e.pointerId); if (!p) return;
  const [x, y] = toUi(e); p.x = x; p.y = y;
  if (p.scroll) { if (Math.abs(y - p.sy) > 3) p.scrolled = true; if (p.scrolled) p.scroll.y = Math.max(0, Math.min(p.scroll.max, p.sy0 - (y - p.sy))); return; }
  if (!p.ui && !G.menus.open) G.scene?.pointerMove?.(x, y);
});
function up(e) {
  const p = pts.get(e.pointerId); if (!p) return;
  pts.delete(e.pointerId);
  const [x, y] = toUi(e);
  if (p.hold) { lake.pointerUp(); return; }
  const moved = Math.abs(x - p.sx) + Math.abs(y - p.sy) > 6;
  if (p.scroll && p.scrolled) { ui.pointerDown(-1, -1); return; }
  if (p.ui) { if (!moved) ui.tap(p.sx, p.sy); ui.pointerDown(-1, -1); return; }
  if (!G.menus.open) G.scene?.pointerUp?.(x, y);
  ui.pointerDown(-1, -1);
}
canvas.addEventListener('pointerup', up);
canvas.addEventListener('pointercancel', (e) => { pts.delete(e.pointerId); ui.pointerDown(-1, -1); lake.pointerUp(); });
canvas.addEventListener('wheel', (e) => { e.preventDefault(); const [x, y] = toUi(e); const s = ui.scrollAt(x, y); if (s) s.y = Math.max(0, Math.min(s.max, s.y + e.deltaY * 0.3)); }, { passive: false });
window.addEventListener('keydown', (e) => {
  if (e.key === ' ' && G.sceneName === 'lake' && !G.menus.open) { e.preventDefault(); if (lake.fishing) lake.key(true); else lake.startFishing(); return; }
  if (e.key === 'Escape') { if (G.menus.open) G.menus.hide(); else if (lake.fishing) G.menus.show('pause'); else if (G.sceneName !== 'lake') G.goto('lake'); }
});
window.addEventListener('keyup', (e) => { if (e.key === ' ') lake.key(false); });

// ---------- appen kommer fram / går undan ----------
function sessionTick() {
  const now = Date.now();
  if (!save.lastSeen || now - save.lastSeen > 30 * 60000) { save.sessions = (save.sessions | 0) + 1; if (save.sessions === 3) G.st8Once('session_3'); }
  save.lastSeen = now; persist();
  const w = waiting(now);
  if (w.n) lake.say?.(w.n === 1 ? t('En fisk väntar på saxarna!') : t('{0} fiskar väntar på saxarna!', w.n), 3.5);
}
document.addEventListener('visibilitychange', () => { if (document.hidden) { save.lastSeen = Date.now(); persist(); if (G.sceneName === 'lake' && lake.fishing && !G.menus.open) G.menus.show('pause'); } else sessionTick(); });
window.addEventListener('pagehide', () => { save.lastSeen = Date.now(); persist(); });
// speldagar (betygsfrågan kräver några)
{ const d = new Date(), k = `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; if (!save.days.includes(k)) { save.days.push(k); if (save.days.length > 90) save.days.shift(); persist(); } }
if (!save.firstAt) { save.firstAt = Date.now(); persist(); }
eventInit();   // 1.1: «Fjorden öppnar» – sju dagar från första starten med 1.1
// 1.1: Game Center – tyst inloggning, spelet väntar aldrig; topplistorna skickas när värdena har ändrats
gcLogin();
const gcSent = {};
function gcRapport() {
  const big = Object.values(save.journal).reduce((a, j) => Math.max(a, j.g | 0), 0);
  for (const [b, v] of [[GC.lb.storsta, big], [GC.lb.arter, speciesCount()], [GC.lb.vecka, veckaMynt()], [GC.lb.helg, helgBast()?.g | 0]]) if (v > 0 && gcSent[b] !== v) { gcSent[b] = v; gcScore(b, v); }
}
G.gcRapport = gcRapport;
// prestationerna (js/prestationer.js, E5) anropar window.gameCenter med id utan prefix
window.gameCenter = {
  achieve: (id, procent = 100) => gcAchieve('frostline.' + id, procent),
  sync: (lista) => { for (const [id, procent] of lista || []) if (procent > 0) gcAchieve('frostline.' + id, procent); },
};
setInterval(gcRapport, 20000);

// ---------- start ----------
try { window.stats8?.start(STATS_APP, { version: VERSION, befintlig: false }); } catch { /* ingen statistik */ }
startNotify(G);
startShop((k) => { if (k) G.onBought(k); });
for (const m of MORE) { const im = new Image(); im.onload = () => { G.moreIcons[m.id] = im; }; im.src = `img/more/${m.id}.jpg`; }

loadAssets().then(() => {
  // första starten går rakt ut på isen med guiden (ingen meny, ingen fråga)
  G.goto('lake');
  sessionTick();
  requestAnimationFrame((n) => { last = n; frame(n); });
  window.__fa.ready = true;
});
