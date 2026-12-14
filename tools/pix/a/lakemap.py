# -*- coding: utf-8 -*-
"""A4 – morfars sjökort: Norrsjön, ån och Djupsjön på gammalt papper, kartnålen och hänglåset."""
from lib import *
from cabin import smart_outline

MW, MH = 232, 320

# zonernas nålar (fotpunkt i map_bg)
ZONES = {
    'z1': [100, 150],   # Grundet – vid sydstranden, nära stugan
    'z2': [44, 104],    # Vassen – viken i väster
    'z3': [124, 96],    # Djupet – mitt i Norrsjön
    'z4': [158, 36],    # Silverviken – viken i norr
    'z5': [92, 262],    # Kallkällan – Djupsjöns västra del
    'z6': [148, 270],   # Avgrunden – Djupsjöns djup
}

PAPER = [mix('b1', 'n1', 0.55), mix('b1', 'n1', 0.35), mix('b1', 'n1', 0.12), mix('b1', 'b2', 0.35), mix('b2', 'b3', 0.3)]
INK = mix('b5', 'b6', 0.4)


def smin(a, b, k=0.25):
    return -k * math.log(math.exp(-a / k) + math.exp(-b / k))


def field_norr(x, y):
    """< 1 = vatten i Norrsjön. Returnerar (värde, del) där del = main/west/north."""
    m = math.sqrt(((x - 120) / 82.0) ** 2 + ((y - 98) / 60.0) ** 2)
    w = math.sqrt(((x - 42) / 25.0) ** 2 + ((y - 108) / 19.0) ** 2)
    n = math.sqrt(((x - 156) / 27.0) ** 2 + ((y - 36) / 15.0) ** 2)
    a = math.atan2(y - 98, x - 120)
    wob = 0.045 * math.sin(7 * a + 0.5) + 0.028 * math.sin(11 * a + 2.0) + 0.008 * math.sin(19 * a)
    f = smin(smin(m, w, 0.12), n, 0.12) + wob
    part = 'main'
    if w < m * 1.05 and w < n:
        part = 'west'
    if n < m * 1.05 and n < w:
        part = 'north'
    return f, part, m


def field_djup(x, y):
    s = math.sqrt(((x - 94) / 34.0) ** 2 + ((y - 262) / 30.0) ** 2)
    d = math.sqrt(((x - 146) / 44.0) ** 2 + ((y - 266) / 34.0) ** 2)
    a = math.atan2(y - 264, x - 120)
    wob = 0.04 * math.sin(6 * a + 1.0) + 0.025 * math.sin(11 * a + 0.3)
    f = smin(s, d, 0.14) + wob
    return f, ('spring' if s < d * 1.0 else 'abyss'), d


def river_pts():
    pts = []
    for seg in (((176, 148), (194, 172), (174, 190)), ((174, 190), (156, 206), (162, 232))):
        pts += bez_pts(seg, 30)
    return pts


def bez_pts(p, steps):
    (x0, y0), (x1, y1), (x2, y2) = p
    return [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * x1 + t * t * x2, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * y1 + t * t * y2)
            for t in [i / steps for i in range(steps + 1)]]


def spruce_sym(im, x, y, big=False):
    if big:
        grid(im, x - 2, y - 7, ['..a..', '..a..', '.aab.', '.aab.', 'aabbc', '..t..', '..t..'],
             {'a': 'f2', 'b': 'f3', 'c': 'f4', 't': 'b4'})
    else:
        grid(im, x - 1, y - 5, ['.a.', '.a.', 'aab', 'abb', '.t.'], {'a': 'f2', 'b': 'f3', 't': 'b4'})


def map_bg():
    im = new(MW, MH)
    noise = PNoise(17, 256, cell=24, H=360)
    noise2 = PNoise(29, 256, cell=9, H=360)
    # papper: krämvitt med fläckar och mörkare kanter
    for y in range(MH):
        for x in range(MW):
            e = min(x, MW - 1 - x, y, MH - 1 - y)
            v = 0.15 + noise(x, y) * 0.55 + noise2(x, y) * 0.25
            v += max(0.0, (14 - e) / 14.0) * 0.6
            t = v * (len(PAPER) - 1) + (bay(x, y) - 0.5) * 0.7
            px(im, x, y, PAPER[max(0, min(len(PAPER) - 1, int(t)))])
    # svagt gradnät
    for x in range(36, MW, 40):
        for y in range(8, MH - 8):
            if y % 3 != 0:
                px(im, x, y, mix(get(im, x, y), 'b3', 0.18))
    for y in range(40, MH, 40):
        for x in range(8, MW - 8):
            if x % 3 != 0:
                px(im, x, y, mix(get(im, x, y), 'b3', 0.18))
    # ram
    for i, c in ((3, INK), (5, 'b3')):
        for x in range(i, MW - i):
            px(im, x, i, c); px(im, x, MH - 1 - i, c)
        for y in range(i, MH - i):
            px(im, i, y, c); px(im, MW - 1 - i, y, c)

    water = {}   # (x, y) -> (sjö, värde, del, m)
    for y in range(MH):
        for x in range(MW):
            f, part, m = field_norr(x, y)
            if f < 1:
                water[(x, y)] = ('n', f, part, m)
                continue
            f, part, m = field_djup(x, y)
            if f < 1:
                water[(x, y)] = ('d', f, part, m)
    # ån
    river = set()
    for (rx, ry) in river_pts():
        w = 1.6 + (ry - 148) / 84.0 * 0.6
        for yy in range(int(ry - 3), int(ry + 4)):
            for xx in range(int(rx - 3), int(rx + 4)):
                if math.hypot(xx + 0.5 - rx, yy + 0.5 - ry) <= w:
                    if (xx, yy) not in water:
                        river.add((xx, yy))
    # färglägg vattnet
    L = {'sh': mix('w2', 'b1', 0.3), 'mid': mix('w3', 'b1', 0.3), 'deep': mix('w4', 'b1', 0.2),
         'deeper': mix('w5', 'n7', 0.25), 'reed': mix('w3', 'g2', 0.4), 'reed2': mix('w3', 'g3', 0.45),
         'silver': mix('w2', 'sv1', 0.45), 'silver2': mix('w3', 'sv2', 0.5),
         'spring': mix('w1', 'w2', 0.5), 'spring2': mix('w2', 'w3', 0.4),
         'abyss': mix('n8', 'p5', 0.35), 'abyss2': mix('n7', 'p5', 0.3), 'abyss3': mix('ink2', 'p5', 0.3)}
    for (x, y), (lake, f, part, m) in water.items():
        if lake == 'n':
            if part == 'west':
                c = L['reed'] if f > 0.55 or bay(x, y) < 0.5 else L['reed2']
            elif part == 'north':
                c = L['silver'] if f > 0.6 else L['silver2']
            else:
                dd = min(f, m + 0.04 * math.sin(5 * math.atan2(y - 98, x - 120)))
                c = L['sh'] if dd > 0.8 else (L['mid'] if dd > 0.6 else (L['deep'] if dd > 0.38 else L['deeper']))
                for edge, inner in ((0.8, L['mid']), (0.6, L['deep']), (0.38, L['deeper'])):
                    if edge - 0.025 < dd <= edge and bay(x, y) < 0.5:
                        c = inner
        else:
            # hur långt in i avgrunden: 0 vid källan, 1 i djupet
            g = (x - 116 + 7 * math.sin((y - 230) / 11.0)) / 5.0
            if g < 0 or (g < 1 and bay(x, y) > g):
                c = L['spring'] if f > 0.55 else L['spring2']
            elif g < 1.6:
                c = mix('w4', 'p5', 0.3)   # branten ned mot avgrunden
            else:
                c = L['abyss2'] if m > 0.7 else (L['abyss'] if m > 0.4 else L['abyss3'])
        px(im, x, y, c)
    for (x, y) in river:
        px(im, x, y, L['mid'])
    allw = set(water) | river
    # vattenlinjer innanför stranden (gammal karta)
    for (x, y), (lake, f, part, m) in water.items():
        if lake == 'n' and part == 'main' and (0.9 < f < 0.915) and (x + y) % 2 == 0:
            px(im, x, y, mix('w4', 'b1', 0.3))
        if lake == 'd' and part == 'spring' and (0.88 < f < 0.9):
            px(im, x, y, mix('w3', 'b1', 0.2))
    # djupkurvor
    for (x, y), (lake, f, part, m) in water.items():
        if lake == 'n' and part == 'main':
            for lv in (0.36, 0.2):
                if abs(m - lv) < 0.012 * 2.2 and (x + y) % 3:
                    px(im, x, y, mix('w5', 'n7', 0.5))
        if lake == 'd' and part == 'abyss' and x > 124:
            for lv in (0.55, 0.32, 0.12):
                if abs(m - lv) < 0.022 and (x + y) % 3:
                    px(im, x, y, mix('p4', 'n7', 0.45))
    # strandlinje (mörk bläckkant) + ljus rand på land
    for (x, y) in list(allw):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in allw and 0 <= q[0] < MW and 0 <= q[1] < MH:
                px(im, q[0], q[1], INK)
    for (x, y) in list(allw):
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            q = (x + dx, y + dy)
            if q not in allw and 0 <= q[0] < MW and 0 <= q[1] < MH and get(im, *q)[:3] != INK[:3]:
                px(im, q[0], q[1], PAPER[0])

    def wet(x, y, r):
        for yy in range(y - r, y + r + 1):
            for xx in range(x - r, x + r + 1):
                if (xx, yy) in allw:
                    return True
        return False

    # vass: små streck i västra viken
    rnd = random.Random(5)
    for (x, y), (lake, f, part, m) in water.items():
        if lake == 'n' and part == 'west' and x % 5 == (y // 4) % 5 and y % 4 == 0 and f > 0.2 and rnd.random() < 0.8:
            vl(im, x, y - 2, y, 'g4'); px(im, x, y - 3, 'g3')
            if rnd.random() < 0.5:
                px(im, x + 1, y - 1, 'g4')
    # glitter i Silverviken
    for (x, y) in ((140, 30), (150, 42), (163, 26), (172, 38), (146, 22), (160, 46), (178, 30)):
        if (x, y) in water:
            px(im, x, y, 'sv1')
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                px(im, x + dx, y + dy, 'y1' if (x + y) % 2 else 'n1')
    # iskristaller och bubblor vid källan
    for (x, y) in ((80, 250), (96, 270), (104, 254), (86, 276), (74, 262)):
        if (x, y) in water:
            grid(im, x - 2, y - 2, ['..a..', 'a.a.a', '.aaa.', 'a.a.a', '..a..'], {'a': 'w4'})
    for (x, y) in ((92, 258), (95, 252), (90, 247)):
        px(im, x, y, 'w4'); px(im, x + 1, y - 1, 'n1')
    # vågor i sjöarna
    for (x, y) in ((70, 70), (96, 128), (150, 132), (188, 96), (84, 52), (176, 70), (110, 44), (128, 232) ,
                   (162, 290), (110, 292)):
        if (x, y) in water and (x + 3, y) in water:
            grid(im, x, y, ['.aa..a', 'a..aa.'], {'a': mix('w5', 'b1', 0.2)})
    # isflak (små rutor)
    for (x, y) in ((60, 136), (182, 120), (96, 72), (200, 104)):
        if (x, y) in water:
            grid(im, x, y, ['aab', 'aab', 'bbb'], {'a': 'n1', 'b': mix('w4', 'b1', 0.3)})
    # granar på land: skogsdungar (brus) och tätare närmast stränderna
    forest = PNoise(41, 256, cell=36, H=360)
    pts = []
    for gy in range(10, MH - 8, 6):
        for gx in range(8 + (gy // 6 % 2) * 3, MW - 6, 6):
            x = gx + rnd.randint(-2, 2); y = gy + rnd.randint(-1, 1)
            if wet(x, y, 4) or wet(x, y - 7, 3) or not (9 <= x < MW - 9 and 14 <= y < MH - 9):
                continue
            near = wet(x, y, 14)
            p = max(0.0, (forest(x, y) - 0.42) * 2.4) + (0.35 if near else 0.0)
            if rnd.random() < min(0.9, p):
                pts.append((x, y, rnd.random() < 0.55))
    keep_out = [(108, 155, 134, 182), (14, 268, 60, 312)]   # stugan, kompassrosen
    for (x, y, big) in sorted(pts, key=lambda p: p[1]):
        if any(a <= x <= c and b <= y <= d for (a, b, c, d) in keep_out):
            continue
        spruce_sym(im, x, y, big)
    # stugan: liten röd stuga med rök vid sydstranden
    cx, cy = 120, 168
    grid(im, cx - 5, cy - 7, [
        '...kkk....',
        '..kWWWk...',
        '.kWWWWWk..',
        'kkkkkkkkk.',
        '.krrrrrk..',
        '.krwrrrk..',
        '.krrrrrk..',
        '.kkkkkkk..',
    ], {'k': 'inkwarm', 'W': 'n1', 'r': 'r4', 'w': 'y2'})
    px(im, cx + 1, cy - 7, 'r5'); px(im, cx + 1, cy - 8, 'r5')
    for (dx, dy, c) in ((1, -9, 'sv4'), (2, -10, 'sv3'), (2, -11, 'sv3'), (1, -12, 'sv3'), (1, -13, 'sv2'),
                        (2, -14, 'sv2'), (3, -15, 'sv2')):
        px(im, cx + dx, cy + dy, c)
    # brygga ut i sjön
    vl(im, cx + 7, cy - 10, cy - 6, 'b4'); vl(im, cx + 8, cy - 10, cy - 6, 'b3')
    # kompassros
    compass(im, 36, 290)
    # liten stig från stugan till ån
    for i, (x, y) in enumerate(bez_pts(((128, 170), (150, 182), (170, 178)), 24)):
        if i % 3 != 2 and (int(x), int(y)) not in allw:
            px(im, x, y, 'b3')
    return im


def compass(im, cx, cy):
    r = 14
    for a in range(0, 360, 6):
        t = math.radians(a)
        px(im, cx + r * math.cos(t), cy + r * math.sin(t), 'b4')
    # åtta uddar
    for i in range(8):
        t = i * math.pi / 4 - math.pi / 2
        L = 12 if i % 2 == 0 else 7
        for j in range(L):
            w = (L - j) / L * (2.2 if i % 2 == 0 else 1.4)
            for s in (-1, 1):
                for k in range(int(round(w)) + 1):
                    x = cx + math.cos(t) * j - math.sin(t) * k * s
                    y = cy + math.sin(t) * j + math.cos(t) * k * s
                    c = ('r4' if s < 0 else 'r5') if i == 0 else (('b3' if s < 0 else 'b5') if i % 2 == 0 else 'b4')
                    px(im, x, y, c)
    px(im, cx, cy, 'y2'); px(im, cx + 1, cy, 'y3')
    # nordpil-spets
    px(im, cx, cy - 13, 'r4'); px(im, cx, cy - 14, 'r4')


def map_pin_frame(sel):
    lay = new(16, 20)
    # nål
    for y in range(11, 20):
        px(lay, 7, y, 'sv2'); px(lay, 8, y, 'sv4')
    px(lay, 7, 19, 'sv3')
    # huvud
    for y in range(0, 13):
        for x in range(16):
            q = in_ell(x, y, 8, 6.5, 5.5, 5.5)
            if q > 1:
                continue
            nx = (x + 0.5 - 8) / 5.5; ny = (y + 0.5 - 6.5) / 5.5
            v = -nx * 0.6 - ny * 0.75 + (1 - q) * 0.3
            if sel:
                c = 'y1' if v > 0.55 else ('y2' if v > 0.05 else ('y3' if v > -0.45 else 'y4'))
            else:
                c = 'r2' if v > 0.55 else ('r3' if v > 0.05 else ('r4' if v > -0.45 else 'r5'))
            px(lay, x, y, c)
    px(lay, 5, 3, 'n1'); px(lay, 6, 3, 'n1'); px(lay, 5, 4, 'n1')
    # liten vit stjärna/prick i mitten
    grid(lay, 7, 5, ['.w.', 'www', '.w.'], {'w': 'n1' if not sel else 'r3'})
    smart_outline(lay)
    if sel:
        # gloria runt huvudet
        src = lay.copy()
        for y in range(20):
            for x in range(16):
                if src.getpixel((x, y))[3]:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < 16 and 0 <= yy < 20 and src.getpixel((xx, yy))[3] and yy < 13:
                        px(lay, x, y, 'y1')
                        break
    return lay


def map_pin():
    return strip([map_pin_frame(False), map_pin_frame(True)])


def map_lock():
    lay = new(14, 16)
    # bygel
    for y in range(1, 8):
        for x in range(14):
            q = in_ell(x, y, 7, 7, 4.6, 6.2)
            qi = in_ell(x, y, 7, 7, 2.6, 4.2)
            if q <= 1 and qi > 1 and y < 8:
                px(lay, x, y, 'sv2' if x < 7 else 'sv4')
    # kropp
    for y in range(7, 15):
        for x in range(2, 12):
            u = (x - 2) / 9.0
            c = 'y2' if u < 0.25 else ('y3' if u < 0.7 else 'y4')
            if y == 7:
                c = 'y1' if u < 0.7 else 'y2'
            if y == 14:
                c = 'y5'
            px(lay, x, y, c)
    grid(lay, 6, 9, ['kk', 'kk', '.k', '.k'], {'k': 'inkwarm'})
    px(lay, 3, 8, 'y1')
    outline(lay, 'ink')
    return lay


def build(reg):
    reg.add('map_bg', map_bg(), 'map')
    reg.add('map_pin', map_pin(), 'map', frames=2, fps=2)
    reg.add('map_lock', map_lock(), 'map')
    return {'zones': {k: list(v) for k, v in ZONES.items()}}


def previews(reg):
    I = reg.images
    m = I['map_bg'].copy()
    for i, (k, (x, y)) in enumerate(sorted(ZONES.items())):
        foot(m, I['map_pin'], x, y, 1 if k == 'z3' else 0, 16)
        if k in ('z5', 'z6'):
            paste(m, I['map_lock'], x + 6, y - 22)
    save_prev('a_map', m, 3)
    preview('a_map_items', frames_of(I['map_pin'], 16) + [I['map_lock']], scale=8, cols=3, bg='#f3d3a6')
