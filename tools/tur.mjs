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
const PORT = +(process.env.PORT || 8985);
const srv = await startServer(PORT);
const b = await chromium.launch();
for (const size of BUTIK ? ['iphone69', 'iphone65', 'ipadb'] : [arg('size') || 'iphone']) await korning(size);
async function korning(size) {
const SZ = SIZES[size], safe = BUTIK && size !== 'ipadb' ? '&safe' : '';
const p = await b.newPage({ viewport: { width: SZ.width, height: SZ.height }, deviceScaleFactor: SZ.s, isMobile: true, hasTouch: true });
p.on('pageerror', (e) => fel.push('pageerror: ' + e.message + '\n' + (e.stack || '').split('\n').slice(1, 4).join('\n')));
p.on('console', (m) => { if (m.type() === 'error' && !/404/.test(m.text())) fel.push(m.text()); });
await p.route('**/stats.8bitcat.io/**', (r) => r.fulfill({ status: 204 }));
await p.goto(`http://localhost:${PORT}/index.html?utannat&lang=${lang}${safe}`, { timeout: 300000 });
await p.waitForFunction(() => window.__fa?.lake, null, { timeout: 300000 });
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
// Product Page Optimization (bonus 13): två varianter mot originalet (BUTIKSBILDER) → app/store/ppo-<variant>/<språk>/
//   node tools/tur.mjs --butik --ppo fjord|natt [--en]   (app/tools/asc-ppo.mjs laddar upp dem)
// fjord: den nya världen först (fjorden, norrskenet över fjorden, sjökortet, sjöboden, garderoben, kampen)
// natt:  norrskenet och den stora fångsten först, sedan kampen i natten, journalen, stugan och kartan
const FJORD = `const m=await import('/js/fiskar.js'); const {save,persist}=await import('/js/state.js'); m.FISKAR.filter((f)=>f.zon!=='z9').forEach((f,i)=>{ save.journal[f.id] ||= { n: 1+(i%4), g: Math.round(f.kmax*700), s: 1+(i%3) }; }); save.drill=4; save.zone='z7'; save.bod=2; save.pet='cat'; save.hat='fur'; save.hatsKopt.fur=1; persist(); (await import('/js/prestationer.js')).newlyReached(); __fa.lake.say?.('',0);`;
const SJON = `const m=await import('/js/fiskar.js'); const {save,persist}=await import('/js/state.js'); m.FISKAR.filter((f)=>f.zon==='z4' && f.i%3).forEach((f,i)=>{ save.journal[f.id] ||= { n: 1+(i%3), g: Math.round(f.kmax*600), s: 1+(i%3) }; }); save.drill=2; save.zone='z4'; save.pet=null; save.hat='red'; persist(); (await import('/js/prestationer.js')).newlyReached(); __fa.lake.say?.('',0);`;
const KAMP = (fisk, g, natt) => `__fa.sky='${natt ? 'night' : 'day'}'; __fa.night=${natt}; __fa.aurora=${natt}; const m=await import('/js/fiskar.js'); __fa.lake.startFishing(); await new Promise(r=>setTimeout(r,60)); const F=__fa.F; Object.assign(F,{ph:'fight',t0:performance.now()/1000,f:m.FISK.${fisk},g:${g},T:0.52,P:0.62,tut:true,fx:120,fy:300,dir:1}); __fa.holding.on=true; window.__fa.__stopp=setInterval(()=>{const G=__fa.F; if(G&&G.ph==='fight'){G.T=0.5+Math.sin(Date.now()/300)*0.04; G.P=0.62;}},16)`;
const STOPP = `clearInterval(window.__fa.__stopp); __fa.holding.on=false; __fa.lake.cancelFishing?.();`;
const DAG = `__fa.sky='day'; __fa.night=false; __fa.aurora=false;`, NATT = `__fa.sky='night'; __fa.night=true; __fa.aurora=true;`;
const PPO = {
  fjord: [
    ['fjord', `${FJORD} ${DAG}`],
    ['fjordnatt', `${NATT}`],
    ['fjordkarta', `${DAG} __fa.G.goto('map','z7')`],
    ['bod', `__fa.G.menus.show('bod')`],
    ['garderob', `__fa.G.menus.show('garderob')`],
    ['fjordkamp', `${KAMP('torsk', 8400, false)}`],
  ],
  natt: [
    ['natt', `${STOPP} ${SJON} ${NATT}`],
    ['fangst', `${NATT} const f=${F('silvergadda')}; __fa.G.menus.show('catch',{f,g:14600,ny:true,stars:3,bonus:150})`],
    ['nattkamp', `${KAMP('norrskensroding', 4300, true)}`],
    ['journal', `${STOPP} ${DAG} __fa.G.menus.show('journal','z4')`],
    ['stugan', `__fa.G.menus.show('cabin')`],
    ['karta', `__fa.G.goto('map','z4')`],
  ],
};
const ppo = arg('ppo');
if (ppo && !PPO[ppo]) throw new Error(`okänd variant ${ppo}: ${Object.keys(PPO).join(' | ')}`);
const lista = BUTIK ? (ppo ? PPO[ppo] : BUTIKSBILDER) : TUR;
for (const [namn, js] of lista) {
  if (only && namn !== only) continue;
  await p.evaluate(async (src) => { window.__fa.G.menus.hide(); if (window.__fa.scene?.name !== 'lake') window.__fa.G.goto('lake'); await new Function('return (async()=>{' + src + '})()')(); }, js);
  await p.waitForTimeout(900);
  if (BUTIK) {
    const dir = path.join(ROOT, 'app/store', ppo ? `ppo-${ppo}` : 'skarmbilder', lang); fs.mkdirSync(dir, { recursive: true });
    const n = lista.findIndex((x) => x[0] === namn) + 1, pre = size === 'ipadb' ? 'ipad' : size;
    await p.screenshot({ path: path.join(dir, `${pre}-${n}.png`) });
  } else await p.screenshot({ path: path.join(ROOT, `shots/tur-${namn}.png`) });
}
await p.close();
}
console.log(fel.length ? fel.join('\n') : 'inga fel');
await Promise.race([b.close(), new Promise((r) => setTimeout(r, 1500))]); srv.close?.();   // stängningen kan hänga i en minut; process.exit avslutar webbläsaren
process.exit(fel.length ? 1 : 0);
