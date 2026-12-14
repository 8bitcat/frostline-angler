// Rundtur: alla rutor och sjökortet i ett mitt-i-spelet-läge → shots/tur-<namn>.png. Hittar konsolfel och visar layouten.
//   node tools/tur.mjs [--en | --lang de] [--only namn] [--size iphone|mini|ipad|iap]
//   node tools/tur.mjs --butik [--en]   App Store-bilderna ur riktigt spel (APPLE-FEL 2.3.3) →
//     app/store/skarmbilder/<sv|en>/iphone69-N.png (1320×2868), iphone65-N.png (1242×2688), ipad-N.png (2064×2752)
import { chromium } from 'playwright';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const arg = (n) => (process.argv.includes('--' + n) ? process.argv[process.argv.indexOf('--' + n) + 1] : null);
const lang = arg('lang') || (process.argv.includes('--en') ? 'en' : 'sv'), only = arg('only');
const SIZES = { iap: { width: 414, height: 736, s: 3 }, iphone: { width: 402, height: 874, s: 2 }, mini: { width: 375, height: 667, s: 2 }, ipad: { width: 1032, height: 1376, s: 1 } };
const BUTIK = process.argv.includes('--butik');
SIZES.iphone69 = { width: 440, height: 956, s: 3 }; SIZES.iphone65 = { width: 414, height: 896, s: 3 }; SIZES.ipadb = { width: 1032, height: 1376, s: 2 };
const fel = [];
const srv = await startServer(8985);
const b = await chromium.launch();
for (const size of BUTIK ? ['iphone69', 'iphone65', 'ipadb'] : [arg('size') || 'iphone']) await korning(size);
async function korning(size) {
const SZ = SIZES[size], safe = BUTIK && size !== 'ipadb' ? '&safe' : '';
const p = await b.newPage({ viewport: { width: SZ.width, height: SZ.height }, deviceScaleFactor: SZ.s, isMobile: true, hasTouch: true });
p.on('pageerror', (e) => fel.push('pageerror: ' + e.message + '\n' + (e.stack || '').split('\n').slice(1, 4).join('\n')));
p.on('console', (m) => { if (m.type() === 'error' && !/404/.test(m.text())) fel.push(m.text()); });
await p.route('**/stats.8bitcat.io/**', (r) => r.fulfill({ status: 204 }));
await p.goto(`http://localhost:8985/index.html?utannat&lang=${lang}${safe}`);
await p.waitForFunction(() => window.__fa?.lake, null, { timeout: 15000 });
// mitt i spelet: 22 arter, mynt, hink, saxar, stuga steg 3
await p.evaluate(async () => {
  const { save, persist } = await import('/js/state.js');
  const { FISKAR } = await import('/js/fiskar.js');
  FISKAR.filter((f) => f.zon === 'z1' || f.zon === 'z2' || (f.zon === 'z3' && f.i % 2)).forEach((f, i) => { save.journal[f.id] = { n: 1 + (i % 5), g: Math.round(f.kmax * 700), s: 1 + (i % 3) }; });
  save.coins = 1840; save.caught = 64; save.cabin = 3; save.drill = 1; save.baitMax = 3; save.bait = 2; save.lines = 3;
  save.bucket = [[0, 420], [3, 380], [9, 1800], [15, 2600], [1, 120]];
  save.holes = { z1: [{ t: Date.now() - 3600e3 }, { t: Date.now() - 1800e3 }, 1, 0, 0] };
  save.tut = { fiska: 1, rulla: 1, sax: 1, journal: 1, kiosk: 1, klar: 1 };
  save.days = ['a', 'b', 'c', 'd']; save.sessions = 5;
  persist();
  window.__fa.guide.skip?.();
});
await p.waitForTimeout(600);
const F = (id) => `(await import('/js/fiskar.js')).FISK['${id}']`;
const TUR = [
  ['sjon', ''],
  ['fangst', `const f=${F('gadda')}; __fa.G.menus.show('catch',{f,g:4210,ny:true,stars:3,bonus:30})`],
  ['saxar', `const m=await import('/js/fiskar.js'); __fa.G.menus.show('collect',[{f:m.FISK.abborre},{f:m.FISK.abborre},{f:m.FISK.mort,ny:true},{f:m.FISK.gadda}])`],
  ['journal', `__fa.G.menus.show('journal','z1')`],
  ['kiosk', `__fa.G.menus.show('kiosk')`],
  ['stugan', `__fa.G.menus.show('cabin')`],
  ['uppdrag', `__fa.G.menus.show('quests')`],
  ['butik', `__fa.G.menus.show('shop')`],
  ['gava', `__fa.G.menus.show('gift')`],
  ['installningar', `__fa.G.menus.show('settings')`],
  ['vanner', `__fa.G.menus.show('friends')`],
  ['flerspel', `__fa.G.menus.show('more')`],
  ['notis', `__fa.G.menus.show('notis')`],
  ['paus', `__fa.G.menus.show('pause')`],
  ['karta', `__fa.G.goto('map','z3')`],
  ['natt', `__fa.sky='night'; __fa.night=true; __fa.aurora=true`],
];
const BUTIKSBILDER = [
  ['kamp', `__fa.sky='day'; __fa.night=false; __fa.aurora=false; const m=await import('/js/fiskar.js'); __fa.lake.startFishing(); await new Promise(r=>setTimeout(r,60)); const F=__fa.F; Object.assign(F,{ph:'fight',t0:performance.now()/1000,f:m.FISK.gadda,g:5200,T:0.52,P:0.62,tut:true,fx:120,fy:300,dir:1}); __fa.holding.on=true; window.__fa.__stopp=setInterval(()=>{const G=__fa.F; if(G&&G.ph==='fight'){G.T=0.5+Math.sin(Date.now()/300)*0.04; G.P=0.62;}},16)`],
  ['fangst', `clearInterval(window.__fa.__stopp); __fa.holding.on=false; __fa.lake.cancelFishing?.(); __fa.sky='night'; __fa.night=true; __fa.aurora=true; const f=${F('silvergadda')}; __fa.G.menus.show('catch',{f,g:14600,ny:true,stars:3,bonus:150})`],
  ['natt', `__fa.sky='night'; __fa.night=true; __fa.aurora=true`],
  ['journal', `__fa.sky='day'; __fa.night=false; __fa.aurora=false; __fa.G.menus.show('journal','z1')`],
  ['stugan', `__fa.G.menus.show('cabin')`],
  ['karta', `__fa.G.goto('map','z3')`],
];
const lista = BUTIK ? BUTIKSBILDER : TUR;
for (const [namn, js] of lista) {
  if (only && namn !== only) continue;
  await p.evaluate(async (src) => { window.__fa.G.menus.hide(); if (window.__fa.scene?.name !== 'lake') window.__fa.G.goto('lake'); await new Function('return (async()=>{' + src + '})()')(); }, js);
  await p.waitForTimeout(900);
  if (BUTIK) {
    const dir = path.join(ROOT, 'app/store/skarmbilder', lang); fs.mkdirSync(dir, { recursive: true });
    const n = lista.findIndex((x) => x[0] === namn) + 1, pre = size === 'ipadb' ? 'ipad' : size;
    await p.screenshot({ path: path.join(dir, `${pre}-${n}.png`) });
  } else await p.screenshot({ path: path.join(ROOT, `shots/tur-${namn}.png`) });
}
await p.close();
}
console.log(fel.length ? fel.join('\n') : 'inga fel');
await b.close(); srv.close?.();
process.exit(fel.length ? 1 : 0);
