# -*- coding: utf-8 -*-
"""1.1 – Ishavsfjorden (sjö f): havsvattnet och bottnarna i z7–z9, fjordstranden med fyren, sjöboden i tre steg
(dag och natt) och fjordens sjökort.

Allt här är nytt; de andra modulerna lämnas orörda så att 1.0-grafiken blir pixelidentisk.
"""
from lib import *
from sky import nightify, night_mul
from water import FW, FH, K, uw, ground, rock, finish
from cabin import put, boards, snow_cap, glow, lantern, boat
from lakemap import MW, MH, PAPER, INK, bez_pts, compass, spruce_sym

# ================================================================ vattnet (8×240): kallare och grönare än sjöarna
WATER_F = {
    # Fjordmynningen: ljust, grunt, turkos
    'water_z7': ([mix('w2', 'a3', 0.22), mix('w3', 'a3', 0.25), mix('w3', 'a4', 0.28), mix('w4', 'a4', 0.3),
                  mix('w4', 'a5', 0.32), mix('w5', 'a5', 0.35)], [0, 0.14, 0.32, 0.55, 0.78, 1.0]),
    # Tångskogen: mellandjupt, blågrönt med en brun ton av tången
    'water_z8': ([mix('w4', 'a4', 0.35), mix('w5', 'a5', 0.4), mix(mix('w5', 'a5', 0.45), 'b4', 0.22),
                  mix(mix('w6', 'a6', 0.45), 'b5', 0.25), mix(mix('w7', 'a6', 0.4), 'b6', 0.3)],
                 [0, 0.25, 0.5, 0.78, 1.0]),
    # Ishavsdjupet: kallt blåsvart
    'water_z9': ([mix('w6', 'a6', 0.3), mix('w7', 'a6', 0.28), mix('w7', 'ink2', 0.45), mix('ink2', 'a6', 0.14),
                  'ink2'], [0, 0.2, 0.45, 0.72, 1.0]),
}


def water_f(name):
    ramp, stops = WATER_F[name]
    im = new(8, 240)
    dgrad(im, 0, 0, 8, 240, ramp, stops, sharp=0.3)
    return im


# ================================================================ små bottendjur
def starfish(im, x, y, c=('r2', 'r3', 'r4')):
    grid(im, x - 3, y - 3, [
        '...a...',
        '..aba..',
        'aabcbaa',
        '.abbba.',
        '.ab.ba.',
        '.a...a.',
    ], {'a': uw(c[2], 0.15), 'b': uw(c[1], 0.15), 'c': uw(c[0], 0.1)})


def scallop(im, x, y):
    grid(im, x - 2, y - 2, ['.aba.', 'abcba', 'abcba', '.ddd.'],
         {'a': uw('r2', 0.25), 'b': uw('r1', 0.2), 'c': uw('b2', 0.2), 'd': uw('b4', 0.25)})


def mussels(im, x, y, n=3):
    for i in range(n):
        xx = x + i * 3 - (i // 2); yy = y - (i % 2)
        grid(im, xx, yy, ['ab.', 'bbc'], {'a': mix('w4', 'n6', 0.3), 'b': mix('n8', 'p5', 0.25), 'c': 'n9'})


def urchin(im, x, y):
    grid(im, x - 3, y - 3, [
        'k..k..k',
        '.kaab..',
        'kaabbbk',
        '.abbbc.',
        'k.ccc.k',
    ], {'a': mix('p3', 'w4', 0.25), 'b': mix('p4', 'w5', 0.25), 'c': mix('p5', 'n8', 0.3), 'k': mix('p4', 'n8', 0.35)})


# ================================================================ z7 Fjordmynningen: sand och sten, snäckor och sjöstjärnor
def floor_z7():
    im = new(FW, FH)
    S = [uw(mix('b1', 'sv2', 0.35), 0.28, 'w2'), uw(mix('b2', 'sv3', 0.35), 0.3, 'w3'),
         uw(mix('b3', 'sv4', 0.4), 0.38, 'w4'), uw(mix('b4', 'sv5', 0.4), 0.45, 'w5')]
    prof = lambda x: 57 + 2.5 * math.sin(K * x + 1.4) + 1.4 * math.sin(3 * K * x + 0.3) + 0.6 * math.sin(8 * K * x)
    ground(im, prof, S, [1, 5, 11, 99])
    # sandvågor
    for x in range(FW):
        top = int(round(prof(x)))
        for y in range(top + 3, FH, 4):
            if (x + y * 2) % 11 < 3:
                pxw(im, x, y, S[2] if y < top + 10 else S[3])
    # stenar (grå, kantiga) med lite tång på toppen
    rocks = new(FW, FH)
    R = [uw('sv2', 0.3, 'w3'), uw('sv3', 0.3, 'w4'), uw('sv4', 0.32, 'w5'), uw('sv5', 0.38, 'w6'),
         mix('n8', 'w6', 0.3)]
    stones = ((14, 56, 9, 7), (24, 60, 5, 4), (70, 54, 11, 8), (83, 59, 5, 3), (113, 58, 7, 5))
    for n_, (cx, cy, rx, ry) in enumerate(stones):
        rock(rocks, cx, cy, rx, ry, R, seed=n_ * 11 + 5)
    finish(rocks, mix('n8', 'w6', 0.4))
    im.alpha_composite(rocks)
    # blåmusslor på stenarnas fot
    mussels(im, 18, 61, 3)
    mussels(im, 74, 61, 4)
    # blåstång i små buskar på stenarna
    TUFT = [uw(mix('b3', 'g3', 0.45), 0.2), uw(mix('b4', 'g4', 0.5), 0.22), uw(mix('b5', 'g5', 0.5), 0.25)]
    for x in (12, 16, 69, 75, 111):
        for y in range(FH):
            if getw(rocks, x, y)[3]:
                tuft(im, x, y + 1, TUFT)
                break
    # småsten
    rnd = random.Random(72)
    for i in range(16):
        x = rnd.randrange(FW); y = int(prof(x)) + rnd.randint(1, 12)
        if getw(rocks, x, y)[3]:
            continue
        c1, c2 = (uw('sv3', 0.3), uw('sv4', 0.3)) if i % 3 else (uw('b3', 0.3), uw('b4', 0.4))
        pxw(im, x, y, c1); pxw(im, x + 1, y, c2)
    # sjöstjärnor och snäckor i sanden
    starfish(im, 44, int(prof(44)) + 3)
    starfish(im, 98, int(prof(98)) + 5, ('y1', 'y3', 'y4'))
    scallop(im, 33, int(prof(33)) + 1)
    scallop(im, 122, int(prof(122)) + 2)
    # en liten snäcka (strandsnäcka) med spiral
    sx = 56; sy = int(prof(sx)) - 2
    grid(im, sx, sy, ['.ab.', 'abca', '.ddd'], {'a': uw('sv3', 0.2), 'b': uw('sv1', 0.2), 'c': uw('sv5', 0.2),
                                                 'd': uw('sv4', 0.3)})
    return im


# ================================================================ z8 Tångskogen: höga tångruskor
KELP = [uw(mix('b3', 'g3', 0.5), 0.15, 'w4'), uw(mix('b3', 'g4', 0.5), 0.2, 'w5'),
        uw(mix('b4', 'g4', 0.5), 0.2, 'w5'), uw(mix('b5', 'g5', 0.5), 0.25, 'w6')]


def kelp_plant(lay, x0, base, hh, ph, rnd, ramp=KELP):
    """En tångruska: smal stjälk med långa breda band (blad) som böljar uppåt och åt sidorna."""
    pts = []
    for j in range(hh):
        y = base - j
        x = x0 + 1.4 * math.sin(j / 12.0 + ph) + 0.5 * math.sin(j / 5.0 + ph * 2)
        pts.append((x, y))
        pxw(lay, x, y, ramp[2]); pxw(lay, x + 1, y, ramp[3])
    j = rnd.randint(7, 12)
    side = 1 if rnd.random() < 0.5 else -1
    while j < hh - 3:
        x, y = pts[j]
        L = rnd.randint(13, 22)
        for i in range(L):
            t = i / float(L)
            w = 0.6 + 2.8 * math.sin(math.pi * min(1.0, t * 1.05 + 0.04))
            cx = x + 0.5 + side * (1.5 + i * 0.42) + 1.4 * math.sin(i * 0.32 + ph + j)
            cy = y - i * 0.9
            xs = int(round(cx - w / 2)); xe = int(round(cx + w / 2))
            for xx in range(xs, xe + 1):
                c = ramp[0] if xx == xs else (ramp[2] if xx == xe else ramp[1])
                if xe - xs >= 3 and xx == xs + 1 and i % 5 == 2:
                    c = ramp[0]
                pxw(lay, xx, cy, c)
        side = -side
        j += rnd.randint(9, 14)
    # toppbladet
    x, y = pts[-1]
    for i in range(10):
        w = 0.6 + 2.2 * math.sin(math.pi * min(1.0, i / 10.0 + 0.05))
        cx = x + 0.5 + 1.2 * math.sin(i * 0.4 + ph)
        xs = int(round(cx - w / 2)); xe = int(round(cx + w / 2))
        for xx in range(xs, xe + 1):
            pxw(lay, xx, y - i, ramp[0] if xx == xs else (ramp[2] if xx == xe else ramp[1]))


def tuft(im, x, y, ramp):
    """Liten buske av blåstång (sitter på sten eller sand)."""
    grid(im, x - 2, y - 4, ['.a.a.', 'abab.', '.bbab', 'b.bb.', '..c..'],
         {'a': ramp[0], 'b': ramp[1], 'c': ramp[2]})


def floor_z8():
    im = new(FW, FH)
    rnd = random.Random(88)
    prof = lambda x: 61 + 1.8 * math.sin(K * x + 2.1) + 1.0 * math.sin(4 * K * x + 0.7)
    # bortre tång: matt och blåare, utan kontur
    back = new(FW, FH)
    BK = [mix(KELP[1], 'w5', 0.55), mix(KELP[2], 'w6', 0.55), mix(KELP[3], 'w6', 0.55), mix(KELP[3], 'w7', 0.6)]
    for (x0, hh, ph) in ((6, 60, 2.0), (40, 68, 0.4), (63, 50, 3.3), (91, 70, 1.2), (122, 58, 4.1)):
        kelp_plant(back, x0, int(prof(x0)), hh, ph, rnd, BK)
    im.alpha_composite(back)
    # främre tång
    plants = new(FW, FH)
    for (x0, hh, ph) in ((20, 70, 0.0), (52, 64, 2.7), (78, 46, 0.9), (104, 72, 3.6)):
        kelp_plant(plants, x0, int(prof(x0)) + 1, hh, ph, rnd)
    finish(plants, 'inkgreen')
    im.alpha_composite(plants)
    # botten: mörk sten och grus
    g = new(FW, FH)
    M = [uw(mix('sv4', 'g5', 0.4), 0.3, 'w5'), uw(mix('sv5', 'g6', 0.4), 0.3, 'w6'), mix('n8', 'g6', 0.4), 'inkgreen']
    ground(g, prof, M, [1, 4, 9, 99])
    for i in range(20):
        x = rnd.randrange(FW); y = int(prof(x)) + rnd.randint(2, 10)
        pxw(g, x, y, M[0] if i % 3 else M[2]); pxw(g, x + 1, y, M[1])
    # fästen (rötterna) vid foten av varje ruska
    for x0 in (20, 52, 78, 104):
        y = int(prof(x0))
        grid(g, x0 - 2, y - 1, ['.a.a.', 'abbba', 'b.b.b'], {'a': KELP[2], 'b': KELP[3]})
    finish(g, 'inkgreen')
    im.alpha_composite(g)
    urchin(im, 40, int(prof(40)))
    urchin(im, 90, int(prof(90)) + 1)
    starfish(im, 64, int(prof(64)) + 3, ('r1', 'r2', 'r4'))
    return im


# ================================================================ z9 Ishavsdjupet: mörk dy, sjöpennor och lysande prickar
def floor_z9():
    im = new(FW, FH)
    rnd = random.Random(99)
    prof = lambda x: 62 + 2.2 * math.sin(K * x + 0.6) + 1.2 * math.sin(3 * K * x + 2.4) + 0.5 * math.sin(9 * K * x)
    D = [mix('w6', 'n8', 0.55), mix('n9', 'w7', 0.35), mix('ink2', 'w7', 0.2), 'ink2']
    # klippor längst bak
    rocks = new(FW, FH)
    R = [mix('w6', 'n8', 0.5), mix('n8', 'w7', 0.4), mix('n9', 'w7', 0.3), 'n9', 'ink2']
    for n_, (cx, cy, rx, ry) in enumerate(((22, 58, 13, 10), (86, 57, 16, 12), (120, 61, 8, 6))):
        rock(rocks, cx, cy, rx, ry, R, seed=n_ * 5 + 91)
    finish(rocks, 'ink2')
    im.alpha_composite(rocks)
    g = new(FW, FH)
    ground(g, prof, D, [1, 4, 9, 99])
    for i in range(18):
        x = rnd.randrange(FW); y = int(prof(x)) + rnd.randint(2, 9)
        pxw(g, x, y, D[1])
    im.alpha_composite(g)
    # sjöpennor: bleka stjälkar med fjäderlika toppar som lyser svagt
    for (x0, hh) in ((8, 14), (44, 10), (58, 17), (104, 12)):
        base = int(prof(x0))
        for j in range(hh):
            x = x0 + 0.6 * math.sin(j * 0.35)
            pxw(im, x, base - j, mix('w5', 'n8', 0.45) if j < hh - 5 else mix('w4', 'a5', 0.35))
            if j >= hh - 6 and j % 2 == 0:
                pxw(im, x - 1, base - j, mix('w4', 'a5', 0.4)); pxw(im, x + 1, base - j - 1, mix('w4', 'a5', 0.4))
        pxw(im, x0, base - hh, 'a2')
    # ormstjärna (tunna böjda armar)
    cx, cy = 72, int(prof(72)) + 1
    for a in range(5):
        ang = a * TAU / 5 + 0.3
        for i in range(1, 6):
            bend = 0.12 * i
            pxw(im, cx + math.cos(ang + bend) * i, cy + math.sin(ang + bend) * i * 0.45, mix('sv4', 'n8', 0.4))
    pxw(im, cx, cy, mix('sv3', 'n8', 0.3))
    # lysande prickar (mareld) i vattnet ovanför och på botten
    for i in range(20):
        x = rnd.randrange(FW)
        y = rnd.randint(4, int(prof(x)) - 3) if i < 13 else rnd.randint(int(prof(x)) + 2, FH - 2)
        if getw(rocks, x, y)[3] and i < 13:
            continue
        c = ('a3', 'w2', 'a2', 'w3')[i % 4]
        pxw(im, x, y, c)
        if i % 5 == 0 and i < 13:   # några större, med ett svagt sken runt
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                pxw(im, x + dx, y + dy, mix(c, 'w7', 0.55))
    return im


# ================================================================ fjordstranden (256×80, kaklas)
SW_, SH_ = 256, 80
LAMP_F = (121, 39)       # fyrens lykta i shore_f (mitten på lyktrutan, x 119..122, y 38..40)


def _seg_dist(x, y, p0, p1):
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / L))
    return math.hypot(x - (x0 + dx * t), y - (y0 + dy * t))


def mountain(lay, ax, ay, sl, sr, base, P, seed, snow=0.4, spurs=4, rough=1.4, wrap=True):
    """Ett fjäll i fasetter: huvudåsen går ned från toppen och sidoåsar grenar av åt båda hållen. Ytan till
    vänster om närmaste ås får ljus (ljuset kommer uppifrån vänster), till höger skugga. Snö ovanför en taggig
    snögräns, längre ned längs åsarna och i fläckar på berget. sl/sr = lutning (px ned per px i sidled)."""
    rnd = random.Random(seed)
    f = pxw if wrap else px
    nz = PNoise(seed, 256, cell=5, H=8)
    nz2 = PNoise(seed + 7, 256, cell=2, H=8)
    patch = PNoise(seed + 3, 256, cell=4, H=260)
    span_l = int((base - ay) / sl) + 8; span_r = int((base - ay) / sr) + 8
    tops = {}
    for x in range(ax - span_l, ax + span_r + 1):
        d = x - ax
        s = sl if d < 0 else sr
        r = min(1.0, abs(d) / 5.0)
        t = ay + s * abs(d) + ((nz(x) - 0.5) * 2 + (nz2(x) - 0.5) * 0.8) * rough * r * (0.6 + 0.4 * s)
        if t < base:
            tops[x] = t
    # åsarna
    segs = []
    main = [(ax + 0.5, float(ay))]
    x, y = ax + 0.5, float(ay)
    lean = rnd.uniform(-0.2, 0.3)
    while y < base + 4:
        dy = rnd.uniform(4, 7)
        y += dy; x += lean * dy + rnd.uniform(-0.8, 0.8)
        main.append((x, y))
    segs += [(main[i], main[i + 1]) for i in range(len(main) - 1)]
    n_main = len(segs)
    side = -1 if rnd.random() < 0.5 else 1
    for i in range(spurs):
        sy = ay + (base - ay) * (0.12 + 0.72 * (i + rnd.random() * 0.6) / spurs)
        a, b = next((a, b) for (a, b) in segs if a[1] <= sy <= b[1])
        sx = a[0] + (b[0] - a[0]) * (sy - a[1]) / max(1e-6, b[1] - a[1])   # punkten på huvudåsen
        s = sl if side < 0 else sr
        pts = [(sx, sy)]
        qx, qy = sx, sy
        for k in range(3):
            dx = rnd.uniform(4, 9) * side
            qx += dx; qy += abs(dx) * s * rnd.uniform(0.75, 1.05)
            pts.append((qx, qy))
        segs += [(pts[k], pts[k + 1]) for k in range(3)]
        side = -side
    sline = {x: ay + (base - ay) * snow + 4 * (nz(x + 40) - 0.5) + 2.5 * (nz2(x + 9) - 0.5) for x in tops}
    for x, t in tops.items():
        top = int(round(t))
        for y in range(top, base + 1):
            best = 1e9; side_ = 0.0; spur = False
            for i, (a, b) in enumerate(segs):
                dd = _seg_dist(x + 0.5, y + 0.5, a, b)
                if dd < best:
                    (x0_, y0_), (x1_, y1_) = (a, b) if a[1] <= b[1] else (b, a)
                    best = dd; spur = i >= n_main
                    side_ = (x1_ - x0_) * (y + 0.5 - y0_) - (y1_ - y0_) * (x + 0.5 - x0_)
            lit = side_ > 0
            d = y - top
            sn = y < sline[x] or (spur and best < 1.8 and y < sline[x] + 9 and lit) or \
                (y < sline[x] + 22 and patch(x, y * 2.5) > (0.74 if lit else 0.82))
            if sn:
                if lit:
                    c = P['s1'] if d < 2 or (bay(x, y) < 0.3 and y < sline[x] - 4) else P['s2']
                else:
                    c = P['s4'] if best < 1.3 else P['s3']
            else:
                if lit:
                    c = P['r1'] if not (best > 5 and bay(x, y) < 0.2) else P['r2']
                else:
                    c = P['r3'] if best < 2.5 else P['r2']
                    if best >= 2.5 and bay(x, y) < 0.15:
                        c = P['r3']
            f(lay, x, y, c)
    return tops


NEAR = {'s1': 'n1', 's2': 'n2', 's3': 'n3', 's4': 'n4',
        'r1': mix('sv4', 'n5', 0.35), 'r2': mix('sv5', 'n6', 0.4), 'r3': mix('sv5', 'n7', 0.55), 'r4': 'n8'}
MID = {'s1': 'n2', 's2': mix('n2', 'n3', 0.5), 's3': 'n3', 's4': mix('n3', 'n4', 0.5),
       'r1': mix('n4', 'sv4', 0.3), 'r2': mix('n5', 'sv4', 0.3), 'r3': mix('n5', 'n6', 0.5), 'r4': 'n6'}
FAR = {'s1': mix('n3', 'n2', 0.4), 's2': 'n3', 's3': mix('n3', 'n4', 0.45), 's4': 'n4',
       'r1': 'n4', 'r2': mix('n4', 'n5', 0.5), 'r3': 'n5', 'r4': 'n5'}


def lighthouse(lay, cx, base, lit=False):
    """Liten röd-vit fyr: 6 px bred kropp, räcke, lyktrum och rött tak. cx = mitten, base = fotens rad."""
    x0 = cx - 3
    for y in range(base - 17, base + 1):
        k = (base - y)
        narrow = 1 if k > 10 else 0
        band = ((base - y) // 4) % 2
        for x in range(x0 + narrow, x0 + 6 - narrow):
            u = x - x0
            if band:
                c = 'r3' if u < 3 else ('r4' if u < 5 else 'r5')
            else:
                c = 'n1' if u < 3 else ('n2' if u < 5 else 'n3')
            px(lay, x, y, c)
    # dörr
    vl(lay, cx - 1, base - 3, base, 'b5'); vl(lay, cx, base - 3, base, 'b6')
    # räcket
    y = base - 18
    hl(lay, x0 - 1, x0 + 6, y, 'n8'); px(lay, x0 - 1, y - 1, 'n8'); px(lay, x0 + 6, y - 1, 'n8')
    # lyktrummet
    for yy in range(base - 21, base - 18):
        for x in range(x0 + 1, x0 + 5):
            if lit:
                c = 'y1' if x < x0 + 3 else 'y2'
            else:
                c = 'w2' if x < x0 + 3 else 'w4'
            px(lay, x, yy, c)
    # taket
    hl(lay, x0, x0 + 5, base - 22, 'r4'); hl(lay, x0 + 1, x0 + 4, base - 23, 'r4')
    px(lay, x0 + 1, base - 22, 'r3'); px(lay, x0 + 2, base - 23, 'r3')
    px(lay, cx - 1, base - 24, 'n8'); px(lay, cx - 1, base - 25, 'n8')


def shore_f():
    W, H = SW_, SH_
    k = TAU / W
    im = new(W, H)
    # 1) bortre fjäll längst in i fjorden
    far = new(W, H)
    for (ax, ay, sl, sr, sd) in ((100, 28, 0.9, 1.1, 3), (134, 22, 1.0, 0.85, 7), (162, 30, 0.9, 1.0, 11)):
        mountain(far, ax, ay, sl, sr, 56, FAR, sd, snow=0.55, spurs=2, rough=1.0)
    im.alpha_composite(far)
    # 2) den frusna fjorden (havsis) från fjällens fot ned mot isen
    for y in range(46, H):
        for x in range(W):
            if get(im, x, y)[3] and y < 52:
                continue
            f = (y - 46) / (H - 46.0)
            c = 'n3' if f < 0.12 else ('n2' if bay(x, y) < f * 1.8 else 'n3')
            if f > 0.55:
                c = 'n2'
            px(im, x, y, c)
    # isvallar och blå glimtar i havsisen
    for (x0, y0, L) in ((60, 55, 26), (140, 53, 18), (180, 58, 30), (98, 62, 14), (230, 54, 16)):
        for i in range(L):
            yy = y0 + int(round(0.6 * math.sin(i * 0.4 + x0)))
            pxw(im, x0 + i, yy, 'n1'); pxw(im, x0 + i, yy + 1, 'n4' if i % 3 else 'n3')
    for (x, y) in ((76, 58), (150, 60), (204, 57), (118, 66), (30, 64)):
        hl(im, x, x + 3, y, 'w2', wrap=True); pxw(im, x + 1, y - 1, 'w1')
    # 3) mellanfjäll: fjordens sidor som går in i bilden
    mid = new(W, H)
    mountain(mid, 80, 20, 1.5, 1.15, 60, MID, 21, snow=0.42, spurs=3)
    mountain(mid, 168, 24, 1.1, 1.5, 60, MID, 23, snow=0.42, spurs=3)
    outline_wrap(mid, mix('n5', 'n6', 0.5))
    im.alpha_composite(mid)
    # 4) de branta klipporna närmast: vänster (bakom sjöboden) och höger, de möts över kanten
    near = new(W, H)
    mountain(near, 30, 3, 1.3, 2.6, 76, NEAR, 31, snow=0.34, spurs=5, rough=1.8)
    mountain(near, 220, 5, 2.8, 1.4, 76, NEAR, 37, snow=0.34, spurs=5, rough=1.8)
    mountain(near, 250, 18, 1.6, 1.6, 76, NEAR, 41, snow=0.36, spurs=3)
    mountain(near, 58, 30, 1.4, 2.2, 76, NEAR, 43, snow=0.4, spurs=3)
    mountain(near, 192, 32, 2.4, 1.2, 76, NEAR, 47, snow=0.4, spurs=3)
    outline_wrap(near, 'n7')
    im.alpha_composite(near)
    # 5) skäret med fyren mitt i fjordmynningen
    sk = new(W, H)
    for y in range(58, 64):
        for x in range(110, 132):
            q = in_ell(x, y, 121, 63, 11, 5)
            if q > 1:
                continue
            ny = (y + 0.5 - 63) / 5.0; nx = (x + 0.5 - 121) / 11.0
            c = NEAR['r1'] if nx < -0.1 else (NEAR['r2'] if nx < 0.5 else NEAR['r3'])
            if ny < -0.5 or (ny < -0.2 and bay(x, y) < 0.5):
                c = 'n1' if nx < 0.3 else 'n2'
            px(sk, x, y, c)
    lighthouse(sk, LAMP_F[0], 59)
    # fyrvaktarens lilla bod
    grid(sk, 124, 54, ['..nn..', '.nnnn.', 'nnnnnn', 'rRrrRk', 'rRyrRk', 'rRrrRk'],
         {'n': 'n1', 'r': 'r3', 'R': 'r4', 'y': 'y3', 'k': 'r5'})
    hl(sk, 124, 129, 53, 'n2')
    outline(sk, 'n7')
    im.alpha_composite(sk)
    # 6) snöstranden i förgrunden (där sjöboden står och kiosken står), möter isen
    bank = new(W, H)
    for x in range(W):
        top = 72.5 + 1.6 * math.sin(2 * k * x + 0.9) + 1.0 * math.sin(5 * k * x + 0.3) + 0.6 * math.sin(11 * k * x)
        # sänkan i mitten: fjordisen syns ända ned
        mid_ = math.cos(k * (x - 121))
        top += max(0.0, mid_ - 0.55) * 18
        for y in range(int(round(top)), H):
            d = y - top
            if y >= 76:
                c = 'n2' if bay(x, y) > (y - 76) * 0.12 else 'n1'
                if y == 76 and bay(x, 0) < 0.3:
                    c = 'n3'
            elif d < 1.0:
                c = 'n1'
            elif d < 2.6:
                c = 'n1' if bay(x, y) < 0.5 else 'n2'
            else:
                c = 'n2'
            pxw(bank, x, y, c)
    for x in range(W):
        for y in range(1, H):
            if get(bank, x, y)[3] and not get(bank, x, y - 1)[3]:
                px(bank, x, y - 1, 'n4')
    # stenar som sticker upp ur snön
    for (x, y, w) in ((96, 73, 3), (156, 73, 4), (240, 73, 3)):
        for i in range(w):
            pxw(bank, x + i, y, NEAR['r2'] if i else NEAR['r1'])
            pxw(bank, x + i, y - 1, 'n1')
        pxw(bank, x + w, y, 'n4')
    im.alpha_composite(bank)
    return im


def shore_f_night(lit=True):
    """Samma fjordstrand i nattljus (allt × n5); fyren lyser och kastar ljus på skäret och isen."""
    im = nightify(shore_f(), 'n5')
    if lit:
        x0 = LAMP_F[0] - 3
        for yy in range(59 - 21, 59 - 18):
            for x in range(x0 + 1, x0 + 5):
                px(im, x, yy, 'y1' if x < x0 + 3 else 'y2')
        glow(im, LAMP_F[0], LAMP_F[1] + 0.5, 9, 0.45)
        glow(im, LAMP_F[0], 64, 14, 0.35, ry=6)
        # fyrvaktarboden har också ett tänt fönster
        px(im, 126, 58, 'y2')
        glow(im, 126.5, 58.5, 4, 0.4)
    return im


# ================================================================ sjöboden (80×60), tre steg + tom tomt
BW, BH = 80, 60
BGROUND = 59
BOAT_SMOKE = (57, 17)        # kaminrörets topp (rökens fotpunkt), samma i alla steg
BEACON_LAMP = (75, 9)        # fyrlyktans mitt i boathouse_3


def bh_gable_inside(x, y):
    """Gaveln: väggar x 28..47, y 38..57, triangel från y 27."""
    if 38 <= y <= 57:
        return 28 <= x <= 47
    if 27 <= y < 38:
        kk = y - 27
        return 37 - kk <= x <= 38 + kk
    return False


def bh_body(stage):
    lay = new(BW, BH)
    boards(lay, 28, 47, 27, 57, 'r3', 'r2', 'r4', seed=21, inside=bh_gable_inside)
    boards(lay, 48, 60, 38, 57, 'r4', 'r3', 'r5', seed=22)
    for x in range(48, 61):
        px(lay, x, 38, 'r6'); px(lay, x, 39, 'r5' if x % 3 else 'r6')
    for x in range(29, 47):
        if bh_gable_inside(x, 38):
            px(lay, x, 38, 'r4')
    # stenfot
    for x in range(28, 61):
        px(lay, x, 57, 'sv4' if x < 48 else 'sv5')
        if x % 4 == 1:
            px(lay, x, 57, 'sv3' if x < 48 else 'sv4')
    # vita knutar
    for y in range(38, 57):
        px(lay, 28, y, 'n1'); px(lay, 29, y, 'n2')
        px(lay, 46, y, 'n1'); px(lay, 47, y, 'n3')
        px(lay, 59, y, 'n3'); px(lay, 60, y, 'n4')
    # vindskivor
    for y in range(26, 40):
        kk = y - 27
        xl = 37 - kk; xr = 38 + kk
        px(lay, xl - 1, y, 'n2'); px(lay, xl, y, 'n3')
        px(lay, xr, y, 'n2'); px(lay, xr + 1, y, 'n3')
    # båtporten: dubbeldörr med vit ram och vita snedslåar
    x0, x1, y0 = 31, 44, 44
    for y in range(y0, 57):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == y0:
                c = 'n1' if (x == x0 or y == y0) else 'n3'
            elif x in (37, 38):
                c = 'n2' if x == 37 else 'n3'
            else:
                c = 'r4' if (x - x0) % 2 == 1 else 'r5'
            px(lay, x, y, c)
    for i in range(11):   # snedslåar
        px(lay, 32 + i * 5 // 11, 55 - i, 'n2')
        px(lay, 43 - i * 5 // 11, 55 - i, 'n3')
    hl(lay, 32, 36, 45, 'n2'); hl(lay, 39, 43, 45, 'n3'); hl(lay, 32, 36, 55, 'n2'); hl(lay, 39, 43, 55, 'n3')
    px(lay, 36, 50, 'y3'); px(lay, 39, 50, 'y3')     # handtag
    # litet fönster uppe i gaveln
    gable_window(lay, False)
    return lay


def gable_window(lay, night, lit=True):
    x0, y0 = 35, 31
    for y in range(y0, y0 + 6):
        for x in range(x0, x0 + 6):
            if x in (x0, x0 + 5) or y in (y0, y0 + 5) or x == x0 + 3 or y == y0 + 3:
                c = 'n1' if (x == x0 or y == y0) else 'n3'
                if night:
                    c = mix(night_mul(c), 'y3', 0.35) if lit else night_mul(c)
            elif night and lit:
                c = 'y1' if (x - x0) + (y - y0) < 5 else 'y2'
            elif night:
                c = night_mul('n7')
            else:
                c = 'n7' if (x - x0) + (y - y0) > 3 else 'n6'
            px(lay, x, y, c)


def bh_roof():
    lay = new(BW, BH)
    quad = [(38, 25), (51, 25), (63, 37), (48, 37)]
    roof = new(BW, BH)
    poly(roof, quad, 'n2')
    rp = set((x, y) for y in range(BH) for x in range(BW) if roof.getpixel((x, y))[3])
    for (x, y) in rp:
        t = (y - 25) / 12.0
        if (x, y - 1) not in rp:
            c = 'n1'
        elif t > 0.75 and bay(x, y) < (t - 0.75) * 3:
            c = 'n3'
        elif x > 58 and bay(x, y) < 0.35:
            c = 'n3'
        elif t < 0.4 and bay(x, y) < 0.5:
            c = 'n1'
        else:
            c = 'n2'
        px(lay, x, y, c)
    for x in range(47, 64):
        px(lay, x, 38, 'b6' if x > 48 else 'n3')
    for x in range(48, 63):
        if (x * 5) % 7 < 3:
            px(lay, x, 38, 'n2')
    cap = []
    for y in range(23, 40):
        kk = y - 27
        xl = 37 - kk
        for d in (2, 3):
            cap.append((xl - d, y))
        if y <= 27:
            for x in range(xl - 1, 39):
                cap.append((x, y - 1))
    cap += [(25, 39), (24, 40), (25, 40)]
    snow_cap(lay, cap)
    for x in range(37, 52):
        px(lay, x, 24, 'n1')
        if 39 <= x <= 49:
            px(lay, x, 23, 'n1' if x % 5 else 'n2')
    for x, l in ((50, 2), (54, 1), (58, 2), (62, 1), (27, 1)):
        for j in range(l):
            px(lay, x, 39 + j, 'w2' if j == 0 else 'w1')
    return lay


def stovepipe():
    lay = new(BW, BH)
    x = BOAT_SMOKE[0]
    for y in range(BOAT_SMOKE[1] + 3, 31):
        px(lay, x - 1, y, 'sv2'); px(lay, x, y, 'sv4')
    grid(lay, x - 3, BOAT_SMOKE[1], ['.nnnn.', 'ssssss', '.k..k.'], {'n': 'n1', 's': 'sv3', 'k': 'sv5'})
    px(lay, x - 3, BOAT_SMOKE[1] + 1, 'sv2'); px(lay, x + 2, BOAT_SMOKE[1] + 1, 'sv4')
    hl(lay, x - 2, x + 1, 30, 'n1')
    return lay


def lifebuoy(lay, cx=55, cy=48):
    """Livboj på sidoväggen: röd-vit ring, 7×7, med kroken ovanför."""
    grid(lay, cx - 3, cy - 3, [
        '..aab..',
        '.aa.bb.',
        'aa...bb',
        'a.....b',
        'bb...cc',
        '.bb.cc.',
        '..bcc..',
    ], {'a': 'r3', 'b': 'n1', 'c': 'r4'})
    for (x, y) in ((cx - 1, cy - 1), (cx, cy - 1), (cx + 1, cy - 1), (cx - 2, cy), (cx - 1, cy), (cx, cy),
                   (cx + 1, cy), (cx + 2, cy), (cx - 1, cy + 1), (cx, cy + 1), (cx + 1, cy + 1)):
        px(lay, x, y, 'r6')
    px(lay, cx, cy - 4, 'b6')


def crates(x0, y0=57):
    lay = new(BW, BH)
    for (x, y) in ((x0, y0 - 5), (x0 + 7, y0 - 5), (x0 + 3, y0 - 10)):
        grid(lay, x, y, ['kkkkkk', 'k2222k', 'k3333k', 'k2222k', 'k3333k', 'kkkkkk'],
             {'k': 'b5', '2': 'b2', '3': 'b3'})
        px(lay, x + 2, y + 2, 'y4'); px(lay, x + 3, y + 2, 'sv3')      # fisk som sticker upp
    hl(lay, x0 + 3, x0 + 8, y0 - 11, 'n1'); hl(lay, x0, x0 + 5, y0 - 6, 'n1'); hl(lay, x0 + 10, x0 + 12, y0 - 6, 'n1')
    return lay


def annex():
    """Nätlagrets utbyggnad till höger: lågt pulpettak, öppen front med nät och flöten innanför."""
    lay = new(BW, BH)
    for y in range(44, 58):
        for x in range(61, 73):
            c = 'r4' if (x - 61) % 3 else 'r3'
            if (x - 61) % 3 == 2:
                c = 'r5'
            px(lay, x, y, c)
    # öppningen
    for y in range(47, 57):
        for x in range(63, 71):
            px(lay, x, y, 'r6' if (x + y) % 4 else 'inkwarm')
    # nät som hänger innanför (rutmönster) och flöten
    for y in range(48, 56):
        for x in range(64, 70):
            if (x + y) % 3 == 0 or (x - y) % 3 == 0:
                px(lay, x, y, mix('g4', 'b4', 0.5))
    for x in (64, 67, 69):
        px(lay, x, 48, 'y3'); px(lay, x, 49, 'y4')
    px(lay, 72, 47, 'n3')
    # pulpettaket med snö
    for x in range(60, 75):
        yy = 43 - (74 - x) // 6
        px(lay, x, yy + 1, 'b6')
        px(lay, x, yy, 'n2'); px(lay, x, yy - 1, 'n1')
        if x % 4 == 0:
            px(lay, x, yy - 2, 'n1')
    for y in range(44, 58):
        px(lay, 72, y, 'n3')
    hl(lay, 61, 72, 57, 'sv5')
    return lay


def net_rack():
    """Torkställning för nät till vänster: två stolpar, en slå, ett nät som hänger i båge och flöten."""
    lay = new(BW, BH)
    for xp in (5, 22):
        for y in range(35, 59):
            px(lay, xp, y, 'b3'); px(lay, xp + 1, y, 'b4')
    hl(lay, 3, 25, 35, 'b3'); hl(lay, 3, 25, 36, 'b5')
    hl(lay, 3, 25, 34, 'n1')
    NET = mix('g4', 'b4', 0.45)
    for x in range(7, 22):
        sag = int(round(10 + 3 * math.sin(math.pi * (x - 7) / 14.0)))
        for y in range(37, 37 + sag):
            if (x + y) % 3 == 0 or (x - y) % 3 == 0:
                px(lay, x, y, NET)
        px(lay, x, 37 + sag, mix('g5', 'b5', 0.5))
    for x in (8, 12, 16, 20):     # flöten längs slån
        grid(lay, x, 37, ['ab', 'bc'], {'a': 'y2', 'b': 'r3', 'c': 'r4'})
    # en rad korkflöten i nedre kanten
    for x in range(8, 21, 3):
        sag = int(round(10 + 3 * math.sin(math.pi * (x - 7) / 14.0)))
        px(lay, x, 37 + sag, 'y3')
    return lay


def barrel(x0=68):
    lay = new(BW, BH)
    grid(lay, x0, 50, ['.kkkk.', 'k2332k', 'kssssk', 'k2332k', 'k2332k', 'kssssk', 'k2332k', '.kkkk.'],
         {'k': 'b5', '2': 'b2', '3': 'b3', 's': 'sv4'})
    hl(lay, x0 + 1, x0 + 4, 49, 'n1')
    return lay


def beacon():
    """Fyrlyktan (steg 3): smalt röd-vitt torn till höger med lyktrum, räcke och rött tak."""
    lay = new(BW, BH)
    cx = BEACON_LAMP[0]
    lighthouse_tall(lay, cx, 58)
    return lay


def lighthouse_tall(lay, cx, base):
    x0 = cx - 3
    top = BEACON_LAMP[1] + 4
    for y in range(top, base + 1):
        k = base - y
        narrow = 1 if k > 24 else 0
        band = (k // 6) % 2
        for x in range(x0 + narrow, x0 + 7 - narrow):
            u = x - x0
            if band:
                c = 'r3' if u < 3 else ('r4' if u < 5 else 'r5')
            else:
                c = 'n1' if u < 3 else ('n2' if u < 5 else 'n3')
            px(lay, x, y, c)
    vl(lay, cx - 1, base - 4, base, 'b5'); vl(lay, cx, base - 4, base, 'b6')
    px(lay, cx, base - 14, 'n8'); px(lay, cx, base - 26, 'n8')        # små gluggar
    # räcke
    y = top - 1
    hl(lay, x0 - 1, x0 + 7, y, 'n8'); px(lay, x0 - 1, y - 1, 'n8'); px(lay, x0 + 7, y - 1, 'n8')
    hl(lay, x0 - 1, x0 + 7, y + 1, 'n1')
    # lyktrum (dag: blankt glas med lampan synlig)
    lamp(lay, False)
    # tak
    hl(lay, x0, x0 + 6, top - 5, 'r4'); hl(lay, x0 + 1, x0 + 5, top - 6, 'r4'); hl(lay, x0 + 2, x0 + 4, top - 7, 'r4')
    px(lay, x0 + 1, top - 5, 'r3'); px(lay, x0 + 2, top - 6, 'r3')
    vl(lay, cx, top - 9, top - 8, 'n8')
    hl(lay, x0 + 1, x0 + 5, top - 7, 'n1')


def lamp(lay, night):
    cx, cy = BEACON_LAMP
    x0 = cx - 2
    for y in range(cy - 1, cy + 2):
        for x in range(x0, x0 + 5):
            if night:
                c = 'n1' if (x, y) == (cx, cy) else ('y1' if abs(x - cx) < 2 else 'y2')
            else:
                c = 'w1' if x < cx else ('w2' if x == cx else 'w3')
                if (x, y) == (cx, cy):
                    c = 'y2'
            px(lay, x, y, c)
    vl(lay, x0 - 1, cy - 1, cy + 1, 'sv5'); vl(lay, x0 + 5, cy - 1, cy + 1, 'sv5')
    hl(lay, x0 - 1, x0 + 5, cy + 2, 'n8')


def pennant():
    lay = new(BW, BH)
    for y in range(13, 24):
        px(lay, 37, y, 'n2'); px(lay, 38, y, 'n4')
    px(lay, 37, 12, 'y2'); px(lay, 38, 12, 'y3')
    for i, x in enumerate(range(36, 26, -1)):
        w = 3.6 - i * 2.8 / 10
        wave = int(round(0.8 * math.sin(i * 0.8)))
        for j in range(int(round(w))):
            c = 'r3' if j == 0 else ('r4' if j < w - 1 else 'r5')
            px(lay, x, 14 + wave + j, c)
    return lay


def bh_drift(stage):
    lay = new(BW, BH)
    spans = [(0, 79)] if stage >= 2 else [(14, 70)]
    if stage == 0:
        spans = [(4, 72)]
    for (a, b) in spans:
        for x in range(a, b + 1):
            e = min(x - a, b - x)
            hh = min(3.5, 1 + e * 0.5) + 0.8 * math.sin(x * 0.7 + 1) + 0.6 * math.sin(x * 1.9)
            if 26 <= x <= 30 or 45 <= x <= 49 or 58 <= x <= 61:
                hh += 1.2
            if stage >= 1 and 31 <= x <= 44:
                hh = min(hh, 1.6)     # skottat framför båtporten
            top = int(round(BGROUND - hh))
            for y in range(top, BGROUND + 1):
                c = 'n1' if y == top else ('n2' if y < BGROUND - 1 or bay(x, y) < 0.5 else 'n3')
                if y == top + 1 and bay(x, y) < 0.3:
                    c = 'n1'
                px(lay, x, y, c)
    return lay


def plot():
    """Steg 0 (före köpet): en tom båtplats – gamla slipräls, några stolpar och en uppdragen eka under snön."""
    lay = new(BW, BH)
    # slipen: två räls ned mot isen
    for x in range(30, 62):
        y = 54 + (x - 30) // 8
        px(lay, x, y, 'b3'); px(lay, x, y + 1, 'b5')
    for x in range(34, 62, 6):
        y = 54 + (x - 30) // 8
        vl(lay, x, y - 1, y + 2, 'b4')
    # gamla stolpar (där boden ska stå)
    for (x, top) in ((30, 44), (46, 46), (60, 48)):
        for y in range(top, 58):
            px(lay, x, y, 'b4'); px(lay, x + 1, y, 'b5')
        hl(lay, x, x + 1, top - 1, 'n1')
    put(lay, crates(14))
    return lay


def boathouse(stage, night=False):
    im = new(BW, BH)
    if stage == 0:
        put(im, plot())
        put(im, bh_drift(0))
        if night:
            im = nightify(im, 'n5')
        return im
    if stage >= 2:
        put(im, net_rack())
    if stage >= 3:
        put(im, beacon())
    if stage >= 2:
        put(im, annex())
    body = bh_body(stage)
    lifebuoy(body)
    put(im, body)
    put(im, bh_roof())
    put(im, stovepipe())
    if stage >= 3:
        put(im, pennant())
    if stage == 1:
        put(im, crates(63))
        put(im, boat())
    put(im, bh_drift(stage))
    if stage >= 2:
        put(im, barrel(9))
        lantern(im, False, x=48, y=40)
    if night:
        im = nightify(im, 'n5')
        gable_window(im, True, True)
        glow(im, 37.5, 34, 7, 0.3)
        glow(im, 37.5, 58, 12, 0.3, ry=4)
        if stage >= 2:
            lantern(im, True, x=48, y=40)
            glow(im, 49.5, 44, 7, 0.45)
            glow(im, 49.5, 58, 8, 0.45, ry=4)
        if stage >= 3:
            lamp(im, True)
            glow(im, BEACON_LAMP[0] + 0.5, BEACON_LAMP[1] + 0.5, 8, 0.5)
    return im


# ================================================================ fjordens sjökort (232×320, samma papper som map_bg)
ZONES_F = {
    'z7': [118, 136],   # Fjordmynningen – grunt vid mynningen, nära fyren och sjöboden
    'z8': [86, 226],    # Tångskogen – viken mitt i fjorden
    'z9': [152, 62],    # Ishavsdjupet – ute i havet
}
MAP_LH = (154, 118)      # fyren på kartan
MAP_BOD = (96, 122)      # sjöboden på kartan


def fjord_line():
    pts = []
    for seg in (((122, 96), (124, 140), (110, 166)), ((110, 166), (90, 196), (90, 226)),
                ((90, 226), (90, 262), (62, 290))):
        p = bez_pts(seg, 40)
        pts += p if not pts else p[1:]
    return pts


def coast_y(x):
    return 104 + 7 * math.sin(x * 0.045 + 1.0) + 4 * math.sin(x * 0.12 + 0.3) + 2 * math.sin(x * 0.29)


def map_bg_f():
    im = new(MW, MH)
    noise = PNoise(17, 256, cell=24, H=360)
    noise2 = PNoise(29, 256, cell=9, H=360)
    for y in range(MH):
        for x in range(MW):
            e = min(x, MW - 1 - x, y, MH - 1 - y)
            v = 0.15 + noise(x, y) * 0.55 + noise2(x, y) * 0.25
            v += max(0.0, (14 - e) / 14.0) * 0.6
            t = v * (len(PAPER) - 1) + (bay(x, y) - 0.5) * 0.7
            px(im, x, y, PAPER[max(0, min(len(PAPER) - 1, int(t)))])
    for x in range(36, MW, 40):
        for y in range(8, MH - 8):
            if y % 3 != 0:
                px(im, x, y, mix(get(im, x, y), 'b3', 0.18))
    for y in range(40, MH, 40):
        for x in range(8, MW - 8):
            if x % 3 != 0:
                px(im, x, y, mix(get(im, x, y), 'b3', 0.18))

    line_pts = fjord_line()
    n = len(line_pts)
    islands = [(40, 66, 11, 7), (198, 96, 8, 5), (70, 94, 5, 3), (186, 40, 6, 4), (24, 108, 6, 4)]

    def fj(x, y):
        """(avstånd till fjordens mittlinje / halva bredden, t längs fjorden 0 = mynningen … 1 = innersta)."""
        best = 1e9; bi = 0
        for i in range(0, n, 2):
            d = (x - line_pts[i][0]) ** 2 + (y - line_pts[i][1]) ** 2
            if d < best:
                best = d; bi = i
        t = bi / (n - 1.0)
        hw = 21 - 13 * t + 7 * math.exp(-((t - 0.55) / 0.11) ** 2) + 1.3 * math.sin(t * 23 + 0.7)
        return math.sqrt(best) / hw, t

    water = {}
    for y in range(8, MH - 8):
        for x in range(8, MW - 8):
            cy = coast_y(x)
            if y < cy and not any(in_ell(x, y, a, b, c, d) <= 1 for (a, b, c, d) in islands):
                water[(x, y)] = ('sea', cy - y, 0.0)
                continue
            if y > 80:
                f, t = fj(x, y)
                if f < 1:
                    water[(x, y)] = ('fj', f, t)
    # ramens innersta rader är också hav upptill (havet fortsätter bortom kartan)
    L = {'sand': mix('w2', 'b1', 0.5), 'sand2': mix('w3', 'b1', 0.45), 'mid': mix('w3', 'b1', 0.3),
         'deep': mix('w4', 'b1', 0.2), 'deeper': mix('w5', 'n7', 0.25),
         'kelp': mix(mix('w3', 'a4', 0.3), 'b1', 0.3), 'kelp2': mix(mix('w4', 'g4', 0.35), 'b3', 0.2),
         'sea': mix(mix('w4', 'a5', 0.2), 'b1', 0.15), 'sea2': mix(mix('w5', 'a6', 0.2), 'n7', 0.2),
         'abyss': mix('n8', 'w7', 0.4), 'abyss2': mix('n7', 'w6', 0.4), 'abyss3': mix('ink2', 'w7', 0.3)}
    zc = ZONES_F['z9']

    def zdist(x, y):
        a = math.atan2(y - zc[1], x - zc[0])
        return math.hypot((x - zc[0]) / 1.25, y - zc[1] - 2) - 2.5 * math.sin(5 * a + 0.6) - 1.5 * math.sin(3 * a + 2.0)

    def mouthd(x, y):
        return math.hypot(x - 120, (y - 106) * 1.5) - 2.5 * math.sin(x * 0.27)

    for (x, y), (kind, f, t) in water.items():
        if kind == 'sea':
            dz = zdist(x, y); mo = mouthd(x, y)
            if mo < 26 or (mo < 29 and bay(x, y) < (29 - mo) / 3.0):
                c = L['sand'] if f < 7 or bay(x, y) < 0.3 else L['sand2']
            elif dz < 34 or (dz < 37 and bay(x, y) < (37 - dz) / 3.0):
                c = L['abyss'] if dz > 22 else (L['abyss2'] if dz > 11 else L['abyss3'])
            else:
                c = L['mid'] if f < 5 else (L['sea'] if f < 16 else L['sea2'])
                if (4 < f < 6 or 14 < f < 18) and bay(x, y) < 0.5:
                    c = L['sea']
        else:
            te = t + 0.03 * math.sin(x * 0.23 + y * 0.11) + 0.02 * math.sin(y * 0.41 + 1.0) + (bay(x, y) - 0.5) * 0.04
            if te < 0.22:
                c = L['sand'] if f > 0.5 else L['sand2']
            elif te < 0.36:
                c = L['mid'] if f > 0.55 else L['sand2']
            elif te < 0.74:
                c = L['kelp'] if f > 0.72 else L['kelp2']
            else:
                c = L['mid'] if f > 0.6 else L['deep']
        px(im, x, y, c)
    allw = set(water)
    # djupkurvor runt Ishavsdjupet
    for (x, y), (kind, f, t) in water.items():
        if kind == 'sea':
            dz = zdist(x, y)
            for lv in (6, 16, 27):
                if abs(dz - lv) < 0.6 and (x + y) % 3:
                    px(im, x, y, mix('w5', 'n7', 0.5) if lv > 16 else mix('w6', 'a5', 0.35))
    # strandlinje + ljus rand på land
    for (x, y) in list(allw):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in allw and 8 <= q[0] < MW - 8 and 8 <= q[1] < MH - 8:
                px(im, q[0], q[1], INK)
    for (x, y) in list(allw):
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            q = (x + dx, y + dy)
            if q not in allw and 8 <= q[0] < MW - 8 and 8 <= q[1] < MH - 8 and get(im, *q)[:3] != INK[:3]:
                px(im, q[0], q[1], PAPER[0])
    # ramen ovanpå havet
    for i, c in ((3, INK), (5, 'b3')):
        for x in range(i, MW - i):
            px(im, x, i, c); px(im, x, MH - 1 - i, c)
        for y in range(i, MH - i):
            px(im, i, y, c); px(im, MW - 1 - i, y, c)
    for y in range(6, 8):
        for x in range(6, MW - 6):
            if (x, 8) in allw:
                px(im, x, y, get(im, x, 8))
    for y in range(8, MH - 8):
        for x in (6, 7):
            if (8, y) in allw:
                px(im, x, y, get(im, 8, y))
        for x in (MW - 8, MW - 7):
            if (MW - 9, y) in allw:
                px(im, x, y, get(im, MW - 9, y))

    def wet(x, y, r):
        for yy in range(y - r, y + r + 1):
            for xx in range(x - r, x + r + 1):
                if (xx, yy) in allw:
                    return True
        return False

    rnd = random.Random(7)
    # tångstreck i Tångskogen
    for (x, y), (kind, f, t) in water.items():
        if kind == 'fj' and 0.4 < t < 0.72 and f < 0.8 and x % 5 == (y // 5) % 5 and y % 5 == 0 and rnd.random() < 0.85:
            for j in range(4):
                px(im, x + (1 if j % 2 else 0), y - j, 'g4' if j < 3 else 'b3')
    # sandprickar vid mynningen
    for (x, y), (kind, f, t) in water.items():
        sandy = (kind == 'fj' and t < 0.2) or (kind == 'sea' and mouthd(x, y) < 24)
        if sandy and ((x * 73856093) ^ (y * 19349663)) % 19 == 0:
            px(im, x, y, mix('b2', 'b1', 0.3))
    # isflak i havet
    for (x, y) in ((24, 30), (62, 22), (104, 44), (200, 70), (86, 74), (178, 20), (36, 88), (214, 30)):
        if (x, y) in water and (x + 6, y + 3) in water:
            grid(im, x, y, ['.aaab..', 'aaaaabb', 'aaaabbb', '.bbbb..'], {'a': 'n1', 'b': mix('w3', 'b1', 0.3)})
    # vågor
    for (x, y) in ((50, 46), (120, 24), (188, 54), (16, 52), (140, 86), (96, 58)):
        if (x, y) in water and (x + 6, y) in water:
            grid(im, x, y, ['.aa..a', 'a..aa.'], {'a': mix('w5', 'b1', 0.2)})
    # valstjärt i havet (gammal karta)
    grid(im, 58, 50, ['k.....k', 'kk...kk', '.kkkkk.', '..kkk..', '...k...', '...k...'],
         {'k': mix('n7', 'w6', 0.3)})
    px(im, 60, 47, 'w2'); px(im, 59, 45, 'w2'); px(im, 61, 46, 'w2')
    # fjäll på land: tätt längs fjordens branta sidor, glesare längre in
    land_n = PNoise(53, 256, cell=30, H=360)
    pts = []
    for gy in range(14, MH - 10, 7):
        for gx in range(10 + (gy // 7 % 2) * 4, MW - 10, 8):
            x = gx + rnd.randint(-2, 2); y = gy + rnd.randint(-1, 1)
            if wet(x, y, 4) or wet(x, y - 6, 4) or not (12 <= x < MW - 12 and 16 <= y < MH - 10):
                continue
            near = wet(x, y, 16)
            p = max(0.0, (land_n(x, y) - 0.38) * 2.2) + (0.45 if near else 0.0)
            if rnd.random() < min(0.9, p):
                pts.append((x, y, near and rnd.random() < 0.7))
    keep_out = [(84, 110, 106, 130), (146, 104, 166, 128), (176, 270, 216, 312)]   # boden, fyren, kompassen
    for (x, y, big) in sorted(pts, key=lambda p: p[1]):
        if any(a <= x <= c and b <= y <= d for (a, b, c, d) in keep_out):
            continue
        fell_sym(im, x, y, big)
    # några granar längst in (söder om trädgränsen)
    for (x, y) in ((30, 300), (38, 304), (22, 296), (110, 302), (118, 298), (126, 304)):
        if not wet(x, y, 3):
            spruce_sym(im, x, y, False)
    # fyren på udden öster om mynningen, med ljusstrålar
    lx, ly = MAP_LH
    grid(im, lx - 2, ly - 12, [
        '..k..',
        '.kyk.',
        'kkkkk',
        '.kwk.',
        '.krk.',
        '.kwk.',
        '.krk.',
        '.kwk.',
        'kkrkk',
        'kkkkk',
    ], {'k': INK, 'y': 'y2', 'w': 'n1', 'r': 'r4'})
    for (dx, dy) in ((-5, -12), (-7, -13), (-9, -14), (5, -12), (7, -13), (9, -14)):
        px(im, lx + dx, ly + dy, 'y4')
    # sjöboden i viken väster om mynningen, med brygga ut i vattnet
    bx, by = MAP_BOD
    grid(im, bx - 5, by - 7, [
        '...kkk....',
        '..kWWWk...',
        '.kWWWWWk..',
        'kkkkkkkkk.',
        '.krrrrrk..',
        '.krwwrrk..',
        '.krwwrrk..',
        '.kkkkkkk..',
    ], {'k': 'inkwarm', 'W': 'n1', 'r': 'r4', 'w': 'n2'})
    hl(im, bx + 3, bx + 9, by - 1, 'b3'); hl(im, bx + 3, bx + 9, by, 'b5')
    compass(im, 196, 290)
    return im


def fell_sym(im, x, y, big=False):
    if big:
        grid(im, x - 4, y - 6, [
            '....s....',
            '...ssk...',
            '..sasKk..',
            '..aaaKkk.',
            '.aaaaakkk',
            'aaaaaakkk',
        ], {'s': 'n1', 'a': mix('b2', 'b1', 0.3), 'K': 'n3', 'k': 'b4'})
        hl(im, x - 4, x + 4, y, 'b5')
    else:
        grid(im, x - 3, y - 4, [
            '...s...',
            '..sak..',
            '.aaakk.',
            'aaaakkk',
        ], {'s': 'n1', 'a': mix('b2', 'b1', 0.3), 'k': 'b4'})
        hl(im, x - 3, x + 3, y, 'b5')


# ================================================================ build + previews
def build(reg):
    for z in (7, 8, 9):
        reg.add('water_z%d' % z, water_f('water_z%d' % z), 'water')
    fl = {7: floor_z7, 8: floor_z8, 9: floor_z9}
    for z in (7, 8, 9):
        reg.add('floor_z%d' % z, fl[z](), 'water')
    reg.add('shore_f', shore_f(), 'bg')
    reg.add('shore_f_night', shore_f_night(), 'bg')
    for s in range(4):
        reg.add('boathouse_%d' % s, boathouse(s), 'bg')
    for s in range(4):
        reg.add('boathouse_n%d' % s, boathouse(s, True), 'bg')
    reg.add('map_bg_f', map_bg_f(), 'map')
    return {
        'points': {
            'boathouse': list(BOAT_SMOKE),
            'lighthouse_lamp': list(BEACON_LAMP),
            'shore_f_lamp': list(LAMP_F),
        },
        'zones': {k: list(v) for k, v in ZONES_F.items()},
    }


def screen_f(reg, mode='day', t=0, zone=7, stage=3):
    """Hela skärmen vid fjorden (234×506), satt ihop som i lake.js."""
    SW, SH = 234, 506
    I = reg.images
    fr = lambda nm, i=0: reg.frame(nm, i)
    im = new(SW, SH, col('ink'))
    night = mode == 'night'
    HZ = 150   # som scene.py: isens överkant
    sky = {'day': 'sky_day', 'eve': 'sky_eve', 'night': 'sky_night'}[mode]
    for x in range(0, SW, 8):
        paste(im, I[sky], x, HZ - 150)
    if mode != 'day':
        st = fr('stars', t % 2)
        for y in (0, 64):
            for x in range(0, SW, 64):
                lay = st if (mode == 'night' or y == 0) else new(64, 64)
                paste(im, lay, x, y)
    if night:
        au = fr('aurora', t % 6)
        for x in (-20, 108, 236):
            paste(im, au, x, HZ - 136)
    sh = I['shore_f_night' if night else 'shore_f']
    for x in range(0, SW, SW_):
        paste(im, sh, x, HZ + 2 - SH_)
    bh = fr(('boathouse_n%d' if night else 'boathouse_%d') % stage)
    foot(im, bh, 46, HZ + 4)
    if stage >= 1:
        sm = fr('smoke', t % 6)
        if night:
            sm = nightify(sm, 'n4')
        foot(im, sm, 46 - 40 + BOAT_SMOKE[0], HZ + 4 - 60 + BOAT_SMOKE[1])
    foot(im, fr('kiosk_n' if night else 'kiosk'), SW - 34, HZ + 4)
    ice = new(SW, 46)
    for x in range(0, SW, 32):
        paste(ice, I['ice_top'], x, 0)
    items = new(SW, 70)
    for (x, y, nm, f) in [(40, 176, 'hole', 0), (92, 172, 'hole', 1), (150, 178, 'hole', 2), (204, 174, 'hole_mark', 0)]:
        foot(items, fr(nm, f), x, y - 150 + 10 + 5)
    foot(items, fr('tipup', 0), 92, 172 - 150 + 10)
    foot(items, fr('tipup', 2), 150, 178 - 150 + 10)
    if night:
        ice = nightify(ice, 'n5'); items = nightify(items, 'n5')
    E = HZ + 46
    wtr = I['water_z%d' % zone]
    for x in range(0, SW, 8):
        paste(im, wtr, x, E)
        last = wtr.crop((0, 239, 8, 240))
        for y in range(E + 240, SH):
            paste(im, last, x, y)
    if night:
        im.alpha_composite(new(SW, SH - E, A('n9', 110)), (0, E))
    paste(im, I['rays'], 40 - 32, E - 2)
    for x in range(0, SW, 128):
        paste(im, I['floor_z%d' % zone], x, SH - 72)
    edge = new(SW, 12)
    for x in range(0, SW, 32):
        paste(edge, I['ice_edge'], x, 0)
    if night:
        edge = nightify(edge, 'n5')
    paste(im, ice, 0, HZ)
    paste(im, edge, 0, E)
    paste(im, items, 0, HZ - 10)
    rnd = random.Random(3 + t)
    for i in range(14):
        f = fr('snow', i % 3)
        paste(im, f if not night else nightify(f, 'n3'), rnd.randrange(SW), rnd.randrange(0, HZ))
    return im


def previews(reg):
    I = reg.images
    # vatten och bottnar
    sheet = new(3 * 70, 240, col('ink'))
    for i, z in enumerate((7, 8, 9)):
        for j in range(8):
            paste(sheet, I['water_z%d' % z], i * 70 + j * 8, 0)
    save_prev('a_fjord_water', sheet, 2)
    fl = new(256, (FH + 4) * 3, col('ink'))
    for i, z in enumerate((7, 8, 9)):
        y0 = i * (FH + 4)
        for x in range(0, 256, 8):
            paste(fl, I['water_z%d' % z].crop((0, 240 - FH, 8, 240)), x, y0)
        paste(fl, I['floor_z%d' % z], 0, y0); paste(fl, I['floor_z%d' % z], 128, y0)
    save_prev('a_fjord_floors', fl, 3)
    # stranden dag och natt (två varv för att se sömmen)
    land = new(SW_ * 2, (SH_ + 4) * 2, col('ink'))
    for i, (sk, sh) in enumerate((('sky_day', 'shore_f'), ('sky_night', 'shore_f_night'))):
        y0 = i * (SH_ + 4)
        for x in range(0, SW_ * 2, 8):
            paste(land, I[sk].crop((0, 160 - SH_, 8, 160)), x, y0)
        paste(land, tiled(I[sh], 2), 0, y0)
    save_prev('a_fjord_shore', land, 3)
    # sjöboden
    preview('a_boathouse_day', [I['boathouse_%d' % s] for s in range(4)], scale=4, cols=2, bg='#c3d6e6')
    preview('a_boathouse_night', [I['boathouse_n%d' % s] for s in range(4)], scale=4, cols=2, bg='#1f3159')
    # kartan med nålarna
    m = I['map_bg_f'].copy()
    for k, (x, y) in sorted(ZONES_F.items()):
        foot(m, I['map_pin'], x, y, 1 if k == 'z7' else 0, 16)
        if k == 'z9':
            paste(m, I['map_lock'], x + 6, y - 22)
    save_prev('a_map_f', m, 3)
    # hela skärmen vid fjorden
    a = screen_f(reg, 'day', zone=7, stage=1)
    b = screen_f(reg, 'eve', zone=8, stage=2)
    c = screen_f(reg, 'night', zone=9, stage=3)
    SW, SH = a.size
    sh = new(SW * 3 + 8, SH, col('ink'))
    paste(sh, a, 0, 0); paste(sh, b, SW + 4, 0); paste(sh, c, 2 * SW + 8, 0)
    save_prev('a_fjord_screen', sh, 2)
