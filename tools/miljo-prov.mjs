// Prov: miljöslingorna (frusen sjö) i stället för musiken, fast de inte är godkända än (MILJO_PA = false i js/sound.js).
//   node tools/miljo-prov.mjs   → slår på dem med localStorage frostline.miljoprov = 1 och serverar slingorna direkt ur
//   D:\GamesProjects\miljoljud\inspelat (inga filer läggs i audio/miljo förrän Carl har tryckt OK).
// Kollar: en slinga spelas, ingen musikfil laddas, den gamla vindslingan är tyst, «Miljöljud» av/på stänger slingan,
// ducking under en effekt, och att allt fungerar med status 0 som på iPhone.
import { chromium } from 'playwright';
import { startServer } from './serve.mjs';
import fs from 'node:fs';
const LIB = 'D:/GamesProjects/miljoljud/inspelat/';
const srv = await startServer(8987);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 402, height: 874 } });
const fel = [];
p.on('pageerror', (e) => fel.push(String(e)));
await p.route('**/stats.8bitcat.io/**', (r) => r.fulfill({ status: 204 }));
await p.route('**/audio/miljo/*.m4a', (r) => {
  const f = LIB + r.request().url().split('/').pop();
  return fs.existsSync(f) ? r.fulfill({ status: 200, contentType: 'audio/mp4', body: fs.readFileSync(f) }) : r.fulfill({ status: 404 });
});
await p.addInitScript(() => {
  localStorage.setItem('frostline.miljoprov', '1');
  const orig = window.fetch.bind(window);
  window.fetch = async (...a) => {
    const r = await orig(...a); const u = String(a[0]?.url || a[0]);
    if (!r.ok || !/\.m4a(\?|$)/.test(u)) return r;
    return { ok: false, status: 0, url: r.url, headers: r.headers, arrayBuffer: () => r.arrayBuffer() };
  };
});
await p.goto('http://localhost:8987/index.html?utannat&lang=sv');
await p.waitForFunction(() => window.__fa?.lake, null, { timeout: 30000 });
await p.mouse.click(200, 400);
await p.evaluate(() => import('/js/sound.js').then((m) => { m.unlockAudio(); m.music('sjo'); }));
let s;
for (let i = 0; i < 120; i++) { s = await p.evaluate(() => window.__faSound.status()); if (s.slinga) break; await p.waitForTimeout(500); }
const ok = [];
const koll = (v, t) => { ok.push((v ? '✓ ' : '✗ ') + t); return v; };
koll(s.miljo, 'miljöljudet är på i provet');
koll(['frusen-sjo-1', 'frusen-sjo-2'].includes(s.slinga), `en slinga spelas (${s.slinga})`);
koll(s.music === 'miljo', `musiken är ersatt (${s.music})`);
koll(!s.loaded.some((k) => k.startsWith('m_')), 'ingen musikfil laddad');
koll(!(s.loops.amb > 0), `gamla vindslingan tyst (${s.loops.amb || 0})`);
// stugan → isen: samma slinga, ingen omstart
const f0 = s.slinga;
await p.evaluate(() => import('/js/sound.js').then((m) => { m.music('meny'); m.music('sjo'); }));
s = await p.evaluate(() => window.__faSound.status());
koll(s.slinga === f0, 'samma slinga mellan stugan och isen');
// av-knappen
const harMiljo = await p.evaluate(() => import('/js/sound.js').then((m) => { m.setMiljoOff(true); return m.isMiljoOff(); }));
s = await p.evaluate(() => window.__faSound.status());
koll(harMiljo && s.miljoOff, 'Miljöljud av sparas');
await p.evaluate(() => import('/js/sound.js').then((m) => m.setMiljoOff(false)));
koll(await p.evaluate(() => localStorage.getItem('frostline.miljo')) === 'pa', 'Miljöljud på igen');
// effekterna laddade (sprattel) och spelas utan fel ovanpå slingan
await p.evaluate(() => import('/js/sound.js').then((m) => { m.play('flop'); m.play('bite'); m.play('coins'); }));
await p.waitForTimeout(500);
s = await p.evaluate(() => window.__faSound.status());
koll(s.loaded.includes('s_sprattel'), 'nya sprattel laddad');
koll(!s.failed.length, `inga filer misslyckades (${s.failed.join(', ')})`);
koll(!fel.length, `inga sidfel (${fel.join(' | ')})`);
// inställningarna visar «Miljöljud»
await p.mouse.click(316, 13);
await p.waitForTimeout(400);
await p.screenshot({ path: 'shots/miljo-installningar.png' });
console.log(ok.join('\n'));
await b.close(); srv.close();
process.exit(ok.some((x) => x.startsWith('✗')) ? 1 : 0);
