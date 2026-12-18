# Mäter mixen: miljöslingan med gain G mot spelets effekter (sfxBus 0,36 × v) och den gamla musiken, som i sound.js.
#   python tools/miljo_mix.py <slinga.m4a> [gain …]
# Spelar en minut med en typisk fiskerunda (klick, borr, hål, sänk, napp, rulle, plask, sprattel, mynt …) och jämför
# varje effekts momentana loudness (400 ms) med slingans i samma ögonblick. Målet: effekterna 10–14 dB över slingan.
import sys, subprocess, re, wave, numpy as np, os, tempfile
SR = 44100; MASTER = 0.9; SFXBUS = 0.36
# volymerna läses ur js/sound.js (fil → v), så att mätningen alltid följer spelet
import re as _re
SFX = {f: float(v) for f, v in _re.findall(r"\{ f: '(\w+)', v: ([0-9.]+)", open('js/sound.js', encoding='utf-8').read().split('const SFX = {', 1)[1].split('};', 1)[0])}
def las(p):
    raw = subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
def skriv(p,x):
    y = np.clip(x,-1,1); w = wave.open(p,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((y*32767).astype('<i2').tobytes()); w.close()
def mom(p):   # momentan loudness var 100 ms
    e = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return np.array([float(m) for m in re.findall(r'M:\s*(-?[\d.]+)',e)])
def lufs(p):
    e = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s*(-?[\d.]+) LUFS',e)[-1])
args = sys.argv[1:]; DUCK = 1.0
if '--duck' in args: i = args.index('--duck'); DUCK = float(args[i+1]); del args[i:i+2]
slinga = args[0]; gains = [float(g) for g in args[1:]] or [0.3]
T = 60; n = T*SR
amb0 = las(slinga)[:n]
runda = ['klick','borr','hal','sank','napp','rulle','rulle','rulle','plask','sprattel','hamta','mynt','knarr','sida','oppna','stang','kop','ny_art']
fx = np.zeros((n,2),np.float32); hand = []
t = 1.0; i = 0
while t < T-2:
    k = runda[i % len(runda)]; x = las(f'audio/sfx/{k}.m4a') * (MASTER*SFXBUS*SFX[k])
    a = int(t*SR); b = min(n, a+len(x)); fx[a:b] += x[:b-a]; hand.append((k,t,len(x)/SR)); t += 2.2 if k!='rulle' else 0.6; i += 1
def rms(x, win):   # RMS i dBFS per fönster (högpass 100 Hz ungefär som K-vägningen), steg 10 ms
    m = x.mean(1); m = m - np.convolve(m, np.ones(441)/441, 'same'); h = int(SR*0.01); k = int(win/0.01)
    e = np.convolve((m[:len(m)//h*h].reshape(-1,h)**2).mean(1), np.ones(k)/k, 'same')
    return 10*np.log10(e+1e-12)
Rfx = rms(fx, 0.05)
d = tempfile.mkdtemp(); skriv(f'{d}/fx.wav', fx); Mfx = mom(f'{d}/fx.wav')
musik = {m: lufs(f'audio/music/{m}.m4a') + 20*np.log10(MASTER*v) for m,v in [('meny',.3),('sjo',.26)]}
print(f'slinga {os.path.basename(slinga)}: fil {lufs(slinga):.1f} LUFS')
print('gamla musiken som den låter i spelet: ' + ', '.join(f'{m} {v:.1f} LUFS' for m,v in musik.items()))
# ducking som i sound.js: slingan ned till DUCK under effekten (tidskonstant 15 ms), tillbaka med 250 ms
mal = np.ones(n, np.float32)
for k,t0,L in hand: mal[int(t0*SR):int((t0+L)*SR)] = DUCK
env = np.empty(n, np.float32); y = 1.0; a_ned = 1-np.exp(-1/(SR*0.015)); a_upp = 1-np.exp(-1/(SR*0.25))
for i in range(0, n, 32):   # grovt steg räcker
    m = mal[i]; y += (m - y) * (1-(1-(a_ned if m < y else a_upp))**32); env[i:i+32] = y
print(f'ducking {DUCK} ({20*np.log10(DUCK):+.0f} dB) under effekterna')
for g in gains:
    amb = amb0 * (MASTER*g) * env[:len(amb0),None]; skriv(f'{d}/amb.wav', amb); Ma = mom(f'{d}/amb.wav'); Ia = lufs(f'{d}/amb.wav')
    Ra = rms(amb, 0.4); kort = []
    for k,t0,L in hand:
        a = int(t0*100); b = min(len(Rfx), a + max(5,int(L*100)))
        kort.append((k, Rfx[a:b].max() - Ra[a:b].mean()))
    kk = np.array([x for _,x in kort]); perk = {}
    for k,x in kort: perk.setdefault(k,[]).append(x)
    diff = []
    for k,t0,L in hand:
        a = int(t0*10)+3; b = a + max(2,int(L*10))   # ebur128 M-fönstret är 400 ms; första värdet efter 0,4 s
        if b >= len(Mfx): continue
        diff.append((k, Mfx[a:b].max() - Ma[a:b].max()))
    dd = np.array([x for _,x in diff])
    per = {}
    for k,x in diff: per.setdefault(k,[]).append(x)
    print(f'gain {g:.2f}: slingan {Ia:.1f} LUFS i spelet (topp M {Ma.max():.1f}); effekter över slingan: median {np.median(dd):+.1f} dB, minst {dd.min():+.1f} dB')
    print('   400 ms: ' + ', '.join(f'{k} {min(v):+.0f}' for k,v in sorted(per.items(), key=lambda kv: min(kv[1]))))
    print(f'   50 ms-topp mot slingans 400 ms: median {np.median(kk):+.1f} dB, minst {kk.min():+.1f} dB')
    print('   50 ms: ' + ', '.join(f'{k} {min(v):+.0f}' for k,v in sorted(perk.items(), key=lambda kv: min(kv[1]))))
