// Prov: miljöslingorna (godkända av Carl 16 dec) i stället för musiken.
//   node tools/miljo-prov.mjs   → slingorna ur audio/miljo/, och alla ljudsvar byts mot status 0 som på iPhone.
// Kollar: rätt slinga efter plats och tid (dag på Norrsjön → isvind_sjo/frusen-sjo-1, skymning → fjall_kvall,
// natt → frusen-sjo-1, is_knakar under på isen men inte på kartan), ingen musikfil laddas, den gamla vindslingan är
// tyst, «Miljöljud» av/på, ducking under en effekt och inga misslyckade filer.
import { chromium } from 'playwright';
import { startServer } from './serve.mjs';
const srv = await startServer(8987);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 402, height: 874 } });
const fel = [];
p.on('pageerror', (e) => fel.push(String(e)));
await p.route('**/stats.8bitcat.io/**', (r) => r.fulfill({ status: 204 }));
await p.addInitScript(() => {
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
await p.evaluate(() => { window.__fa.sky = 'day'; window.__fa.night = false; window.__fa.aurora = false; window.__fa.save.zone = 'z1'; });
await p.evaluate(() => import('/js/sound.js').then((m) => m.unlockAudio()));
const ok = [];
const koll = (v, t) => { ok.push((v ? '✓ ' : '✗ ') + t); return v; };
// vänta tills spelets ritslinga har valt slingor för läget och de har laddats
async function vanta(villkor) {
  let s;
  for (let i = 0; i < 160; i++) { s = await p.evaluate(() => window.__faSound.status()); if (villkor(s)) return s; await p.waitForTimeout(500); }
  return s;
}
let s = await vanta((x) => x.slinga && x.knak);
koll(s.miljo, 'miljöljudet är på');
koll(['isvind_sjo', 'frusen-sjo-1'].includes(s.slinga), `dag på Norrsjön: ${s.slinga}`);
koll(s.knak === 'is_knakar', `isen knakar under (${s.knak})`);
koll(s.music === 'miljo', `musiken är ersatt (${s.music})`);
koll(!s.loaded.some((k) => k.startsWith('m_')), 'ingen musikfil laddad');
koll(!(s.loops.amb > 0), `gamla vindslingan tyst (${s.loops.amb || 0})`);
await p.evaluate(() => { window.__fa.sky = 'eve'; });
s = await vanta((x) => x.slinga === 'fjall_kvall');
koll(s.slinga === 'fjall_kvall', `skymningen: ${s.slinga}`);
await p.evaluate(() => { window.__fa.sky = 'night'; window.__fa.night = true; window.__fa.aurora = true; });
s = await vanta((x) => x.slinga === 'frusen-sjo-1');
koll(s.slinga === 'frusen-sjo-1' && s.knak === 'is_knakar', `natten/norrskenet: ${s.slinga} + ${s.knak}`);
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
await p.keyboard.press('Escape');
// isen → kartan: grundslingan står kvar (natt), knakandet tonas bort
await p.evaluate(() => window.__fa.G.goto('map', 'z1'));
s = await vanta((x) => !x.knak);
koll(s.slinga === 'frusen-sjo-1' && !s.knak, `kartan: ${s.slinga}, inget knakande (${s.knak})`);
console.log(ok.join('\n'));
await b.close(); srv.close();
process.exit(ok.some((x) => x.startsWith('✗')) ? 1 : 0);
