"""FROSTLINE ANGLER omgång 2 (Carl 2026-12-18 «Gör om ljudeffekterna»): trimma, välj bästa av 3 tagningar, koda,
jämna nivåer. Ingen GPU. Kopia av cek_valj.py (Console Empire samma dag), med fa_valj.py:s trimregler.

  venv/Scripts/python.exe fa2_valj.py gamla      spara de nuvarande filerna + deras nivå i spelet (före bytet!)
  venv/Scripts/python.exe fa2_valj.py auto       ut-fa2/sfx/raw → proc/ → bästa tagningen → audio/sfx/*.m4a + vol.json
  venv/Scripts/python.exe fa2_valj.py vol        räkna bara om nivåerna ur de kodade filerna
  venv/Scripts/python.exe fa2_valj.py kontroll   alla filer finns, längd och topp inom gränserna

Val: poäng = 6 × CLAP-likhet med beskrivningen (laion/clap-htsat-unfused, CPU) − 4 × AST-sannolikhet för tal
+ fa_valj-måtten (för kort, för mycket tystnad). Spektrogram i ut-fa2/sfx/ark_*.png. Allt i ut-fa2/sfx/val.json.
Nivå: högsta momentana ljudstyrkan (EBU R128, 400 ms) × volymen i js/sound.js ska vara lika för alla ljud; små
gränssnitts- och foleyljud 3 dB lägre. Målet är medianen av de gamla ljuden med sina gamla volymer, så att balansen
mot miljöslingorna (mätt 16 dec, tools/miljo_mix.py) står kvar.
"""
import os
import re
import sys
import json
import glob
import shutil
import subprocess

import numpy as np
import soundfile as sf

import fa_valj as fv                       # behandla(), matt(), ff(), ark(), LANGD, OPT, FFMPEG
from gen_fa2_sfx import LJUD, LJUD2

ROT = os.path.dirname(os.path.abspath(__file__))
ARB = os.path.join(ROT, "ut-fa2", "sfx")
RAW = os.path.join(ARB, "raw")
PROC = os.path.join(ARB, "proc")
GAMLA = os.path.join(ARB, "gamla")
SPEL = r"C:\GamesProjects\frostline-angler"
UT = os.path.join(SPEL, "audio", "sfx")
# Carls eget val 16 dec (riktig CC0-inspelning, ljudsidan): tagningarna görs men filen byts inte
BEHALL = {"sprattel"}
SMA = {"klick", "oppna", "stang", "sida", "rulle", "sank", "knarr", "hamta"}
# volymerna i js/sound.js före omgång 2 (fil → v)
GAMMAL_VOL = {"klick": 0.5, "oppna": 0.45, "stang": 0.4, "sida": 0.45, "fel": 0.5, "borr": 0.5, "hal": 0.5,
              "sank": 0.45, "napp": 0.6, "rulle": 0.35, "brast": 0.6, "plask": 0.55, "sprattel": 0.45, "hamta": 0.5,
              "knarr": 0.35, "ny_art": 0.6, "stjarna": 0.5, "mynt": 0.5, "kop": 0.55, "gava": 0.55, "bygg": 0.55,
              "rok": 0.5, "norrsken": 0.55, "zon": 0.55}
# miljöljud som ska ligga lägre än effekterna (knarr är bakgrund på isen)
EXTRA_DB = {"knarr": -3.0}


def momentan_max(p):
    """Högsta momentana ljudstyrkan (LUFS, 400 ms). Korta ljud fylls ut med tystnad så att fönstret får plats."""
    r = subprocess.run([fv.FFMPEG, "-hide_banner", "-nostats", "-i", p, "-af", "apad=pad_dur=0.6,ebur128=framelog=info",
                        "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    m = [float(x) for x in re.findall(r"M:\s*(-?[\d.]+)", r)]
    return max(m) if m else -70.0


def las(p, sr=44100):
    """Läs vilken ljudfil som helst (m4a också, som soundfile inte kan) som mono float32 via ffmpeg."""
    r = subprocess.run([fv.FFMPEG, "-hide_banner", "-loglevel", "error", "-i", p, "-ac", "1", "-ar", str(sr),
                        "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy(), sr


def topp(p):
    y, _ = las(p)
    return float(np.max(np.abs(y)))


class Domare:
    def __init__(self):
        import torch
        from transformers import ClapModel, ClapProcessor, ASTForAudioClassification, ASTFeatureExtractor
        self.torch = torch
        self.clap = ClapModel.from_pretrained("laion/clap-htsat-unfused").eval()
        self.cp = ClapProcessor.from_pretrained("laion/clap-htsat-unfused")
        self.ast = ASTForAudioClassification.from_pretrained("MIT/ast-finetuned-audioset-10-10-0.4593").eval()
        self.af = ASTFeatureExtractor.from_pretrained("MIT/ast-finetuned-audioset-10-10-0.4593")
        lab = self.ast.config.label2id
        self.tal = [lab[k] for k in ("Speech", "Male speech, man speaking", "Female speech, woman speaking",
                                     "Narration, monologue", "Conversation") if k in lab]

    @staticmethod
    def _sr(y, sr, ny):
        from scipy.signal import resample_poly
        from math import gcd
        g = gcd(sr, ny)
        return resample_poly(y, ny // g, sr // g).astype(np.float32)

    def bedom(self, y, sr, text):
        t = self.torch
        y48 = self._sr(y, sr, 48000)
        with t.inference_mode():
            a = self.cp(audio=[y48], text=[text], sampling_rate=48000, return_tensors="pt", padding=True)
            o = self.clap(**a)
            ae = o.audio_embeds / o.audio_embeds.norm(dim=-1, keepdim=True)
            te = o.text_embeds / o.text_embeds.norm(dim=-1, keepdim=True)
            clap = float((ae * te).sum())
            y16 = self._sr(y, sr, 16000)
            f = self.af(y16, sampling_rate=16000, return_tensors="pt")
            pr = t.sigmoid(self.ast(**f).logits)[0]
            tal = float(pr[self.tal].max()) if self.tal else 0.0
        return round(clap, 3), round(tal, 3)


def kort_text(nm):
    """Beskrivningen utan REN-tillägget (CLAP jämför med vad ljudet ÄR, inte hur det är inspelat)."""
    return (LJUD2.get(nm) or LJUD[nm])[0].split(", clean dry studio")[0]   # 2b: alla sex tagningar mot den enklare texten


def poang(nm, d):
    maxs = fv.LANGD[nm][0]
    p = -2.0 * d["tyst_andel"]
    p -= 3.0 * max(0.0, 0.25 * maxs - d["sek"])        # för kort: troligen bara en knäpp
    p += 0.5 * min(1.0, d["sek"] / maxs)
    p += 6.0 * d["clap"] - 4.0 * d["tal"]
    return round(p, 3)


def gamla():
    """Kopiera spelets nuvarande effekter till ut-fa2/sfx/gamla/ (görs en gång, före bytet)."""
    os.makedirs(GAMLA, exist_ok=True)
    for nm in GAMMAL_VOL:
        src, dst = os.path.join(UT, f"{nm}.m4a"), os.path.join(GAMLA, f"{nm}.m4a")
        if os.path.exists(src) and not os.path.exists(dst):
            shutil.copy2(src, dst)
    print("gamla:", len(os.listdir(GAMLA)), "filer i", GAMLA)


def auto():
    if not os.path.isdir(GAMLA):
        gamla()
    os.makedirs(PROC, exist_ok=True)
    dom = Domare()
    alla, filer = {}, {}
    for p in sorted(glob.glob(os.path.join(RAW, "*.wav"))):
        b = os.path.basename(p)[:-4]
        nm, k = b.rsplit("_", 1)
        if nm not in LJUD:
            continue
        maxs, loop = fv.LANGD[nm]
        raw, sr = sf.read(p)
        y = fv.behandla(raw, sr, maxs, loop, fv.OPT.get(nm))
        q = os.path.join(PROC, b + ".wav")
        sf.write(q, y, sr, subtype="PCM_16")
        d = fv.matt(raw, y, sr, loop)
        d["clap"], d["tal"] = dom.bedom(y, sr, kort_text(nm))
        d["poang"] = poang(nm, d)
        alla[b] = d
        filer.setdefault(nm, []).append((q, d))
        print(b, d, flush=True)
    # gamla filen bedöms på samma sätt, som jämförelse i val.json
    for nm in LJUD:
        g = os.path.join(GAMLA, f"{nm}.m4a")
        if os.path.exists(g):
            y, sr = las(g)
            c, t = dom.bedom(y, sr, kort_text(nm))
            alla[f"{nm}_gammal"] = {"clap": c, "tal": t}
    best = {}
    for b, d in alla.items():
        nm, k = b.rsplit("_", 1)
        if k == "gammal":
            continue
        if nm not in best or d["poang"] > alla[f"{nm}_{best[nm]}"]["poang"]:
            best[nm] = k
    try:
        namn = [n for n in LJUD if n in filer]
        for s in range(0, len(namn), 6):
            fv.ark(namn[s: s + 6], filer, os.path.join(ARB, f"ark_{s // 6 + 1}.png"))
    except Exception as e:   # matplotlib saknas: valet gäller ändå
        print("inget ark:", e)
    os.makedirs(UT, exist_ok=True)
    for nm in LJUD:
        if nm not in best:
            print("SAKNAS", nm)
            continue
        if nm in BEHALL:
            print("BEHÅLLS (Carls val):", nm)
            continue
        aac(os.path.join(PROC, f"{nm}_{best[nm]}.wav"), os.path.join(UT, f"{nm}.m4a"))
    json.dump({"val": best, "matt": alla}, open(os.path.join(ARB, "val.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("VALT:", " ".join(f"{n}={k}" for n, k in best.items()))
    vol()


def aac(src, dst):
    """AAC mono 72 kbit/s; AAC slår över toppen på korta ljud, så sänk tills toppen är ≤ −1 dBFS."""
    sank = 0.0
    for _ in range(4):
        fv.ff(["-i", src] + (["-af", f"volume={sank:.2f}dB"] if sank else []) +
              ["-ac", "1", "-c:a", "aac", "-b:a", "72k", "-movflags", "+faststart", dst])
        t = 20 * np.log10(topp(dst) + 1e-9)
        if t <= -0.9:
            break
        sank -= t + 1.0
    print(os.path.basename(dst), os.path.getsize(dst), "byte", flush=True)


def vol():
    gam = {}
    for nm, v in GAMMAL_VOL.items():
        p = os.path.join(GAMLA, f"{nm}.m4a")
        if os.path.exists(p):
            gam[nm] = momentan_max(p) + 20 * np.log10(v)
    mal = float(np.median([gam[n] for n in gam if n not in SMA]))
    mal_sma = mal - 3.0
    print(f"gamla i spelet: stora median {mal:.1f} LUFS (spridning {np.std([gam[n] for n in gam if n not in SMA]):.1f} dB), "
          f"små median {np.median([gam[n] for n in gam if n in SMA]):.1f} (spridning "
          f"{np.std([gam[n] for n in gam if n in SMA]):.1f} dB) → mål stora {mal:.1f}, små {mal_sma:.1f}")
    ut, info = {}, {}
    for nm in LJUD:
        p = os.path.join(UT, f"{nm}.m4a")
        if not os.path.exists(p):
            continue
        m = momentan_max(p)
        tgt = (mal_sma if nm in SMA else mal) + EXTRA_DB.get(nm, 0.0)
        v = min(10 ** ((tgt - m) / 20), 1.0)   # aldrig över filens egen nivå (toppen −1 dBFS)
        ut[nm] = round(v, 3)
        info[nm] = {"fil_lufs_max": round(m, 1), "mal": round(tgt, 1), "vol": ut[nm],
                    "i_spelet": round(m + 20 * np.log10(v), 1), "gammal_i_spelet": round(gam.get(nm, float("nan")), 1)}
        print(nm, info[nm])
    json.dump({"mal": mal, "mal_sma": mal_sma, "vol": ut, "info": info},
              open(os.path.join(ARB, "vol.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for grupp, sel in (("stora", lambda n: n not in SMA), ("små", lambda n: n in SMA)):
        ny = [info[n]["i_spelet"] - EXTRA_DB.get(n, 0) for n in info if sel(n)]
        ga = [gam[n] for n in info if sel(n) and n in gam]
        print(f"{grupp}: spridning i spelet nu {np.std(ny):.2f} dB (max−min {max(ny) - min(ny):.1f}), "
              f"förut {np.std(ga):.2f} dB (max−min {max(ga) - min(ga):.1f})")
    print("VOL =", json.dumps(ut, ensure_ascii=False))


def kontroll():
    fel = 0
    for nm in LJUD:
        p = os.path.join(UT, f"{nm}.m4a")
        if not os.path.exists(p):
            print("SAKNAS", nm); fel += 1; continue
        y, sr = las(p)
        sek, t = len(y) / sr, 20 * np.log10(np.max(np.abs(y)) + 1e-9)
        ok = sek <= fv.LANGD[nm][0] + 0.15 and t <= -0.5 and sek >= 0.03
        print(("ok " if ok else "FEL"), nm, f"{sek:.2f} s, topp {t:.1f} dBFS")
        fel += 0 if ok else 1
    print("kontroll:", "GRÖN" if not fel else f"{fel} fel")
    sys.exit(1 if fel else 0)


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    {"auto": auto, "kontroll": kontroll, "vol": vol, "gamla": gamla}.get(c, lambda: print(__doc__))()
