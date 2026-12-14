# -*- coding: utf-8 -*-
"""A1 – himlen, stjärnorna, norrskenet, kullarna, stranden, röken och snöflingorna."""
from lib import *

# ---------------------------------------------------------------- himlarna (8×160)
SKY = {
    'sky_day': ([mix('n5', 'w4', 0.5), mix('n4', 'w3', 0.45), mix('n4', 'w3', 0.2), mix('n3', 'w2', 0.4), 'n3',
                 mix('n3', 'n2', 0.5), 'n2'],
                [0.0, 0.16, 0.34, 0.52, 0.7, 0.85, 1.0]),
    'sky_eve': (['n8', 'n7', mix('n7', 'p4', 0.45), mix('p4', 'r2', 0.35), mix('p3', 'r2', 0.65), 'r2',
                 mix('r2', 'y2', 0.5), 'y2'],
                [0.0, 0.18, 0.36, 0.52, 0.64, 0.76, 0.88, 1.0]),
    'sky_night': (['ink2', 'n9', mix('n9', 'n8', 0.5), 'n8', mix('n8', 'n7', 0.5), 'n7'],
                  [0.0, 0.2, 0.42, 0.62, 0.8, 1.0]),
}


def sky(name):
    ramp, stops = SKY[name]
    im = new(8, 160)
    dgrad(im, 0, 0, 8, 160, ramp, stops, sharp=0.28)
    return im


# ---------------------------------------------------------------- stjärnorna (64×64 × 2)
def stars():
    W = 64
    rnd = random.Random(7)
    pts = []
    for i in range(34):
        x = rnd.randrange(W); y = rnd.randrange(W)
        if any((abs(x - a) % W < 4 or abs(x - a) % W > W - 4) and abs(y - b) < 4 for a, b, _, _ in pts):
            continue
        kind = rnd.random()
        k = 'cross' if kind < 0.1 else ('big' if kind < 0.3 else 'dot')
        c = rnd.choice(['n1', 'n1', 'n2', 'w2', 'n3', 'y1'])
        pts.append((x, y, k, c))
    frames = []
    for f in range(2):
        im = new(W, W)
        for i, (x, y, k, c) in enumerate(pts):
            tw = (i % 4 == 1)
            if f == 1 and tw:  # blinkar: kors krymper, prickar växer eller slocknar
                if k == 'cross':
                    k = 'dot'; c = 'n3'
                elif k == 'big':
                    k = 'cross'; c = 'n1'
                elif i % 8 == 1:
                    continue
                else:
                    c = 'n4'
            if k == 'dot':
                pxw(im, x, y, c)
            elif k == 'big':
                pxw(im, x, y, c)
                if c in ('n1', 'y1'):
                    pxw(im, x + 1, y, 'n4')
            else:
                pxw(im, x, y, 'n1')
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    pxw(im, x + dx, y + dy, 'n3' if c != 'y1' else 'y2')
        frames.append(im)
    return strip(frames)


# ---------------------------------------------------------------- norrskenet (128×64 × 6, halvgenomskinligt)
AUR_G = [col('a1'), col('a2'), col('a3'), col('a4'), col('a5'), col('a6')]
AUR_P = [col('p2'), col('p3'), col('p4'), col('p5')]


def aurora_frame(f, n=6):
    W, H = 128, 64
    ph = f / n * TAU
    k = TAU / W
    im = new(W, H)
    acc = [[None] * W for _ in range(H)]

    def band(yb_f, len_f, amax, seed, env_f):
        for x in range(W):
            yb = yb_f(x)
            L = len_f(x)
            env = env_f(x)
            # strålar: lodräta ränder som långsamt glider (heltal i x och tid => söm-fri loop)
            r1 = 0.5 + 0.5 * math.sin(9 * k * x + seed + 0.9 * math.sin(ph))
            r2 = 0.5 + 0.5 * math.sin(23 * k * x + 2 * seed + ph)
            r3 = 0.5 + 0.5 * math.sin(14 * k * x - seed * 1.7 - ph)
            ray = (0.45 * r1 + 0.3 * r2 + 0.25 * r3)
            ray = ray * ray * (3 - 2 * ray)
            Lx = L * (0.62 + 0.6 * ray) * (0.7 + 0.3 * env)
            for y in range(H):
                s = (yb - y) / Lx  # 0 vid underkanten, 1 i toppen
                if s < 0 or s > 1.0:
                    continue
                if s < 0:
                    a = 0.5; ci = ('g', 0.6)
                else:
                    e = (1 - s) ** 1.6
                    a = (0.3 + 0.7 * e) * (0.5 + 0.5 * ray) * (0.45 + 0.55 * env)
                    if s < 0.07:
                        ci = ('g', 0.7 + (1 - ray) * 0.8)
                        a = max(a, 0.8 * (0.5 + 0.5 * env))
                    elif s < 0.6:
                        t = (s - 0.07) / 0.53
                        ci = ('g', 1.6 + t * 2.6 - ray * 0.8)
                    else:
                        t = (s - 0.6) / 0.4
                        ci = ('p', 0.2 + t * 3.0 - ray * 0.4)
                    if s > 0.78:
                        a *= 1 - (s - 0.78) / 0.22 * 0.8
                a *= amax
                kind, v = ci
                ramp = AUR_G if kind == 'g' else AUR_P
                v = max(0.0, min(len(ramp) - 1.0, v))
                i0 = int(v); fr = v - i0
                i = min(len(ramp) - 1, i0 + (1 if fr > bay(x, y) else 0))
                c = ramp[i]
                old = acc[y][x]
                if old is None:
                    acc[y][x] = (c, a)
                elif a > old[1]:
                    acc[y][x] = (c, a + old[1] * 0.3)
                else:
                    acc[y][x] = (old[0], old[1] + a * 0.3)

    # bortre, svagare band högt upp
    band(lambda x: 24 + 3 * math.sin(2 * k * x + 1.3 + 0.5 * math.sin(ph)) + 1.5 * math.sin(5 * k * x + ph),
         lambda x: 16 + 4 * math.sin(3 * k * x + 0.4), 0.62, 2.1,
         lambda x: 0.15 + 0.85 * max(0.0, math.sin(2 * k * x + 2.6 + 0.25 * math.sin(ph))))
    # huvudbandet
    band(lambda x: 50 + 6 * math.sin(k * x + 0.35 * math.sin(ph)) + 3 * math.sin(3 * k * x + 1.1 + 0.6 * math.cos(ph))
         + 1.2 * math.sin(6 * k * x + ph),
         lambda x: 32 + 6 * math.sin(2 * k * x + 2.0), 1.0, 0.0,
         lambda x: 0.5 + 0.5 * math.sin(k * x + 0.9 + 0.3 * math.cos(ph)) * 0.8 + 0.1 * math.sin(4 * k * x + ph))

    LV = [60, 90, 120, 150, 180, 200]
    for y in range(H):
        for x in range(W):
            v = acc[y][x]
            if v is None:
                continue
            c, a = v
            a = max(0.0, min(1.0, a)) * 200
            if a < 60:
                if a / 60 > 0.35 + 0.65 * bay(x + 1, y + 2):
                    a = 60
                else:
                    continue
            # kvantisera alfan till få nivåer (pixelkänsla)
            q = (a - 60) / 140 * (len(LV) - 1)
            qi = int(q) + (1 if (q - int(q)) > bay(x, y) else 0)
            a = LV[max(0, min(len(LV) - 1, qi))]
            im.putpixel((x, y), (c[0], c[1], c[2], a))
    return im


def aurora():
    return strip([aurora_frame(f) for f in range(6)])


# ---------------------------------------------------------------- avlägsna kullar (128×40)
def spruce_mask(cx, base, hgt, wmax, tiers=None, droop=False):
    """Mängd av (x, y) för en gran i silhuett (lager av barr)."""
    tiers = tiers or max(3, hgt // 6)
    pts = set()
    top = base - hgt
    for y in range(top, base + 1):
        s = (y - top) / max(1, hgt)
        ti = min(tiers - 1, int(s * tiers))
        ts = s * tiers - ti
        wb = wmax * (0.35 + 0.65 * (ti + 1) / tiers)
        hw = wb * (0.35 + 0.65 * ts)
        if y <= top + 1:
            hw = 0.5
        for x in range(int(math.floor(cx - hw)), int(math.ceil(cx + hw)) + 1):
            if abs(x + 0.5 - cx) <= hw + 0.25:
                pts.add((x, y))
        if droop and ti > 0 and ts > 0.86 and y < base - 1:
            # grenspetsarna längst ut i varje lager
            pts.add((int(math.floor(cx - hw)) - 1, y)); pts.add((int(math.ceil(cx + hw)), y))
    return pts


def hills():
    W, H = 128, 40
    im = new(W, H)
    k = TAU / W
    # bakre åsen
    for x in range(W):
        top = 12 + 4 * math.sin(k * x + 0.6) + 3 * math.sin(2 * k * x + 2.2) + 1.5 * math.sin(5 * k * x + 0.3)
        slope = 4 * math.cos(k * x + 0.6) + 6 * math.cos(2 * k * x + 2.2) + 7.5 * math.cos(5 * k * x + 0.3)
        for y in range(int(top), H):
            d = y - top
            c = 'n5'
            if d < 2.2 and slope < 1.5:
                c = 'n4'  # snöiga åskammar i ljuset (vänstersluttningar)
            elif d < 1.2:
                c = mix('n5', 'n4', 0.5)
            elif d > 9 and bay(x, y) < (d - 9) / 8:
                c = mix('n5', 'n6', 0.5)
            px(im, x, y, c)
    # skogsbältet framför (n6) med små granspetsar
    rnd = random.Random(3)
    lay = new(W, H)
    for x in range(W):
        base = 27 + 2 * math.sin(2 * k * x + 0.9) + 1.2 * math.sin(7 * k * x)
        for y in range(int(base), H):
            px(lay, x, y, 'n6')
    x = 0
    while x < W:
        hgt = rnd.randint(4, 9)
        base = int(27 + 2 * math.sin(2 * k * x + 0.9) + 1.2 * math.sin(7 * k * x)) + 1
        for (xx, yy) in spruce_mask(x + 0.5, base, hgt, 2.6, tiers=3):
            pxw(lay, xx, yy, 'n6')
        x += rnd.randint(2, 5)
    # snöprickar i skogskanten
    for x in range(W):
        for y in range(H):
            if get(lay, x, y)[3] and not getw(lay, x, y - 1)[3] and (x * 7 + y * 3) % 5 == 0:
                px(lay, x, y, mix('n6', 'n5', 0.55))
    for y in range(34, H):
        for x in range(W):
            if bay(x, y) < (y - 34) / 7:
                px(lay, x, y, mix('n6', 'n7', 0.35))
    im.alpha_composite(lay)
    return im


# ---------------------------------------------------------------- stranden med granar (128×44)
DAYP = {'f0': 'f1', 'fl': 'f1', 'fm': 'f2', 'fd': 'f3', 'fx': 'f4', 's1': 'n1', 's2': 'n2', 's3': 'n3', 's4': 'n4',
        'tr': 'b5', 'tr2': 'b6'}


def draw_spruce(lay, cx, base, hgt, wmax, P, wrap=True, seed=0):
    """Gran i snö: lager av barr, ljus från vänster, snö på varje lagers ovansida."""
    rnd = random.Random(seed)
    tiers = max(3, int(hgt / 5.2))
    mask = spruce_mask(cx, base, hgt, wmax, tiers, droop=True)
    f = pxw if wrap else px
    top = base - hgt
    # stam
    for y in range(base - 2, base + 3):
        f(lay, int(cx) - 1, y, P['tr']); f(lay, int(cx), y, P['tr2'])
    for (x, y) in mask:
        s = (y - top) / max(1, hgt)
        ti = min(tiers - 1, int(s * tiers)); ts = s * tiers - ti
        wb = wmax * (ti + 1) / tiers; hw = max(0.6, wb * (0.4 + 0.6 * ts))
        u = (x + 0.5 - cx) / hw  # -1 vänster … 1 höger
        if ts > 0.78:
            c = P['fx'] if u > -0.5 else P['fd']   # skugga under lagret
        elif u < -0.45:
            c = P['fl']
        elif u < 0.25:
            c = P['fm']
        elif u < 0.7:
            c = P['fd']
        else:
            c = P['fx']
        if c == P['fm'] and bay(x, y) < 0.2:
            c = P['fl'] if u < 0 else P['fd']
        f(lay, x, y, c)
    # snö: på allt som har luft ovanför, tjockare åt vänster
    for (x, y) in sorted(mask, key=lambda p: p[1]):
        if (x, y - 1) not in mask and y > top + 2:
            u = (x + 0.5 - cx)
            f(lay, x, y, P['s1'] if u < 0.5 else P['s2'])
            if (x, y + 1) in mask and u < wmax * 0.6 and rnd.random() < 0.75:
                f(lay, x, y + 1, P['s2'] if u < 0 else P['s3'])
                if u < -1 and (x, y + 2) in mask and rnd.random() < 0.3:
                    f(lay, x, y + 2, P['s3'])
    return mask


def shore_scene(P):
    W, H = 128, 44
    k = TAU / W
    im = new(W, H)
    trees = new(W, H)
    rnd = random.Random(11)
    # granar: grupper med luckor så att kullarna syns
    spots = [(4, 30), (11, 22), (17, 34), (24, 19), (38, 26), (45, 33), (52, 21), (60, 17),
             (75, 24), (81, 31), (88, 21), (96, 28), (110, 20), (116, 32), (123, 24)]
    for i, (x, hgt) in enumerate(sorted(spots, key=lambda s: s[1])):
        base = 37 + (i % 3)
        draw_spruce(trees, x + 0.5, base, hgt, max(3.6, hgt * 0.25), P, wrap=True, seed=i * 13 + 1)
    outline_wrap(trees, P.get('ol', 'inkgreen'))
    im.alpha_composite(trees)
    # snövallen (stranden)
    bank = new(W, H)
    for x in range(W):
        top = 33.5 + 2.2 * math.sin(2 * k * x + 0.4) + 1.4 * math.sin(5 * k * x + 1.9) + 0.8 * math.sin(11 * k * x)
        dt = 2.2 * 2 * math.cos(2 * k * x + 0.4) + 1.4 * 5 * math.cos(5 * k * x + 1.9) + 0.8 * 11 * math.cos(11 * k * x)
        for y in range(int(round(top)), H):
            d = y - top
            if y >= 40:
                c = P['s2'] if bay(x, y) > (y - 40) * 0.12 else P['s1']
                if y == 40 and bay(x, 0) < 0.3:
                    c = P['s3']
            elif d < 1.0:
                c = P['s1']
            elif dt * 0.2 > 0.25 and d < 3.5:   # sluttning mot höger = skugga
                c = P['s3'] if bay(x, y) < 0.6 else P['s2']
            elif d < 2.6:
                c = P['s1'] if bay(x, y) < 0.5 else P['s2']
            else:
                c = P['s2']
                if 39 - y < 1.5 and bay(x, y) < 0.5:
                    c = P['s3']
            pxw(bank, x, y, c)
    # kontur bara på vallens ovansida
    for x in range(W):
        for y in range(1, H):
            if get(bank, x, y)[3] and not get(bank, x, y - 1)[3]:
                px(bank, x, y - 1, P['s4'])
    # små stenar/buskar som sticker upp ur snön
    for (x, y, w) in ((20, 37, 3), (66, 36, 4), (101, 37, 3)):
        for i in range(w):
            pxw(bank, x + i, y, P['fd'] if i else P['fm'])
            pxw(bank, x + i, y - 1, P['s1'])
        pxw(bank, x + w, y, P['s4'])
    im.alpha_composite(bank)
    return im


def shore():
    return shore_scene(DAYP)


def night_mul(c, m='n5', lift=0):
    """Nattfärg: multiplicera med en blå ton (behåller nyanserna, blir mörkare och blåare)."""
    c = col(c); m = col(m)
    return (min(255, c[0] * m[0] // 255 + lift), min(255, c[1] * m[1] // 255 + lift),
            min(255, c[2] * m[2] // 255 + lift), c[3])


def nightify(im, m='n5', lift=0):
    out = im.copy(); p = out.load()
    for y in range(out.height):
        for x in range(out.width):
            if p[x, y][3]:
                p[x, y] = night_mul(p[x, y], m, lift)
    return out


def shore_night():
    """Samma strand i nattljus: allt multipliceras med n5 (snön blir n5/n6, granarna mörkt blågröna)."""
    im = nightify(shore(), 'n5')
    p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if p[x, y][3] and p[x, y][:3] == col(night_mul('inkgreen'))[:3]:
                p[x, y] = col('ink2')
    return im


# ---------------------------------------------------------------- röken (12×28 × 6)
def smoke():
    W, H, N = 12, 28, 6
    frames = []
    S = 6.0  # avstånd mellan tussarna; flyttar S/N px per ruta => söm-fri loop
    for f in range(N):
        im = new(W, H)
        lay = new(W, H)
        for j in range(-1, 7):
            d = j * S + f * S / N          # hur högt tussen stigit
            if d < 0 or d > H + 2:
                continue
            cy = H - 2 - d
            cx = 5.5 + 1.2 * math.sin(d / 6.0) + d * 0.02
            r = 2.9 + d * 0.04
            fade = d / H
            for y in range(int(cy - r - 1), int(cy + r + 2)):
                for x in range(int(cx - r - 1), int(cx + r + 2)):
                    q = in_ell(x, y, cx, cy, r, r)
                    if q > 1.0:
                        continue
                    lx = (x + 0.5 - cx) / r; ly = (y + 0.5 - cy) / r
                    v = lx * 0.6 + ly * 0.7 + q * 0.3
                    c = 'n2' if v < -0.15 else ('n3' if v < 0.45 else 'n4')
                    a = 255
                    if fade > 0.45:
                        a = int(255 - (fade - 0.45) / 0.55 * 175)
                        if q > 0.6:
                            a = int(a * 0.7)
                    a = max(70, a)
                    if fade > 0.92 and bay(x, y) < (fade - 0.92) * 10:
                        continue
                    old = lay.getpixel((x, y)) if 0 <= x < W and 0 <= y < H else None
                    if old and old[3] >= a:
                        continue
                    px(lay, x, y, A(c, a))
        im.alpha_composite(lay)
        frames.append(im)
    return strip(frames)


# ---------------------------------------------------------------- snöflingor (4×4 × 3)
def snow():
    a = new(4, 4); grid(a, 0, 0, ['.33.', '3113', '3113', '.33.'], {'1': 'n1', '3': 'n3'})
    b = new(4, 4); grid(b, 0, 0, ['.1..', '111.', '.1..', '....'], {'1': 'n1'})
    c = new(4, 4); grid(c, 0, 0, ['1..1', '.11.', '.11.', '1..1'], {'1': 'n1'})
    px(c, 1, 1, 'n2'); px(c, 2, 2, 'n3')
    return strip([a, b, c])


def build(reg):
    for n in ('sky_day', 'sky_eve', 'sky_night'):
        reg.add(n, sky(n), 'bg')
    reg.add('stars', stars(), 'bg', frames=2, fps=2)
    reg.add('aurora', aurora(), 'bg', frames=6, fps=3, semi=True)
    reg.add('hills', hills(), 'bg')
    reg.add('shore', shore(), 'bg')
    reg.add('shore_night', shore_night(), 'bg')
    reg.add('smoke', smoke(), 'bg', frames=6, fps=6, semi=True)
    reg.add('snow', snow(), 'bg', frames=3, fps=1)


def previews(reg):
    I = reg.images
    skies = new(3 * 34, 160)
    for i, n in enumerate(('sky_day', 'sky_eve', 'sky_night')):
        for j in range(4):
            paste(skies, I[n], i * 34 + j * 8, 0)
    save_prev('a_skies', skies, 3)
    st = new(64 * 4 + 6, 64, col('n9'))
    for i in range(2):
        paste(st, tiled(I['stars'].crop((i * 64, 0, i * 64 + 64, 64)), 2), i * 134, 0)
    save_prev('a_stars', st, 3)
    fr = frames_of(I['aurora'], 128)
    sheet = new(256, 64 * 6, col('n9'))
    for i, f in enumerate(fr):
        bgk = new(128, 64)
        dgrad(bgk, 0, 0, 128, 64, ['ink2', 'n9', 'n8'], None)
        paste(sheet, bgk, 0, i * 64); paste(sheet, bgk, 128, i * 64)
        paste(sheet, f, 0, i * 64); paste(sheet, f, 128, i * 64)
    save_prev('a_aurora', sheet, 3)
    gif('a_aurora', [tiled(f, 2, '#14213d') for f in fr], scale=3, ms=330, bg='#14213d')
    land = new(128 * 2, 90)
    for i, (sk, sh) in enumerate((('sky_day', 'shore'), ('sky_night', 'shore_night'))):
        y0 = i * 45
        for x in range(0, 256, 8):
            paste(land, I[sk].crop((0, 116, 8, 160)), x, y0 - 0)
        paste(land, tiled(I['hills'], 2), 0, y0 - 2)
        paste(land, tiled(I[sh], 2), 0, y0 + 1)
    save_prev('a_shore', land, 4)
    sn = new(12, 28); paste(sn, I['snow'].crop((0, 0, 4, 4)), 4, 2); paste(sn, I['snow'].crop((4, 0, 8, 4)), 4, 10)
    paste(sn, I['snow'].crop((8, 0, 12, 4)), 4, 18)
    save_prev('a_smoke_snow', strip(frames_of(I['smoke'], 12) + [sn]), 6, '#4a6fa5')
    gif('a_smoke', frames_of(I['smoke'], 12), scale=8, ms=160, bg='#2f4b7c')
