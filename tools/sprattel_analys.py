# Hittar smällarna (sprattel) i en inspelning: RMS-hölje per 10 ms, toppar 12 dB över golvet.
import sys, subprocess, numpy as np
def las(p, sr=44100):
    raw = subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw, np.float32), sr
for p in sys.argv[1:]:
    x, sr = las(p); h = int(sr*0.01)
    n = len(x)//h; r = np.sqrt((x[:n*h].reshape(n,h)**2).mean(1)+1e-12); db = 20*np.log10(r)
    golv = np.percentile(db, 20)
    on = []
    for i in range(1,n-1):
        if db[i] > golv+12 and db[i] >= db[i-1] and db[i] >= db[i+1] and (not on or i-on[-1][0] > 8):
            on.append((i, db[i]))
    # bas under 200 Hz andel
    X = np.abs(np.fft.rfft(x)); f = np.fft.rfftfreq(len(x), 1/sr)
    bas = 10*np.log10((X[f<200]**2).sum()/(X**2).sum()+1e-12)
    print(f'{p.split("/")[-1]}: {len(x)/sr:.1f}s golv {golv:.0f} dB topp {db.max():.0f} dB bas<200Hz {bas:.1f} dB')
    print('   smällar (s, dB):', ' '.join(f'{i/100:.2f}:{d:.0f}' for i,d in on[:40]))
