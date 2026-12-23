# -*- coding: utf-8 -*-
"""Fiskaren (38×40), mössorna, följeslagarna och porträtten – omritade dec 2026 med formverktyget (form.py)."""
import math
from lib import *
from form import Duk, R, mix

W, H, OY = 38, 44, 4      # OY: allt ritas 4 bildpunkter ner, så att tofsen får plats
FEET = (16, 43)
PET = (-10, 44)
EYE = '#2a1c1e'


# ---------------------------------------------------------------- mössorna. (x, y) = mössbrättets mitt
def tofs(d, x, y, ramp='vit', r=2.7):
    m = d.form(d.ell(x, y, r, r), ramp); d.px(R[ramp][3], (x + 1, y), (x - 1, y + 1)); d.px(R[ramp][0], (x - 1, y - 1))
    return m


def kulle(d, x, y, ramp, h=8.2, b=8.2):
    return d.form(d.mjuk([(x - b, y), (x - b + .6, y - h * .55), (x - b * .45, y - h), (x + b * .3, y - h),
                          (x + b - 1, y - h * .5), (x + b, y)]), ramp)


def band(d, x, y, ramp, b=9.0, h=3.6):
    m = d.form(d.mjuk([(x - b, y - h / 2), (x, y - h / 2 - .5), (x + b, y - h / 2), (x + b, y + h / 2), (x, y + h / 2 + .3), (x - b, y + h / 2)]), ramp, platt=.45)
    for i in range(int(x - b) + 1, int(x + b), 2):
        d.ton(d.rekt(i, y - 5, 1, 10), -.13, m)
    return m


def stickad(ramp, kant, boll, prick=None, rand=None):
    def f(d, x, y, dx, t):
        tofs(d, x - 1 + dx, y - 10, boll)
        m = kulle(d, x, y, ramp)
        if rand:
            for k in (-4, -8): d.fyll(d.rekt(0, int(y) + k, 40, 2), R[rand][1], m); d.fyll(d.rekt(int(x) + 3, int(y) + k, 20, 2), R[rand][2], m)
        if prick:
            for i, j in ((-5, -3), (-1, -3), (3, -3), (-3, -5), (1, -5), (5, -5), (-1, -7), (3, -7)): d.px(R[prick][1 if i < 3 else 3], (int(x) + i, int(y) + j))
        band(d, x, y + .5, kant)
    return f


def h_blue(d, x, y, dx, t):
    tofs(d, x - 1 + dx, y - 10); kulle(d, x, y, 'bla'); x, y = int(x), int(y)
    for a, b in ((-3, -5), (4, -4)): d.px('#fff8ec', (x + a, y + b), (x + a - 1, y + b), (x + a + 1, y + b), (x + a, y + b - 1), (x + a, y + b + 1))
    d.px('#b8d8f0', (x, y - 7), (x - 6, y - 3), (x + 1, y - 3))
    band(d, x, y + .5, 'vit')


def h_fur(d, x, y, dx, t):
    m = kulle(d, x, y, 'brun', 9.5, 8.4)
    d.linje([(x - 1, y - 9), (x, y - 5), (x, y)], R['brun'][4], m)
    lapp = d.form(d.mjuk([(x - 9, y), (x - 4, y), (x - 4.5, y + 7), (x - 7, y + 9), (x - 9.5, y + 6)]), 'tra')
    b = d.form(d.mjuk([(x - 9.5, y - 3), (x, y - 4), (x + 9, y - 3), (x + 9.5, y + 2), (x, y + 1.6), (x - 9.5, y + 2.4)]), 'tra', platt=.2)
    for i in range(-8, 9, 3):
        d.px(R['tra'][3], (int(x) + i, int(y) - 1 + i % 2), (int(x) + i + 1, int(y) + i % 2)); d.px(R['tra'][0], (int(x) + i, int(y) - 3))
    d.px(R['tra'][3], (int(x) - 7, int(y) + 4), (int(x) - 6, int(y) + 6))


def h_deep(d, x, y, dx, t):
    m = kulle(d, x, y, 'natt', 10, 8.4)
    for i in range(-7, 8, 3): d.ton(d.rekt(int(x) + i, y - 12, 1, 12), -.25, m)
    b = band(d, x, y + .5, 'natt', h=4.4); d.fyll(d.rekt(0, int(y), 40, 1), '#6cc4e4', b)
    d.linje([(x + 1, y - 11), (x + 5, y - 14), (x + 9, y - 13), (x + 11, y - 11)], '#424c8a')
    g = t % 4
    d.form(d.ell(x + 11.5, y - 8.5, 2, 2), 'turkos' if g else ['#ffffff', '#e8fff4', '#b8ffe4', '#70e8c8', '#40b8a8', '#227478'])
    if g < 2: d.px('#90ecd4', (int(x) + 14, int(y) - 11), (int(x) + 14, int(y) - 6), (int(x) + 8, int(y) - 7))


def h_gold(d, x, y, dx, t):
    stickad('guld', 'vit', 'guld', prick='vit')(d, x, y, dx, t)
    for i, (a, b) in enumerate(((-11, -2), (10, -8), (6, -12), (-9, -9), (11, 0))):
        p = (t + i * 2) % 6; a += int(x); b += int(y)
        if p == 0: d.px('#fff0a0', (a - 1, b), (a + 1, b), (a, b - 1), (a, b + 1)); d.px('#ffffff', (a, b))
        elif p == 1: d.px('#ffea84', (a, b))


HATS = {'red': stickad('rod', 'vit', 'vit', prick='vit'), 'blue': h_blue, 'fur': h_fur,
        'light': stickad('rod', 'rod', 'gul', rand='vit'), 'deep': h_deep, 'gold': h_gold,
        'pass': stickad('gron', 'guld', 'guld', prick='gul')}


# ---------------------------------------------------------------- fiskaren
def huvud(d, x, y, min_, hat, dx, t):
    """(x, y) = ansiktets mitt; tittar åt höger."""
    d.form(d.mjuk([(x - 8, y - 4), (x - 3, y - 5), (x - 3, y + 3), (x - 6, y + 4), (x - 8.4, y + 1)]), 'brun')    # hår i nacken
    m = d.form(d.mjuk([(x - 6, y - 5), (x + 6, y - 5), (x + 7.4, y - 1), (x + 7, y + 3), (x + 3, y + 5.4), (x - 3, y + 5), (x - 6, y + 2)]), 'hud', platt=.35, bias=-.1)
    d.fyll(d.rekt(x - 6, y - 5, 2.4, 6), R['brun'][2], m); d.fyll(d.rekt(x - 6, y - 5, 1.2, 6), R['brun'][3], m)
    X, Y = int(x), int(y)
    d.px(R['hud'][3], (X - 4, Y + 1), (X - 3, Y + 2)); d.px(R['hud'][1], (X - 4, Y), (X - 3, Y + 1))                # örat
    d.px(R['hud'][1], (X + 8, Y + 1), (X + 7, Y + 1)); d.px(R['hud'][5], (X + 9, Y + 1), (X + 8, Y), (X + 8, Y + 2)); d.px(R['hud'][3], (X + 7, Y + 2))
    d.px('#f49a88', (X, Y + 2), (X + 1, Y + 2), (X, Y + 3), (X + 1, Y + 3))                                       # kinden
    if min_ == 'open': d.px(EYE, (X + 1, Y - 1), (X + 1, Y), (X + 5, Y - 1), (X + 5, Y)); d.px('#8a4a3c', (X + 4, Y + 3), (X + 5, Y + 3))
    if min_ == 'blink': d.px('#8a4a3c', (X, Y), (X + 1, Y), (X + 5, Y), (X + 6, Y), (X + 4, Y + 3), (X + 5, Y + 3))
    if min_ == 'focus': d.px(EYE, (X, Y), (X + 1, Y), (X + 5, Y), (X + 6, Y)); d.px(R['brun'][3], (X, Y - 2), (X + 1, Y - 1), (X + 5, Y - 1), (X + 6, Y - 2)); d.px('#8a4a3c', (X + 4, Y + 3))
    if min_ == 'happy':
        d.px(EYE, (X, Y), (X + 1, Y - 1), (X + 2, Y), (X + 4, Y), (X + 5, Y - 1), (X + 6, Y))
        d.px('#8c2636', (X + 3, Y + 2), (X + 4, Y + 2), (X + 5, Y + 2), (X + 4, Y + 3), (X + 5, Y + 3)); d.px('#fff8ec', (X + 4, Y + 2), (X + 5, Y + 2))
    HATS[hat](d, x - .5, y - 4.5, dx, t)


def halsduk(d, x, y):
    m = d.form(d.mjuk([(x - 6, y - 1), (x, y - .5), (x + 6, y - 1), (x + 6, y + 1.8), (x, y + 2.8), (x - 6, y + 2)]), 'gul')
    X = int(x)
    for i in (-4, -1, 2, 5): d.px(R['gul'][3], (X + i, int(y) + 1), (X + i, int(y)))


def hink(d, x, y):
    d.form(d.kap([(x + 2, y + 2), (x + 1, y - 2)], 1.2), 'is'); d.form(d.poly([(x - 1, y - 3), (x + 4, y - 4), (x + 1.5, y - 1)]), 'is')
    m = d.form(d.poly([(x, y), (x + 12, y), (x + 10.6, y + 9), (x + 1.4, y + 9)]), 'sten', rund=5)
    d.fyll(d.rekt(x - 1, y + 3, 14, 1), R['sten'][3], m); d.fyll(d.rekt(x - 1, y + 6, 14, 1), R['sten'][3], m)
    d.form(d.rekt(x - .4, y - .6, 13, 1.8), 'sten', platt=.6, bias=-.2)


def ben(d, x0, y0, xk, yk, xf, yf, ramp='gra', b=0.0):
    d.form(d.kap([(x0, y0), (xk, yk)], [3.1, 2.7]), ramp, bias=b); d.form(d.kap([(xk, yk), (xf, yf - 3)], [2.6, 2.1]), ramp, bias=b)
    yf = round(yf)
    m = d.form(d.mjuk([(xf - 2.6, yf - 5), (xf + 2, yf - 5), (xf + 2.6, yf - 3), (xf + 5, yf - 2.6), (xf + 5.4, yf), (xf - 2.6, yf)]), 'tra', bias=b + .12)
    d.linje([(int(xf - 2), yf - 1), (int(xf + 5), yf - 1)], R['brun'][4])
    d.form(d.kap([(xf - 1.6, yf - 5), (xf + 1.4, yf - 5)], 1.1), 'vit', bias=b)


def kropp(d, x, y, h=12):
    m = d.form(d.mjuk([(x - 5, y), (x + 3, y - .5), (x + 6.6, y + 3), (x + 6.6, y + h - 1), (x + 3, y + h), (x - 6, y + h), (x - 7.6, y + h - 3), (x - 7, y + 4)]), 'bla', rund=6)
    for k in (4, 8):       # täckjackans sömmar, med en ljus kant under
        d.linje([(x - 8, y + k), (x - 1, y + k + 1), (x + 8, y + k)], R['bla'][4], m); d.linje([(x - 6, y + k + 1), (x - 1, y + k + 2)], R['bla'][1], m)
    return m


def arm(d, p, hand, b=0.0):
    d.form(d.kap(p, [2.7, 2.4, 2.0][:len(p)]), 'bla', bias=b)
    x, y = hand; d.form(d.ell(x, y, 2.4, 2.2), 'rod', bias=b - .1); d.px(R['rod'][0], (x - 1, y - 1))


def spo(d, x0, y0, x1, y1, boj=0.0):
    n = 40; P = []
    for i in range(n + 1):
        t = i / n; p = (int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t + boj * t * t))
        if p not in P: P.append(p)
    for i, p in enumerate(P):
        if i < 4: d.px(R['tra'][1], p); d.px(R['tra'][4], (p[0], p[1] + 1))
        else: d.px('#46281c' if i % 3 else '#a0683a', p)
    d.px('#e8604c', P[-1]); return P[-1]


def sitt(t, hy=0, dx=0, min_='open', hand=(24, 28), tip=(33, 23), boj=0, vev=None, hat='red'):
    d = Duk(W, H, OY)
    hink(d, 3, 30)
    ben(d, 15, 33, 25, 31, 25.4, 38, b=.22)
    kropp(d, 13, 21 + (hy > 0) * .4, 12.5)
    ben(d, 13, 33, 20, 32.4, 19.6, 39)
    halsduk(d, 15, 21 + hy); huvud(d, 16, 16 + hy, min_, hat, dx, t)
    end = spo(d, hand[0] - 2, hand[1], tip[0], tip[1], boj)
    if vev is not None:
        d.form(d.ell(hand[0] + 2.5, hand[1] + 2.5, 1.7, 1.7), 'sten')
        a = vev * math.pi / 2; h2 = (hand[0] + 2 + round(2 * math.cos(a)), hand[1] + 3 + round(2 * math.sin(a)))
        arm(d, [(12, 25 + hy), (15, 30), (hand[0] - 3, hand[1] + .5)], hand)
        d.form(d.ell(h2[0], h2[1], 1.5, 1.4), 'rod', bias=.1)
    else: arm(d, [(12, 25 + hy), (16, 30), (hand[0] - 3, hand[1])], hand)
    return d.bild(), end


def sta(t, dy=0, dx=0, min_='happy', upp=True, hat='red', k=0):
    d = Duk(W, H, OY); hink(d, 0, 30)
    ben(d, 19, 32, 20, 33, 20.6, 38, b=.2)
    if upp:
        hl, hr = (4, 9 + 2 * dy), (33, 10 + 2 * dy)
        arm(d, [(11, 23 + dy), (7, 18 + dy), (hl[0] + 1, hl[1] + 2)], hl, .18)
    ben(d, 13, 32, 13, 33, 12.6, 39)
    kropp(d, 15.5, 20 + dy, 13 - dy)
    if not upp:         # isborren: vevhandtag, stång och spiral som snurrar
        X = 30; a = k * math.pi / 2; o = round(2.5 * math.cos(a))
        d.form(d.rekt(X - .5, 20 + dy, 2, 12), 'sten', platt=.3)
        for j in range(30, 39):
            q = (j + k) % 3; d.linje([(X - 2 + q, j), (X + 1 + q, j)], R['sten'][q + 1]); d.px(R['sten'][5], (X - 3 + q, j), (X + 2 + q, j))
        d.form(d.kap([(X - 3 + o, 25 + dy), (X + 3 + o, 25 + dy)], .9), 'rod'); d.form(d.kap([(X - 2, 19 + dy), (X + 3, 19 + dy)], 1.1), 'tra')
        for i in range(5):
            a2 = i * 1.3 + k * 1.7; r = 3 + (i * 2 + k) % 4; d.px('#fffcf4' if i % 2 else '#a8e4f0', (X + int(r * math.cos(a2)), 38 - int(abs(3.4 * math.sin(a2)))))
    halsduk(d, 17, 20 + dy); huvud(d, 18, 15 + dy, min_, hat, dx, t)
    if upp: arm(d, [(20, 25 + dy), (28, 22 + dy), (hr[0] - 1, hr[1] + 3)], hr)
    else:
        arm(d, [(15, 24 + dy), (21, 23 + dy), (26, 20 + dy)], (29, 19 + dy))
        arm(d, [(15, 25 + dy), (20, 28 + dy), (25 + o, 26 + dy)], (28 + o, 25 + dy))
    return d.bild()


ANIMS = {'idle': [0, 8, 3], 'jig': [8, 4, 6], 'reel': [12, 4, 10], 'cheer': [16, 4, 6], 'drill': [20, 4, 10]}


def rutor(hat):
    fr = []; tip = None
    for k in range(8):
        im, e = sitt(k, hy=[0, 0, 1, 1][k % 4], dx=[0, 1, 0, -1][k % 4], min_='blink' if k == 5 else 'open', hat=hat); tip = tip or e; fr.append(im)
    for k in range(4): u = [0, -3, -2, 0][k]; fr.append(sitt(k, dx=[0, -1, 0, 1][k], hand=(24, 28 + [0, -2, -1, 0][k]), tip=(33, 23 + u), hat=hat)[0])
    for k in range(4): fr.append(sitt(k, hy=[0, 0, 1, 1][k], min_='focus', hand=(23, 26), tip=(33, 20), boj=7 + k % 2, vev=k, hat=hat)[0])
    for k in range(4): fr.append(sta(k, dy=k % 2, dx=[0, 1, 0, -1][k], hat=hat))
    for k in range(4): fr.append(sta(k, dy=k % 2, dx=[1, 0, -1, 0][k], min_='focus', upp=False, hat=hat, k=k))
    return fr, tip


# ---------------------------------------------------------------- följeslagarna (4 rutor: svans, svans, blinkar, svans)
def ora(d, x, y, r, h=4, b=2.2, inre=True):
    d.form(d.poly([(x - b, y), (x, y - h), (x + b, y)]), r)
    if inre: d.px('#f4a0a8', (int(x), int(y - 1.2)))


def katt(k, r='katt', rav=False):
    d = Duk(22, 20); s = [0, 1, 0, -1][k]
    if rav: d.form(d.kap([(6, 16), (3, 13), (3 + s, 8)], [2.4, 3.1, 1.6]), r)
    else:
        d.form(d.kap([(6, 17), (2.5, 14), (3 + s, 8), (4.5 + s, 6)], [1.4, 1.3, 1.2, 1.1]), r); d.px('#fff4e2', (4 + s, 5), (4 + s, 6), (5 + s, 5))
    d.form(d.mjuk([(6, 11), (10, 8.6), (14, 10), (15, 14), (14.4, 18.4), (5, 18.4), (4.4, 14.6)]), r, rund=5)
    if not rav:
        for x in (6, 8, 10): d.linje([(x, 10 + (x == 6)), (x - 1, 13)], R[r][4])
    d.form(d.kap([(13.4, 13), (13.6, 17.6)], 1.5), r); d.form(d.kap([(11, 14), (10.6, 17.8)], 1.5), r)
    d.px('#fffcf4', (13, 18), (14, 18), (10, 18), (11, 18)); d.form(d.ell(7.4, 16.4, 2.8, 2.2), r, kontur=False)
    if rav: d.px('#c2c4cc', (5, 18), (6, 18))
    m = d.form(d.ell(13.8, 7.6, 4.6 if not rav else 4.2, 3.7), r)
    ora(d, 11, 5, r, 4.4); ora(d, 16.4, 5, r, 4.4); d.fyll(d.rekt(9.6, 5, 8, 1), R[r][1])
    d.px('#fffcf4', *[(x, y) for y in (9, 10) for x in (13, 14, 15, 16)], (17, 9))
    if rav: d.form(d.poly([(15, 7.4), (19.6, 8.4), (19.6, 10), (15, 11)]), r); d.px(EYE, (19, 8), (18, 8))
    else:
        d.px('#e8748a', (16, 8)); d.px(R[r][4], (12, 4), (14, 4), (10, 7), (10, 9)); d.px('#c2a49c', (15, 10))
    e = (12, 16) if not rav else (12, 15)
    if k == 2: d.px(R[r][4], (e[0], 7), (e[0] + 1, 7), (e[1] + 1, 7))
    else: d.px(EYE, (e[0], 7), (e[0], 6), (e[1] + 1, 7), (e[1] + 1, 6)); d.px('#a4d85c' if not rav else '#6cc4e4', (e[0] + 1, 7))
    return d.bild()


def hund(k):
    d = Duk(24, 24); s = [0, 1, 0, -1][k]
    d.form(d.kap([(5, 17), (2.8, 13), (4 + s, 9.4), (7 + s, 9.6)], [1.9, 2.0, 1.9, 1.4]), 'gra'); d.px('#fffcf4', (6 + s, 9), (7 + s, 9), (7 + s, 10))
    m = d.form(d.mjuk([(6, 14), (11, 9), (16, 10), (17, 16), (16, 22.4), (5, 22.4), (4, 18)]), 'gra', rund=6)
    d.form(d.mjuk([(13, 11), (17, 11), (17.4, 16), (15, 19), (12.6, 16)]), 'vit', kontur=False)
    d.form(d.kap([(15.6, 16), (15.8, 21.4)], 1.8), 'vit'); d.form(d.kap([(12.4, 17), (12.2, 21.4)], 1.8), 'vit'); d.form(d.ell(8, 19.8, 3.4, 2.7), 'gra', kontur=False); d.px('#fff4e2', (7, 22), (8, 22), (9, 22))
    d.form(d.mjuk([(11, 12), (18, 12), (18, 14), (11, 14)]), 'rod'); d.px('#ffe478', (16, 14), (16, 15))
    ora(d, 12, 5, 'gra', 4.6, 2.4); ora(d, 17.4, 5, 'gra', 4.6, 2.4)
    d.form(d.ell(14.6, 7.6, 5.2, 4.3), 'gra')
    d.form(d.mjuk([(14, 7), (18, 5.8), (22, 8.4), (21.4, 11), (16, 12), (13, 10)]), 'vit', kontur=False)
    d.kontur(d.mjuk([(17, 7), (21, 8), (21.4, 10.6), (17, 11.6)]) & (d.a[..., 3] > 0) & False, EYE)
    d.px(R['vit'][5], (22, 10), (21, 11), (20, 12), (19, 12), (18, 12), (22, 7), (21, 6)); d.px(EYE, (21, 7), (22, 8), (21, 8), (22, 9)); d.px('#e8604c', (18, 11), (19, 11), (19, 12)); d.px('#fffcf4', (13, 5), (18, 5))
    if k == 2: d.px('#343850', (13, 7), (14, 7), (18, 7))
    else: d.px(EYE, (14, 7), (18, 7)); d.px('#7cd0ec', (13, 7), (17, 7))
    return d.bild()


def sal(k):
    d = Duk(27, 17); u = [0, -1, 0, 0][k]
    d.form(d.mjuk([(0.6, 7 + u), (3.4, 7 + u), (6, 11), (4, 13), (1.4, 10 + u)]), 'har'); d.form(d.mjuk([(1, 12.5), (6, 12), (6, 14.6), (1.4, 15)]), 'har')
    d.form(d.mjuk([(4, 12.6), (9, 8.8), (15, 8), (20, 9.6), (21, 13), (18, 15.6), (8, 15.6)]), 'har', rund=5)
    d.form(d.ell(19.4, 7.6, 5.4, 4.8), 'har'); d.fyll(d.ell(18, 11.4, 3.4, 1.4), R['har'][1])
    d.form(d.mjuk([(14, 13), (17, 12.4), (15.4, 15.8), (11.6, 15.8)]), 'har', bias=.1)
    for p in ((9, 11), (12, 10), (8, 13), (11, 13), (15, 10), (16, 4), (18, 4)): d.px(R['har'][3], p)
    d.fyll(d.ell(22.4, 9, 2, 1.6), '#ffffff'); d.px(EYE, (22, 8), (23, 8)); d.px(R['har'][4], (22, 10), (21, 9), (24, 9), (20, 10))
    if k == 2: d.px(EYE, (18, 7), (19, 7), (23, 6), (24, 6))
    else: d.px(EYE, *[(x, y) for x in (18, 19) for y in (6, 7)], (23, 6), (23, 7), (24, 6)); d.px('#ffffff', (18, 6))
    d.px('#f8c0c0', (18, 9), (17, 9))
    return d.bild()


PETS = {'pet_cat': katt, 'pet_dog': hund, 'pet_seal': sal, 'pet_fox': lambda k: katt(k, 'har', True)}


# ---------------------------------------------------------------- porträtten 40×40
def anlete(d, uttr, y=17, brun='#6e3a2c', gl=False):
    """Ögon, bryn, kinder och mun. Mitten är x = 20."""
    d.fyll(d.ell(12.6, y + 4.6, 2.2, 1.5), '#f8a08c'); d.fyll(d.ell(27.4, y + 4.6, 2.2, 1.5), '#ee8c7c')
    for x in (15, 24):
        if uttr == 'happy': d.px(EYE, (x - 1, y + 1), (x, y), (x + 1, y), (x + 2, y + 1))
        else:
            up = -1 if uttr == 'think' else 0; dx = 1 if uttr == 'think' else 0; hh = 4 if uttr == 'wow' else 3
            for j in range(hh): d.px(EYE, (x + dx, y - 1 + j + up), (x + dx + 1, y - 1 + j + up))
            d.px('#ffffff', (x + dx, y - 1 + up))


def stjarnor(d, u):
    if u == 'wow':
        for x, y in ((4, 9), (35, 5), (36, 14)): d.px('#ffea84', (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)); d.px('#ffffff', (x, y))
    if u == 'think': d.px('#fff8ec', (33, 11), (35, 8), (35, 7), (34, 8)); d.fyll(d.ell(36, 3.6, 3, 2.2), '#fff8ec')


def inga(u):
    d = Duk(40, 40)
    d.form(d.mjuk([(3, 41), (3.4, 33), (9, 28), (20, 26), (31, 28), (36.6, 33), (37, 41)]), 'gul', rund=7)
    for x in (8, 14, 26, 32):
        for y in range(31, 40, 2): d.px(R['gul'][3], (x, y), (x + 1, y + 1)); d.px(R['gul'][0], (x + 1, y))
    d.form(d.ell(20, 5, 4.6, 3.8), 'har'); d.linje([(17, 5), (20, 3), (22, 5), (20, 6)], R['har'][3]); d.form(d.kap([(17, 8), (23, 8)], .9), 'rod')
    d.form(d.ell(20, 17, 12, 11), 'har', rund=7)
    d.form(d.mjuk([(10, 17), (13, 12), (20, 10.6), (27, 12), (30, 17), (29, 24), (24, 28), (16, 28), (11, 24)]), 'hud', kontur=False, platt=.35, bias=-.12, rund=6)
    hm = d.mjuk([(8.6, 18), (9, 11), (16, 7), (24, 7), (31, 11), (31.4, 18), (28, 13.6), (22, 11), (18, 12), (12, 14)]); d.form(hm, 'har', kontur=False, rund=4)
    for p in ([(12, 11), (17, 8)], [(24, 9), (28, 12)], [(18, 11), (22, 8)]): d.linje(p, R['har'][3], hm)
    anlete(d, u, 18)
    br = {'happy': (13, 13), 'neutral': (14, 14), 'think': (14, 12), 'wow': (12, 12)}[u]
    d.linje([(14, br[0]), (17, br[0])], R['har'][3]); d.linje([(24, br[1]), (27, br[1])], R['har'][3])
    for cx in (15.5, 24.5):                                                     # runda glasögon, ihåliga
        o = d.ell(cx + .5 - .5, 18.5, 4.2, 4); i = d.ell(cx, 18.5, 3.2, 3); d.fyll(o & ~i, '#a0683a'); d.fyll(o & ~i & d.rekt(0, 19, 40, 9), '#78482a'); d.px('#ffffff', (int(cx) - 2, 17), (int(cx) - 1, 16))
    d.px('#a0683a', (19, 18), (20, 18)); d.px(R['hud'][3], (20, 21), (21, 21), (19, 22), (20, 22)); d.px(R['hud'][0], (19, 21))
    if u == 'happy': d.form(d.mjuk([(16.6, 23.6), (23.4, 23.6), (22, 26), (18, 26)]), ['#8c2636'] * 5 + ['#6e3a2c']); d.linje([(18, 24), (21, 24)], '#fff8ec'); d.px('#f0705a', (19, 25), (20, 25))
    if u == 'neutral': d.px('#8a4a3c', (17, 24), (18, 25), (19, 25), (20, 25), (21, 25), (22, 24))
    if u == 'think': d.px('#8a4a3c', (18, 25), (19, 25), (20, 25), (21, 24), (22, 24))
    if u == 'wow': d.form(d.ell(20, 25, 1.7, 1.7), ['#8c2636'] * 5 + ['#6e3a2c'])
    s = d.form(d.mjuk([(8, 29), (13, 27), (20, 29.6), (27, 27), (32, 29), (28, 34), (21, 38.4), (19, 38.4), (12, 34)]), 'rod', rund=5)
    for i, j in ((13, 31), (17, 32), (21, 33), (25, 31), (15, 34), (20, 36), (23, 35), (28, 30)): d.px('#ffd8c4', (i, j)); d.px(R['rod'][4], (i + 1, j + 1))
    d.form(d.ell(20, 31, 2.4, 1.9), 'rod'); stjarnor(d, u)
    return d.bild()


def sigge(u):
    d = Duk(40, 40); r = 'gul'
    d.form(d.mjuk([(1.6, 41), (2.4, 33), (9, 28), (20, 27), (31, 28), (37.6, 33), (38.4, 41)]), r, rund=7)
    d.linje([(8, 33), (7, 39)], R[r][3]); d.linje([(32, 33), (33, 39)], R[r][4])
    d.form(d.mjuk([(9, 18), (31, 18), (30.6, 25), (26, 30), (14, 30), (9.6, 25)]), 'hud', platt=.35, bias=-.05, rund=6)
    d.form(d.poly([(8, 27), (13, 29), (18, 36), (12, 35)]), r); d.form(d.poly([(32, 27), (27, 29), (22, 36), (28, 35)]), r)
    sk = d.form(d.mjuk([(8.8, 18), (11.4, 19), (13, 24), (20, 23.6), (27, 24), (28.6, 19), (31.2, 18), (31, 27), (27, 33), (20, 37), (13, 33), (9, 27)]), 'har', rund=6)
    for p in ([(12, 26), (14, 31)], [(16, 29), (17, 34)], [(20, 30), (20, 35)], [(24, 29), (23, 34)], [(28, 26), (26, 31)]): d.linje(p, R['har'][3], sk)
    anlete(d, u, 18)
    by = {'happy': 15, 'neutral': 16, 'think': 15, 'wow': 14}[u]
    for x in (13, 23): d.form(d.kap([(x + 1, by + .6), (x + 4.4, by + .6)], .9), 'har', kontur=False); d.linje([(x, by + 1), (x + 4, by + 1)], R['har'][3])
    if u in ('happy', 'wow'): d.form(d.mjuk([(17, 26.4), (23, 26.4), (22, 29.6), (18, 29.6)]) if u == 'happy' else d.ell(20, 28.5, 1.8, 2), ['#8c2636'] * 5 + ['#5e2a30']); d.px('#f0705a', (19, 28), (20, 28))
    else: d.linje([(18, 28), (22, 28 - (u == 'think'))], '#6e4a4c')
    d.form(d.mjuk([(12.4, 26.6), (15, 23.4), (20, 23.4), (25, 23.4), (27.6, 26.6), (23, 26.8), (20, 25.4), (17, 26.8)]), 'har', kant=R['har'][3])
    d.form(d.ell(20, 22, 2.6, 2.1), ['#ffd0b4', '#ffb096', '#f08c78', '#d86c60', '#b8504c', '#7e3a34'])
    k = d.form(d.mjuk([(9.6, 13), (11, 5.6), (17, 1.6), (23, 1.6), (29, 5.6), (30.4, 13)]), r, rund=8)
    d.linje([(20, 2), (20, 12)], R[r][3], k); d.linje([(14, 4), (12, 12)], R[r][3], k); d.linje([(26, 4), (28, 12)], R[r][4], k)
    d.form(d.mjuk([(3, 15), (9, 11.4), (20, 10.6), (31, 11.4), (37, 15), (37.4, 18), (31, 15.6), (20, 14.6), (9, 15.6), (2.6, 18)]), r, rund=3)
    if u == 'think': d.form(d.ell(28, 31, 3, 2.5), 'hud'); d.form(d.kap([(27, 30), (25, 27.6)], 1.1), 'hud')
    stjarnor(d, u)
    return d.bild()


def torvald():
    d = Duk(40, 40); d.form(d.rekt(1, 1, 38, 38), 'tra', platt=.5, rund=3)
    for q in range(4, 36, 5): d.px(R['tra'][3], (q, 2), (q + 1, 2), (q, 37), (2, q), (37, q), (37, q + 1))
    for x, y in ((3, 3), (36, 3), (3, 36), (36, 36)): d.px('#ffe478', (x, y)); d.px('#ae7022', (x + 1, y), (x, y + 1))
    inn = d.rekt(5, 5, 30, 30); d.kontur(inn, '#46281c'); d.fyll(inn, '#e6c48c'); d.fyll(d.ell(20, 17, 14, 13), '#f2d8a4', inn); d.fyll(d.ell(18, 15, 9, 9), '#fae8c0', inn)
    e = Duk(40, 40)
    e.form(e.mjuk([(6, 41), (7, 31), (13, 27), (27, 27), (33, 31), (34, 41)]), 'brun', rund=6)
    e.form(e.mjuk([(12, 14), (28, 14), (27.6, 22), (20, 27), (12.4, 22)]), 'hud', platt=.3, bias=.05)
    e.fyll(e.ell(14.5, 20, 1.6, 1), '#ee9c84'); e.fyll(e.ell(25.5, 20, 1.6, 1), '#e08c78'); e.px(EYE, (16, 17), (17, 17), (23, 17), (24, 17), (15, 18), (25, 18))
    s = e.form(e.mjuk([(11.6, 17), (13.4, 20.4), (20, 21), (26.6, 20.4), (28.4, 17), (27.6, 25), (23, 31), (20, 33), (17, 31), (12.4, 25)]), 'vit', rund=5)
    for p in ([(15, 24), (17, 28)], [(20, 26), (20, 31)], [(25, 24), (23, 28)]): e.linje(p, R['vit'][3], s)
    e.linje([(15, 15), (17, 15)], '#fffcf4'); e.linje([(23, 15), (25, 15)], '#fffcf4'); e.form(e.ell(20, 19.6, 1.8, 1.6), 'hud', bias=.1); e.linje([(18, 24), (22, 24)], '#8a5a4c')
    kulle(e, 20, 13, 'rod', 6.4, 8.4); band(e, 20, 13, 'vit', 9)
    e.linje([(23, 25), (27, 26)], '#46281c'); e.form(e.rekt(27, 23.4, 3, 3.6), 'brun'); e.px('#ffb25c', (28, 23), (29, 23)); e.px('#fffaec', (29, 20), (30, 19), (29, 17), (30, 15), (31, 14))
    a = e.a.copy(); a[~inn] = 0; d.lagg(Image.fromarray(a, 'RGBA'))
    # gammalt foto: sepiaton
    v = d.a[inn][:, :3].astype(float); g = v @ np.array([.3, .55, .15]); sep = np.stack([g * .36 + 170, g * .46 + 110, g * .5 + 55], 1); d.a[inn, :3] = np.clip(v * .72 + sep * .28, 0, 255)
    d.linje([(6, 5), (34, 5)], '#a87c4c')
    return d.bild()


import numpy as np  # noqa


def build(put, anchor):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(7) as ex: alla = dict(zip(HATS, ex.map(rutor, list(HATS))))     # en process per mössa
    fr, tip = alla['red']; put('angler', 'chars/angler.png', fr, fps=3, anims=ANIMS); prov = []
    sel = [0, 5, 9, 12, 13, 16, 17, 20, 21]
    prov += [fr[k] for k in sel]
    for h_ in HATS:
        if h_ == 'red': continue
        v, _ = alla[h_]; put('angler_hat_' + h_, 'chars/angler_hat_%s.png' % h_, v, fps=3, anims=ANIMS); prov += [v[k] for k in sel]
    anchor('angler', tip=[tip[0], tip[1] + OY], feet=list(FEET), pet=list(PET))
    strip_preview('b_angler_hats', prov, scale=4, bg=('#e8f1f7', '#c3d6e6'), perrow=len(sel))
    pv = []
    for n, f in PETS.items():
        q = [f(k) for k in range(4)]; put(n, 'chars/%s.png' % n, q, fps=3)
        for k in (0, 1, 2):
            sc = new(62, 46); blit(sc, fr[k], 24, 1); blit(sc, q[k], 24 + PET[0] - q[k].width // 2, 1 + PET[1] - q[k].height); pv.append(sc)
    preview('b_pets', pv, scale=5, cols=3, bg='#e8f1f7')
    ps = []
    for n, f in (('inga', inga), ('sigge', sigge)):
        for e in ('happy', 'neutral', 'think', 'wow'): im = f(e); put('%s_%s' % (n, e), 'chars/%s_%s.png' % (n, e), im); ps.append(im)
        if n == 'inga': tv = torvald(); put('torvald', 'chars/torvald.png', tv); ps.append(tv)
    preview('b_portraits', ps, scale=6, cols=5, bg='#4a6fa5')
