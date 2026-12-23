# -*- coding: utf-8 -*-
"""Morfars sjökort (Norrsjön + Djupsjön) och fjordkortet, nålen och låset – omritade 2026-12-23.
Kartan är en tecknad fågelvy på gammalt papper: djupkurvor ur avståndet till stranden, snöiga granar, fjäll och små hus.
Zonernas nålar står på samma platser som förut."""
from n_bas import *

MW, MH = 232, 320
ZONES = {'z1': [100, 150], 'z2': [44, 104], 'z3': [124, 96], 'z4': [158, 36], 'z5': [92, 262], 'z6': [148, 270], 'z7': [118, 136], 'z8': [86, 226], 'z9': [152, 62]}
PAP = ('#fff2d2', '#f9e6bc', '#f0d6a2', '#e2c088', '#c89e68', '#a27848'); BL = '#7c5034'


def papper(seed):
    im = new(MW, MH); n = PNoise(seed, 256, 26, 360); n2 = PNoise(seed + 1, 256, 9, 360)
    for y in range(MH):
        for x in range(MW):
            e = min(x, MW - 1 - x, y, MH - 1 - y); v = n(x, y) * .7 + n2(x, y) * .3 + max(0, (13 - e) / 13) * .75
            px(im, x, y, PAP[0] if v < .36 else PAP[1] if v < .62 else PAP[2] if v < .86 else PAP[3] if v < 1.15 else PAP[4])
    for k in (77, 155):                                                             # vikta kanter i papperet
        for y in range(6, MH - 6): px(im, k, y, dk(get(im, k, y), .1)); px(im, k + 1, y, lt(get(im, k + 1, y), .4))
    for x in range(6, MW - 6): px(im, x, 160, dk(get(im, x, 160), .1)); px(im, x, 161, lt(get(im, x, 161), .4))
    return im


def ram(im):
    """Ram av rep och hörnbeslag."""
    for i, c in ((0, '#54321e'), (1, '#c98e52'), (2, '#e8b878'), (3, '#a46a3a'), (4, '#54321e')):
        for x in range(i, MW - i): px(im, x, i, c); px(im, x, MH - 1 - i, c if i != 2 else '#c98e52')
        for y in range(i, MH - i): px(im, i, y, c); px(im, MW - 1 - i, y, c if i != 2 else '#c98e52')
    for x in range(6, MW - 6, 5): 
        for y in (1, MH - 4): px(im, x, y + 1, '#7c4a2a'); px(im, x + 1, y, '#7c4a2a')
    for y in range(6, MH - 6, 5):
        for x in (1, MW - 4): px(im, x + 1, y, '#7c4a2a'); px(im, x, y + 1, '#7c4a2a')
    for sx in (0, 1):
        for sy in (0, 1):
            for j in range(12):
                for i in range(12 - j):
                    x = i if not sx else MW - 1 - i; y = j if not sy else MH - 1 - j
                    px(im, x, y, '#54321e' if i + j == 11 or i == 0 or j == 0 else '#fff0a0' if i + j < 4 else '#f6d050' if i + j < 8 else '#d8a030')
            x = 3 if not sx else MW - 4; y = 3 if not sy else MH - 4; px(im, x, y, '#a87020')


def avstand(mask):
    """Avståndet till stranden för varje vattenruta (chamfer)."""
    INF = 999; d = {}
    for y in range(MH):
        for x in range(MW):
            d[x, y] = 0 if (x, y) not in mask else min(d.get((x - 1, y), 0) + 1, d.get((x, y - 1), 0) + 1, d.get((x - 1, y - 1), 0) + 1.4, d.get((x + 1, y - 1), 0) + 1.4)
    for y in range(MH - 1, -1, -1):
        for x in range(MW - 1, -1, -1):
            if (x, y) in mask: d[x, y] = min(d[x, y], d.get((x + 1, y), 0) + 1, d.get((x, y + 1), 0) + 1, d.get((x + 1, y + 1), 0) + 1.4, d.get((x - 1, y + 1), 0) + 1.4)
    return d


def strand(im, mask, d):
    """Stranden: mörk linje, snökant utanför och två tunna linjer på land som på ett gammalt sjökort."""
    for y in range(6, MH - 6):
        for x in range(6, MW - 6):
            if (x, y) in mask: continue
            n = min((abs(a) + abs(b) for a in range(-4, 5) for b in range(-4, 5) if (x + a, y + b) in mask), default=9)
            if n == 1: px(im, x, y, '#5a4a4c')
            elif n in (2, 3): px(im, x, y, '#fffdf4')
            elif n == 4: px(im, x, y, '#dcd8cc')


def vagor(im, mask, n, seed, c):
    r = random.Random(seed); k = 0
    while k < n:
        x, y = r.randrange(MW), r.randrange(MH)
        if all((x + i, y + j) in mask for i in (-3, 0, 8) for j in (-2, 3)):
            for i, q in enumerate((1, 0, 0, 1, 1, 0, 0)): px(im, x + i, y + q, mix(get(im, x + i, y + q), c, .5))
            k += 1


def ros(im, cx, cy):
    ell(im, cx, cy, 17, 17, BL); ell(im, cx, cy, 16, 16, PAP[1]); ell(im, cx, cy, 13, 13, PAP[3]); ell(im, cx, cy, 12, 12, PAP[0])
    for a in range(0, 360, 15): t = math.radians(a); px(im, cx + math.cos(t) * 14.4, cy + math.sin(t) * 14.4, BL)
    for i in (1, 3, 5, 7, 0, 2, 4, 6):
        t = i * math.pi / 4 - math.pi / 2; L_ = 15 if i % 2 == 0 else 8
        for j in range(L_ * 2):
            q = j / 2; w = (1 - q / L_) * (3 if i % 2 == 0 else 2)
            for s in range(int(-w * 2), int(w * 2) + 1):
                x = cx + math.cos(t) * q - math.sin(t) * s / 2; y = cy + math.sin(t) * q + math.cos(t) * s / 2
                px(im, x, y, (('#ff9a84', '#c23e3a') if i == 0 else ('#c98e52', '#7c4a2a'))[s > 0])
    ell(im, cx, cy, 2.4, 2.4, BL); ell(im, cx - .3, cy - .3, 1.5, 1.5, '#f6d050')


def hus(im, x, y, rok=True, ton=('#f07060', '#c8443e', '#8c2c36')):
    L = new(26, 24); poly(L, [(5, 12), (10, 6), (15, 12), (15, 20), (5, 20)], ton[1]); rect(L, 16, 12, 6, 9, ton[2]); vl(L, 5, 12, 20, ton[0])
    poly(L, [(3, 12), (9, 5), (19, 5), (24, 12), (17, 12), (11, 6)], '#fffdf4'); line(L, 10, 6, 16, 13, '#c8d8e2'); line(L, 3, 12, 9, 6, '#fffdf4'); hl(L, 17, 23, 12, '#c8d8e2')
    rect(L, 8, 13, 4, 4, '#ffe88a'); px(L, 10, 13, '#fffdf4'); rect(L, 18, 15, 3, 6, '#54301e'); rect(L, 17, 2, 3, 4, ton[2]); hl(L, 17, 19, 1, '#fffdf4'); outline(L)
    paste(im, L, x - 13, y - 20)
    if rok:
        for i, (a, b, q) in enumerate(((6, -22, 1.4), (7, -26, 1.9), (9, -31, 2.4))): ell(im, x + a, y + b, q, q, '#b8b4b0'); ell(im, x + a - .4, y + b - .4, q * .75, q * .75, '#fffdf4')


def skog(im, pts):
    for x, y, h_, s in sorted(pts, key=lambda p: p[1]):
        for k in range(-h_ // 4, h_ // 3 + 2): px(im, x + k + 1, y + 1, mix(get(im, x + k + 1, y + 1), BL, .35))
        gran(im, x, y, h_, s, GR, wrap=False)


def slumpskog(im, mask, n, seed, tillat, fri, hojd=(9, 15), mind=6):
    r = random.Random(seed); ut = []; f = 0
    while len(ut) < n and f < n * 60:
        f += 1; x, y = r.randrange(12, MW - 12), r.randrange(24, MH - 9)
        if not tillat(x, y) or any(a <= x <= c and b <= y <= d for a, b, c, d in fri): continue
        if any((x + a, y + b) in mask for a in (-6, 0, 6) for b in (-13, -6, 0, 5)): continue
        if any(abs(x - a) + abs(y - b) * 1.3 < mind for a, b, _, _ in ut): continue
        ut.append((x, y, r.randint(*hojd), len(ut) + seed))
    skog(im, ut)


def berg(im, x, y, w, hh, seed):
    """Ett litet snöfjäll tecknat på kartan."""
    r = random.Random(seed); L = new(w + 4, hh + 3); cx = w * r.uniform(.42, .58) + 2
    for xx in range(2, w + 2):
        z = hh * (1 - abs(xx - cx) / (cx - 1 if xx < cx else w + 3 - cx)) + r.uniform(-.9, .9)
        for yy in range(int(hh + 1 - z), hh + 2):
            q = (yy - (hh + 1 - z)); rel = (yy - 1) / hh; ljus = xx < cx + math.sin(yy * .8 + seed) * 1.6 + (rel * 3)
            sn = rel < .5 + .16 * math.sin(xx * 1.3 + seed)
            px(L, xx, yy, ('#fffdf4' if ljus else '#bccddc') if sn else ('#c4a688' if ljus else '#8c6c5c'))
    outline(L)
    for k in range(w): px(im, x - w // 2 + k + 2, y + 1, mix(get(im, x - w // 2 + k + 2, y + 1), BL, .3))
    paste(im, L, x - w // 2 - 2, y - hh - 1)


def bez(p, n):
    (a, b), (c, d), (e, f) = p
    return [((1 - t) ** 2 * a + 2 * (1 - t) * t * c + t * t * e, (1 - t) ** 2 * b + 2 * (1 - t) * t * d + t * t * f) for t in [i / n for i in range(n + 1)]]


def smin(a, b, k): return -k * math.log(math.exp(-a / k) + math.exp(-b / k))


def sjokort():
    im = papper(17); N, D, R = {}, {}, set()
    for y in range(6, MH - 6):
        for x in range(6, MW - 6):
            m = math.hypot((x - 120) / 82, (y - 98) / 60); w = math.hypot((x - 42) / 25, (y - 108) / 19); n = math.hypot((x - 156) / 27, (y - 36) / 15)
            a = math.atan2(y - 98, x - 120); f = smin(smin(m, w, .12), n, .12) + .045 * math.sin(7 * a + .5) + .028 * math.sin(11 * a + 2) + .01 * math.sin(19 * a)
            if f < 1: N[x, y] = 'v' if w < m * 1.02 and w < n else 's' if n < m * 1.02 else 'm'; continue
            s = math.hypot((x - 94) / 34, (y - 262) / 30); d = math.hypot((x - 146) / 44, (y - 266) / 34); a = math.atan2(y - 264, x - 120)
            if smin(s, d, .14) + .04 * math.sin(6 * a + 1) + .025 * math.sin(11 * a + .3) < 1: D[x, y] = (x - 116 + 7 * math.sin((y - 230) / 11)) / 5
    for x, y in bez(((176, 148), (194, 172), (174, 190)), 60) + bez(((174, 190), (156, 206), (162, 232)), 60):
        for a in range(-3, 4):
            for b in range(-3, 4):
                q = (int(x + a), int(y + b))
                if a * a + b * b < 7 and q not in N and q not in D: R.add(q)
    allt = set(N) | set(D) | R; d = avstand(allt)
    v = [vag(300 + i, 4, 1.4) for i in range(6)]
    for (x, y), z in N.items():
        q = d[x, y] + v[0](x * 2) + v[1](y * 2)
        if z == 'v': c = '#c4e4b4' if q < 4 else '#98cca0' if q < 9 else '#74b494'
        elif z == 's': c = '#f2fafa' if q < 3.5 else '#cfe8f0' if q < 8 else '#a8d2e6'
        else: c = '#bfe8ec' if q < 5 else '#94d2e4' if q < 13 else '#68b6da' if q < 24 else '#4698cc' if q < 36 else '#3480b8' if q < 46 else '#296aa2'
        px(im, x, y, c)
    for (x, y), g in D.items():
        q = d[x, y] + v[2](x * 2) + v[3](y * 2)
        if g < 0: c = '#dcf6f8' if q < 5 else '#b0e6f2' if q < 11 else '#82d2ea'
        elif g < .7: c = '#7a86c0'
        else: c = '#6c64a4' if q < 5 else '#51488a' if q < 11 else '#3c336e' if q < 19 else '#2a2350'
        px(im, x, y, c)
    for q in R: px(im, *q, '#94d2e4' if (q[0] + q[1]) % 7 else '#d8f2f4')
    strand(im, allt, d); vagor(im, set(N), 26, 3, '#fffdf4'); vagor(im, set(D), 10, 5, '#d8d0f4')
    r = random.Random(3)
    for i in range(44):                                                             # vass i viken
        x, y = r.randint(19, 58), r.randint(90, 124)
        if N.get((x, y)) == 'v':
            for k in range(6): px(im, x + k // 4, y - k, '#4c8a3c' if k < 4 else '#a8c84a')
            px(im, x + 1, y - 6, '#8a5030')
    for x, y in ((146, 30), (166, 28), (150, 44), (172, 40), (84, 244), (76, 268), (102, 280), (108, 246)):      # glitter i Silverviken och källan
        px(im, x, y, '#fffdf4'); [px(im, x + a, y + b, '#fffdf4' if abs(a) + abs(b) == 1 else '#fffdf4') for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; px(im, x + 2, y, '#c8ecf4'); px(im, x - 2, y, '#c8ecf4')
    for k in range(260):                                                            # virveln över Avgrunden
        a = k * .1; q = 2 + k * .07; x, y = 152 + math.cos(a) * q * 1.3, 262 + math.sin(a) * q * .8
        if D.get((int(x), int(y)), 0) > 1.2 and k % 4: px(im, x, y, '#8478c0')
    for x, y, w in ((196, 22, 30), (214, 34, 22), (22, 32, 26), (204, 214, 24)): berg(im, x, y, w, int(w * .72), x)
    fri = [(94, 158, 160, 188), (10, 268, 62, 316), (176, 4, 230, 36), (6, 4, 38, 34), (188, 196, 222, 216)]
    slumpskog(im, allt, 54, 40, lambda x, y: y < 158, fri); slumpskog(im, allt, 66, 90, lambda x, y: y > 158, fri)
    for i, (x, y) in enumerate(bez(((134, 178), (152, 188), (168, 180)), 26)): px(im, x, y, BL) if i % 3 else None
    hus(im, 122, 180); 
    for y in range(156, 166): px(im, 132, y, TR[0]); px(im, 133, y, TR[1])
    for y in (157, 160, 163): px(im, 131, y, TR[1]); px(im, 134, y, TR[1])
    ros(im, 36, 292); ram(im)
    return im


TR = ('#c98e52', '#7c4a2a')


def fjordkort():
    im = papper(29); H_, F_ = set(), {}
    ln = bez(((122, 96), (124, 140), (110, 166)), 40) + bez(((110, 166), (90, 196), (90, 226)), 40)[1:] + bez(((90, 226), (90, 262), (62, 290)), 40)[1:]
    oar = [(40, 66, 13, 8), (200, 98, 9, 6), (70, 92, 7, 4), (190, 38, 8, 5)]
    kust = lambda x: 104 + 7 * math.sin(x * .045 + 1) + 4 * math.sin(x * .12 + .3) + 2 * math.sin(x * .29)
    for y in range(5, MH - 6):
        for x in range(5, MW - 5):
            if y < kust(x):
                if not any(in_ell(x, y, *o) <= 1 + .12 * math.sin(x + y) for o in oar): H_.add((x, y))
            elif y > 80:
                b, i = min((((x - a) ** 2 + (y - c) ** 2), i) for i, (a, c) in enumerate(ln[::2])); t = i * 2 / (len(ln) - 1)
                if math.sqrt(b) < 22 - 13 * t + 8 * math.exp(-((t - .55) / .11) ** 2) + 1.6 * math.sin(t * 23 + .7): F_[x, y] = t
    allt = H_ | set(F_); rand = allt | {(x, y) for y in range(0, 6) for x in range(MW)} | {(x, y) for y in range(110) for x in list(range(6)) + list(range(MW - 6, MW)) if y < kust(x)}
    d = avstand(rand); v = [vag(320 + i, 4, 1.5) for i in range(4)]
    for x, y in H_:
        a = math.atan2(y - 62, x - 152); z = math.hypot((x - 152) / 1.25, y - 64) - 3 * math.sin(5 * a + .6) - 2 * math.sin(3 * a + 2); q = kust(x) - y + v[0](x * 2) + v[1](y * 2)
        c = '#1c1c3c' if z < 12 else '#232a54' if z < 22 else '#2c3c6c' if z < 32 else '#34527f' if z < 39 else '#b4e4dc' if q < 5 else '#7cc8cc' if q < 13 else '#52a6bc' if q < 26 else '#3c88aa' if q < 46 else '#326f96'
        px(im, x, y, c)
    for (x, y), t in F_.items():
        q = d[x, y] + v[2](x * 2); tang = .44 < t < .72
        px(im, x, y, ('#a8d8b0' if q < 4 else '#6cb494' if q < 9 else '#4c947e') if tang else ('#bfe8e0' if q < 4 else '#84cccc' if q < 9 else '#58acbc' if q < 14 else '#4494ac'))
    strand(im, allt, d); vagor(im, H_, 34, 7, '#d8f0f4'); vagor(im, set(F_), 8, 8, '#fffdf4')
    r = random.Random(6)
    for i in range(70):                                                             # tången
        x, y = r.randint(66, 112), r.randint(186, 250)
        if (x, y) in F_ and (x, y - 6) in F_:
            for k in range(7): px(im, x + int(math.sin(k * .9 + i) * 1.3), y - k, '#8a8a34' if k < 4 else '#c4b44c')
    for x, y, w in ((66, 40, 12), (100, 26, 15), (30, 30, 10), (208, 66, 13), (112, 60, 9), (24, 88, 8), (214, 20, 11)):     # isflak
        for k in range(w):
            z = int(2.2 * math.sin(math.pi * (k + .5) / w) + .6)
            for q in range(z + 1): px(im, x + k, y - q, '#fffdf4'); 
            px(im, x + k, y + 1, '#8fc8dc')
    for k in range(18): px(im, 60 + k, 56 - int(3 * math.sin(k / 17 * math.pi)), '#24304e'); px(im, 60 + k, 57 - int(3 * math.sin(k / 17 * math.pi)), '#3c5478')  # valryggen
    for a, b in ((60, 53), (59, 51), (61, 51), (58, 50), (62, 50), (75, 51), (74, 48), (76, 48), (73, 47), (77, 47)): px(im, a, b, '#24304e' if a < 64 else '#e8f8fa')
    B = []
    for i in range(400):
        x, y = r.randint(16, MW - 16), r.randint(132, MH - 12)
        if any((x + a, y + b) in allt for a in (-11, 0, 11) for b in (-15, -7, 0, 4)) or (x > 170 and y > 262) or (72 < x < 100 and y < 146): continue
        if any(abs(x - a) < 15 and abs(y - b) < 10 for a, b in B): continue
        B.append((x, y))
    for x, y in sorted(B, key=lambda p: p[1])[:80]:
        w = r.randint(15, 24)
        if r.random() < .74: berg(im, x, y, w, int(w * r.uniform(.6, .85)), x * 3 + y)
        else: skog(im, [(x - 5, y, 10, x), (x + 3, y + 2, 13, y), (x + 9, y, 9, x + y)])
    L = new(16, 34)                                                                  # fyren
    for y in range(8, 32):
        w = 2.4 + (y - 8) * .06; b = ((y - 8) // 5) % 2
        for x in range(int(8 - w), int(8 + w) + 1): px(L, x, y, ('#fffdf4' if x < 8 else '#ccd4dc') if not b else ('#e8604c' if x < 8 else '#a83440'))
    rect(L, 6, 4, 5, 4, '#ffe88a'); hl(L, 5, 11, 8, '#3c4460'); hl(L, 6, 10, 3, '#c23e3a'); hl(L, 7, 9, 2, '#c23e3a'); outline(L); paste(im, L, 158, 92)
    hus(im, 88, 138, True)
    for y in range(128, 130): hl(im, 98, 108, y, TR[y - 128])
    ros(im, 200, 292); ram(im)
    return im


def nal(sel):
    L = new(16, 20); T = ('#fffbe0', '#fff0a0', '#f6d050', '#c88c2c') if sel else ('#ffd8cc', '#ff9a84', '#e8504a', '#a82c3c')
    for y in range(11, 19): px(L, 7, y, '#f0f4f4'); px(L, 8, y, '#8a98a8')
    px(L, 8, 19, '#5e6a7a')
    for y in range(13):
        for x in range(16):
            dx, dy = (x + .5 - 8) / 5.8, (y + .5 - 6.6) / 5.8
            if dx * dx + dy * dy <= 1: l = -dx * .6 - dy * .8; px(L, x, y, T[0] if l > .72 else T[1] if l > .3 else T[2] if l > -.42 else T[3])
    px(L, 5, 3, '#fffdf6'); px(L, 6, 3, '#fffdf6'); px(L, 5, 4, '#fffdf6'); outline(L)
    grid(L, 6, 6, ['a..aa.', 'aaaaba', 'aaaaaa', 'a..aa.'], {'a': '#fffdf6' if not sel else '#a85028', 'b': '#2a1c1e' if not sel else '#fff6cc'})
    return L


def las():
    L = new(14, 16)
    for y in range(1, 8):
        for x in range(14):
            q = in_ell(x, y, 7, 6.6, 4.6, 5.6); i = in_ell(x, y, 7, 6.6, 2.5, 3.6)
            if q <= 1 < i: px(L, x, y, '#fffdf6' if x < 4 else '#d4dade' if x < 7 else '#8a98a8')
    for y in range(7, 15):
        for x in range(2, 12): px(L, x, y, '#fff6cc' if y == 7 or x == 2 else '#ffe07a' if x < 5 else '#f2c040' if x < 9 else '#c8862c' if y < 14 else '#a06020')
    grid(L, 6, 9, ['kk', 'kk', '.k', '.k'], {'k': '#4a2c1c'}); return outline(L)


def build(reg):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as ex: a, b = ex.submit(sjokort), ex.submit(fjordkort); reg.add('map_bg', a.result(), 'map'); reg.add('map_bg_f', b.result(), 'map')
    reg.add('map_pin', strip([nal(0), nal(1)]), 'map', 2, 2); reg.add('map_lock', las(), 'map')
    return {'zones': ZONES}
