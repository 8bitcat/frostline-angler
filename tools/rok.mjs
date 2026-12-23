// Rökprov: laddar spelet i Chromium (iPhone-storlek), samlar konsolfel och tar en skärmbild.
//   node tools/rok.mjs [query] [sekunder] [js] [namn]   → shots/<namn=rok>.png, exit 1 vid fel
//   js körs i sidan när spelet laddat, t.ex. "__fa.sky='night'; __fa.aurora=true; __fa.guide.skip()"
import { chromium } from 'playwright';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = 8983;
const srv = await startServer(PORT);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 402, height: 874 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
const fel = [];
p.on('pageerror', (e) => fel.push('pageerror: ' + e.message + '\n' + (e.stack || '').split('\n').slice(1, 4).join('\n')));
p.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') fel.push(m.type() + ': ' + m.text()); });
await p.route('**/stats.8bitcat.io/**', (r) => r.fulfill({ status: 204 }));
await p.goto(`http://localhost:${PORT}/index.html?utannat${process.argv[2] ? '&' + process.argv[2] : ''}`);
await p.waitForFunction(() => window.__fa?.lake && window.__fa?.ready, null, { timeout: 15000 }).catch(() => fel.push('spelet startade inte'));
if (process.argv[4]) await p.evaluate(process.argv[4]);
await p.waitForTimeout((+process.argv[3] || 3) * 1000);
await p.screenshot({ path: path.join(ROOT, `shots/${process.argv[5] || 'rok'}.png`) });
console.log(fel.length ? fel.join('\n') : 'inga fel');
await Promise.race([b.close(), new Promise((r) => setTimeout(r, 1500))]); srv.close?.();   // stängningen kan hänga i en minut; process.exit avslutar webbläsaren
process.exit(fel.length ? 1 : 0);
