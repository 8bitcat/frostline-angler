// Fyller app/gamecenter.json med prestationerna från js/prestationer.js, med texter på alla spelets språk
// (namn och text är svenska nycklar som redan är översatta i js/i18n-en.js och js/i18n/<id>.js).
// Bilderna görs av tools/pix/gc_bilder.py (app/gc/<id>.png). Kör: node tools/gc-prestationer.mjs
import fs from 'fs';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const src = fs.readFileSync(path.join(ROOT, 'js/prestationer.js'), 'utf8');
const lit = (re) => { const m = src.match(re); if (!m) throw new Error('hittar inte ' + re); return m[1]; };
const GRUPPER = new Function('return ' + lit(/export const GRUPPER = (\[[\s\S]*?\n\]);/).replace(/,?\s*v: .*? \}(,?)\s*$/gm, ' }$1'))();
const MASTER = new Function('return ' + lit(/export const MASTER = (\{.*\});/))();
const { EN } = await import(pathToFileURL(path.join(ROOT, 'js/i18n-en.js')));
const SPRAK = { sv: null, en: { t: EN, dec: '.' } };
for (const f of fs.readdirSync(path.join(ROOT, 'js/i18n'))) SPRAK[f.replace('.js', '')] = (await import(pathToFileURL(path.join(ROOT, 'js/i18n', f)))).default;
const tr = (k, l, ...a) => {
  const s = l === 'sv' ? k : (SPRAK[l].t[k] ?? (() => { throw new Error(`${l} saknar «${k}»`); })());
  return s.replace(/\{(\d)\}/g, (_, i) => a[i]);
};
const kg = (g, l) => (g >= 1000 ? (g / 1000).toFixed(g >= 10000 ? 1 : 2).replace('.', l === 'sv' ? ',' : (SPRAK[l].dec ?? '.')) + ' kg' : g + ' g');
const rader = [];
for (const g of GRUPPER) g.mal.forEach((m, k) => rader.push({ id: `${g.id}_${k + 1}`, namn: g.namn[k], text: g.text, m, kg: !!g.kg, poang: g.poang[k], dold: !!g.dold }));
rader.push({ id: MASTER.id, namn: MASTER.namn, text: MASTER.text, m: null, kg: false, poang: MASTER.poang, dold: false });
const ach = rader.map((r) => {
  const namn = {}, fore = {}, efter = {};
  for (const l of Object.keys(SPRAK)) {
    namn[l] = tr(r.namn, l);
    fore[l] = r.m == null ? tr(r.text, l) : tr(r.text, l, r.kg ? kg(r.m, l) : r.m);
    efter[l] = fore[l];
  }
  return { id: r.id, referens: `${namn.sv} (${r.id})`, poang: r.poang, dold: r.dold, namn, fore, efter, bild: `gc/${r.id}.png` };
});
const sum = ach.reduce((a, x) => a + x.poang, 0);
if (sum > 1000) throw new Error('poängen blir ' + sum);
const fil = path.join(ROOT, 'app/gamecenter.json');
const spec = JSON.parse(fs.readFileSync(fil, 'utf8'));
spec.achievements = ach;
fs.writeFileSync(fil, JSON.stringify(spec, null, 2) + '\n');
console.log(`${ach.length} prestationer, ${sum} poäng, språk: ${Object.keys(SPRAK).join(' ')}`);
