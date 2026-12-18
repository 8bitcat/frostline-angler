// Ljud och musik: filer gjorda med vår lokala AI (Stable Audio Open för effekterna, omgjorda 18 dec; ACE-Step för musiken, se
// audio/README.md), spelade med WebAudio. Filerna laddas i bakgrunden efter första trycket. Tills en fil finns, eller
// om den inte går att ladda, spelas det gamla syntljudet som reserv. Inga köpta ljud, inget från molnet.
let ac = null, master = null, sfxBus = null, musicBus = null, muted = false;
const MASTER = 0.9;
// ljud och musik av/på var för sig (inställningarna) – sparas i telefonen
const LJUD_KEY = 'frostline.ljud', MUSIK_KEY = 'frostline.musik';
let musicOff = false;
try { muted = localStorage.getItem(LJUD_KEY) === 'av'; musicOff = localStorage.getItem(MUSIK_KEY) === 'av'; } catch { /* ingen lagring */ }

// ---------- tabellerna ----------
// spelets namn → { f: fil i audio/sfx/, v: volym 0..1, j: slumpad tonhöjd ±, med: [[annat ljud, fördröjning s]] }
// Omgång 2 (18 dec 2026): v jämnar nivåerna, så att varje effekt når samma högsta momentana ljudstyrka i spelet
// (EBU R128: stora −27,4 LUFS, små gränssnitts- och foleyljud 3 dB lägre, knarr 6 dB lägre). ai-ljud\fa2_valj.py vol.
const SFX = {
  click: { f: 'klick', v: 0.79, j: 0.05 },         // knappar och val
  open: { f: 'oppna', v: 0.37, j: 0.03 },         // en ruta öppnas (stugdörren)
  close: { f: 'stang', v: 0.59, j: 0.03 },
  page: { f: 'sida', v: 0.53, j: 0.05 },          // journalen bläddras
  fel: { f: 'fel', v: 0.66, j: 0.03 },             // går inte
  drill: { f: 'borr', v: 0.86, j: 0.04 },          // isborren
  hole: { f: 'hal', v: 0.59, j: 0.05 },            // borren går igenom
  sink: { f: 'sank', v: 0.72, j: 0.1 },           // linan sänks
  bite: { f: 'napp', v: 0.46, j: 0.05 },           // napp!
  reel: { f: 'rulle', v: 0.44, j: 0.08 },         // rullen vevas
  snap: { f: 'brast', v: 0.79, j: 0.03 },          // linan brister
  splash: { f: 'plask', v: 0.48, j: 0.08 },       // fisken upp ur hålet
  flop: { f: 'sprattel', v: 0.62, j: 0.1 },       // fisken sprattlar på isen
  collect: { f: 'hamta', v: 0.43, j: 0.08 },       // saxarna tas in
  creak: { f: 'knarr', v: 0.45, j: 0.05 },        // isen knarrar (småljud)
  newfish: { f: 'ny_art', v: 0.48, j: 0 },         // ny art i journalen
  star: { f: 'stjarna', v: 0.57, j: 0.04 },
  coins: { f: 'mynt', v: 0.44, j: 0.06 },          // sälj
  buy: { f: 'kop', v: 0.28, j: 0 },
  gift: { f: 'gava', v: 0.55, j: 0 },
  build: { f: 'bygg', v: 0.55, j: 0 },            // stugan byggs ut
  smoke: { f: 'rok', v: 0.79, j: 0.05 },           // rökeriet
  aurora: { f: 'norrsken', v: 0.54, j: 0 },       // norrskenet tänds
  zone: { f: 'zon', v: 0.17, j: 0 },              // ny zon öppen
};
const LOOPS = { amb: { f: 'vind', v: 0.22 } };
const MUSIC = { meny: { f: 'meny', v: 0.3 }, sjo: { f: 'sjo', v: 0.26 }, natt: { f: 'natt', v: 0.28 } };
// Miljöljud i stället för musik (Carl 16 dec: «ute på en frusen sjö, en slinga för vind som blåser lugnt in och is som
// knakar»; meny och sjo → miljöljud). Godkänt av Carl 16 dec 22:21 («Slingor att godkänna»): frusen-sjo-1 (egen, CC0),
// isvind_sjo och is_knakar (freesound, CC0), fjall_kvall (Sonniss GDC, inget erkännande krävs). Filerna ligger i
// audio/miljo/, alla på −26 LUFS. Vilken slinga som spelas beror på plats och tid (skyNow: dag 8–15, skymning 15–18):
//   skymningen, var som helst            → fjall_kvall
//   dagen på Norrsjön och Djupsjön       → isvind_sjo, växlar med frusen-sjo-1
//   annars (natt, norrsken, fjorden, stugan) → frusen-sjo-1 (i stället för sjo.m4a)
// På isen ligger dessutom is_knakar svagt under hela tiden (−6 dB under grundslingan, under knarr-effekten).
// Byte av plats eller tid tonar över på 2 s, slingorna avlöser varandra med 4 s övertoning, ~12 dB under effekterna.
const MILJO_PA = true;
const MILJO = { v: 0.25, duck: 0.4, byt: 2 };   // −12 dB, −8 dB under en effekt
// egen nivå där mätningen (tools/miljo_mix.py, BESLUT.md) kräver det: knakandet −18 dB, fjällvinden 1 dB lägre
const MILJO_V = { is_knakar: 0.125, fjall_kvall: 0.22 };
const MILJO_FILER = ['frusen-sjo-1', 'isvind_sjo', 'fjall_kvall', 'is_knakar'];
// name: 'meny' (stugan/kartan), 'sjo' eller 'natt' (isen); plats: { sjo: 'n'|'d'|'f', sky: 'day'|'eve'|'night' }
function miljoVal(name, plats = {}) {
  const sky = plats.sky || 'night', is = name !== 'meny';
  const bas = sky === 'eve' ? ['fjall_kvall']
    : sky === 'day' && is && (plats.sjo === 'n' || plats.sjo === 'd') ? ['isvind_sjo', 'frusen-sjo-1']
    : ['frusen-sjo-1'];
  return { bas, knak: is ? ['is_knakar'] : [] };
}
const MILJO_KEY = 'frostline.miljo';
let miljoOff = false;
try { miljoOff = localStorage.getItem(MILJO_KEY) === 'av'; } catch { /* ingen lagring */ }
// provet (tools/miljo-prov.mjs) slår på slingorna lokalt med localStorage frostline.miljoprov = 1
const miljoPa = () => { try { return MILJO_PA || localStorage.getItem('frostline.miljoprov') === '1'; } catch { return MILJO_PA; } };
export const harMiljo = miljoPa;

// ---------- laddning ----------
const buf = {};            // nyckel → AudioBuffer (null = gick inte att ladda)
const pending = {};
const url = (p) => new URL(p, document.baseURI).href;
function decode(ab) {      // Safari äldre än 14.1 har bara callback-varianten
  return new Promise((res, rej) => { const p = ac.decodeAudioData(ab, res, rej); if (p && p.then) p.then(res, rej); });
}
function load(key, path) {
  if (key in buf) return Promise.resolve(buf[key]);
  if (pending[key]) return pending[key];
  // iPhone: Capacitors filserver svarar ljudfiler med status 0 (ok = false) fast filen kom (APPLE-FEL.md, Beacon Beat 5c97e93).
  return (pending[key] = fetch(url(path)).then((r) => { if ((!r.ok && r.status !== 0)) throw new Error(r.status); return r.arrayBuffer(); })
    .then(decode).then((b) => (buf[key] = b)).catch(() => (buf[key] = null)));
}
const sfxKey = (f) => 's_' + f, musKey = (f) => 'm_' + f;
const loadSfx = (f) => load(sfxKey(f), `audio/sfx/${f}.m4a`);
const loadMusic = (n) => load(musKey(MUSIC[n].f), `audio/music/${MUSIC[n].f}.m4a`);
const loadMiljo = (f) => load('a_' + f, `audio/miljo/${f}.m4a`);
function preload() {
  // önskad låt och ångans slinga först, sedan effekterna en i taget, sist den andra låten; inget blockerar spelet
  // med miljöljudet: ingen musik alls, slingorna laddas sist (de är stora)
  const first = miljoPa() ? Promise.resolve() : want && MUSIC[want] ? loadMusic(want) : Promise.resolve();
  first.then(() => Promise.all(Object.values(LOOPS).map((l) => loadSfx(l.f))))
    .then(() => [...new Set(Object.values(SFX).map((s) => s.f))].reduce((p, f) => p.then(() => loadSfx(f)), Promise.resolve()))
    .then(() => (miljoPa() ? MILJO_FILER.reduce((p, f) => p.then(() => loadMiljo(f)), Promise.resolve()) : Promise.all(Object.keys(MUSIC).map(loadMusic))));
}

// ---------- grund ----------
export function unlockAudio() {
  try {
    if (!ac) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      ac = new AC();
      master = ac.createGain(); master.gain.value = muted ? 0 : MASTER; master.connect(ac.destination);
      sfxBus = ac.createGain(); sfxBus.gain.value = 0.36; sfxBus.connect(master);   // som förut (0,32) med volymtabellen
      musicBus = ac.createGain(); musicBus.gain.value = busOff() ? 0 : 1; musicBus.connect(master);
      preload();
      if (want) { const w = want; want = null; curName = null; music(w, wantPlats); }
    }
    if (ac.state === 'suspended' && !document.hidden) ac.resume();
  } catch { /* inget ljud */ }
}
export function setMuted(m) {
  muted = !!m;
  try { localStorage.setItem(LJUD_KEY, muted ? 'av' : 'pa'); } catch { /* ingen lagring */ }
  if (master) master.gain.setTargetAtTime(muted ? 0 : MASTER, ac.currentTime, 0.03);
}
export const isMuted = () => muted;
export function setMusicOff(m) {
  musicOff = !!m;
  try { localStorage.setItem(MUSIK_KEY, musicOff ? 'av' : 'pa'); } catch { /* ingen lagring */ }
  if (musicBus) musicBus.gain.setTargetAtTime(busOff() ? 0 : 1, ac.currentTime, 0.05);
}
export const isMusicOff = () => musicOff;
// med miljöljudet styr musikbussen slingorna, med en egen av-knapp (inställningarna visar «Miljöljud» i stället för «Musik»)
const busOff = () => (miljoPa() ? miljoOff : musicOff);
export function setMiljoOff(m) {
  miljoOff = !!m;
  try { localStorage.setItem(MILJO_KEY, miljoOff ? 'av' : 'pa'); } catch { /* ingen lagring */ }
  if (musicBus) musicBus.gain.setTargetAtTime(busOff() ? 0 : 1, ac.currentTime, 0.05);
}
export const isMiljoOff = () => miljoOff;
// i bakgrunden (appen lämnad, skärmen släckt) ska inget låta
document.addEventListener('visibilitychange', () => {
  if (!ac) return;
  try { if (document.hidden) ac.suspend(); else ac.resume(); } catch { /* ok */ }
});

// ---------- syntljuden (reserv) ----------
function tone(f0, f1, dur, type = 'square', vol = 0.5, delay = 0) {
  if (!ac || muted) return;
  const t0 = ac.currentTime + delay, o = ac.createOscillator(), g = ac.createGain();
  o.type = type; o.frequency.setValueAtTime(f0, t0);
  if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t0 + dur);
  g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(vol, t0 + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  o.connect(g); g.connect(sfxBus); o.start(t0); o.stop(t0 + dur + 0.02);
}
function noise(dur, vol = 0.3, hp = 800, delay = 0) {
  if (!ac || muted) return;
  const t0 = ac.currentTime + delay, n = Math.floor(ac.sampleRate * dur), b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0);
  for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n);
  const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain();
  s.buffer = b; f.type = 'highpass'; f.frequency.value = hp; g.gain.value = vol;
  s.connect(f); f.connect(g); g.connect(sfxBus); s.start(t0);
}
const N = { c5: 523, d5: 587, e5: 659, g5: 784, a5: 880, c6: 1047, d6: 1175, e6: 1319, g6: 1568 };
const SYNTH = {
  click: () => tone(520, 420, 0.05, 'triangle', 0.3),
  open: () => { noise(0.06, 0.1, 1500); tone(330, 440, 0.08, 'triangle', 0.18); },
  close: () => { noise(0.05, 0.08, 1200); tone(440, 300, 0.07, 'triangle', 0.15); },
  page: () => noise(0.09, 0.12, 2500),
  fel: () => { tone(200, 160, 0.14, 'triangle', 0.3); tone(150, 120, 0.16, 'sine', 0.25, 0.05); },
  drill: () => { for (let i = 0; i < 8; i++) noise(0.06, 0.12, 1200 + (i % 2) * 600, i * 0.09); },
  hole: () => { noise(0.12, 0.25, 900); tone(300, 120, 0.25, 'sine', 0.18, 0.05); },
  sink: () => tone(900, 300, 0.12, 'sine', 0.18),
  bite: () => [N.e6, N.g6, N.e6].forEach((f, i) => tone(f, f, 0.07, 'sine', 0.22, i * 0.07)),
  reel: () => { tone(1200, 1100, 0.025, 'square', 0.05); tone(1000, 900, 0.025, 'square', 0.05, 0.04); },
  snap: () => { tone(1400, 200, 0.18, 'sawtooth', 0.2); noise(0.08, 0.15, 3000); },
  splash: () => { noise(0.25, 0.3, 700); tone(500, 200, 0.15, 'sine', 0.12); },
  flop: () => { noise(0.04, 0.2, 600); noise(0.04, 0.18, 600, 0.12); noise(0.04, 0.15, 600, 0.26); },
  collect: () => { noise(0.1, 0.15, 2000); tone(400, 700, 0.1, 'triangle', 0.15); },
  creak: () => tone(90, 60, 0.6, 'sawtooth', 0.04),
  newfish: () => [N.c6, N.e6, N.g6, N.c6 * 2].forEach((f, i) => { tone(f, f, 0.4, 'sine', 0.18, i * 0.09); tone(f * 2, f * 2, 0.25, 'triangle', 0.04, i * 0.09); }),
  star: () => { tone(N.g6, N.g6, 0.1, 'sine', 0.22); tone(N.c6 * 2, N.c6 * 2, 0.25, 'sine', 0.14, 0.07); },
  coins: () => [0, 0.06, 0.12].forEach((d, i) => tone(1800 + i * 300, 1700 + i * 300, 0.06, 'square', 0.06, d)),
  buy: () => { tone(N.g5, N.g5, 0.1, 'sine', 0.22); tone(N.c6, N.c6, 0.1, 'sine', 0.22, 0.08); tone(N.e6, N.e6, 0.3, 'sine', 0.2, 0.16); },
  gift: () => [N.e5, N.g5, N.c6, N.e6].forEach((f, i) => tone(f, f, 0.25, 'sine', 0.22, i * 0.1)),
  build: () => { for (let i = 0; i < 3; i++) { noise(0.05, 0.25, 400, i * 0.18); tone(220, 160, 0.06, 'square', 0.12, i * 0.18); } },
  smoke: () => noise(0.6, 0.1, 500),
  aurora: () => [N.a5, N.c6, N.e6, N.a5 * 2].forEach((f, i) => tone(f, f, 0.9, 'sine', 0.12, i * 0.18)),
  zone: () => [N.c5, N.g5, N.c6, N.e6, N.g6].forEach((f, i) => tone(f, f, 0.4, 'sine', 0.22, i * 0.13)),
};

// ---------- effekter ----------
const last = {};
function playFile(name, delay) {   // true om filen spelades (eller ljudet är av), annars tar syntljudet över
  const s = SFX[name]; if (!s) return false;
  const b = buf[sfxKey(s.f)]; if (!b) return false;
  if (muted) return true;
  const now = ac.currentTime; if (last[name] && now - last[name] < 0.04) return true; last[name] = now;
  const src = ac.createBufferSource(), g = ac.createGain();
  src.buffer = b; src.playbackRate.value = 1 + (Math.random() * 2 - 1) * (s.j || 0); g.gain.value = s.v;
  src.connect(g); g.connect(sfxBus); src.start(now + delay);
  if (duck && bas.cur) {   // miljöslingan viker undan medan effekten låter, så att den aldrig maskerar den
    const t1 = now + delay, t2 = t1 + b.duration;
    duck.gain.cancelScheduledValues(t1); duck.gain.setTargetAtTime(MILJO.duck, t1, 0.015);
    if (t2 > duckEnd || duckEnd < now) duckEnd = t2;
    duck.gain.setTargetAtTime(1, duckEnd, 0.25);
  }
  for (const [n, d] of s.med || []) play(n, { delay: delay + d });
  return true;
}
// play('deg') … ; opts.delay i sekunder
export function play(name, opts = {}) {
  try {
    if (!ac || muted) return;
    const d = opts.delay || 0;
    if (playFile(name, d)) return;
    if (d > 0) setTimeout(() => { try { SYNTH[name]?.(); } catch { /* inget ljud */ } }, d * 1000);
    else SYNTH[name]?.();
  } catch { /* inget ljud */ }
}

// ---------- slingor ----------
const loops = {};          // namn → { src, g, synth }
function trimLoop(src, b) { // AAC kan ha tystnad i början/slutet; hoppa över den så att slingan inte klickar
  const x = b.getChannelData(0), eps = 1e-4; let a = 0, e = x.length - 1;
  while (a < e && Math.abs(x[a]) < eps) a++; while (e > a && Math.abs(x[e]) < eps) e--;
  if (e - a > b.sampleRate * 0.5) { src.loopStart = a / b.sampleRate; src.loopEnd = (e + 1) / b.sampleRate; }
  return src.loopStart || 0;
}
function synthCrackle() {  // reserv för vindens bakgrundssus: mycket lågt brus
  const sr = ac.sampleRate, b = ac.createBuffer(1, sr * 2, sr), x = b.getChannelData(0); let y = 0;
  for (let i = 0; i < x.length; i++) { y = 0.97 * y + 0.03 * (Math.random() * 2 - 1); x[i] = y * 3 + (Math.random() < 0.0008 ? (Math.random() - 0.5) : 0); }
  return b;
}
// loop('anga', 1) medan mjölken ångas, loop('anga', 0) annars
export function loop(name, level = 1) {
  if (!ac) return;
  const L0 = LOOPS[name]; if (!L0) return;
  if (name === 'amb' && miljoPa()) level = 0;   // miljöslingan har redan vinden
  let L = loops[name];
  const b = buf[sfxKey(L0.f)];
  if (!L && level <= 0) return;
  if (!L || (L.synth && b)) {   // starta, eller byt reserven mot filen när den har laddats
    const g = L?.g || ac.createGain();
    if (!L) { g.gain.value = 0; g.connect(sfxBus); }
    if (L?.src) try { L.src.stop(ac.currentTime + 0.05); } catch { /* ok */ }
    const src = ac.createBufferSource(); src.buffer = b || synthCrackle(); src.loop = true; src.connect(g);
    src.start(0, b ? trimLoop(src, b) : 0);
    L = loops[name] = { src, g, synth: !b };
  }
  const v = Math.max(0, Math.min(1, level)) * (L.synth ? 0.012 : L0.v);
  if (L.lv !== v) { L.g.gain.setTargetAtTime(v, ac.currentTime, 0.15); L.lv = v; }
}
function quietLoops() { for (const n in loops) loop(n, 0); }

// ---------- musik ----------
let want = null, wantPlats = null, cur = null, curName = null, token = 0, miljoKey = null;
const FADE = 1.2;
// music('sjo') på isen, music('natt') under norrskenet, music('meny') i stugan; byter med övertoning och slingar utan glapp.
// Med miljöljudet: music(name, { sjo, sky }) väljer slingor efter plats och tid (anropas varje bild, billigt när inget ändrats).
export function music(name, plats) {
  if (name && !MUSIC[name]) name = null;
  if (miljoPa()) return miljoMusic(name, plats);
  if (!ac) { want = name; return; }
  if (name === curName) return;
  curName = name; const my = ++token, t = ac.currentTime;
  if (cur) {
    const o = cur; o.g.gain.cancelScheduledValues(t); o.g.gain.setValueAtTime(o.g.gain.value, t); o.g.gain.linearRampToValueAtTime(0, t + FADE);
    try { o.src.stop(t + FADE + 0.05); } catch { /* ok */ }
    cur = null;
  }
  if (!name) return;
  // finns inget nattspår (än) spelas sjöspåret under norrskenet i stället för tystnad
  loadMusic(name).then((b) => b || (name === 'natt' ? loadMusic('sjo') : null)).then((b) => {
    if (!b || my !== token) return;
    const src = ac.createBufferSource(), g = ac.createGain(), t0 = ac.currentTime;
    src.buffer = b; src.loop = true;
    g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(MUSIC[name].v, t0 + FADE);
    src.connect(g); g.connect(musicBus); src.start(t0, trimLoop(src, b)); cur = { src, g };
  });
}

// ---------- miljöslingorna ----------
// två kanaler: bas (grundslingan) och knak (isen som knakar). En kanal spelar en slinga ur sin pool, och strax före
// slutet tonar nästa (slumpad, inte samma igen om poolen har fler) in medan den tonar ut.
const MFADE = 4;
let duck = null, duckEnd = 0;   // gemensam ducknivå för slingorna (playFile sänker den under effekterna)
const bas = { pool: [], cur: null, tok: 0 }, knak = { pool: [], cur: null, tok: 0 };
function miljoMusic(name, plats) {
  const sky = plats?.sky || null, key = name ? `${name}|${plats?.sjo || ''}|${sky || ''}` : '';
  if (!ac) { want = name; wantPlats = plats; return; }
  if (key === miljoKey) return;
  miljoKey = key; curName = name ? 'miljo' : null;
  const val = name ? miljoVal(name, plats || {}) : { bas: [], knak: [] };
  kanal(bas, val.bas); kanal(knak, val.knak);
}
function fadeUt(o, t0, fade) {
  o.g.gain.cancelScheduledValues(t0); o.g.gain.setValueAtTime(o.g.gain.value, t0); o.g.gain.linearRampToValueAtTime(0, t0 + fade);
  try { o.src.stop(t0 + fade + 0.05); } catch { /* ok */ }
}
function kanal(k, pool) {
  if (pool.join() === k.pool.join()) return;
  k.pool = pool;
  if (k.cur && pool.includes(k.cur.f)) return;   // slingan som spelas passar fortfarande: ingen omstart
  const my = ++k.tok;
  if (!pool.length) { if (k.cur) { fadeUt(k.cur, ac.currentTime, MILJO.byt); k.cur = null; } return; }
  kanalNext(k, my, null, MILJO.byt);
}
function kanalNext(k, my, prev, fade) {
  if (!duck) { duck = ac.createGain(); duck.connect(musicBus); }
  const val = k.pool.filter((f) => f !== prev), f = val[Math.floor(Math.random() * val.length)] || prev;
  if (!f) return;
  loadMiljo(f).then((b) => {
    if (my !== k.tok) return;
    if (!b) { if (prev === null && k.pool.length > 1) kanalNext(k, my, f, fade); return; }   // trasig fil: ta en annan
    const src = ac.createBufferSource(), g = ac.createGain(), t0 = ac.currentTime;
    src.buffer = b; src.loop = true;   // slingar själv om nästa inte hinner laddas
    g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(MILJO_V[f] || MILJO.v, t0 + fade);
    src.connect(g); g.connect(duck); src.start(t0, trimLoop(src, b));
    const o = k.cur; k.cur = { src, g, f };
    if (o) fadeUt(o, t0, fade);
    const len = (src.loopEnd || b.duration) - (src.loopStart || 0);
    setTimeout(() => { if (my === k.tok && k.cur && k.cur.src === src) kanalNext(k, my, f, MFADE); }, Math.max(10, len - MFADE) * 1000);
  });
}

// för testerna: vilka filer som laddats och vilka som inte gick
window.__faSound = {
  status: () => ({
    ctx: !!ac, muted, musicOff, miljoOff, miljo: miljoPa(), slinga: bas.cur?.f || null, knak: knak.cur?.f || null, miljoKey, music: curName, master: master ? master.gain.value : 0,
    loaded: Object.keys(buf).filter((k) => buf[k]), failed: Object.keys(buf).filter((k) => !buf[k]),
    loops: Object.fromEntries(Object.entries(loops).map(([n, L]) => [n, L.lv || 0])),
    loopSynth: Object.fromEntries(Object.entries(loops).map(([n, L]) => [n, L.synth])),
  }),
};
