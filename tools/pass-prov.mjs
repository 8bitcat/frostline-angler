// Prov: Isfiskepasset vid månadsskiftet, med ställd klocka 31 dec → 1 jan. Steg som är nådda men inte hämtade får aldrig försvinna.
//   node tools/pass-prov.mjs
const RD = Date; let nu = new RD(2026, 11, 31, 23, 50).getTime();
globalThis.Date = class extends RD { constructor(...a) { if (a.length) super(...a); else super(nu); } static now() { return nu; } };
const l = {}; globalThis.window = {}; globalThis.localStorage = { getItem: (k) => l[k] ?? null, setItem: (k, v) => { l[k] = v; }, removeItem: (k) => { delete l[k]; } };
let fel = 0; const ok = (n, v, d = '') => { if (!v) fel++; console.log(v ? '✓' : '✗', n, d); };
const { save } = await import('../js/state.js'), P = await import('../js/pass.js'), K = await import('../js/kop.js');
const till = (...a) => { nu = new RD(...a).getTime(); }, fisk = (n, rar = 1) => { for (let i = 0; i < n; i++) P.passFangst({ rar }); };
const om = (pass, mynt = 100) => { save.pass = pass; save.coins = mynt; save.passAgt = {}; delete save.passForra; };
const dec = { k: '2026-12', p: 0, fri: 0, bet: 0, kopt: false };

// 1. köpt pass, 150 poäng (fem steg), hämtat ett på fria raden
om({ ...dec }); K.grantProduct('isfiskepass'); fisk(150); P.passHamta('fri'); let m = save.coins;
ok('31 dec 23:50: fem steg nådda', P.passNatt(P.pass().p) === 5 && P.passRedo('fri') === 4 && P.passRedo('bet') === 5);
till(2027, 0, 1, 0, 5); const ny = P.pass();
ok('1 jan: nytt pass', ny.k === '2027-1' && ny.p === 0 && !ny.kopt);
ok('1 jan: mynten är utdelade (fri 150+200+250+300, köpt 300+500+600)', save.coins - m === 900 + 1400, save.coins - m);
ok('1 jan: de köpta sakerna är spelarens', P.passAgt('hat_pass') && P.passAgt('sagenbete') && !P.passAgt('pet_fox'));
const f = P.passForra(); ok('rutan berättar vad som kom', f?.mynt === 2300 && f.saker.join() === 'hat_pass,sagenbete'); ok('bara en gång', P.passForra() === null);
m = save.coins; for (let i = 0; i < 5; i++) P.pass(); ok('inget delas ut två gånger', save.coins === m);
// 2. utan köp: bara fria raden
till(2026, 11, 31, 23, 50); om({ ...dec, p: 60 }); till(2027, 0, 1, 8); P.pass(); ok('utan köp: bara fria raden', save.coins === 100 + 450 && !P.passAgt('hat_pass'), save.coins - 100);
// 3. allt hämtat: ingenting nytt och ingen ruta
om({ ...dec, p: 30, fri: 2 }); P.pass(); ok('allt hämtat: ingen ruta', save.coins === 100 && P.passForra() === null);
// 4. första fisken efter midnatt, utan att menyn öppnats
om({ ...dec, p: 10 }); fisk(1); ok('fisk efter midnatt: decembers steg kvar, poängen på januari', save.coins === 200 && save.pass.p === 1);
// 5. telefonen går tillbaka över nyår (resa västerut): januaris köpta pass ligger kvar
om({ k: '2027-1', p: 30, fri: 0, bet: 0, kopt: true }); till(2026, 11, 31, 20); ok('klockan bakåt över nyår: köpet kvar', P.pass().kopt && P.passRedo('bet') === 2); till(2027, 0, 1, 9); ok('… och på nyårsdagen', P.pass().kopt && P.pass().p === 30);
// 6. flera månader borta, och sparat på telefonen
till(2027, 3, 12); om({ ...dec, p: 400, kopt: true }); P.pass(); ok('fyra månader borta: hela passet kommer', P.passAgt('pet_fox') && save.coins === 100 + 2700 + 3700, save.coins - 100);
ok('sparat', JSON.parse(l['frostline.save']).pass.k === '2027-4' && JSON.parse(l['frostline.save']).passAgt.pet_fox === 1);
console.log(fel ? `UNDERKÄNT (${fel})` : 'GODKÄNT'); process.exit(fel ? 1 : 0);
