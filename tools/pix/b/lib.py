# -*- coding: utf-8 -*-
"""Hjälpfunktioner för grafiker B (figurerna och fiskarna) i Frostline Angler. Bygger på common.py (ändras inte)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *  # noqa
from PIL import Image

# Enstaka mellantoner (tillåtna enligt specen) – bara för B.
EXTRA = {
    'sk1': '#ffe2c8', 'sk2': '#f6bf98', 'sk3': '#d98d6a',     # hud
    'hr1': '#e9eef2', 'hr2': '#bcc6d0', 'hr3': '#8a96a6',     # grått/vitt hår och skägg
    'pa1': '#565a6b', 'pa2': '#3a3d4d',                       # byxor
    # fiskfärger
    'ol1': '#c7c46a', 'ol2': '#8c9a45', 'ol3': '#5c6b30', 'ol4': '#3c4a22',   # oliv (abborre, gädda, sutare)
    'br1': '#d9b26a', 'br2': '#b58a45', 'br3': '#7d5c2e', 'br4': '#4f3a1f',   # brons/brun (braxen, lake, simpa)
    'pk1': '#ffe1ee', 'pk2': '#ffb3cf', 'pk3': '#f07aa6',                   # rosa (mask, solmört)
    'or1': '#ffcf8a', 'or2': '#ff9f45', 'or3': '#e0662a',                   # orange (rödingens buk, räka)
    'st1': '#c9d1da', 'st2': '#97a3b2', 'st3': '#66727f', 'st4': '#3e4752',   # stålgrått (järngös)
    'sh1': '#4a4f68', 'sh2': '#2e3148', 'sh3': '#1c1e30',                   # skugga (skuggöring)
    'gh1': '#f3f7fb', 'gh2': '#dde6f0', 'gh3': '#bccbdb',                   # spöke
    # 1.1 Ishavsfjorden
    'sg1': '#a9b8ae', 'sg2': '#71857a', 'sg3': '#4b5d55', 'sg4': '#2f3d38',   # gröngrått (sej)
    'gs1': '#a69c90', 'gs2': '#7d746b', 'gs3': '#5b544e', 'gs4': '#3e3935',   # gråbrunt (ishavshajen)
    'tb1': '#f2c9a0', 'tb2': '#e0a070', 'tb3': '#c27a4e', 'tb4': '#8f5434', 'tb5': '#5e3421',   # rödbrun (katten)
}
for _k, _v in EXTRA.items():
    C[_k] = h(_v)


def L(w, hh):
    return new(w, hh)


def ell(im, cx, cy, rx, ry, c):
    c = col(c)
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                px(im, x, y, c)


def line(im, x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(im, x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def line_pts(x0, y0, x1, y1):
    out = []
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        out.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy
    return out


def blit(dst, src, x, y):
    """Klistra in med klippning (x, y får vara negativa)."""
    sx0 = max(0, -x); sy0 = max(0, -y)
    sx1 = min(src.width, dst.width - x); sy1 = min(src.height, dst.height - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    dst.alpha_composite(src.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))


def shift(im, dx, dy):
    out = new(im.width, im.height)
    blit(out, im, dx, dy)
    return out


def pts(im, lst, c):
    for x, y in lst:
        px(im, x, y, c)


def lay(dst, layer, ink=None, diagonal=False):
    """Lägg ett lager (med egen kontur om ink anges) ovanpå dst."""
    if ink:
        outline(layer, ink, diagonal)
    dst.alpha_composite(layer)
    return dst


def recolor(im, mapping):
    m = {col(a): col(b) for a, b in mapping.items()}
    out = im.copy(); d = out.load()
    for y in range(out.height):
        for x in range(out.width):
            p = d[x, y]
            if p in m:
                d[x, y] = m[p]
    return out


def gridim(rows, legend, w=None, hh=None):
    w = w or max(len(r) for r in rows); hh = hh or len(rows)
    im = new(w, hh)
    grid(im, 0, 0, rows, legend)
    return im


def flipx(im):
    return im.transpose(Image.FLIP_LEFT_RIGHT)


def opaque(im, x, y):
    return 0 <= x < im.width and 0 <= y < im.height and im.getpixel((x, y))[3] != 0


def get(im, x, y):
    if 0 <= x < im.width and 0 <= y < im.height:
        return im.getpixel((x, y))
    return CLEAR


# ------------------------------------------------------------------ granskning
def strip_preview(name, frames, scale=6, bg=('#5b7f99', '#3f5d78'), perrow=None):
    """Remsbild: alla rutor intill varandra på omväxlande bakgrund."""
    os.makedirs(PREV, exist_ok=True)
    w, hh = frames[0].size
    n = len(frames)
    perrow = perrow or n
    rows = (n + perrow - 1) // perrow
    sheet = Image.new('RGBA', (w * perrow, hh * rows), h('#22303f'))
    for i, f in enumerate(frames):
        cxp, cyp = (i % perrow) * w, (i // perrow) * hh
        b = bg[(i % perrow + i // perrow) % len(bg)]
        sheet.paste(Image.new('RGBA', (w, hh), h(b)), (cxp, cyp))
        sheet.alpha_composite(f, (cxp, cyp))
    sheet = sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST)
    p = os.path.join(PREV, name + '.png')
    sheet.convert('RGB').save(p)
    return p


def gif(name, frames, scale=6, fps=6, bg='#5b7f99'):
    os.makedirs(PREV, exist_ok=True)
    out = []
    for f in frames:
        b = Image.new('RGBA', f.size, h(bg))
        b.alpha_composite(f)
        out.append(b.resize((f.width * scale, f.height * scale), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
    p = os.path.join(PREV, name + '.gif')
    out[0].save(p, save_all=True, append_images=out[1:], duration=int(1000 / fps), loop=0, disposal=2)
    return p


def check_alpha(im, name=''):
    bad = sum(1 for p in im.getdata() if p[3] not in (0, 255))
    if bad:
        print('VARNING: %s har %d halvgenomskinliga pixlar' % (name, bad))
    return bad
