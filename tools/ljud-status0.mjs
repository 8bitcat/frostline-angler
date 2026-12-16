// Prov: ljudet laddas även när filservern svarar status 0 (som Capacitors WebViewAssetHandler på iPhone, APPLE-FEL.md).
//   node tools/ljud-status0.mjs        → «ljud status 0: N laddade, 0 misslyckade» och kod 0, annars kod 1
// Varje svar på en .m4a byts mot ett svar med ok = false och status 0, men samma innehåll. Utan rättningen i
// js/sound.js (godta status 0) misslyckas varje fil.
import { chromium } from 'playwright';
import { startServer } from './serve.mjs';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
// filer som inte finns än (t.ex. nattspåret) får misslyckas: de saknas på webben också
const saknas = (k) => !fs.existsSync(path.join(ROOT, 'audio', k.startsWith('m_') ? 'music' : 'sfx', k.slice(2) + '.m4a'));

const srv = await startServer(8986);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 402, height: 874 } });
await p.route('**/stats.8bitcat.io/**', (r) => r.fulfill({ status: 204 }));
await p.addInitScript(() => {
  const orig = window.fetch.bind(window);
  window.__status0 = 0;
  window.fetch = async (...a) => {
    const r = await orig(...a);
    const u = String(a[0]?.url || a[0]);
    if (!r.ok || !/\.(m4a|mp3|wav|ogg)(\?|$)/.test(u)) return r;
    window.__status0++;
    // som på iPhone: innehållet kom, men status 0 och ok = false
    return { ok: false, status: 0, url: r.url, headers: r.headers, arrayBuffer: () => r.arrayBuffer(), blob: () => r.blob() };
  };
});
await p.goto('http://localhost:8986/index.html?utannat&lang=sv');
await p.waitForFunction(() => window.__fa?.lake, null, { timeout: 15000 });
await p.mouse.click(200, 400);   // låser upp ljudet (unlockAudio) → preload
await p.evaluate(() => import('/js/sound.js').then((m) => m.unlockAudio()));
// vänta tills alla filer är klara: antalet har stått still i 4 s
let s, n = -1, still = 0;
for (let i = 0; i < 240 && still < 8; i++) {
  s = await p.evaluate(() => window.__faSound.status());
  const m = s.loaded.length + s.failed.length;
  still = m && m === n ? still + 1 : 0; n = m;
  await p.waitForTimeout(500);
}
const n0 = await p.evaluate(() => window.__status0);
console.log(`ljud status 0: ${s.loaded.length} laddade, ${s.failed.length} misslyckade (${n0} svar med status 0)`);
const fel = s.failed.filter((k) => !saknas(k));
if (s.failed.length) console.log('misslyckade:', s.failed.map((k) => k + (saknas(k) ? ' (finns inte än)' : '')).join(', '));
await b.close(); srv.close();
process.exit(fel.length || !s.loaded.length || !n0 ? 1 : 0);
