// Före- och efterbilder till omritningen: alla skärmar och scener i 390×844 @3 → tools/out/omritning/<scen>-<fore|efter>.png
//   node tools/omritning.mjs fore|efter [scen,scen…]      sex sidor parallellt, slumpen är låst så att bilderna går att jämföra
import { chromium } from 'playwright';
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const kind = process.argv[2] || 'efter', only = process.argv[3]?.split(',');
const DAG = `__fa.sky='day'; __fa.night=false; __fa.aurora=false;`, NATT = `__fa.sky='night'; __fa.night=true; __fa.aurora=true;`, KVALL = `__fa.sky='eve'; __fa.night=false; __fa.aurora=false;`;
const Z = (z) => `save.zone='${z}';`, M = (n, a = '') => `${DAG} __fa.G.menus.show('${n}'${a ? ',' + a : ''});`;
const KAMP = (id, g) => `__fa.lake.startFishing(); await new Promise(r=>setTimeout(r,60)); Object.assign(__fa.F,{ph:'fight',f:FISK.${id},g:${g},T:0.52,P:0.62,tut:false,fx:110,fy:300,dir:1}); __fa.holding.on=true; __fa.__s=setInterval(()=>{const G=__fa.F; if(G&&G.ph==='fight'){G.T=0.55;G.P=0.5;G.fx=110;}},16);`;
const S = {
  'sjo-dag': DAG + Z('z1'), 'sjo-kvall': KVALL + Z('z2'), 'sjo-natt': NATT + Z('z4'),
  'vass': DAG + Z('z2'), 'djup': DAG + Z('z3'), 'norrskensviken': DAG + Z('z4'), 'djupsjon': DAG + Z('z5'), 'djupsjon-2': DAG + Z('z6'),
  'fjord-dag': DAG + Z('z7'), 'fjord-natt': NATT + Z('z8'), 'fjord-djup': DAG + Z('z9'),
  'stuga-0': DAG + Z('z1') + 'save.cabin=0;', 'stuga-1': DAG + Z('z1') + 'save.cabin=1;', 'stuga-2': NATT + Z('z1') + 'save.cabin=2;', 'stuga-4': DAG + Z('z1') + 'save.cabin=4;', 'stuga-4-natt': NATT + Z('z1') + 'save.cabin=4;',
  'bod-1': DAG + Z('z7') + 'save.bod=0;', 'bod-3': NATT + Z('z7') + 'save.bod=3;',
  'snoyra': `${DAG}${Z('z1')}__fa.vader='snoyra';`, 'dimma': `${DAG}${Z('z1')}__fa.vader='dimma';`, 'var': `${DAG}${Z('z1')}__fa.var=true;`,
  'kamp-gadda': DAG + Z('z2') + KAMP('gadda', 5200), 'kamp-torsk': DAG + Z('z7') + KAMP('torsk', 8400), 'kamp-natt': NATT + Z('z4') + KAMP('norrskensroding', 4300),
  'karta': `${DAG} __fa.G.goto('map','z3');`, 'karta-fjord': `${DAG} __fa.G.goto('map','z7');`,
  'fangst': M('catch', '{f:FISK.gadda,g:4210,ny:true,stars:3,bonus:30}'), 'fangst-natt': `${NATT} __fa.G.menus.show('catch',{f:FISK.silvergadda,g:14600,ny:true,stars:3,bonus:150});`,
  'saxar': M('collect', '[{f:FISK.abborre},{f:FISK.abborre},{f:FISK.mort,ny:true},{f:FISK.gadda}]'),
  'journal-1': M('journal', "'z1'"), 'journal-3': M('journal', "'z3'"), 'journal-5': M('journal', "'z5'"), 'journal-7': M('journal', "'z7'"),
  'kiosk': M('kiosk'), 'stugan': M('cabin'), 'sjoboden': M('bod'), 'uppdrag': M('quests'), 'butik': M('shop'), 'gava': M('gift'), 'installningar': M('settings'), 'vanner': M('friends'),
  'fler-spel': M('more'), 'notis': M('notis'), 'paus': M('pause'), 'garderob': M('garderob'), 'pass': M('pass'), 'prestationer': M('pres'), 'trofevagg': M('trofe'), 'helg': M('helg'), 'handelse': M('handelse'), 'sprak': M('lang'),
  'hatt-katt': DAG + Z('z1') + "save.hat='fur';save.pet='cat';", 'hatt-hund': DAG + Z('z1') + "save.hat='gold';save.pet='dog';", 'hatt-rav': DAG + Z('z1') + "save.hat='blue';save.pet='fox';", 'hatt-sal': DAG + Z('z7') + "save.hat='deep';save.pet='seal';",
  'beloning': DAG + `__fa.G.menus.reward({icon:'home',title:'Stugan växer',text:'Nytt i stugan: Kamin.'});`,
};
const names = Object.keys(S).filter((n) => !only || only.some((o) => n === o || n.startsWith(o + '-')));
const srv = await startServer(8986), b = await chromium.launch({ args: ['--use-angle=d3d11'] }), fel = [];
async function arbetare(q) {
  // en sida per arbetare: läget nollställs mellan scenerna i stället för att sidan laddas om (laddningen är det långsamma)
  let n = 'start', himmel = '';
  const c = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, bypassCSP: true }), p = await c.newPage();
  p.on('pageerror', (e) => fel.push(n + ': ' + e.message));
  p.on('console', (m) => { if (m.type() === 'error' && !/404|ERR_|CORS/.test(m.text())) fel.push(n + ': ' + m.text()); });
  await p.route((u) => !/localhost/.test(u.host), (r) => r.fulfill({ status: 204 }));
  await p.addInitScript(() => { window.__fro = () => { let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; }; window.__fro(); });
  await p.goto('http://localhost:8986/index.html?utannat&lang=sv&safe'); await p.waitForFunction(() => window.__fa?.ready, null, { timeout: 60000 });
  while ((n = q.shift())) {
    try {
      const h = await p.evaluate(async (src) => {
        const { save, persist } = await import('/js/state.js'), { FISKAR, FISK } = await import('/js/fiskar.js');
        clearInterval(__fa.__s); __fa.holding.on = false; __fa.lake.cancelFishing(); __fa.G.checkUnlocks = () => {}; __fa.G.menus.hide(); if (__fa.scene !== 'lake') __fa.G.goto('lake');
        window.__fro(); save.journal = {};
        FISKAR.forEach((f, i) => { if (f.zon === 'z1' || i % 3) save.journal[f.id] = { n: 1 + (i % 5), g: Math.round(f.kmax * 700), s: 1 + (i % 3) }; });
        Object.assign(save, { coins: 1840, caught: 64, cabin: 3, bod: 2, drill: 4, baitMax: 3, bait: 2, lines: 3, sessions: 2, zone: 'z1', hat: 'red', pet: null, days: ['a', 'b', 'c', 'd'], bucket: [[0, 420], [3, 380], [9, 1800], [15, 2600], [1, 120]] });
        const t = Date.now(); for (const z of ['z1', 'z2', 'z3', 'z4', 'z5', 'z6', 'z7', 'z8', 'z9']) save.holes[z] = [z === 'z1' ? { t: t - 3600e3 } : 1, z === 'z1' ? { t } : 1, 1, 0, 0];
        save.tut = { fiska: 1, rulla: 1, sax: 1, journal: 1, klar: 1 }; persist(); __fa.guide.skip?.(); __fa.vader = 'klart'; __fa.var = false; (await import('/js/prestationer.js')).newlyReached();
        await new Function('save', 'FISK', 'return (async()=>{' + src + '})()')(save, FISK);
        __fa.lake.say('', 0); return __fa.sky + __fa.aurora;
      }, S[n]);
      await p.waitForTimeout(h === himmel ? 900 : 3700); himmel = h;   // himlen och norrskenet tonar över i 3,5 s
      // canvasen i spelpixlar (1/S): samma pixlar som på skärmen men en liten fil; tornsidan förstorar med heltal
      const d = await p.evaluate(() => { const g = document.getElementById('game'), S = __fa.ui.S, c = document.createElement('canvas'); c.width = Math.floor(g.width / S); c.height = Math.floor(g.height / S); const x = c.getContext('2d'); x.imageSmoothingEnabled = false; x.drawImage(g, 0, 0, c.width * S, c.height * S, 0, 0, c.width, c.height); return c.toDataURL().split(',')[1]; });
      fs.writeFileSync(path.join(ROOT, `tools/out/omritning/${n}-${kind}.png`), Buffer.from(d, 'base64'));
    } catch (e) { fel.push(n + ': ' + e.message.split('\n')[0].slice(0, 160)); }
  }
  await c.close();
}
const antal = names.length, q = names.sort((x, y) => (S[x].includes("'night'") - S[y].includes("'night'"))); await Promise.all([1, 2, 3, 4, 5, 6].map(() => arbetare(q)));
await Promise.race([b.close(), new Promise((r) => setTimeout(r, 1500))]); srv.close?.();   // stängningen kan hänga i en minut; process.exit avslutar webbläsaren
console.log(antal + ' bilder', fel.length ? '\nFEL:\n' + [...new Set(fel)].join('\n') : 'inga fel'); process.exit(fel.length ? 1 : 0);
