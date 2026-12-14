# -*- coding: utf-8 -*-
"""A3 – under isen: vattnets färg per zon, sjöbottnarna, ljusstrålarna och vattenväxten."""
from lib import *

FW, FH = 128, 72
K = TAU / FW

# ---------------------------------------------------------------- vattnet (8×240)
WATER = {
    'water_z1': (['w3', mix('w3', 'w4', 0.5), 'w4', mix('w4', 'w5', 0.5), 'w5'], [0, 0.2, 0.45, 0.72, 1.0]),
    'water_z2': ([mix('w4', 'a4', 0.3), mix('w5', 'a5', 0.45), mix('w5', 'g4', 0.5), mix('w6', 'g5', 0.55),
                  mix('w7', 'g6', 0.5)], [0, 0.25, 0.5, 0.78, 1.0]),
    'water_z3': (['w5', mix('w5', 'w6', 0.5), 'w6', 'w7', mix('w7', 'ink2', 0.5), 'ink2'],
                 [0, 0.15, 0.32, 0.55, 0.78, 1.0]),
    'water_z4': (['w4', mix('w4', 'sv4', 0.35), mix('w5', 'sv4', 0.3), mix('n6', 'w5', 0.4), 'n6', 'n7'],
                 [0, 0.18, 0.38, 0.6, 0.8, 1.0]),
    'water_z5': (['w2', mix('w2', 'w3', 0.5), 'w3', mix('w3', 'w4', 0.5), 'w4', 'w5'],
                 [0, 0.14, 0.32, 0.55, 0.78, 1.0]),
    'water_z6': (['n8', 'n9', mix('n9', 'p5', 0.3), mix('n9', 'p5', 0.45), mix('ink2', 'p5', 0.3), 'ink2'],
                 [0, 0.18, 0.4, 0.6, 0.82, 1.0]),
}


def water(name):
    ramp, stops = WATER[name]
    im = new(8, 240)
    dgrad(im, 0, 0, 8, 240, ramp, stops, sharp=0.3)
    return im


# ---------------------------------------------------------------- hjälp för bottnarna
def uw(c, t=0.35, w='w4'):
    """Färg sedd genom vatten."""
    return mix(c, w, t)


def ground(im, prof, ramp, rows=None, wrap=True):
    """Fyll från profilen prof(x) och nedåt; ramp efter djupet under ytan."""
    rows = rows or [1, 3, 8, 99]
    for x in range(FW):
        top = int(round(prof(x)))
        for y in range(max(0, top), FH):
            d = y - top
            i = 0
            while i < len(rows) - 1 and d >= rows[i]:
                i += 1
            c = ramp[min(i, len(ramp) - 1)]
            if i > 0 and i < len(ramp) - 1 and d == rows[i - 1] and bay(x, y) < 0.5:
                c = ramp[i - 1]
            pxw(im, x, y, c)


def blob(im, cx, cy, rx, ry, ramp, lx=-0.6, ly=-0.75, dith=0.6):
    n = len(ramp)
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            nx = (x + 0.5 - cx) / rx; ny = (y + 0.5 - cy) / ry
            d = nx * nx + ny * ny
            if d > 1:
                continue
            v = nx * lx + ny * ly + (1 - d) * 0.3
            t = (1.0 - v) / 2.0 * n + (bay(x, y) - 0.5) * dith
            pxw(im, x, y, ramp[max(0, min(n - 1, int(t)))])


def rock(im, cx, cy, rx, ry, ramp, seed, n=8):
    """Kantigt stenblock: en mittyta och fasetter runt om, ljus från vänster uppifrån."""
    rnd = random.Random(seed)
    angs = sorted(rnd.uniform(0, TAU) for _ in range(n))
    rad = [rnd.uniform(0.8, 1.05) for _ in range(n)]
    def rr(a):
        # radie vid vinkel a (linjärt mellan hörnen)
        for i in range(n):
            a0 = angs[i]; a1 = angs[(i + 1) % n] + (TAU if i == n - 1 else 0)
            aa = a if a >= a0 else a + TAU
            if a0 <= aa <= a1:
                t = (aa - a0) / (a1 - a0)
                return rad[i] + (rad[(i + 1) % n] - rad[i]) * t, i, a0 + (a1 - a0) / 2
        return rad[0], 0, angs[0]
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            nx = (x + 0.5 - cx) / rx; ny = (y + 0.5 - cy) / ry
            if ny > 0.55:
                ny2 = 0.55 + (ny - 0.55) * 1.6   # plattare undersida
            else:
                ny2 = ny
            d = math.hypot(nx, ny2)
            a = math.atan2(ny2, nx) % TAU
            r, fi, mid = rr(a)
            if d > r:
                continue
            if d < r * 0.55:
                v = 0.25 - ny * 0.4 - nx * 0.15        # mittytan
            else:
                v = -math.cos(mid) * 0.55 - math.sin(mid) * 0.75   # fasettens normal mot ljuset
            t = (1 - v) / 2.0
            i = max(0, min(len(ramp) - 1, int(t * len(ramp))))
            pxw(im, x, y, ramp[i])


def finish(im, oc):
    outline_wrap(im, oc)
    return im


# ---------------------------------------------------------------- z1 grundet: sand
def floor_z1():
    im = new(FW, FH)
    S = [uw('b1', 0.35, 'w2'), uw('b2', 0.35, 'w3'), uw('b3', 0.45, 'w4'), uw('b4', 0.5, 'w5')]
    prof = lambda x: 56 + 3 * math.sin(K * x + 0.5) + 1.5 * math.sin(3 * K * x + 2.0) + 0.7 * math.sin(7 * K * x)
    ground(im, prof, S, [1, 5, 11, 99])
    # sandvågor
    for x in range(FW):
        top = int(round(prof(x)))
        for y in range(top + 3, FH, 4):
            if (x + y * 2) % 9 < 3:
                pxw(im, x, y, S[2] if y < top + 10 else S[3])
    # småsten
    rnd = random.Random(2)
    for i in range(14):
        x = rnd.randrange(FW); y = int(prof(x)) + rnd.randint(1, 12)
        r = rnd.choice([1, 1, 2])
        c1, c2 = uw('sv3', 0.3), uw('sv4', 0.3)
        if rnd.random() < 0.4:
            c1, c2 = uw('b3', 0.3), uw('b4', 0.4)
        hl(im, x, x + r, y, c1, wrap=True); pxw(im, x + r + 1, y, c2)
        if r > 1:
            hl(im, x + 1, x + r, y - 1, uw('sv2', 0.3), wrap=True)
    # snäcka
    sx = 84; sy = int(prof(sx)) - 3
    grid(im, sx, sy, ['.abb.', 'abcbd', 'bcdcd', '.dddd'],
         {'a': 'r1', 'b': uw('r2', 0.2), 'c': uw('b3', 0.2), 'd': uw('b4', 0.2)})
    # tuvor
    for (x, hh) in ((20, 6), (22, 4), (58, 5), (110, 7), (112, 4)):
        top = int(prof(x))
        for j in range(hh):
            pxw(im, x + (j // 3), top - j, 'g3' if j < hh - 2 else 'g2')
    return finish(im, uw('ink', 0.2))


# ---------------------------------------------------------------- z2 vassen: dy, vass och näckrosstjälkar
def floor_z2():
    im = new(FW, FH)
    M = [uw('g4', 0.25, 'w5'), mix('b5', 'g5', 0.5), mix('b6', 'g6', 0.5), 'inkgreen']
    prof = lambda x: 59 + 2 * math.sin(K * x + 1.0) + 1.2 * math.sin(4 * K * x)
    plants = new(FW, FH)
    # näckrosstjälkar som går upp ur bild
    for (x0, ph) in ((14, 0.0), (52, 1.7), (93, 3.1)):
        for y in range(0, int(prof(x0)) + 1):
            x = x0 + 3 * math.sin(y / 14.0 + ph)
            pxw(plants, x, y, mix('g4', 'b3', 0.4))
            pxw(plants, x + 1, y, mix('g5', 'b4', 0.4))
    # vassrör (40–70 px höga)
    rnd = random.Random(8)
    reeds = [(4, 52), (9, 63), (26, 45), (31, 68), (35, 56), (63, 41), (70, 60), (74, 48), (101, 66),
             (106, 50), (112, 58), (121, 44)]
    for (x0, hh) in reeds:
        base = int(prof(x0)) + 1
        lean = rnd.uniform(-0.12, 0.12)
        for j in range(hh):
            x = x0 + lean * j
            y = base - j
            c1 = 'g3' if j < hh - 6 else 'g2'
            pxw(plants, x, y, c1)
            if j < hh * 0.6:
                pxw(plants, x + 1, y, 'g4')
        # brun topp på några
        if hh > 55:
            for j in range(hh - 6, hh - 1):
                pxw(plants, x0 + lean * j, base - j, 'b3'); pxw(plants, x0 + lean * j + 1, base - j, 'b4')
        # blad
        for (start, side, l) in ((4, -1, 14), (10, 1, 11)):
            for j in range(l):
                xx = x0 + side * (j * 0.45 + j * j * 0.02)
                pxw(plants, xx, base - start - j, 'g4' if j < l - 3 else 'g3')
    finish(plants, 'inkgreen')
    im.alpha_composite(plants)
    g = new(FW, FH)
    ground(g, prof, M, [1, 4, 9, 99])
    for i in range(16):
        x = rnd.randrange(FW); y = int(prof(x)) + rnd.randint(2, 10)
        pxw(g, x, y, M[2]); pxw(g, x + 1, y, M[2])
    # nedfallna löv/kvistar
    for x in (40, 84):
        y = int(prof(x))
        hl(g, x, x + 4, y, 'b3', wrap=True)
    finish(g, 'inkgreen')
    im.alpha_composite(g)
    return im


# ---------------------------------------------------------------- z3 djupet: stora mörka stenblock
def floor_z3():
    im = new(FW, FH)
    R = [mix('n6', 'w5', 0.4), mix('n7', 'w6', 0.3), mix('n7', 'n8', 0.6), 'n8', 'ink2']
    prof = lambda x: 61 + 1.5 * math.sin(K * x + 0.2) + 0.8 * math.sin(5 * K * x)
    ground(im, prof, ['n8', mix('n8', 'ink2', 0.5), 'ink2'], [2, 6, 99])
    rocks = new(FW, FH)
    for n_, (cx, cy, rx, ry) in enumerate(((16, 55, 15, 12), (42, 61, 10, 7), (72, 52, 19, 15), (100, 61, 9, 6),
                                           (118, 56, 12, 10), (57, 65, 6, 4))):
        rock(rocks, cx, cy, rx, ry, R, seed=n_ * 7 + 3)
        # mossa på toppen
        for x in range(int(cx - rx * 0.6), int(cx + rx * 0.3)):
            for y in range(int(cy - ry) - 1, int(cy)):
                if getw(rocks, x, y)[3] and not getw(rocks, x, y - 1)[3]:
                    pxw(rocks, x, y, mix('g4', 'w5', 0.45))
                    if bay(x, y) < 0.5:
                        pxw(rocks, x, y + 1, mix('g5', 'w6', 0.4))
                    break
        # spricka
        for j in range(int(ry * 0.6)):
            pxw(rocks, cx + rx * 0.25 + j * 0.3, cy - ry * 0.3 + j, 'ink2')
    finish(rocks, 'ink2')
    im.alpha_composite(rocks)
    # grus
    rnd = random.Random(13)
    for i in range(24):
        x = rnd.randrange(FW); y = rnd.randint(66, 71)
        if not getw(rocks, x, y)[3]:
            pxw(im, x, y, mix('sv5', 'n8', 0.4))
    return im


# ---------------------------------------------------------------- z4 silverviken: silversand, glittrande stenar, frostväxter
def floor_z4():
    im = new(FW, FH)
    S = [mix('sv1', 'w3', 0.25), mix('sv2', 'w4', 0.3), mix('sv3', 'w5', 0.35), mix('sv4', 'n7', 0.4)]
    prof = lambda x: 57 + 2.5 * math.sin(K * x + 2.0) + 1.3 * math.sin(3 * K * x + 0.4)
    plants = new(FW, FH)
    # frostiga växter: fjäderlika blad
    for (x0, hh, s) in ((10, 16, 1), (46, 12, -1), (79, 18, 1), (108, 11, -1)):
        base = int(prof(x0))
        for j in range(hh):
            x = x0 + s * math.sin(j / 6.0) * 1.5
            pxw(plants, x, base - j, mix('n4', 'w4', 0.3))
            if j > 2 and j % 3 == 0:
                l = max(1, int((hh - j) / 3))
                for i in range(1, l + 1):
                    pxw(plants, x - i, base - j - i // 2, 'n2' if i == l else 'w2')
                    pxw(plants, x + i, base - j - i // 2, 'n2' if i == l else 'w2')
        pxw(plants, x0, base - hh, 'n1')
    finish(plants, mix('n7', 'w6', 0.5))
    im.alpha_composite(plants)
    g = new(FW, FH)
    ground(g, prof, S, [1, 4, 10, 99])
    rnd = random.Random(21)
    for i in range(30):
        x = rnd.randrange(FW); y = int(prof(x)) + rnd.randint(1, 13)
        pxw(g, x, y, S[2] if i % 2 else S[0])
    # glittrande stenar
    for (x, d, r) in ((24, 2, 3), (63, 1, 4), (95, 3, 2), (120, 1, 3)):
        y = int(prof(x)) + d
        blob(g, x, y, r, r * 0.7, [mix('sv2', 'w3', 0.2), 'sv3', 'sv4', 'sv5'], dith=0.3)
        pxw(g, x - 1, y - 1, 'sv1')
    outline_wrap(g, mix('n7', 'w6', 0.5))
    # glimtar (plus-form)
    for (x, d) in ((24, -3), (63, -4), (96, 0), (40, 5), (78, 8)):
        y = int(prof(x)) + d
        pxw(g, x, y, 'sv1')
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            pxw(g, x + dx, y + dy, 'w1')
    im.alpha_composite(g)
    return im


# ---------------------------------------------------------------- z5 kallkällan: iskristaller och bubblande källa
def floor_z5():
    im = new(FW, FH)
    S = [mix('w2', 'n2', 0.3), 'w3', mix('w3', 'w4', 0.5), 'w5']
    prof = lambda x: 60 + 2 * math.sin(K * x + 0.9) + 1 * math.sin(6 * K * x + 1.5)
    ground(im, prof, S, [1, 4, 9, 99])
    cr = new(FW, FH)
    # kristallkluster: kantiga skärvor
    for (x0, hh, n) in ((8, 20, 4), (38, 12, 3), (88, 24, 5), (118, 14, 3)):
        base = int(prof(x0)) + 2
        for i in range(n):
            a = (i - (n - 1) / 2) * 0.35
            L = hh * (1 - abs(a) * 0.9)
            tipx = x0 + math.sin(a) * L; tipy = base - math.cos(a) * L
            w = 2.2 if i % 2 == 0 else 1.6
            # skärva = smal fyrhörning
            pts = [(x0 + (i - n / 2) * 1.5 - w, base), (tipx - 0.5, tipy), (tipx + 0.5, tipy),
                   (x0 + (i - n / 2) * 1.5 + w, base)]
            poly(cr, pts, 'w2', wrap=True)
            # ljus vänsterkant
            line(cr, pts[0][0] + 1, base - 1, tipx, tipy + 1, 'w1', wrap=True)
            line(cr, pts[3][0] - 1, base - 1, tipx + 0.5, tipy + 2, 'w3', wrap=True)
    outline_wrap(cr, 'w5')
    im.alpha_composite(cr)
    # källan: ett hål i botten där bubblor stiger
    vx = 62; vy = int(prof(vx))
    for x in range(vx - 5, vx + 6):
        pxw(im, x, vy, 'w5' if abs(x - vx) < 4 else 'w4')
        if abs(x - vx) < 3:
            pxw(im, x, vy + 1, 'w6')
    hl(im, vx - 6, vx - 5, vy - 1, 'w2', wrap=True); hl(im, vx + 5, vx + 6, vy - 1, 'w2', wrap=True)
    rnd = random.Random(4)
    y = vy - 3
    i = 0
    while y > 2:
        r = 0 if y > vy - 12 else (1 if y > vy - 32 else 2)
        x = vx + 2.5 * math.sin(y / 5.0 + i) + rnd.uniform(-1, 1)
        if r == 0:
            pxw(im, x, y, 'w1')
        elif r == 1:
            grid(im, int(x) - 1, y - 1, ['.a.', 'a.b', '.b.'], {'a': 'w1', 'b': 'w2'})
        else:
            grid(im, int(x) - 2, y - 2, ['.aa.', 'a..b', 'a..b', '.bb.'], {'a': 'w1', 'b': 'w2'})
            px(im, int(x) - 1, y - 1, 'n1')
        y -= 3 + r * 2 + rnd.randint(0, 2)
        i += 1
    return im


# ---------------------------------------------------------------- z6 avgrunden: mörk klippkant med lysande växter
def floor_z6():
    im = new(FW, FH)
    RK = [mix('n8', 'p5', 0.3), mix('n9', 'p5', 0.25), 'n9', 'ink2']
    prof = lambda x: (34 + 14 * math.sin(K * x + 0.3) + 6 * math.sin(3 * K * x + 1.2) + 2.5 * math.sin(9 * K * x)
                      + 1.5 * abs(math.sin(17 * K * x)))
    rock = new(FW, FH)
    for x in range(FW):
        top = int(round(prof(x)))
        slope = prof(x + 1) - prof(x - 1)
        for y in range(max(0, top), FH):
            d = y - top
            c = RK[2]
            if d == 0:
                c = RK[0] if slope > -0.3 else RK[1]
            elif d < 3 and slope > 0.2:
                c = RK[1]
            # skikt i klippan (vågräta, brutna)
            yy = y + int(round(1.5 * math.sin(x * 0.11)))
            if d > 2 and yy % 10 == 0 and (x // 9 + y // 10) % 3:
                c = RK[3]
                if get(rock, x, y - 1)[3]:
                    pxw(rock, x, y - 1, RK[1])
            pxw(rock, x, y, c)
    outline_wrap(rock, 'ink2')
    im.alpha_composite(rock)
    # lysande små växter
    rnd = random.Random(66)
    for i in range(16):
        x = rnd.randrange(FW)
        top = int(round(prof(x)))
        hh = rnd.randint(2, 6)
        green = i % 3 != 0
        tip = 'a3' if green else 'p3'
        core = 'a1' if green else 'p1'
        stem = 'a6' if green else 'p5'
        for j in range(hh):
            pxw(im, x, top - 1 - j, stem)
        pxw(im, x, top - 1 - hh, tip)
        if hh > 3:
            pxw(im, x - 1, top - hh, tip); pxw(im, x + 1, top - hh + 1, tip)
            pxw(im, x, top - 1 - hh, core)
    # små lysande prickar i klippan
    for i in range(12):
        x = rnd.randrange(FW); y = rnd.randint(int(prof(x)) + 4, FH - 1)
        pxw(im, x, y, 'a4' if i % 2 else 'p4')
    return im


# ---------------------------------------------------------------- ljusstrålar (64×120, halvgenomskinligt)
def rays():
    W, H = 64, 120
    im = new(W, H)
    c = mix('w1', 'a1', 0.3)
    beams = [(-0.36, 2.2, 0.7), (-0.17, 3.6, 1.0), (0.02, 2.4, 0.7), (0.17, 4.0, 0.95), (0.35, 2.2, 0.65)]
    for y in range(H):
        fall = min(1.0, (1 - y / H) ** 1.2 * 1.15)
        for x in range(W):
            a = 0.0
            for (s, w, st) in beams:
                bx = 32 + s * (y + 8)
                ww = w * (1 + y / 90.0)
                d = abs(x + 0.5 - bx) / ww
                if d < 1:
                    a = max(a, st * (1 - d * d) * fall)
            if a <= 0.02:
                continue
            al = a * 130
            lv = [0, 40, 75, 110, 130]
            q = al / 130 * (len(lv) - 1)
            qi = int(q) + (1 if (q - int(q)) > bay(x, y) else 0)
            al = lv[max(0, min(len(lv) - 1, qi))]
            if al:
                im.putpixel((x, y), (c[0], c[1], c[2], al))
    return im


# ---------------------------------------------------------------- vattenväxt (12×40 × 4)
def weed_frame(f):
    W, H = 12, 40
    lay = new(W, H)
    ph = f / 4.0 * TAU
    pts = []
    for j in range(38):
        t = j / 37.0
        x = 5.5 + 2.6 * math.sin(ph) * t ** 1.4 + 0.9 * math.sin(t * 6 + ph) * t
        y = 39 - j
        pts.append((x, y))
        px(lay, x, y, 'g3')
        if t < 0.55:
            px(lay, x + 1, y, 'g4')
    # blad, omväxlande vänster/höger, följer svajet
    for n, j in enumerate(range(5, 36, 5)):
        x, y = pts[j]
        side = -1 if n % 2 == 0 else 1
        t = j / 37.0
        l = 4 if t < 0.7 else 3
        drift = math.sin(ph) * 0.6
        for i in range(1, l + 1):
            xx = x + side * i
            yy = y - i * 0.5 - (drift * i * 0.3 if side > 0 else -drift * i * 0.3)
            px(lay, xx, yy, 'g2' if i < l - 1 else 'g3')
            if 1 < i < l:
                px(lay, xx, yy + 1, 'g3')
                px(lay, xx, yy - 1, 'g2' if i == 2 else 'g3')
    px(lay, pts[-1][0], pts[-1][1] - 1, 'g2')
    outline(lay, 'inkgreen')
    return lay


def weed():
    return strip([weed_frame(f) for f in range(4)])


def build(reg):
    for z in range(1, 7):
        reg.add('water_z%d' % z, water('water_z%d' % z), 'water')
    fl = [floor_z1, floor_z2, floor_z3, floor_z4, floor_z5, floor_z6]
    for z in range(1, 7):
        reg.add('floor_z%d' % z, fl[z - 1](), 'water')
    reg.add('rays', rays(), 'water', semi=True)
    reg.add('weed', weed(), 'water', frames=4, fps=4)


def previews(reg):
    I = reg.images
    sheet = new(6 * 70, 240, col('ink'))
    for z in range(1, 7):
        x0 = (z - 1) * 70
        for i in range(8):
            paste(sheet, I['water_z%d' % z], x0 + i * 8, 0)
    save_prev('a_water', sheet, 2)
    fl = new(256 * 2 + 8, (FH + 4) * 3, col('ink'))
    for z in range(1, 7):
        x0 = ((z - 1) % 2) * 264; y0 = ((z - 1) // 2) * (FH + 4)
        wtr = I['water_z%d' % z]
        for x in range(0, 256, 8):
            paste(fl, wtr.crop((0, 240 - FH, 8, 240)), x0 + x, y0)
        paste(fl, I['floor_z%d' % z], x0, y0); paste(fl, I['floor_z%d' % z], x0 + 128, y0)
    save_prev('a_floors', fl, 3)
    w = new(64 + 4 * 14, 120, col('w4'))
    dgrad(w, 0, 0, w.width, 120, ['w3', mix('w3', 'w4', 0.5), 'w4', mix('w4', 'w5', 0.5)], None, sharp=0.3)
    paste(w, I['rays'], 0, 0)
    for i, f in enumerate(frames_of(I['weed'], 12)):
        paste(w, f, 66 + i * 14, 80)
    save_prev('a_rays_weed', w, 4)
    gif('a_weed', frames_of(I['weed'], 12), scale=8, ms=250, bg='#2e78ab')
