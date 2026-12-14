# -*- coding: utf-8 -*-
"""Gemensamma hjälpmedel för pixelgrafiken i Frostline Angler (alla tre grafiker importerar den här).
ÄNDRA INTE filen (den delas) – lägg egna hjälpfunktioner i din egen mapp (tools/pix/a|b|c).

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


# ---------- paletten (håll dig till den; enstaka mellantoner får läggas till) ----------
# Konceptets fem färger: #14213d (polarnatt), #4a6fa5 (isblått), #e8f1f7 (snö), #ff6b4a (stugrött), #7cf2b5 (norrsken)
P = {
    # konturer (aldrig ren svart)
    'ink': '#14213d', 'ink2': '#0b1428', 'inkwarm': '#3a2316', 'inkgreen': '#123a33',
    # natt / snö / skugga (himmel, snö, skuggor): n1 ljusast … n8 = ink
    'n1': '#f8fbfe', 'n2': '#e8f1f7', 'n3': '#c3d6e6', 'n4': '#9cb8d3', 'n5': '#7393bd', 'n6': '#4a6fa5',
    'n7': '#2f4b7c', 'n8': '#1f3159', 'n9': '#14213d',
    # is och vatten
    'w1': '#eefcff', 'w2': '#bfeaf5', 'w3': '#86cfe6', 'w4': '#4fa6cf', 'w5': '#2e78ab', 'w6': '#1d4f80', 'w7': '#123561',
    # stugrött / korall
    'r1': '#ffd2c2', 'r2': '#ff9e85', 'r3': '#ff6b4a', 'r4': '#d9452f', 'r5': '#a12f24', 'r6': '#651d1a',
    # norrsken grönt
    'a1': '#e2fff0', 'a2': '#b4fbd8', 'a3': '#7cf2b5', 'a4': '#3fcf8f', 'a5': '#22966b', 'a6': '#145e48',
    # norrsken lila
    'p1': '#f1dcff', 'p2': '#d4a8ff', 'p3': '#b07cf0', 'p4': '#8352c9', 'p5': '#58359a',
    # trä (stuga, kiosk, brygga)
    'b1': '#f3d3a6', 'b2': '#d9a86c', 'b3': '#b5793f', 'b4': '#8a552b', 'b5': '#5e3820', 'b6': '#3a2316',
    # lykta / guld / mynt
    'y1': '#fff4c2', 'y2': '#ffe08a', 'y3': '#ffc14d', 'y4': '#e0962c', 'y5': '#a8661c',
    # fjäll / silver
    'sv1': '#ffffff', 'sv2': '#dfe6ee', 'sv3': '#b2bfcc', 'sv4': '#7f8ea0', 'sv5': '#56627a',
    # gröngul (abborre, vass, granar)
    'g1': '#e6f2a6', 'g2': '#bcd66a', 'g3': '#8fae45', 'g4': '#5f7d2f', 'g5': '#3b5220', 'g6': '#25361a',
    # gran (mörkgröna barr i snö)
    'f1': '#6f9c7a', 'f2': '#4b7a5c', 'f3': '#2f5844', 'f4': '#1d3b30',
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


def outline(im, c='ink', diagonal=False):
    """Lägg en 1 px kontur runt allt som inte är genomskinligt (ritar bara på genomskinliga pixlar)."""
    c = col(c)
    src = im.copy(); w, hh = im.size; a = src.load(); out = im.load()
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if diagonal else [])
    for y in range(hh):
        for x in range(w):
            if a[x, y][3] != 0:
                continue
            for dx, dy in nb:
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < hh and a[xx, yy][3] != 0:
                    out[x, y] = c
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
