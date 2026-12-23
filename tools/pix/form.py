# -*- coding: utf-8 -*-
"""Formverktyget (omritningen dec 2026): ritar skulpterade delar i kod. En del är en mask (ellips, månghörning, kapsel)
som får volym ur avståndet till kanten, ljus uppifrån vänster, 5 platta toner och en kontur i delens egen mörka ton."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as blur, binary_dilation as dil

SS = 8
INK = (42, 28, 30)


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(c[:3])


def mix(a, b, t):
    a, b = rgb(a), rgb(b); return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


R = {  # ramper: ljus → mörk (5 toner), sista = konturen
    'rod': '#ff9a84 #f0705a #d84a40 #ae3038 #82232f #4e1a22', 'bla': '#7cb4e0 #4c8cc8 #3569a8 #2a4e88 #223a6a #1c2444',
    'marin': '#6884b4 #4a6498 #384c7e #2c3862 #24284c #1c1a34', 'is': '#eefcf8 #b8ecf4 #7cd0ec #4aa6d8 #2f7cb8 #1e4672',
    'hud': '#fff0dc #ffdcbc #f6be96 #e09a74 #b8704e #6e3a2c', 'vit': '#fffcf4 #fff4e2 #e6e2dc #c2c4cc #969cae #565468',
    'gul': '#fff6b8 #ffe478 #f6c848 #dc9e30 #ae7022 #623a18', 'tra': '#f6d8a4 #e6b476 #c88c50 #a0683a #78482a #46281c',
    'brun': '#c89468 #a87048 #865234 #683c28 #4c2a20 #2e1a18', 'sten': '#f2f0ea #d4d2ce #aeaeb0 #868890 #626472 #383a48',
    'gra': '#a8b0c0 #828a9e #626a82 #484e68 #343850 #201e34', 'gron': '#d0f088 #a4d85c #74b444 #4e8c3a #366838 #1e3a28',
    'katt': '#ffd49c #f8ac62 #e48840 #b86430 #8a4628 #4e2820', 'lila': '#f0d4f8 #d0a4ec #a474d0 #7a4eaa #563480 #301c4c',
    'rosa': '#ffe4ec #ffbccc #f490ac #d0648a #9c4468 #5a2440', 'orange': '#ffdc98 #ffb25c #f48638 #cc5c2c #983c26 #561e1c',
    'har': '#ffffff #f0f0f0 #d4d8e0 #aeb4c4 #8088a0 #484a60', 'guld': '#fffbd0 #ffea84 #f6cc48 #d89c2c #a86c1e #5e3814',
    'papper': '#fffaec #fff0d4 #f2dcb4 #d8b888 #ac8658 #5e3c28', 'natt': '#5c6aa8 #424c8a #30366c #242650 #1c1a3c #120f26',
    'svart': '#6a6478 #4c4659 #383344 #2a2533 #201b28 #161119', 'turkos': '#d4fcec #90ecd4 #50ccb8 #30a09c #227478 #143c48',
}
R = {k: [rgb(c) for c in v.split()] for k, v in R.items()}


class Duk:
    def __init__(s, w, h, oy=0):
        s.w, s.h, s.oy = w, h, oy; s.a = np.zeros((h, w, 4), np.uint8); s.last = None

    # ---- masker
    def _m(s, f):
        im = Image.new('L', (s.w * SS, s.h * SS)); f(ImageDraw.Draw(im))
        return np.asarray(im.resize((s.w, s.h), Image.BOX)) > 127

    def ell(s, cx, cy, rx, ry, rot=0):
        t = np.linspace(0, 2 * np.pi, 60); c, n = np.cos(rot), np.sin(rot)
        return s.poly([(cx + rx * np.cos(q) * c - ry * np.sin(q) * n, cy + rx * np.cos(q) * n + ry * np.sin(q) * c) for q in t])

    def poly(s, p):
        return s._m(lambda d: d.polygon([(x * SS, (y + s.oy) * SS) for x, y in p], fill=255))

    def mjuk(s, p, n=6):
        """Månghörning med rundade hörn (Catmull-Rom genom punkterna)."""
        o = []; k = len(p)
        for i in range(k):
            a, b, c, d = (np.array(p[(i + j) % k], float) for j in (-1, 0, 1, 2))
            for q in range(n):
                t = q / n
                o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
        return s.poly(o)

    def kap(s, p, r):
        """Kapsel längs punkterna; r = radie eller en radie per punkt."""
        rr = r if isinstance(r, (list, tuple)) else [r] * len(p)
        def f(d):
            for i in range(len(p) - 1):
                for q in np.linspace(0, 1, 40):
                    x = p[i][0] + (p[i + 1][0] - p[i][0]) * q; y = s.oy + p[i][1] + (p[i + 1][1] - p[i][1]) * q
                    e = rr[i] + (rr[i + 1] - rr[i]) * q
                    d.ellipse([(x - e) * SS, (y - e) * SS, (x + e) * SS, (y + e) * SS], fill=255)
        return s._m(f)

    def rekt(s, x, y, w, h):
        return s.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])

    # ---- måla
    def form(s, m, ramp, bias=0.0, kontur=True, platt=0.0, rund=None, kant=None):
        """Volym + sel-out. bias > 0 = mörkare. platt 0–1 dämpar volymen. rund = hur brett kanten rundas."""
        r = R[ramp] if isinstance(ramp, str) else [rgb(c) for c in ramp]
        if not m.any(): return m
        if kontur: s.kontur(m, kant or r[5])
        pad = np.pad(m, 3); d = edt(pad); b = rund or max(2.0, min(6.0, d.max()))
        z = np.sqrt(np.clip(1 - (1 - np.clip(d / b, 0, 1)) ** 2, 0, 1)) * b * .8
        z = blur(z, .7); gy, gx = np.gradient(z)
        n = np.sqrt(gx ** 2 + gy ** 2 + 1); l = (gx * .52 + gy * .66 + .54) / n
        l = l[3:-3, 3:-3] * (1 - platt) + .54 * platt - bias
        t = np.digitize(-l, [-.86, -.52, -.16, .14])
        for y, x in zip(*np.nonzero(m)): s.a[y, x] = (*r[t[y, x]], 255)
        s.last = m
        return m

    def kontur(s, m, c):
        o = dil(m) & ~m; s.a[o] = (*rgb(c), 255)

    def fyll(s, m, c, inom=None):
        if inom is not None: m = m & inom
        s.a[m] = (*rgb(c), 255); return m

    def ton(s, m, k, inom=None):
        """Mörkare (k<0) eller ljusare (k>0) på det som redan är målat."""
        m = m & (s.a[..., 3] > 0)
        if inom is not None: m = m & inom
        t = np.array(INK if k < 0 else (255, 248, 236)); v = s.a[m][:, :3].astype(float)
        s.a[m, :3] = np.round(v + (t - v) * abs(k)).astype(np.uint8)

    def px(s, c, *p):
        for x, y in p:
            y += s.oy
            if 0 <= x < s.w and 0 <= y < s.h: s.a[int(y), int(x)] = (*rgb(c), 255)

    def bort(s, *p):
        for x, y in p: s.a[y, x] = 0

    def linje(s, p, c, inom=None):
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
            for i in range(n + 1):
                x, y = int(round(x0 + (x1 - x0) * i / n)), int(round(s.oy + y0 + (y1 - y0) * i / n))
                if 0 <= x < s.w and 0 <= y < s.h and (inom is None or inom[y, x]): s.a[y, x] = (*rgb(c), 255)

    def rader(s, x, y, rows, leg):
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c in leg: s.px(leg[c], (x + i, y + j))

    def bild(s):
        return Image.fromarray(s.a, 'RGBA')

    def lagg(s, im, x=0, y=0):
        t = s.bild(); t.alpha_composite(im, (x, y)) if x >= 0 and y >= 0 else None
        s.a = np.array(t)
