# -*- coding: utf-8 -*-
"""Stugan (steg 0–4), kiosken, sjöboden (steg 0–3) och fjordstranden, dag och natt – omritade 2026-12-23."""
from n_bas import *
from n_himmel import B_FJARRAN, snobuske

ROD = ('#f4806a', '#d9543f', '#b83e38', '#8a2c36', '#5e2030'); GRA = ('#d6cfc2', '#aea698', '#8a8278', '#665f5c', '#443e42')
TRA = ('#f0c890', '#d09a5c', '#a86e3e', '#7c4c2c', '#54301e'); VIT = ('#fffdf6', '#e6ecec', '#bccddb', '#93abc2')
SN = ('#fffdf8', '#f2f4f0', '#d5e2ea', '#b0c8da'); VARM = ('#fff8d0', '#ffe88a', '#f8c448', '#d8903a')


def brador(im, pts, ton, bredd=4, x0=0, rader=None):
    """Lodräta brädor i en månghörning: ljus kant, yta, mörk fog, kvist här och där."""
    m = new(im.width, im.height); poly(m, pts, '#ffffff'); r = random.Random(len(pts) + x0)
    for x in range(im.width):
        q = (x - x0) % bredd; b = (x - x0) // bredd; ry = r.randrange(200)
        for y in range(im.height):
            if m.getpixel((x, y))[3]:
                c = ton[0] if q == 0 else ton[3] if q == bredd - 1 else ton[1] if (b * 5 + y // 9) % 4 else mix(ton[1], ton[2], .5)
                if (y * 3 + b * 17) % 41 == 0 and q == 1: c = ton[3]
                px(im, x, y, c)


def tak(im, pts, tjock=5, seed=1, istappar=None):
    """Tjockt snötak: ljus ovansida, blå undersida med klumpar som hänger, istappar längs takfoten."""
    L = new(im.width, im.height + 10); poly(L, pts, SN[1]); r = random.Random(seed)
    for x in range(L.width):
        ys = [y for y in range(L.height) if L.getpixel((x, y))[3]]
        if not ys: continue
        t, b = ys[0], ys[-1]; hang = (0, 1, 1, 2, 1, 0, 0, 1)[(x + seed) % 8]
        for y in range(t, b + 1 + hang):
            c = SN[0] if y < t + 3 else SN[1] if y < b - 3 + hang - (x % 5 == 0) else SN[2] if y < b + hang else SN[3]
            px(L, x, y, c)
        if (x * 5 + t * 3) % 23 == 0 and b - t > 8: px(L, x, t + 5, SN[2]); px(L, x + 1, t + 5, SN[2])
    outline(L); im.alpha_composite(L.crop((0, 0, im.width, im.height)))
    if istappar:
        y, a, b = istappar
        for x in range(a, b, 3):
            for q in range(r.randint(2, 5)): px(im, x, y + q, '#e4f6fb' if q < 2 else '#a8d8ec')


def fonster(im, x, y, w, hh, n, tant=True, slackt=False):
    """Fönster med vit karm, spröjs, gardiner och en adventsljusstake. Släckt = steg 0."""
    rect(im, x - 2, y - 2, w + 4, hh + 4, VIT[3]); rect(im, x - 2, y - 2, w + 3, hh + 3, VIT[0]); 
    for j in range(hh):
        for i in range(w):
            if slackt: c = '#2c3a5c' if i + j > w * .8 else '#4a6088'
            else: c = VARM[0] if j > hh * .45 and abs(i - w / 2) < w * .3 else VARM[1] if j > hh * .2 else VARM[2]
            px(im, x + i, y + j, c)
    if not slackt and tant:
        for j in range(hh - 2):
            for i in range(max(1, int((3.4 - j * .3)))): px(im, x + i, y + j, '#f4f0e4' if i == 0 else '#e4b8a0'); px(im, x + w - 1 - i, y + j, '#e4b8a0')
        m = x + w // 2
        for k in range(-3, 4): px(im, m + k, y + hh - 1, TRA[3]); (px(im, m + k, y + hh - 2 - (3 - abs(k)) // 2, '#fffdf6') if k % 2 else px(im, m + k, y + hh - 2, TRA[2]))
    for j in range(hh): px(im, x + w // 2, y + j, VIT[1])
    for i in range(w): px(im, x + i, y + hh // 2 - 1, VIT[1])
    for i in range(-3, w + 3): px(im, x + i, y + hh + 1, SN[0]); px(im, x + i, y + hh + 2, SN[2])
    if slackt: line(im, x + 1, y + 1, x + 4, y + hh - 3, '#8fb0d0'); line(im, x + w - 3, y + 1, x + w - 6, y + 5, '#8fb0d0')


def dorr(im, x, y, w, hh, ton, krans=True):
    rect(im, x - 1, y - 1, w + 2, hh + 1, VIT[1]); rect(im, x - 1, y - 1, 1, hh + 1, VIT[0])
    for i in range(w):
        for j in range(hh): px(im, x + i, y + j, ton[0] if i % 3 == 0 else ton[2] if i % 3 == 2 else ton[1])
    for i in range(w): px(im, x + i, y + 3, ton[3]); px(im, x + i, y + hh - 4, ton[3])
    px(im, x + w - 2, y + hh // 2 + 1, '#ffe08a'); px(im, x + w - 2, y + hh // 2 + 2, '#a87020')
    if krans:
        cx, cy = x + w // 2, y + 6
        for a in range(10): t = a / 10 * TAU; px(im, cx + math.cos(t) * 2.3, cy + math.sin(t) * 2.3, '#5f9c48' if a % 2 else '#2f6238')
        px(im, cx, cy + 2, '#e8504a'); px(im, cx - 1, cy + 3, '#e8504a'); px(im, cx + 1, cy + 3, '#b83e38')


def lykta(im, x, y, n):
    px(im, x, y - 3, '#54301e'); px(im, x - 1, y - 2, '#3e3a44'); px(im, x, y - 2, '#3e3a44'); px(im, x + 1, y - 2, '#3e3a44')
    for j in range(3): px(im, x - 1, y - 1 + j, VARM[1]); px(im, x, y - 1 + j, VARM[0]); px(im, x + 1, y - 1 + j, VARM[2])
    for i in (-1, 0, 1): px(im, x + i, y + 2, '#3e3a44')


def sken(im, cx, cy, rx, ry, st=.34):
    """Varmt ljus på snö och vägg i två platta steg."""
    p = im.load()
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if 0 <= x < im.width and 0 <= y < im.height and p[x, y][3]:
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d < 1: p[x, y] = mix(p[x, y], '#ffc860', st if d < .4 else st * .5)


def mark(im, x0, x1, y, seed=2, hojd=4):
    f = vag(seed, 4, 1., 60)
    for x in range(x0, x1):
        k = min(1, (x - x0 + 1) / 7, (x1 - x) / 7); t = y + 1 - hojd * k * (.75 + .2 * f(x))
        for yy in range(int(round(t)), im.height): px(im, x, yy, SN[0] if yy < t + 1.5 else SN[1] if yy < y - 0 else SN[2])


def lager(im, fn, *a, **k):
    L = new(im.width, im.height); fn(L, *a, **k); outline(L); im.alpha_composite(L)


def skorsten(im, x, y, w, hh, plat=False):
    for j in range(hh):
        for i in range(w):
            if plat: c = ('#d6dade', '#a4acb6', '#7c8694', '#565f70')[min(3, i * 4 // w)]
            else:
                f = (j % 3 == 2) or ((i + (j // 3) * 2) % 4 == 3); c = '#6a2430' if f else ('#e06a58', '#c24a42', '#a03a3c')[min(2, i * 3 // w)]
            px(im, x + i, y + j, c)
    for i in range(-1, w + 1): px(im, x + i, y, SN[0]); px(im, x + i, y - 1, SN[0]); px(im, x + i, y + 1, SN[2])


def ved(im, x, y, rader):
    for r_ in range(rader):
        for k in range(rader - r_ + 1):
            cx = x + k * 5 + r_ * 2.5; cy = y - r_ * 4; ell(im, cx + 2.5, cy - 2, 2.6, 2.4, TRA[3]); ell(im, cx + 2.5, cy - 2, 1.7, 1.6, TRA[0]); px(im, cx + 2, cy - 2, TRA[2])
    for k in range(int(5 * 1 + 3)): px(im, x + rader * 2.5 + k - 1, y - rader * 4 - 1, SN[0])


CW, CH = 92, 68
def stuga(l, n):
    im = new(CW, CH)
    def bod(L):                                                                      # rökeriet
        brador(L, [(4, 48), (13, 38), (22, 48), (22, 64), (4, 64)], GRA, 3); rect(L, 9, 52, 7, 12, '#5a3a2a'); rect(L, 10, 53, 5, 11, '#7c4c2c'); 
        for q in (55, 59): hl(L, 10, 14, q, '#54301e')
        for i in range(3): px(L, 18, 52 + i * 3, '#ffb85c' if i == 1 else '#54301e'); px(L, 19, 52 + i * 3, '#54301e')
    if l >= 3:
        lager(im, skorsten, 14, 29, 4, 13, True); lager(im, bod); tak(im, [(1, 50), (12, 36), (14, 36), (25, 50), (25, 46), (14, 32), (12, 32), (1, 46)], seed=3)
    def hus(L):
        brador(L, [(27, 40), (43, 18), (59, 40), (59, 64), (27, 64)], ROD, 4, 27)
        brador(L, [(59, 38), (83, 38), (83, 64), (59, 64)], ROD[1:] + ('#4a1828',), 4, 59)
        for y in range(41, 65):                                                      # vita knutar
            for x, c in ((27, VIT[0]), (28, VIT[1]), (58, VIT[0]), (59, VIT[2]), (82, VIT[1]), (83, VIT[2])): px(L, x, y, c)
        hl(L, 29, 57, 40, VIT[0]); hl(L, 29, 57, 41, ROD[3]); hl(L, 60, 82, 39, ROD[4]); hl(L, 60, 82, 40, ROD[3])
        ell(L, 43.5, 31, 3.2, 3.2, VIT[0]); ell(L, 43.5, 31, 2.2, 2.2, '#f8c448' if l else '#3a4a6c'); px(L, 43, 30, VIT[1]); px(L, 43, 31, VIT[1]); px(L, 43, 32, VIT[1]); px(L, 42, 31, VIT[1]); px(L, 44, 31, VIT[1])
        for y in (62, 63): hl(L, 27, 83, y, ('#8a8278', '#5e5a5c')[y - 62])
    lager(im, skorsten, 67, 5, 7, 17); lager(im, hus)
    tak(im, [(41, 13), (72, 13), (90, 38), (62, 39), (44, 17)], seed=2, istappar=(40, 62, 86)); tak(im, [(22, 42), (40, 13), (45, 13), (63, 41), (63, 36), (46, 11), (40, 11), (22, 38)], seed=5)
    d = new(CW, CH)
    if l == 0:
        for x, y, w in ((33, 45, 1), (52, 50, 1)): rect(im, x, y, 3, 10, ROD[4])
        dorr(im, 67, 48, 9, 15, TRA[1:] + TRA[4:], False)
        for a, b in (((65, 50), (78, 57)), ((65, 58), (78, 51))): line(im, a[0], a[1], b[0], b[1], TRA[1]); line(im, a[0], a[1] + 1, b[0], b[1] + 1, TRA[3])
    else: dorr(im, 67, 48, 9, 15, ('#5a9a8c', '#3f7c74', '#2f625f', '#234a4c'))
    mark(im, 0 if l >= 3 else 18, 92, 65, 7)
    if l == 0: mark(im, 26, 52, 64, 9, 9)
    if l >= 2:                                                                       # skidorna mot väggen
        for x, c, c2 in ((79, '#f6d050', '#c88a30'), (81, '#5a90dc', '#3d5ca0')):
            for y in range(41, 63): px(im, x, y, c); 
            px(im, x - 1, 40, c); px(im, x, 52, c2); px(im, x, 53, c2)
    if l >= 4:
        lager(im, ved, 13, 65, 2)
        def flagga(L):
            for y in range(4, 63): px(L, 88, y, '#fffdf6'); px(L, 89, y, '#b8c4cc')
            px(L, 88, 3, '#f6d050'); px(L, 89, 3, '#d8a030')
            for x in range(13):                                                      # svensk vimpel
                for y in range(5 - x // 3): px(L, 87 - x, 6 + y + int(1.4 * math.sin(x * .7)), '#f6d050' if y == 2 or x in (3, 4) else '#4a80cc' if y < 2 else '#345c9c')
        lager(im, flagga)
    if n: im = natt(im)
    if l == 0: fonster(im, 36, 46, 14, 11, n, slackt=True) if not n else (fonster(im, 36, 46, 14, 11, n, slackt=True))
    elif l == 1: fonster(im, 38, 47, 11, 11, n, False)
    else: fonster(im, 34, 45, 18, 14, n)
    if l == 0 and n:
        for x in range(33, 54):
            for y in range(43, 61): px(im, x, y, mix(im.getpixel((x, y)), '#222a54', .55))
    if l >= 2: lykta(im, 63, 50, n)
    if n and l: 
        ell(im, 43.5, 31, 2.2, 2.2, VARM[1]); px(im, 43, 31, VIT[1]); sken(im, 43, 62, 22, 8, .42); sken(im, 43, 50, 17, 14, .16)
        if l >= 2: sken(im, 63, 51, 9, 9, .3)
        if l >= 3: px(im, 18, 55, '#ffd070'); px(im, 19, 55, '#ff9a4a'); sken(im, 18, 57, 7, 9, .25)
    return im


def kiosk(n):
    W_, H_ = 58, 56; im = new(W_, H_)
    def kropp(L):
        rect(L, 8, 25, 44, 28, '#4e2c22'); 
        for y in range(26, 40): 
            for x in range(10, 50): px(L, x, y, '#6a3e2c' if (y - 26) % 5 else '#52301e')
        for x in (8, 9, 50, 51): vl(L, x, 24, 53, TRA[1] if x in (8, 50) else TRA[3])
        for i in range(5):                                                            # torkad fisk på tork
            x = 13 + i * 5; vl(L, x + 1, 26, 27, '#e8d8b8'); 
            for j in range(6): px(L, x, 28 + j, '#f6d088' if j < 5 else '#a87020'); px(L, x + 1, 28 + j, '#d8a050'); px(L, x + 2, 29 + min(j, 3), '#a87020')
        # Inga bakom disken
        ell(L, 42, 29.5, 3.6, 3.2, '#e8ecee'); ell(L, 42, 26.4, 1.8, 1.4, '#cdd6da'); rect(L, 40, 29, 5, 4, '#ffdcc0'); px(L, 41, 30, '#2a1c1e'); px(L, 44, 30, '#2a1c1e'); px(L, 40, 31, '#f4a890'); px(L, 44, 32, '#e8a088')
        for j in range(5): hl(L, 38 - j // 2, 46 + j // 2, 34 + j, '#e8604c' if j < 2 else '#c23e3a' if j < 4 else '#8c2636')
        for i in range(5): px(L, 39 + i * 2, 35, '#f6d050')
        rect(L, 6, 39, 48, 3, TRA[0]); hl(L, 6, 53, 41, TRA[2]); hl(L, 6, 53, 39, '#ffe4b4')
        for x in range(8, 52): 
            for y in range(42, 54): px(L, x, y, TRA[1] if (x - 8) % 6 not in (0, 5) else TRA[0] if (x - 8) % 6 == 0 else TRA[3])
        hl(L, 8, 51, 42, TRA[4]); hl(L, 8, 51, 43, TRA[3])
        rect(L, 21, 44, 18, 8, '#f8ecd0'); hl(L, 21, 38, 51, '#d8bc8c'); vl(L, 21, 44, 51, '#fffdf6')      # skylt med fisk och pris
        grid(L, 23, 46, ['a..aaa..', 'aaaaaba.', 'aaaaaaaa', 'a..aaa..'], {'a': '#4a90c8', 'b': '#fffdf6'}); ell(L, 35, 48, 2, 2, '#f6d050'); px(L, 34, 47, '#fff6cc'); px(L, 35, 49, '#d8a030')
        for x, c in ((14, '#c8e8f4'), (20, '#c8e8f4')): rect(L, x - 1, 36, 6, 3, '#fffdf6'); hl(L, x - 1, x + 4, 38, '#a8cfe0'); grid(L, x, 35, ['.aa.', 'aabb'], {'a': '#8fc4e0' if x < 18 else '#f0a080', 'b': '#4a80a8' if x < 18 else '#c06048'})
    lager(im, kropp)
    def skylt(L):                                                                     # träfisken på taket
        rect(L, 27, 11, 3, 8, TRA[2]); vl(L, 27, 11, 18, TRA[1])
        for x in range(12, 45):
            t = (x - 12) / 32; hh = 5.4 * math.sin(math.pi * min(1, max(0, (t - .16) / .86)) ** .8) if t > .18 else 1.2 + (.18 - t) * 26
            for y in range(int(6 - hh), int(6 + hh) + 1):
                v = (y - 6) / max(1, hh)
                if t < .1 and abs(y - 6) < 1.4: continue
                px(L, x, y, TRA[0] if v < -.35 else TRA[1] if v < .3 else TRA[2])
        for x in range(20, 36, 4): 
            for q in range(-2, 3): px(L, x + abs(q) // 2, 6 + q, TRA[3])
        px(L, 40, 4, '#fffdf6'); px(L, 41, 4, '#2a1c1e'); px(L, 40, 5, '#2a1c1e'); hl(L, 41, 44, 7, TRA[4])
        for x in range(21, 40): px(L, x, int(6 - 5.4 * math.sin(math.pi * ((x - 12) / 32 - .16) / .86) ** .8), SN[0]) if x % 7 else None
    lager(im, skylt)
    def markis(L):
        for y in range(18, 28):
            u = (y - 18) // 3
            for x in range(6 - u, 54 + u):
                r_ = ((x - 6 + u) * 8 // (48 + 2 * u)) % 2; kant = y > 25
                if kant and ((x - 6 + u) % 6 in (0, 5)) and y == 27: continue
                px(L, x, y, (('#fffdf6', '#e4e4e0', '#c8d0d6') if r_ else ('#f07060', '#d84a42', '#a83440'))[0 if y < 21 else 1 if y < 25 else 2])
    lager(im, markis)
    tak(im, [(6, 18), (9, 15), (51, 15), (54, 18), (54, 20), (6, 20)], seed=4)
    def tunna(L):
        for y in range(44, 54):
            for x in range(0, 9): px(L, x, y, TRA[4] if y in (46, 51) else TRA[0] if x < 2 else TRA[1] if x < 5 else TRA[2] if x < 7 else TRA[3])
        ell(L, 4.5, 44, 4.4, 1.8, '#d8f0f8'); grid(L, 1, 39, ['a..a..', 'ab.ab.', '.ab.ab', '.bb.bb'], {'a': '#a8d8ee', 'b': '#4a88b8'})
    lager(im, tunna)
    mark(im, 0, W_, 53, 12, 3)
    if n: im = natt(im)
    for i in range(9):                                                                # ljusslingan under markisen
        x = 7 + i * 5.5; y = 28 + (i % 2); px(im, x, y, VARM[0] if n else '#f8d468'); px(im, x, y + 1, ('#ffb060', '#ff8a7a', '#a8e08a')[i % 3])
    if n:
        d = kiosk(False); 
        for x in range(10, 50):
            for y in range(28, 39): px(im, x, y, mix(d.getpixel((x, y)), '#ffc860', .3))
        sken(im, 29, 44, 27, 12, .32); sken(im, 29, 53, 30, 5, .3); sken(im, 28, 22, 26, 6, .14)
    return im


def sjobod(l, n):
    im = new(CW, CH)
    if l == 0:
        def rest(L):
            for x, hh in ((26, 20), (44, 15), (62, 17), (76, 11)):
                rect(L, x, 64 - hh, 4, hh, TRA[2]); vl(L, x, 64 - hh, 63, TRA[1]); vl(L, x + 3, 64 - hh, 63, TRA[4]); rect(L, x, 63 - hh, 4, 2, SN[0])
            for i in range(24): 
                for j in range(3): px(L, 30 + i, 57 - i // 9 + j, (TRA[0], TRA[1], TRA[3])[j])
        lager(im, rest)
        def lada(L):
            for x, y in ((4, 52), (15, 52), (9, 41)):
                rect(L, x, y, 11, 11, TRA[1]); 
                for q in range(0, 11, 4): hl(L, x, x + 10, y + q, TRA[0]); hl(L, x, x + 10, y + q + 3, TRA[3])
                vl(L, x, y, y + 10, TRA[3]); vl(L, x + 10, y, y + 10, TRA[4]); 
            hl(L, 9, 19, 40, SN[0]); hl(L, 9, 19, 41, SN[1])
        lager(im, lada); mark(im, 0, 92, 65, 3, 6)
        return natt(im) if n else im
    if l >= 3:                                                                       # fyren
        def fyr(L):
            for y in range(16, 65):
                w = 4.2 + (y - 16) * .045; b = ((y - 16) // 9) % 2
                for x in range(int(82 - w), int(82 + w) + 1):
                    t = (x - 82) / w; px(L, x, y, (('#fffdf6', '#e6ecec', '#b4c6d4') if not b else ('#f07060', '#d84a42', '#9c3040'))[0 if t < -.35 else 1 if t < .4 else 2])
            rect(L, 80, 40, 3, 4, '#3c4c78'); rect(L, 80, 56, 4, 8, '#7c4c2c')
            rect(L, 76, 14, 13, 2, '#3c4460'); hl(L, 76, 88, 14, '#6c7694'); rect(L, 78, 8, 9, 6, '#f8d468'); rect(L, 80, 8, 3, 6, '#fff8d0'); vl(L, 78, 8, 13, '#3c4460'); vl(L, 86, 8, 13, '#3c4460')
            for k in range(5): hl(L, 78 + k, 86 - k, 7 - k, '#d84a42' if k else '#9c3040')
            px(L, 82, 2, '#3c4460')
        lager(im, fyr)
    def hus(L):
        brador(L, [(28, 42), (43, 22), (58, 42), (58, 64), (28, 64)], ROD, 4, 28); brador(L, [(58, 40), (74, 40), (74, 64), (58, 64)], ROD[1:] + ('#4a1828',), 4, 58)
        for y in range(43, 65):
            for x, c in ((28, VIT[0]), (57, VIT[0]), (58, VIT[2]), (73, VIT[2])): px(L, x, y, c)
        hl(L, 29, 57, 42, VIT[0]); hl(L, 29, 57, 43, ROD[3])
        rect(L, 33, 47, 20, 17, VIT[0]); 
        for x0, s_ in ((35, 1), (44, -1)):                                           # portarna med kryss
            for x in range(8):
                for y in range(15): px(L, x0 + x, 49 + y, ROD[1] if x % 4 else ROD[3])
            for k in range(15): px(L, x0 + (k * 7 // 14 if s_ > 0 else 7 - k * 7 // 14), 49 + k, VIT[0]); px(L, x0 + (k * 7 // 14 if s_ > 0 else 7 - k * 7 // 14), 50 + k, VIT[1])
        hl(L, 33, 52, 47, VIT[1])
        ell(L, 66, 53, 4.2, 4.2, '#fffdf6'); ell(L, 66, 53, 4.2, 4.2, '#fffdf6')
        for a in range(24):                                                          # livbojen
            t = a / 24 * TAU
            for q in (2.6, 3.4, 4.1): px(L, 66 + math.cos(t) * q, 53 + math.sin(t) * q, '#e8604c' if (a // 3) % 2 else '#fffdf6')
        ell(L, 66, 53, 1.8, 1.8, ROD[2])
    lager(im, skorsten, 63, 12, 5, 16, True); lager(im, hus)
    tak(im, [(41, 18), (66, 18), (80, 40), (61, 41), (44, 21)], seed=6, istappar=(42, 62, 77)); tak(im, [(23, 44), (40, 18), (46, 18), (62, 43), (62, 38), (46, 16), (40, 16), (23, 40)], seed=8)
    def eka(L):                                                                      # ekan på bockar
        for x in range(0, 24):
            t = x / 23; d = 7 * math.sin(math.pi * (.1 + t * .85)) ** .5
            for y in range(int(d)): px(L, x, 55 + y - int(2.4 * t * t), '#fffdf6' if y < 1 else '#6cb0d0' if y < 3 else '#4684ac' if y < 5 else '#30608a')
        for x in (6, 16): vl(L, x, 60, 64, TRA[2]); vl(L, x + 1, 60, 64, TRA[4])
        for x in range(2, 21): px(L, x, 53 - int(2.4 * (x / 23) ** 2), SN[0]); px(L, x, 54 - int(2.4 * (x / 23) ** 2), SN[0])
    if l == 1: lager(im, eka)
    else:
        def nat(L):                                                                  # nätställningen
            for x in (1, 23): rect(L, x, 40, 3, 25, TRA[2]); vl(L, x, 40, 64, TRA[0])
            rect(L, 0, 39, 27, 3, TRA[1]); hl(L, 0, 26, 39, TRA[0]); hl(L, 0, 26, 41, TRA[3])
        lager(im, nat)
        for x in range(4, 23):
            z = 56 + int(3 * math.sin(x * .5))
            for y in range(42, z): 
                if (x + y) % 4 == 0 or (x - y) % 4 == 0: px(im, x, y, '#5f8a5c' if y < 50 else '#47704e')
        for x in range(4, 23, 4): ell(im, x + .5, 43, 1.4, 1.4, '#f6d050' if x % 8 else '#e8604c')
        hl(im, 0, 26, 38, SN[0]); hl(im, 1, 25, 37, SN[0])
        def tunnor(L):
            for x0 in (6, 74):
                if x0 == 74 and l >= 3: continue
                for y in range(54, 65):
                    for x in range(9): px(L, x0 + x, y, '#54301e' if y in (56, 61) else TRA[0] if x < 2 else TRA[1] if x < 5 else TRA[3])
                hl(L, x0, x0 + 8, 53, SN[0])
        lager(im, tunnor)
    mark(im, 0, 92, 65, 5)
    if l >= 3:
        for y in range(10, 20): px(im, 43, y, '#e8ecec')
        for x in range(9): 
            for y in range(4 - x // 3): px(im, 44 + x, 10 + y + int(1.2 * math.sin(x * .8)), '#e8604c' if y < 2 else '#a83440')
    if n: im = natt(im)
    rect(im, 39, 30, 9, 8, VIT[0] if not n else '#8c94b0'); rect(im, 40, 31, 7, 6, VARM[1]); rect(im, 41, 33, 4, 4, VARM[0]); vl(im, 43, 31, 36, VIT[1]); hl(im, 40, 46, 33, VIT[1]); hl(im, 38, 48, 38, SN[0])
    if l >= 2: lykta(im, 60, 50, n)
    if n:
        sken(im, 43, 36, 13, 12, .24)
        if l >= 2: sken(im, 60, 52, 12, 13, .34)
        if l >= 3: rect(im, 79, 8, 7, 6, VARM[1]); rect(im, 80, 8, 3, 6, '#fffdf0'); sken(im, 82, 11, 9, 9, .4)
    return im


def fjord(n):
    H_ = 92; im = new(W, H_)
    fjall(im, H_ - 12, [(28, 58, 1.15), (76, 42, .95), (120, 34, .8), (168, 46, 1.0), (214, 62, 1.2), (252, 48, 1.)], ('#eaf0f0', '#aec6de', '#9fb4cc', '#7d97b8'), .66, 41, '#c2d6e2')
    fjall(im, H_ - 10, [(4, 66, 1.35), (48, 40, 1.05), (92, 24, .8), (176, 22, .8), (208, 38, 1.05), (246, 70, 1.4)], ('#fffaf0', '#c0d2e4', '#8a8f9c', '#5c6880'), .5, 47, '#a8c0d2')
    for x in range(W):                                                                # den öppna fjorden bakom isen
        for y in range(H_ - 17, H_ - 8): 
            c = '#4a86a8' if y < H_ - 14 else '#5c9cba' if y < H_ - 11 else '#7cb8cc'
            if (x * 3 + y * 11) % 17 < 3: c = lt(c, .35)
            if 62 < x < 206: px(im, x, y, c)
    for x0, w in ((78, 14), (104, 9), (176, 16), (150, 8)):                             # isflak
        for x in range(w): px(im, x0 + x, H_ - 13 + (x0 % 3), '#fffdf6'); px(im, x0 + x, H_ - 12 + (x0 % 3), '#a8d4e4')
    def skar(L):                                                                       # skäret med fyren
        for x in range(116, 148):
            t = (x - 116) / 31; z = 7 * math.sin(math.pi * t) ** .6
            for y in range(int(H_ - 12 - z), H_ - 10): px(L, x, y, SN[0] if y < H_ - 12 - z + 2 else '#8a92a0' if t < .5 else '#5e6880')
        for y in range(40, H_ - 17):
            w = 2.7 + (y - 40) * .035; b = ((y - 40) // 7) % 2
            for x in range(int(131 - w), int(131 + w) + 1): t = (x - 131) / w; px(L, x, y, (('#fffdf6', '#dfe6e8', '#a8bccc') if not b else ('#f07060', '#d84a42', '#983040'))[0 if t < -.3 else 1 if t < .4 else 2])
        rect(L, 127, 38, 9, 2, '#3c4460'); rect(L, 129, 34, 5, 4, '#f8d468'); vl(L, 130, 34, 37, '#fff8d0')
        for k in range(3): hl(L, 129 + k, 133 - k, 33 - k, '#d84a42')
    lager(im, skar)
    def rorbu(L, x, w, ton):                                                           # rorbuer på pålar
        y = H_ - 11
        for q in range(x, x + w, 4): vl(L, q, y - 3, y + 2, TRA[4])
        for i in range(w):
            for j in range(8): px(L, x + i, y - 11 + j, ton[1] if i % 3 else ton[2])
        for j in range(5): hl(L, x - 1 + j // 2, x + w - j // 2, y - 12 - j, SN[1] if j < 1 else SN[0])
        rect(L, x + 3, y - 9, 3, 3, '#ffe88a'); rect(L, x + w - 6, y - 9, 3, 6, VIT[1])
    for a in ((168, 15, ROD), (187, 12, ('#f6dc90', '#e2b850', '#b88838')), (90, 13, ROD)): lager(im, rorbu, *a)
    r = random.Random(5)
    for i, (x, hh) in enumerate(((2, 22), (12, 16), (70, 15), (62, 20), (212, 19), (221, 14), (258, 24), (248, 17))): gran(im, x, H_ - 6 + i % 2, hh, i + 90)
    drivor(im, H_ - 9, 77, 1.7, ('#fffdf6', '#f3f4ef', '#dde8ec', '#c6d8e4'), 14)
    for x, w in ((40, 11), (112, 9), (150, 13), (232, 10)): snobuske(im, x, H_ - 4, w)
    if n:
        im = natt(im); rect(im, 129, 34, 5, 4, VARM[1]); vl(im, 131, 34, 37, '#fffdf0')
        for x, w in ((168, 15), (187, 12), (90, 13)): rect(im, x + 3, H_ - 20, 3, 3, VARM[1]); sken(im, x + 4, H_ - 16, 8, 8, .3)
        sken(im, 131, 36, 9, 7, .3)
    return im


def build(reg):
    for l in range(5):
        for n in (0, 1): reg.add('cabin_%s%d' % ('n' if n else '', l), stuga(l, n), 'bg')
    for l in range(4):
        for n in (0, 1): reg.add('boathouse_%s%d' % ('n' if n else '', l), sjobod(l, n), 'bg')
    reg.add('kiosk', kiosk(0), 'bg'); reg.add('kiosk_n', kiosk(1), 'bg'); reg.add('shore_f', fjord(0), 'bg'); reg.add('shore_f_night', fjord(1), 'bg')
    d = [reg.images[k] for k in ('cabin_0', 'cabin_1', 'cabin_2', 'cabin_3', 'cabin_4', 'boathouse_0', 'boathouse_1', 'boathouse_2', 'boathouse_3', 'kiosk')]
    n = [reg.images[k] for k in ('cabin_n0', 'cabin_n2', 'cabin_n4', 'boathouse_n2', 'boathouse_n3', 'kiosk_n')]
    preview('n_hus', d, 4, 5, '#c0d8e6'); preview('n_hus_natt', n, 4, 3, '#2a3564')
    return {'points': {'chimney': [70, 4], 'smokehouse': [16, 28], 'boathouse': [65, 11], 'lighthouse_lamp': [82, 11], 'shore_f_lamp': [131, 36]}}
