# -*- coding: utf-8 -*-
"""Hjälpfunktioner för gränssnittsgrafiken (C) i Frostline Angler: masker, 9-slice-kontroll, översiktsbilder."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *  # noqa: F401,F403
from common import P, C, CLEAR, new, px, col, rect, h, outline, save, preview, write_manifest, PREV, ASSETS  # noqa
from PIL import Image

# hörnrundningar: hur många pixlar som skärs bort per rad från hörnet
ROUND = {0: [], 1: [1], 2: [2, 1], 3: [3, 1, 1], 4: [4, 2, 1, 1], 5: [5, 3, 2, 1, 1], 6: [6, 4, 3, 2, 1, 1],
         8: [8, 5, 4, 3, 2, 1, 1, 1]}


def rmask(x, y, w, hh, r=0):
    """Pixlarna i en rundad rektangel. r = int eller (tl, tr, br, bl)."""
    if isinstance(r, int):
        r = (r, r, r, r)
    tl, tr, br, bl = [ROUND[k] for k in r]
    m = set()
    for j in range(hh):
        l = rr = 0
        if j < len(tl): l = max(l, tl[j])
        if j < len(tr): rr = max(rr, tr[j])
        jb = hh - 1 - j
        if jb < len(bl): l = max(l, bl[jb])
        if jb < len(br): rr = max(rr, br[jb])
        for i in range(l, w - rr):
            m.add((x + i, y + j))
    return m


def disc(cx, cy, rx, ry=None):
    """Fylld ellips/cirkel; mitten får vara ett halvtal."""
    ry = rx if ry is None else ry
    m = set()
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                m.add((x, y))
    return m


def erode(m, n=1):
    for _ in range(n):
        m = {(x, y) for (x, y) in m if (x + 1, y) in m and (x - 1, y) in m and (x, y + 1) in m and (x, y - 1) in m}
    return m


def ring(m):
    return m - erode(m)


def edge(m, side):
    dx, dy = {'t': (0, -1), 'b': (0, 1), 'l': (-1, 0), 'r': (1, 0)}[side]
    return {(x, y) for (x, y) in m if (x + dx, y + dy) not in m}


def shift(m, dx, dy):
    return {(x + dx, y + dy) for (x, y) in m}


def paint(im, m, c):
    c = col(c)
    for (x, y) in m:
        if 0 <= x < im.width and 0 <= y < im.height:
            im.putpixel((x, y), c)


def mix(c1, c2, t=0.5):
    a, b = col(c1), col(c2)
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def line(im, x0, y0, x1, y1, c):
    n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(n + 1):
        t = i / max(1, n)
        px(im, round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), c)


def lpts(x0, y0, x1, y1):
    n = max(abs(x1 - x0), abs(y1 - y0))
    return {(round(x0 + (x1 - x0) * i / max(1, n)), round(y0 + (y1 - y0) * i / max(1, n))) for i in range(n + 1)}


def grid(im, x, y, rows, legend):
    """Teckenrutnät: '.' och ' ' = genomskinligt."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in '. ':
                continue
            px(im, x + i, y + j, legend[ch])


def solid(im):
    return {(x, y) for y in range(im.height) for x in range(im.width) if im.getpixel((x, y))[3]}


def nine(src, sl, w, hh, tile=False):
    """Dra ut en 9-slice till w×hh på samma sätt som spelet (js/ui.js nine)."""
    out = new(w, hh)
    sw, sh = src.size
    sx = min(sl, (sw - 1) // 2, w >> 1); sy = min(sl, (sh - 1) // 2, hh >> 1)
    mw, mh = sw - 2 * sx, sh - 2 * sy
    cw, ch = max(0, w - 2 * sx), max(0, hh - 2 * sy)

    def put(sx0, sy0, sw0, sh0, dx, dy, dw, dh):
        if sw0 <= 0 or sh0 <= 0 or dw <= 0 or dh <= 0:
            return
        part = src.crop((sx0, sy0, sx0 + sw0, sy0 + sh0))
        if (dw, dh) != (sw0, sh0):
            part = part.resize((dw, dh), Image.NEAREST)
        out.alpha_composite(part, (dx, dy))

    put(0, 0, sx, sy, 0, 0, sx, sy); put(sw - sx, 0, sx, sy, w - sx, 0, sx, sy)
    put(0, sh - sy, sx, sy, 0, hh - sy, sx, sy); put(sw - sx, sh - sy, sx, sy, w - sx, hh - sy, sx, sy)
    if tile:
        for dx in range(0, cw, mw):
            q = min(mw, cw - dx)
            put(sx, 0, q, sy, sx + dx, 0, q, sy); put(sx, sh - sy, q, sy, sx + dx, hh - sy, q, sy)
        for dy in range(0, ch, mh):
            r = min(mh, ch - dy)
            put(0, sy, sx, r, 0, sy + dy, sx, r); put(sw - sx, sy, sx, r, w - sx, sy + dy, sx, r)
            for dx in range(0, cw, mw):
                q = min(mw, cw - dx)
                put(sx, sy, q, r, sx + dx, sy + dy, q, r)
        return out
    put(sx, 0, mw, sy, sx, 0, cw, sy); put(sx, sh - sy, mw, sy, sx, hh - sy, cw, sy)
    put(0, sy, sx, mh, 0, sy, sx, ch); put(sw - sx, sy, sx, mh, w - sx, sy, sx, ch)
    put(sx, sy, mw, mh, sx, sy, cw, ch)
    return out


def stretch_ok(src, sl):
    """Utdragna (ej kaklade) 9-slice: mitten måste vara likadan längs utdragsriktningen."""
    sw, sh = src.size; p = src.load(); bad = []
    sx = min(sl, (sw - 1) // 2); sy = min(sl, (sh - 1) // 2)
    for y in range(sh):
        if len({p[x, y] for x in range(sx, sw - sx)}) > 1:
            bad.append('rad %d' % y)
    for x in range(sw):
        if len({p[x, y] for y in range(sy, sh - sy)}) > 1:
            bad.append('kol %d' % x)
    return bad


def sheet(name, items, scale=4, cols=8, bgs=('#e8f1f7', '#14213d', '#4a6fa5'), pad=3):
    """Översiktsbild: samma bilder på flera bakgrunder (ljus snö, polarnatt, isblått)."""
    os.makedirs(PREV, exist_ok=True)
    cw = max(i.width for i in items) + pad; ch = max(i.height for i in items) + pad
    n = min(cols, len(items)); rows = (len(items) + cols - 1) // cols
    bw = cw * n + pad; bh = ch * rows + pad
    out = Image.new('RGBA', (bw, bh * len(bgs)))
    for b, bg in enumerate(bgs):
        blk = Image.new('RGBA', (bw, bh), h(bg))
        for k, im in enumerate(items):
            blk.alpha_composite(im, (pad + (k % cols) * cw, pad + (k // cols) * ch))
        out.paste(blk, (0, b * bh))
    out = out.resize((out.width * scale, out.height * scale), Image.NEAREST)
    p = os.path.join(PREV, name + '.png')
    out.convert('RGB').save(p)
    return p


def check_alpha(im, name):
    bad = sum(1 for p in im.getdata() if p[3] not in (0, 255))
    if bad:
        raise ValueError('%s har %d halvgenomskinliga pixlar' % (name, bad))


def rnd(seed):
    """Liten deterministisk slumpgenerator (samma bild varje körning)."""
    s = [seed * 2654435761 % 4294967296 or 1]

    def r():
        s[0] = (s[0] * 1103515245 + 12345) % 2147483648
        return s[0] / 2147483648
    return r
