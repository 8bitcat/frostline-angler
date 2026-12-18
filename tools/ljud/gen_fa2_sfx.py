"""FROSTLINE ANGLER omgång 2 (18 dec 2026, Carls «Gör om ljudeffekterna») — ljudeffekter med Stable Audio Open 1.0 (lokalt på grafikkortet, inga nycklar).
Kopia av gen_rg_sfx.py. Namnen = filerna i frostline-angler/audio/sfx/ (<namn>.m4a).
Stämning: mysigt isfiske (is, trä, vante, rulle, plask, klocka, nyckelharpa). Inget elektroniskt, inga röster.

  python santa_kor.py venv/Scripts/python.exe gen_fa_sfx.py              alla, 3 varianter → ut-fa/sfx/raw/<namn>_<k>.wav
  python santa_kor.py venv/Scripts/python.exe gen_fa_sfx.py klick pling  bara de namngivna
  --n 3  varianter, --steg 120  diffusionssteg, --fran 4  första variantnumret (nytt frö), --om gör om färdiga
  --torr  skriv bara ut vad som skulle genereras (ingen torch, ingen modell, inget lås)

Licens: Stability AI Community License — fritt kommersiellt bruk under 1 MUSD i årsintäkter; ljuden är våra.
Låset heavy.lock tas PER LJUD (DELA-GRAFIKKORTET.md), 5 s paus mellan ljuden. fa_valj.py trimmar, väljer och kodar.
Köns radnummer för Kontrolltornet kommer från kedjan (FA_KO_NR eller JOBB_KO_NR från `jobb.mjs kor`), annars letas
raden «Frostline-ljud» upp i KO.md.
"""
import os
import sys
import json
import time
import gc

ROT = os.path.dirname(os.path.abspath(__file__))
UT = os.path.join(ROT, "ut-fa2", "sfx", "raw")
NEG_SFX = ("low quality, music, melody, speech, voice, talking, singing, distorted, muffled, noise hiss, reverb tail, "
           "electronic, synthesizer, buzzer, harsh")
NEG_MUS = ("low quality, speech, voice, talking, singing, vocals, choir, distorted, muffled, out of tune, harsh, "
           "electronic, synthesizer, drums")
NEG_FOLEY = "low quality, music, melody, speech, voice, talking, singing, distorted, muffled, electronic, synthesizer"
NEG_AMB = ("low quality, music, melody, speech, voice, talking, singing, distorted, clipping, beeping, electronic, "
           "thunder, wind gusts, traffic")

# namn: (prompt, sekunder att generera, negativ). Omgång 2: varje prompt säger «single», «dry», «clean» och «no
# background», så att tagningarna blir korta och rena (omgång 1 hade sus och eftersläntrare på flera ljud).
REN = ", clean dry studio recording, no background noise, isolated"
LJUD = {
    # gränssnittet (trä, vante, isstuga, papper)
    "klick": ("One single short soft tap of a fingertip on a small wooden button, warm muted wooden click" + REN, 1, NEG_SFX),
    "oppna": ("A small wooden cupboard door opening, one short soft creak of a hinge, cosy cabin foley" + REN, 1, NEG_FOLEY),
    "stang": ("A small wooden cupboard door closing, one soft wooden thud with a tiny latch click, cosy cabin foley" + REN,
              1, NEG_FOLEY),
    "sida": ("One page of a thick paper journal being turned, a single soft crisp paper flip" + REN, 1, NEG_FOLEY),
    "fel": ("One soft dull low knock on a thick block of ice, a single short muted friendly thunk" + REN, 1, NEG_SFX),
    # isfisket
    "borr": ("A hand ice auger drilling into thick lake ice, crunchy rhythmic grinding scrape of steel blades cutting "
             "ice, close up foley" + REN, 3, NEG_FOLEY),
    "hal": ("An ice auger breaking through lake ice, one crunchy crack followed by a short gurgling slosh of cold water "
            "rising in the hole, close up foley" + REN, 2, NEG_FOLEY),
    "sank": ("A small lead fishing sinker dropping into a narrow ice hole, one small soft water plop, close up" + REN,
             1, NEG_SFX),
    "napp": ("A tiny brass bell on an ice fishing rod tip jingling quickly three times, small bright clear jingle, close "
             "up" + REN, 1, NEG_SFX),
    "rulle": ("A small fishing reel handle being cranked, a short burst of quick fine ratchet clicks, close up foley" + REN,
              1, NEG_FOLEY),
    "brast": ("A thin taut nylon fishing line snapping, one short sharp twang and whip, close up foley" + REN, 1, NEG_FOLEY),
    "plask": ("A fish pulled up out of an ice hole, one lively short water splash with a few drips, close up foley" + REN,
              1, NEG_FOLEY),
    "sprattel": ("A small fish flopping three times on packed snow, soft wet slaps, close up foley" + REN, 1, NEG_FOLEY),
    "hamta": ("A wet fishing line pulled up quickly by hand, one soft swish of line and a small drip, close up foley" + REN,
              1, NEG_FOLEY),
    "knarr": ("Frozen lake ice creaking and groaning in the cold, one deep resonant low ice crack with a soft boom, calm "
              "field recording, no wind", 3, NEG_AMB),
    # toner och belöningar (klocka, celesta, glas, trä)
    "ny_art": ("A new discovery, one soft warm celesta chime rising in two notes with a gentle shimmer, delicate and "
               "cosy" + REN, 2, NEG_MUS),
    "stjarna": ("One single bright small bell strike, a clear triangle ding with a soft shimmer, gentle" + REN, 2, NEG_MUS),
    "mynt": ("A few small coins dropping into a tin box, three soft bright metallic clinks, close up" + REN, 1, NEG_SFX),
    "kop": ("A small brass shop counter bell rung once, one warm clear ding followed by a coin clink, cosy, close up" + REN,
            2, NEG_SFX),
    "gava": ("A small gift box opened, a soft paper rustle followed by a gentle sparkling chime of small glass bells, "
             "magical and cosy" + REN, 2, NEG_MUS),
    "bygg": ("Building a wooden cabin, three soft hammer knocks on a wooden plank, cosy close up foley" + REN, 2, NEG_FOLEY),
    "rok": ("A small wood fire in a smokehouse catching, a soft whoosh of flame and gentle crackling, close up foley" + REN,
            2, NEG_FOLEY),
    "norrsken": ("Northern lights appearing, a soft airy rising shimmer of glass bells and celesta, dreamy and calm" + REN,
                 3, NEG_MUS),
    "zon": ("Short warm fanfare for a new area unlocked, a gentle acoustic guitar strum with rising glockenspiel notes, "
            "peaceful and hopeful, Nordic folk, ends on a major chord" + REN, 4, NEG_MUS),
}


# Omgång 2b (tagning 4–6, --fran 4): enklare prompter för de åtta som CLAP gav lägre poäng än de gamla ljuden
LJUD2 = {
    "hal": ("Lake ice cracking open, one crunchy ice crack followed by a short slosh of water, close up foley" + REN, 2, NEG_FOLEY),
    "hamta": ("A fishing line pulled quickly out of water, a short wet swish with a few water drips, close up foley" + REN,
              1, NEG_FOLEY),
    "gava": ("A gentle sparkling magical chime, small glass bells twinkling upward, cosy and warm" + REN, 2, NEG_MUS),
    "fel": ("One single soft dull wooden thud, a short muted low knock on wood" + REN, 1, NEG_SFX),
    "oppna": ("An old wooden door opening, one short squeaky creak of a hinge, close up foley" + REN, 1, NEG_FOLEY),
    "norrsken": ("Soft magical shimmering chimes slowly rising, glass bells and celesta with an airy sparkle, dreamy"
                 + REN, 3, NEG_MUS),
    "borr": ("A hand ice auger drilling through ice, crunchy grinding and scraping of ice shavings, close up foley" + REN,
             3, NEG_FOLEY),
    "plask": ("A fish splashing out of water, one short wet splash with drips, close up foley" + REN, 1, NEG_FOLEY),
}


LOCK = r"D:\GamesProjects\_lock\heavy.lock"   # delat; tas PER LJUD enligt ai-ljud/DELA-GRAFIKKORTET.md


def _pid_alive(pid):
    import subprocess
    try:
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
        return str(pid) in out
    except Exception:
        return True


def lock():
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    w = 0
    while True:
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            with os.fdopen(fd, "w") as f:
                json.dump({"pid": os.getpid(), "label": "frostline sfx omgång 2 (stable audio)", "t": time.time()}, f)
            return
        except (FileExistsError, PermissionError):   # PermissionError: filen håller på att raderas (Windows)
            info = {}
            if w % 100 == 0:   # dött/gammalt lås: kolla var 10:e s (tasklist är långsamt)
                try:
                    info = json.load(open(LOCK))
                    if time.time() - info.get("t", 0) > 3 * 3600 or not _pid_alive(int(info.get("pid", 0))):
                        os.remove(LOCK)
                        continue
                except Exception:
                    info = {}
            if w % 3000 == 0:
                print(f"väntar på låset ({info.get('label', '?')}) {w // 600} min", flush=True)
            time.sleep(0.1)   # tätt (var 0,1 s), annars svälter den som väntar (DELA-GRAFIKKORTET.md)
            w += 1


def unlock():
    try:
        if json.load(open(LOCK)).get("pid") == os.getpid():
            os.remove(LOCK)
    except Exception:
        pass


def vram_vanta(gb, max_s):
    """Vänta (med låset) tills grafikkortet har gb ledigt; False efter max_s sekunder."""
    import subprocess
    t = 0
    while True:
        try:
            u, tot = [float(v) for v in subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"],
                capture_output=True, text=True).stdout.strip().splitlines()[0].split(",")]
            fri = (tot - u) / 1024
        except Exception:
            return True
        if fri >= gb:
            return True
        if t >= max_s:
            return False
        if t % 120 == 0:
            print(f"har låset, väntar på grafikminne ({fri:.1f} GB ledigt)", flush=True)
        time.sleep(5)
        t += 5


def ko_nr():
    """Vårt radnummer i kön (KO.md), för framstegen. Från kedjan (FA_KO_NR/JOBB_KO_NR) eller raden «Frostline-ljud»."""
    for v in ("FA_KO_NR", "JOBB_KO_NR"):   # kedjan eller `jobb.mjs kor`
        if os.environ.get(v, "").isdigit():
            return int(os.environ[v])
    import re
    try:
        for rad in open(r"D:\GamesProjects\_lock\KO.md", encoding="utf-8").read().splitlines():
            m = re.match(r"\|\s*(\d+)\s*\|.*Frostline-ljud 2", rad)
            if m:
                return int(m.group(1))
    except Exception:
        pass
    return None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 3
    steg = int(sys.argv[sys.argv.index("--steg") + 1]) if "--steg" in sys.argv else 120
    fran = int(sys.argv[sys.argv.index("--fran") + 1]) if "--fran" in sys.argv else 1
    par = int(sys.argv[sys.argv.index("--par") + 1]) if "--par" in sys.argv else 1   # varianter per omgång (3 dödades av minnesvakten 2026-12-13, mäts i KO #13)
    args = [a for a in args if not a.isdigit()]
    if fran >= 4:   # omgång 2b: de nya prompterna
        LJUD.update(LJUD2)
        namn = args or list(LJUD2)
    else:
        namn = args or list(LJUD)
    om = "--om" in sys.argv     # annars hoppas färdiga varianter över (återupptag efter paus)
    fil = lambda nm, k: os.path.join(UT, f"{nm}_{k}.wav")
    namn = [nm for nm in namn if om or not all(os.path.exists(fil(nm, fran + k)) for k in range(n))]
    print("att göra:", " ".join(namn), flush=True)
    if not namn:
        return
    if "--torr" in sys.argv:   # ingen torch, ingen modell, inget lås
        for nm in namn:
            prompt, gen, neg = LJUD[nm]
            print(f"TORR {nm}_{fran}..{fran + n - 1}.wav  {gen} s  -> {fil(nm, fran)}\n       prompt: {prompt}")
        print(f"TORR totalt {len(namn)} ljud x {n} varianter")
        return
    import soundfile as sf
    import torch
    from diffusers import StableAudioPipeline
    os.makedirs(UT, exist_ok=True)
    # Modellen ligger i datorns minne (cpu_offload, ~3 GB) och bara den del som räknar flyttas till kortet.
    # Helt på kortet spillde den över i datorns minne (WDDM) när andra spels modeller låg kvar där (uppmätt 8–9 GB).
    pipe = StableAudioPipeline.from_pretrained("stabilityai/stable-audio-open-1.0", torch_dtype=torch.float16)
    import ljudkort   # hela modellen på kortet när det finns plats (Carl 2026-12-13), annars offload
    plats = ljudkort.placera(pipe)
    pipe.set_progress_bar_config(disable=True)
    sr = pipe.vae.sampling_rate
    lp = os.path.join(UT, "ljud.json")
    for nm in namn:
        prompt, gen, neg = LJUD[nm]
        seed = 91000 + sum(map(ord, nm)) * 13 + (0 if fran == 1 else 7919 * fran)
        t0 = time.time()
        while True:
            lock()
            if vram_vanta(1.5 if plats == "kort" else 3.5, 600):
                break
            unlock()
            print("för lite grafikminne på 10 min, släpper låset en stund", flush=True)
            time.sleep(60)
        try:
            for k0 in range(0, n, par):   # omgången som börjar på variant k0 får fröet seed + k0
                m = min(par, n - k0)
                if not om and all(os.path.exists(fil(nm, fran + k0 + j)) for j in range(m)):
                    continue
                g = torch.Generator("cpu").manual_seed(seed + k0)
                with torch.inference_mode():
                    ut = pipe(prompt, negative_prompt=neg, num_inference_steps=steg, audio_end_in_s=float(gen),
                              num_waveforms_per_prompt=m, generator=g).audios
                for j in range(m):
                    x = ut[j].float().cpu().numpy()[:, : int(gen * sr)].T
                    sf.write(fil(nm, fran + k0 + j), x, sr, subtype="FLOAT")
                del ut
                torch.cuda.empty_cache()
        finally:
            gc.collect()
            torch.cuda.empty_cache()
            unlock()
        print(f"ok {nm} ({time.time() - t0:.0f} s)", flush=True)
        try:   # Kontrolltornet: 3 låtar + ljuden (KO.md regel 7)
            sys.path.insert(0, r"D:\GamesProjects\_lock")
            from framsteg import framsteg
            klara = sum(all(os.path.exists(fil(x, fran + k)) for k in range(n)) for x in LJUD)
            nr = ko_nr()
            if nr:
                framsteg("gpu", nr, klart=klara, totalt=len(LJUD), enhet="ljud", steg=f"Stable Audio: Frostline omgång 2, {nm}")
        except Exception:
            pass
        logg = json.load(open(lp, encoding="utf-8")) if os.path.exists(lp) else {}
        e = logg.get(nm, {})
        e.update({"modell": "stabilityai/stable-audio-open-1.0", "prompt": prompt, "negativ": neg, "sek": gen,
                  "steg": steg, "per_omgang": par})
        e.setdefault("frön", {})[f"{fran}-{fran + n - 1}"] = seed
        logg[nm] = e
        with open(lp, "w", encoding="utf-8") as f:
            json.dump(logg, f, ensure_ascii=False, indent=1)
        time.sleep(5)   # ge den som väntar på låset en chans (minst 5 s, DELA-GRAFIKKORTET.md)


if __name__ == "__main__":
    main()
