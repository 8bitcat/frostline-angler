# -*- coding: utf-8 -*-
"""Gemensamma hjälpmedel för pixelgrafiken i Frostline Angler (alla tre grafiker importerar den här).
Stilen är Drömgården-stilen sedan 2026-12-15: paletten P, sel-out-konturen i outline() och inga ditherövergångar.

    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    from common import *
"""
import os, json
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ASSETS = os.path.join(ROOT, 'assets')
PREV = os.path.join(ASSETS, '_preview')


def h(s, a=255):
    s = s.lstrip('#')
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


# ---------- paletten: Drömgården-stilen (D:\GamesProjects\grafikstilar\dromgarden\README.md), 2026-12-15 ----------
# Varmt: brunlila kontur (aldrig svart), gräddvitt i stället för vitt, grönt som drar åt gult, inga kallgrå toner.
# Nycklarna är desamma som förut, så att all ritkod fungerar oförändrad. FORE = de gamla kalla tonerna (för
# tools/pix/dromgarden_js.py, som byter samma färger i js/).
FORE = {
    'ink': '#14213d', 'ink2': '#0b1428', 'inkwarm': '#3a2316', 'inkgreen': '#123a33',
    'n1': '#f8fbfe', 'n2': '#e8f1f7', 'n3': '#c3d6e6', 'n4': '#9cb8d3', 'n5': '#7393bd', 'n6': '#4a6fa5',
    'n7': '#2f4b7c', 'n8': '#1f3159', 'n9': '#14213d',
    'w1': '#eefcff', 'w2': '#bfeaf5', 'w3': '#86cfe6', 'w4': '#4fa6cf', 'w5': '#2e78ab', 'w6': '#1d4f80', 'w7': '#123561',
    'r1': '#ffd2c2', 'r2': '#ff9e85', 'r3': '#ff6b4a', 'r4': '#d9452f', 'r5': '#a12f24', 'r6': '#651d1a',
    'a1': '#e2fff0', 'a2': '#b4fbd8', 'a3': '#7cf2b5', 'a4': '#3fcf8f', 'a5': '#22966b', 'a6': '#145e48',
    'p1': '#f1dcff', 'p2': '#d4a8ff', 'p3': '#b07cf0', 'p4': '#8352c9', 'p5': '#58359a',
    'b1': '#f3d3a6', 'b2': '#d9a86c', 'b3': '#b5793f', 'b4': '#8a552b', 'b5': '#5e3820', 'b6': '#3a2316',
    'y1': '#fff4c2', 'y2': '#ffe08a', 'y3': '#ffc14d', 'y4': '#e0962c', 'y5': '#a8661c',
    'sv1': '#ffffff', 'sv2': '#dfe6ee', 'sv3': '#b2bfcc', 'sv4': '#7f8ea0', 'sv5': '#56627a',
    'g1': '#e6f2a6', 'g2': '#bcd66a', 'g3': '#8fae45', 'g4': '#5f7d2f', 'g5': '#3b5220', 'g6': '#25361a',
    'f1': '#6f9c7a', 'f2': '#4b7a5c', 'f3': '#2f5844', 'f4': '#1d3b30',
}
P = {
    # konturer: Drömgårdens brunlila (sel-out görs i outline(), se nedan)
    'ink': '#2a1c1e', 'ink2': '#1c1a30', 'inkwarm': '#2a1c1e', 'inkgreen': '#2a1c1e',
    # snö (gräddvitt) → skugga (skiffer/blått) → polarnatt (blålila): n1 ljusast … n9 mörkast
    'n1': '#fff8ec', 'n2': '#eef0ea', 'n3': '#cddce6', 'n4': '#a4bed4', 'n5': '#7896b4', 'n6': '#56719a',
    'n7': '#3c4c78', 'n8': '#2c3058', 'n9': '#221e3c',
    # is och vatten (Drömgårdens vatten-ramp)
    'w1': '#e4f8f4', 'w2': '#a8e4f0', 'w3': '#6cc4e4', 'w4': '#3e9ad0', 'w5': '#2a70b0', 'w6': '#1e4c84', 'w7': '#1a3462',
    # stugrött (röd + tegel)
    'r1': '#ffd8c4', 'r2': '#ff9a84', 'r3': '#e8604c', 'r4': '#c23e3a', 'r5': '#8c2636', 'r6': '#5a1c26',
    # norrsken och grönt i gränssnittet (gräs-rampen: grönt drar åt gult)
    'a1': '#eaffc8', 'a2': '#c8f08a', 'a3': '#a8d65a', 'a4': '#86c04a', 'a5': '#4c8a36', 'a6': '#2e5a2c',
    # norrsken lila (lila-rampen)
    'p1': '#f0d8f8', 'p2': '#e0b8f0', 'p3': '#a874d0', 'p4': '#7a4ca8', 'p5': '#52307c',
    # trä (trä-rampen)
    'b1': '#f4d4a0', 'b2': '#e8b878', 'b3': '#c98e52', 'b4': '#a46a3a', 'b5': '#7c4a2a', 'b6': '#56321e',
    # lykta / guld / mynt (gul-rampen)
    'y1': '#fff6cc', 'y2': '#fff0a0', 'y3': '#f6d050', 'y4': '#d8a030', 'y5': '#a87020',
    # fjäll / silver (sten-rampen, varm)
    'sv1': '#fff8ec', 'sv2': '#e4dccc', 'sv3': '#c0b6a4', 'sv4': '#948a7c', 'sv5': '#645e58',
    # gröngul (abborre, vass)
    'g1': '#e6f0a0', 'g2': '#c4e070', 'g3': '#a8d65a', 'g4': '#67a63e', 'g5': '#4c8a36', 'g6': '#2e4a26',
    # gran
    'f1': '#5e9a4e', 'f2': '#4c8a36', 'f3': '#386c2e', 'f4': '#244a24',
}
C = {k: h(v) for k, v in P.items()}
CLEAR = (0, 0, 0, 0)


def new(w, hh, fill=CLEAR):
    return Image.new('RGBA', (w, hh), fill)


def px(im, x, y, c):
    """Sätt en pixel (c = färgnamn ur P, hexsträng eller tuple). Utanför bilden = ingenting."""
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col(c))


def col(c):
    if isinstance(c, tuple):
        return c
    if c in C:
        return C[c]
    return h(c)


def rect(im, x, y, w, hh, c):
    c = col(c)
    for yy in range(max(0, y), min(im.height, y + hh)):
        for xx in range(max(0, x), min(im.width, x + w)):
            im.putpixel((xx, yy), c)


def grid(im, x, y, rows, legend):
    """Rita ett teckenrutnät: rows = lista av strängar, legend = {tecken: färg}; '.' och ' ' = genomskinligt."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in '. ':
                continue
            px(im, x + i, y + j, legend[ch])


KONTUR = (0x2a, 0x1c, 0x1e)


def selout(n):
    """Drömgårdens sel-out: grannfärgen × 0,42, blandad 40 % mot #2a1c1e. Aldrig svart."""
    return tuple(int(round(n[i] * 0.42 * 0.6 + KONTUR[i] * 0.4)) for i in range(3)) + (255,)


def is_ink(c):
    """Mörka konturtoner (ink, ink2, inkwarm, inkgreen, b6) byts mot sel-out; andra konturfärger lämnas."""
    c = col(c)[:3]
    return c in {col(k)[:3] for k in ('ink', 'ink2', 'inkwarm', 'inkgreen', 'b6')}


def outline(im, c='ink', diagonal=False, wrap=False):
    """Lägg en 1 px kontur runt allt som inte är genomskinligt (ritar bara på genomskinliga pixlar).
    Är c en mörk konturton blir konturen sel-out: en mörkare ton av färgen innanför (Drömgården-stilen)."""
    sel = is_ink(c)
    c = col(c)
    src = im.copy(); w, hh = im.size; a = src.load(); out = im.load()
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if diagonal else [])
    for y in range(hh):
        for x in range(w):
            if a[x, y][3] != 0:
                continue
            for dx, dy in nb:
                xx, yy = x + dx, y + dy
                if wrap:
                    xx %= w
                if 0 <= xx < w and 0 <= yy < hh and a[xx, yy][3] != 0:
                    out[x, y] = selout(a[xx, yy]) if sel else c
                    break
    return im


def strip(frames):
    """Sätt ihop lika stora bildrutor till en vågrät remsa."""
    w, hh = frames[0].size
    out = new(w * len(frames), hh)
    for i, f in enumerate(frames):
        out.alpha_composite(f, (i * w, 0))
    return out


def save(im, rel):
    """Spara under assets/<rel> (skapar mappen)."""
    p = os.path.join(ASSETS, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p)
    return rel.replace('\\', '/')


def preview(name, images, scale=4, cols=8, bg='#5b7f99', pad=4):
    """Översiktsbild assets/_preview/<name>.png: bilderna i ett rutnät, förstorade (titta på den med Read!)."""
    os.makedirs(PREV, exist_ok=True)
    cw = max(i.width for i in images) + pad; ch = max(i.height for i in images) + pad
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new('RGBA', (cw * min(cols, len(images)) + pad, ch * rows + pad), h(bg))
    for n, im in enumerate(images):
        sheet.alpha_composite(im, (pad + (n % cols) * cw, pad + (n // cols) * ch))
    sheet = sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST)
    p = os.path.join(PREV, name + '.png')
    sheet.convert('RGB').save(p)
    return p


def write_manifest(letter, data):
    """assets/manifest-<letter>.json (a = miljö, b = figurer, c = gränssnitt)."""
    p = os.path.join(ASSETS, 'manifest-%s.json' % letter)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    return p
