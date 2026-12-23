# -*- coding: utf-8 -*-
"""Omritningen (Opus 5.6, 2026-12-23): gemensamma penslar för den nya miljön. Allt ritas W = 264 brett (spelets största bredd),
så att himmel, skog, is och botten aldrig upprepas på en skärm. Ljuset kommer uppifrån vänster."""
from lib import *
W = 264


def dk(c, t=.25): return mix(c, '#2a1c2e', t)
def lt(c, t=.3): return mix(c, 'n1', t)


def natt(im, m=(.40, .46, .70), golv=(10, 10, 26)):
    """Natten: samma bild i månljus (multiplicerat mot blått, med ett litet golv så att formerna syns)."""
    o = im.copy(); p = o.load()
    for y in range(o.height):
        for x in range(o.width):
            r, g, b, a = p[x, y]
            if a: p[x, y] = (min(255, int(r * m[0]) + golv[0]), min(255, int(g * m[1]) + golv[1]), min(255, int(b * m[2]) + golv[2]), a)
    return o


def vag(seed, n=3, A=1., bas=W):
    """En sömlös våglinje i x (summa av sinus med hela perioder över bas)."""
    r = random.Random(seed); k = [(r.randint(1, 2 + 3 * i), r.random() * TAU, A / (i + 1)) for i in range(n)]
    return lambda x: sum(a * math.sin(x / bas * TAU * f + p) for f, p, a in k)


def moln(im, cx, y, w, hh, ton, seed):
    """Ett moln: puffar på en nästan plan undersida, fyra toner med ljuset uppifrån vänster."""
    r = random.Random(seed); P = []
    n = max(3, w // 9)
    for i in range(n):
        t = i / (n - 1); rr = hh * (.42 + .5 * math.sin(math.pi * (.12 + t * .76))) * (.8 + .35 * r.random())
        P.append((cx - w / 2 + rr * .7 + t * (w - rr * 1.4), y - rr * .72, rr))
    for yy in range(int(y - hh * 2), int(y) + 1):
        for xx in range(int(cx - w / 2 - 4), int(cx + w / 2 + 5)):
            bast = None
            for px_, py_, rr in P:
                d = ((xx - px_) ** 2 + ((yy - py_) * 1.12) ** 2) ** .5 / rr
                if d <= 1:
                    l = -(xx - px_) / rr * .45 - (yy - py_) / rr * .85
                    if bast is None or l > bast: bast = l
            if bast is None: continue
            ned = (y - yy) / hh
            k = 0 if bast > .55 else 1 if bast > .12 else 2 if ned > .22 else 3
            pxw(im, xx, yy, ton[k])


def fjall(im, bas, toppar, ton, sno, seed, fot=None):
    """Fjäll: varje topp har en belyst vänstersida och en skuggad högersida med hackig kam. toppar = [(x, höjd, lutning)].
    ton = (snö ljus, snö skugga, berg ljus, berg skugga), sno = hur långt ned snön går (andel av höjden)."""
    n1 = PNoise(seed, W, 6); n2 = PNoise(seed + 1, W, 14)
    for x in range(W):
        best = None
        for i, (tx, hh, lut) in enumerate(toppar):
            dx = (x - tx + W / 2) % W - W / 2
            z = hh - abs(dx) * lut - (n1(x, i * 9) - .5) * 5 * min(1, abs(dx) / 5) 
            if best is None or z > best[0]: best = (z, dx, hh, i)
        z, dx, hh, i = best
        for y in range(int(bas - z), bas + 1):
            if y < 0: continue
            ner = y - (bas - hh); q = ner / max(1, hh)
            rygg = math.sin(ner * .55 + i) * 1.3 + (n2(ner * 3 % W, i * 7) - .5) * 7 * q      # kammen slingrar sig nedåt
            ljus = dx < rygg
            ran = ((dx * (1 if ljus else -1)) * .55 + ner) % 13 < 2.2 + q * 2 and q > .22        # raviner längs sidorna
            sn = q < sno + (n1(x * 1.7 % W, y * .8) - .5) * .5
            c = (ton[0] if ljus else ton[1]) if sn else (ton[2] if ljus else ton[3])
            if ran: c = mix(c, ton[3], .45 if ljus else .3)
            if fot is not None: c = mix(c, fot, max(0, min(.75, int((q - .55) * 5) / 4)))
            px(im, x, y, c)


GR = {'d': '#1c3a2e', 'm': '#2a5638', 'l': '#3f7a44', 'h': '#62994e'}


def gran(im, x, y, hh, seed=0, G=GR, S=('#fff8ec', '#dfe9ec', '#b4cade'), sno=1., wrap=True, kontur=True):
    """En gran: våningar av grenar som hänger, snö på varje våning till vänster, djup skugga till höger."""
    r = random.Random(seed * 7919 + hh); L = new(hh + 8, hh + 4); cx = L.width // 2; by = hh + 1
    for q in range(max(1, hh // 9)): px(L, cx, by - q, 'b5'); px(L, cx + 1, by - q, 'b6')
    n = max(3, int(hh / 4.6)); topp = by - hh + 1; hb = hh - max(1, hh // 9) - 1
    for i in range(n):
        y0 = topp + int(i * hb / n * .96); hv = int(hb / n * 1.55) + 1; bmax = 1.0 + (i + 1) / n * hh * .27 + r.random() * .8
        for q in range(hv):
            t = q / max(1, hv - 1); b = (.25 + .75 * t) * bmax
            if q == hv - 1: b -= .4
            for xx in range(int(-b - .5), int(b + .5) + 1):
                yy = y0 + q
                if q >= hv - 1 and (xx + i + seed) % 3 == 0: continue
                k = xx / max(1, b)
                c = G['h'] if k < -.55 and q < hv - 2 else G['l'] if k < -.05 else G['m'] if k < .45 else G['d']
                if q >= hv - 2: c = G['d'] if k > -.3 else G['m']
                px(L, cx + xx, yy, c)
        for q in range(max(1, int(hv * .55 * sno))):                                  # snön ligger på våningens ovansida
            t = q / max(1, hv - 1); b = (.25 + .75 * t) * bmax
            for xx in range(int(-b - .5), int(b * (.55 - .5 * t)) + 1):
                if r.random() < .9 - t * .35: px(L, cx + xx, y0 + q, S[0] if xx < -b * .15 else S[1] if xx < b * .3 else S[2])
    px(L, cx, topp - 1, S[0])
    if kontur: outline(L)
    for yy in range(L.height):
        for xx in range(L.width):
            c = L.getpixel((xx, yy))
            if c[3]: (pxw if wrap else px)(im, x - cx + xx, y - by + yy, c)


def drivor(im, y0, seed, A, ton, djup, wrap=W):
    """En snödriva: vågig överkant, ljus kant, två skuggtoner under. ton = (kant, bas, skugga, djup)."""
    f = vag(seed, 4, A, wrap); g = vag(seed + 9, 4, A * .8, wrap)
    for x in range(im.width):
        t = y0 + f(x); lut = f(x + 1) - f(x - 1)
        for y in range(int(round(t)), min(im.height, int(t + djup))):
            d = y - t
            c = ton[0] if d < 1.6 and lut < .12 else ton[1] if d < djup * .38 + g(x) * .6 - lut * 5 else ton[2] if d < djup * .75 + g(x) else ton[3]
            px(im, x, y, c)


def sten(im, cx, by, rx, ry, ton, seed, mossa=None, wrap=True):
    """En rundad sten med fasetter: ljus ovansida, bas, skugga, djup skugga, spricka och ev. mossa."""
    r = random.Random(seed); a0 = [r.uniform(-.09, .09) for _ in range(7)]
    L = new(int(rx * 2 + 6), int(ry * 1.7 + 6)); ox = L.width / 2; oy = L.height - 2 - ry * .55
    for y in range(L.height):
        for x in range(L.width):
            dx = (x + .5 - ox) / rx; dy = (y + .5 - oy) / ry
            if y > L.height - 2: continue
            a = math.atan2(dy, dx); d = math.hypot(dx, dy) * (1 + a0[int((a + math.pi) / TAU * 6.99)])
            if d > 1: continue
            l = -dx * .55 - dy * .95 + r.uniform(-.03, .03)
            px(L, x, y, ton[0] if l > .72 else ton[1] if l > .22 else ton[2] if l > -.3 else ton[3])
    for k in range(int(rx * .7)): 
        x = ox + rx * .1 + k * .5; y = oy - ry * .35 + k * .8 + math.sin(k) * .8
        if get(L, x, y)[3]: px(L, x, y, ton[3])
    if mossa:
        for x in range(L.width):
            for y in range(L.height):
                if get(L, x, y)[3]:
                    n = 1 + (x * 7 + seed) % 3
                    for q in range(n): px(L, x, y + q, mossa[0] if q == 0 else mossa[1])
                    break
    outline(L)
    for y in range(L.height):
        for x in range(L.width):
            c = L.getpixel((x, y))
            if c[3]: (pxw if wrap else px)(im, cx - ox + x, by - L.height + 1 + y, c)
