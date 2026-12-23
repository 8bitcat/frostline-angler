# -*- coding: utf-8 -*-
"""Appikonen 128×128 (förstoras ×8): rödingen hoppar ur hålet framför stugan i norrsken. Omritad dec 2026 med spelets
egna nya bilder (himmel, norrsken, fjäll, stuga) och en stor skulpterad fisk (form.py)."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image
from form import Duk, R

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'assets')
RODING = {'rygg': '#8ac4e4 #4c94c4 #2f6ea6 #24508a #1c386c #14203f'.split(), 'buk': '#ffc890 #ff9a5c #f07040 #d04a34 #a03034 #5a1c26'.split()}


def bild(n): return Image.open(os.path.join(A, n)).convert('RGBA')


def fiskkurva(t):
    """Ryggraden från huvudet (t = 0) uppe till höger till stjärten (t = 1) nere vid hålet, i en båge."""
    p = [(89, 27), (80, 56), (66, 76), (49, 90)]; a = [(1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3]
    return sum(q * x for q, (x, _) in zip(a, p)), sum(q * y for q, (_, y) in zip(a, p))


def scene(N=128):
    im = Image.new('RGBA', (N, N)); im.paste(bild('bg/sky_night.png').crop((0, 60, N, 60 + N)), (0, 0))
    au = bild('bg/aurora.png').crop((60, 0, 60 + N, 96)); im.alpha_composite(au, (0, 4))
    h = bild('bg/hills_night.png'); im.alpha_composite(h.crop((20, 0, 20 + N, h.height)), (0, 74 - h.height))
    s = bild('bg/shore_night.png'); im.alpha_composite(s.crop((110, 0, 110 + N, s.height)), (0, 78 - s.height))
    k = bild('bg/cabin_n2.png'); im.alpha_composite(k.crop((0, 0, 92, 68)), (-14, 12))
    d = Duk(N, N); d.a = np.array(im)
    # isen: ljus snö i mjuka band
    for y0, c in ((78, '#a8bce0'), (81, '#c4d4ee'), (87, '#dce8f6'), (97, '#eef4fa'), (118, '#d4e2f2')):
        d.fyll(d.mjuk([(-9, y0), (30, y0 - 1.6), (70, y0 + 1), (137, y0 - 1), (137, 140), (-9, 140)]), c)
    for x, y, l in ((6, 91, 14), (100, 88, 16), (4, 121, 20), (92, 122, 24), (108, 96, 12)): d.fyll(d.rekt(x, y, l, 1), '#b4c8e4'); d.fyll(d.rekt(x + 2, y + 1, l, 1), '#ffffff')
    # hålet
    d.fyll(d.ell(58, 107, 47, 15), '#b4c8e4'); d.fyll(d.ell(58, 105.4, 46, 14.4), '#ffffff'); d.fyll(d.ell(58, 106, 42, 12.6), '#a8e4f0'); d.fyll(d.ell(58, 107.4, 39.6, 11.4), '#4aa6d8'); d.fyll(d.ell(58, 108.6, 38, 10.4), '#1e4c84'); d.fyll(d.ell(58, 111, 32, 7.4), '#1a3462')
    for r, c in ((22, '#4aa6d8'), (14, '#a8e4f0')): d.fyll(d.ell(50, 109, r, r * .24) & ~d.ell(50, 109.2, r - 1.6, r * .24 - 1.1), c)
    # linan upp ur bild
    d.linje([(93, 19), (127, 1)], '#ffffff')
    P = [fiskkurva(i / 40) for i in range(41)]; B = [(.42 + .58 * math.sin(min(1, i / 13) * math.pi / 2)) * 14.6 if i < 13 else 14.6 * (1 - ((i - 13) / 27) ** 1.7 * .76) for i in range(41)]
    def sida(f, a=0, b=41):
        q = []
        for i in range(a, b):
            x0, y0 = P[max(0, i - 1)]; x1, y1 = P[min(40, i + 1)]; l = math.hypot(x1 - x0, y1 - y0); q.append((P[i][0] - (y1 - y0) / l * B[i] * f, P[i][1] + (x1 - x0) / l * B[i] * f))
        return q
    # stjärt och fenor (bakom kroppen)
    ror = ['#ffb08c', '#f47c54', '#d84a40', '#ae3038', '#7a2432', '#4e1a22']
    d.form(d.mjuk([(52, 86), (44, 86), (29, 84), (35, 93), (36, 104), (46, 97), (53, 92)]), ror)
    for a, b in (((47, 90), (33, 87)), ((46, 92), (37, 99))): d.linje([a, b], ror[3])
    kr = d.kap(P, B); v, h_ = sida(1.0), sida(-1.0)
    f = lambda q, i: q[i]
    ryg = v if v[15][0] < h_[15][0] else h_; buk = h_ if ryg is v else v
    d.form(d.mjuk([ryg[15], (ryg[17][0] - 13, ryg[17][1] - 7), (ryg[22][0] - 11, ryg[22][1] + 1), ryg[24]]), RODING['rygg'])
    d.form(d.mjuk([buk[11], (buk[14][0] + 12, buk[14][1] + 7), (buk[17][0] + 7, buk[17][1] + 8), buk[17]]), ror); d.form(d.mjuk([buk[25], (buk[28][0] + 9, buk[28][1] + 6), (buk[30][0] + 3, buk[30][1] + 7), buk[31]]), ror)
    d.form(kr, RODING['rygg'], rund=11)
    mitt = d.poly(sida(-.12 if ryg is v else .12) + buk[::-1] + [(N, 0)]) if False else d.poly([(x, y) for x, y in sida(0 if ryg is v else 0)] + [(q[0] + (q[0] - p[0]), q[1] + (q[1] - p[1])) for q, p in list(zip(buk, P))[::-1]])
    e = Duk(N, N); e.form(kr, RODING['buk'], kontur=False, rund=11); m = kr & mitt; d.a[m] = e.a[m]
    s1, s2 = (.16, -.12) if ryg is v else (-.16, .12); vit = d.poly(sida(s1, 8) + sida(s2, 8)[::-1]) & kr; d.fyll(vit, '#ffe8cc')
    for i in range(12, 37, 3):                                     # ljusa prickar på sidan
        for q in (.36, .62): x = P[i][0] + (ryg[i][0] - P[i][0]) * q; y = P[i][1] + (ryg[i][1] - P[i][1]) * q + (2 if q > .5 else 0); d.px('#ffd8b0', (int(x), int(y)), (int(x) + 1, int(y))) if i < 28 else d.px('#ffd8b0', (int(x), int(y)))
    # huvudet: gällock, öga, mun
    g = [(P[10][0] + (a - P[10][0]) * 1, P[10][1] + (b - P[10][1])) for a, b in (ryg[10], (P[12][0], P[12][1] + 1), buk[10])]; d.linje([(int(ryg[10][0] + 2), int(ryg[10][1])), (int(P[12][0]), int(P[12][1] + 1)), (int(buk[10][0] - 2), int(buk[10][1]))], '#1c386c'); d.linje([(int(ryg[10][0] + 3), int(ryg[10][1] - 1)), (int(P[12][0]), int(P[12][1]))], '#8ac4e4')
    ex, ey = int(P[4][0] - 3), int(P[4][1] + 1); d.fyll(d.ell(ex + .5, ey + .5, 4, 4), '#14203f'); d.fyll(d.ell(ex + .5, ey + .5, 3, 3), '#ffe478'); d.fyll(d.ell(ex + 1, ey + 1, 2, 2), '#14203f'); d.px('#ffffff', (ex, ey - 1), (ex - 1, ey - 1), (ex - 1, ey))
    d.linje([(int(P[0][0] + 3), int(P[0][1] - 5)), (int(P[3][0] + 4), int(P[3][1] + 3))], '#5a1c26'); d.px('#ffffff', (92, 20), (93, 20))
    # bröstfenan
    d.form(d.mjuk([(P[13][0] + 3, P[13][1]), (P[17][0] + 6, P[17][1] + 1), (P[19][0] + 4, P[19][1] + 5), (P[15][0] - 1, P[15][1] + 2)]), ror)
    # stänk
    for x, y, r in ((30, 78, 1.6), (24, 90, 1.2), (66, 97, 1.7), (76, 90, 1.3), (39, 72, 1.1), (88, 95, 1.5), (18, 82, 1), (60, 90, 1)): d.fyll(d.ell(x, y + 1, r + .6, r + .8), '#6cc4e4'); d.fyll(d.ell(x - .3, y, r, r), '#ffffff')
    sk = d.ell(41, 107, 15, 4.6); d.fyll(sk, '#a8e4f0'); d.fyll(d.ell(41, 106, 12.6, 3.2), '#ffffff')
    for x, h_, b in ((28, 9, 2), (33, 6, 1.8), (49, 7, 1.8), (54, 11, 2.1), (41, 4, 1.6)): d.fyll(d.poly([(x - b, 107), (x + (x - 41) * .22, 107 - h_), (x + b, 107)]), '#ffffff'); d.fyll(d.poly([(x, 107), (x + (x - 41) * .22 + .6, 108 - h_), (x + b + .6, 107)]), '#a8e4f0')
    for x, y, L in ((112, 56, 4), (22, 64, 0), (108, 82, 3)):
        for i in range(1, L): d.px('#fff0a0', (x + i, y), (x - i, y), (x, y + i), (x, y - i))
        if L: d.px('#ffffff', (x, y))
    a = d.bild(); u = Image.new('RGBA', (N, N), (28, 26, 48, 255)); u.alpha_composite(a); return u.convert('RGB')


if __name__ == '__main__': scene().resize((768, 768), 0).save(sys.argv[1])
