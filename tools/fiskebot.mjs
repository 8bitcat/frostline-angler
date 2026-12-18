// Fiskeboten: spelar spänningsspelet i Chromium (håller när nålen är låg, släpper när den är hög) och visar hur det går.
//   node tools/fiskebot.mjs [antal=8] [--lang en] [--slarvig]   → shots/bot-*.png, exit 1 vid konsolfel
import { chromium } from 'playwright';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const N = +process.argv[2] || 8, lang = process.argv.includes('--en') ? 'en' : 'sv', slarv = process.argv.includes('--slarvig');
const PORT = +process.env.FA_PORT || 8984;   // FA_PORT när en annan app har 8984
const srv = await startServer(PORT);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 402, height: 874 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
const fel = [];
p.on('pageerror', (e) => fel.push('pageerror: ' + e.message + '\n' + (e.stack || '').split('\n').slice(1, 4).join('\n')));
p.on('console', (m) => { if (m.type() === 'error' && !/404/.test(m.text())) fel.push(m.type() + ': ' + m.text()); });
await p.route('**/stats.8bitcat.io/**', (r) => r.fulfill({ status: 204 }));
await p.goto(`http://localhost:${PORT}/index.html?utannat&lang=${lang}`);
await p.waitForFunction(() => window.__fa?.lake, null, { timeout: 15000 });
await p.waitForTimeout(800);
const res = [];
for (let i = 0; i < N; i++) {
  await p.evaluate(() => { const M = window.__fa.G.menus; for (let j = 0; j < 9 && M.open; j++) M.hide(); window.__fa.lake.startFishing(); });   // en öppen ruta fryser kampen
  let shot = false, maxT = 0, ph = '', tF = 0;
  for (let k = 0; k < 600; k++) {
    const s = await p.evaluate(({ slarv }) => {
      const F = window.__fa.F; if (!F) return null;
      if (F.ph === 'bite') window.__fa.holding.on = true;
      else if (F.ph === 'fight') window.__fa.holding.on = slarv ? Math.random() < 0.7 : F.T < 0.6;
      return { ph: F.ph, T: F.T, P: F.P, f: F.f.id, g: F.g, why: F.why };
    }, { slarv });
    if (!s) break;
    ph = s.ph; maxT = Math.max(maxT, s.T); if (s.ph === 'fight' && !tF) tF = Date.now();
    if (s.ph === 'fight' && s.P > 0.4 && !shot && i === 0) { await p.screenshot({ path: path.join(ROOT, 'shots/bot-kamp.png') }); shot = true; }
    if (s.ph === 'landed' || s.ph === 'lost') { res.push({ ...s, maxT: +maxT.toFixed(2), sek: tF ? ((Date.now() - tF) / 1000).toFixed(1) : '-' }); break; }
    await p.waitForTimeout(50);
  }
  await p.waitForTimeout(1500);
  if (i === 0) await p.screenshot({ path: path.join(ROOT, 'shots/bot-fangst.png') });
}
const save = await p.evaluate(() => ({ coins: window.__fa.save.coins, caught: window.__fa.save.caught, bucket: window.__fa.save.bucket.length, arter: Object.keys(window.__fa.save.journal).length, guide: window.__fa.guide.current?.() }));
const seen = new Map(); for (const r of res) seen.set(r.f + r.ph + r.g, r);
console.log([...seen.values()].map((r) => `${r.ph.padEnd(6)} ${r.f.padEnd(14)} ${String(r.g).padStart(6)} g  maxT ${r.maxT}  ${r.sek} s${r.why ? '  ' + r.why : ''}`).join('\n'));
console.log('spara:', JSON.stringify(save));
console.log(fel.length ? fel.join('\n') : 'inga fel');
await b.close(); srv.close?.();
process.exit(fel.length ? 1 : 0);
