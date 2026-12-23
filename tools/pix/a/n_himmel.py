# -*- coding: utf-8 -*-
"""Himlen (dag, kväll, natt), stjärnorna, norrskenet, fjällen, skogen och snön – omritade 2026-12-23."""
from n_bas import *

DAG = ['#4a86bc', '#5795c8', '#67a5d2', '#7ab5da', '#8fc4e1', '#a6d2e6', '#bfdfe9', '#d6e8ea', '#eaeee4', '#f8eed8']
KVALL = ['#2b2858', '#3b3168', '#513d7c', '#6e4a8c', '#905a96', '#b46e98', '#d58692', '#eda288', '#f9c088', '#ffdf9e']
NATT = ['#0e0f28', '#121533', '#171b3e', '#1c224a', '#222b56', '#293563', '#324170', '#3d4f7e', '#4a5f8c']
HH = 200
B_FJARRAN = {'d': '#4a7484', 'm': '#54808e', 'l': '#64929c', 'h': '#7aa6aa'}


def snobuske(s, x, y, w):
    for i in range(w):
        z = int(3.4 * math.sin(math.pi * (i + .5) / w)) + 1
        for q in range(z): px(s, x + i, y - q, '#fffaf0' if q == z - 1 or i < w * .4 else '#cddde8')


def himmel(ramp, seed):
    im = new(W, HH); f = [vag(seed + i, 3, 1.5) for i in range(len(ramp))]
    for x in range(W):
        for y in range(HH):
            k = (y / HH) ** 1.08 * len(ramp); i = int(k)
            if i + 1 < len(ramp) and k - i > .9 - f[i](x) * .045: i += 1          # bandens kant går i mjuka vågor
            px(im, x, y, ramp[min(i, len(ramp) - 1)])
    return im


def strimma(im, x, y, w, c, c2=None):
    for i in range(w):
        t = i / w; hl_ = 1 + (t > .15) * (t < .8)
        for q in range(hl_): pxw(im, x + i, y - q + (1 if t > .55 else 0), c if q else (c2 or c))


def skiva(im, cx, cy, r, ton, ringar):
    for rr, c, a in ringar:
        for y in range(int(cy - rr), int(cy + rr) + 1):
            for x in range(int(cx - rr), int(cx + rr) + 1):
                if (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= rr * rr: pxw(im, x, y, mix(getw(im, x, y), c, a))
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            d = ((x + .5 - cx) ** 2 + (y + .5 - cy) ** 2) ** .5
            if d <= r: pxw(im, x, y, ton[0] if (x - cx) + (y - cy) < r * .35 else ton[1])


def build(reg):
    d = himmel(DAG, 3)
    skiva(d, 138, 148, 8, ('#fffbe6', '#fff0b8'), ((26, '#fff4d0', .22), (17, '#fff4d0', .35), (11, '#fff4d0', .5)))
    T = ('#fffaf0', '#f1f1ec', '#d5e2ea', '#b7cfe0')
    for a in ((34, 66, 58, 11, 1), (196, 52, 74, 13, 2), (110, 92, 40, 7, 3), (244, 110, 46, 8, 4), (60, 124, 52, 7, 5), (176, 128, 36, 5, 6)): moln(d, a[0], a[1], a[2], a[3], T, a[4])
    for x, y, w in ((90, 40, 44), (6, 100, 30), (150, 74, 38), (214, 86, 30)): strimma(d, x, y, w, '#d5e2ea', '#c0d8e6')
    reg.add('sky_day', d, 'bg')
    e = himmel(KVALL, 8)
    skiva(e, 138, 162, 11, ('#fff6cc', '#ffe08a'), ((34, '#ffd890', .22), (22, '#ffdc98', .35), (15, '#ffe6a8', .5)))
    T = ('#ffd9a8', '#f0a48c', '#b06a92', '#7c4e88')
    for a in ((40, 78, 62, 11, 11), (206, 62, 76, 12, 12), (112, 104, 46, 7, 13), (246, 122, 50, 7, 14), (70, 134, 58, 6, 15)): moln(e, a[0], a[1], a[2], a[3], T, a[4])
    for x, y, w in ((96, 58, 50), (4, 112, 36), (150, 90, 44), (168, 140, 40)): strimma(e, x, y, w, '#e58e90', '#a4648f')
    reg.add('sky_eve', e, 'bg')
    n = himmel(NATT, 5); r = random.Random(4)
    for i in range(900):                                                           # vintergatan: ett snett band av svaga stjärnor
        x = r.random() * W; y = 20 + x * .32 + r.gauss(0, 11)
        if 0 <= y < 150: pxw(n, x, y, mix(getw(n, x, y), '#8a90c8', r.choice((.12, .18, .3))))
    skiva(n, 206, 66, 9, ('#fff8e0', '#e8e4d8'), ((22, '#a8b4e0', .1), (15, '#b8c4ec', .18)))
    for dx, dy, q in ((-3, -2, 2), (2, 2, 2.4), (3, -4, 1.4), (-2, 4, 1.4)): ell(n, 206 + dx, 66 + dy, q, q * .8, '#cfcabc')
    for x, y, w in ((20, 120, 46), (120, 138, 60), (196, 112, 40)): strimma(n, x, y, w, '#3a4a78', '#31406c')
    reg.add('sky_night', n, 'bg')

    # stjärnorna: 132 brett, två rutor som blinkar
    fr = []
    for k in range(2):
        s = new(132, 64); r = random.Random(12)
        for i in range(34):
            x, y, b = r.randrange(132), r.randrange(60), r.random(); on = (i + k) % 3
            c = ('#fff8ec', '#c8d4f4', '#ffe9b0', '#8f9cd0')[i % 4]
            if b > .84:
                pxw(s, x, y, '#fff8ec')
                if on:
                    for a, q in ((1, 0), (-1, 0), (0, 1), (0, -1)): pxw(s, x + a, y + q, '#8f9cd0')
            elif on or b > .5: pxw(s, x, y, c if on else '#6a76ac')
        fr.append(s)
    reg.add('stars', strip(fr), 'bg', 2, 1)

    # norrskenet: hängande draperier med strålar. Halvgenomskinligt i fem fasta steg, ingen gradient
    fr = []
    AW, AH = 264, 96
    for k in range(6):
        a = new(AW, AH); p = k / 6 * TAU
        for ton, y0, amp, f1, f2, hh, fas in ((('#c98cf0', '#8d5ad0', '#5b3aa8'), 30, 9, 2, 5, 34, 1.7), (('#e6ffc0', '#8df08c', '#3fcf9a', '#2a9a9c', '#5a5ac0'), 58, 12, 1, 4, 52, 0.)):
            for x in range(AW):
                q = x / AW * TAU
                bot = y0 + amp * math.sin(q * f1 + p + fas) + amp * .45 * math.sin(q * f2 - p + fas * 2)
                st = .5 + .5 * math.sin(q * 23 + 2 * math.sin(p) + fas) * .6 + .2 * math.sin(q * 61 + p); st = max(.12, min(1, st))
                ljus = .55 + .45 * math.sin(q * 3 + p * 1 + fas)
                L_ = hh * (.45 + .55 * st) * (.6 + .4 * ljus)
                for y in range(max(0, int(bot - L_)), int(bot) + 1):
                    t = min(1., max(0., (bot - y) / L_))
                    al = (1 - t) ** 1.15 * (.35 + .65 * st) * (.45 + .55 * ljus)
                    al = int(al * 5 + .35) / 5
                    if al <= 0: continue
                    c = ton[min(len(ton) - 1, int(t * len(ton) * 1.05))]
                    o = a.getpixel((x, y)); na = min(225, int(al * 225))
                    if na > o[3]: px(a, x, y, A(c, na))
        fr.append(a)
    reg.add('aurora', strip(fr), 'bg', 6, 5, semi=True)

    # fjällen bakom skogen
    hl_ = new(W, 64)
    fjall(hl_, 63, [(18, 34, .62), (62, 47, .8), (104, 36, .7), (150, 55, .85), (196, 40, .7), (236, 50, .78)], ('#eef2f0', '#b3cbe0', '#a9bdd4', '#8aa4c4'), .62, 5, '#c6d8e4')
    fjall(hl_, 63, [(0, 22, .4), (40, 26, .5), (88, 20, .4), (126, 27, .5), (174, 24, .45), (216, 29, .5)], ('#dfe9ee', '#9db8d2', '#8aa6c4', '#6d8cb0'), .5, 15, '#a9c2d6')
    for x in range(0, W): 
        z = 7 + 3 * vag(4, 4, 1)(x) + (x * 7 % 5) * .7                               # den bortersta skogsranden
        for y in range(int(63 - z), 64): px(hl_, x, y, '#6f92a8' if y < 63 - z + 2 else '#5d8098')
    reg.add('hills', hl_, 'bg'); reg.add('hills_night', natt(hl_, (.36, .42, .66)), 'bg')

    # skogen på stranden: tre led granar, gärdsgård, stig och snödrivor
    s = new(W, 58); r = random.Random(21)
    B = B_FJARRAN
    for i in range(46): gran(s, int(i * W / 46 + r.randint(-2, 2)), 44 + r.randint(-1, 1), r.randint(13, 22), i, B, ('#dbe8ec', '#c3d8e2', '#a4c0d4'), .8, kontur=False)
    for i in range(30):
        x = int(i * W / 30 + r.randint(-3, 3)); gran(s, x, 47 + r.randint(-1, 2), r.randint(17, 29), i + 60, {'d': '#23483c', 'm': '#2f5c44', 'l': '#40744c', 'h': '#588c56'}, ('#f2f3ee', '#d3e1e8', '#aac4d8'), .9)
    drivor(s, 46, 31, 1.6, ('#fffaf0', '#eff1ec', '#d6e3ea', '#c0d3e2'), 14)
    for i, (x, hh) in enumerate(((96, 30), (108, 22), (118, 35), (131, 19), (171, 21), (183, 32), (196, 25), (90, 17), (252, 30), (4, 28), (18, 34))): gran(s, x, 52 + (i % 3), hh, i + 200)
    for x in range(134, 170, 9):                                                      # gärdsgården
        for q in range(9): px(s, x, 53 - q, 'b3' if q < 8 else 'n1'); px(s, x + 1, 53 - q, 'b5' if q < 8 else 'n1')
        if x < 160:
            for q in range(9): 
                for y0 in (47, 50): px(s, x + 1 + q, y0 + q // 5, 'b3'); px(s, x + 1 + q, y0 + 1 + q // 5, 'b5')
                px(s, x + 1 + q, 46 + q // 5, 'n1')
    drivor(s, 53.5, 37, 1.1, ('#fffdf6', '#f6f5ee', '#e2ebee', '#cfdee8'), 9)
    for x, w in ((60, 9), (150, 12), (208, 10)):                                       # snöbuskar
        snobuske(s, x, 54, w)
    reg.add('shore', s, 'bg'); reg.add('shore_night', natt(s), 'bg')

    reg.add('snow', strip([_s(k) for k in range(3)]), 'bg', 3)
    fr = []                                                                          # röken: puffar som växer och driver åt höger
    for k in range(6):
        im = new(12, 28)
        for i in range(4):
            t = ((i + k / 6) / 4) % 1; r_ = 1.4 + t * 2.6; x = 5 + math.sin(t * 5 + i) * 1.4 + t * 1.2; y = 26 - t * 24
            if t > .86: r_ *= .7
            ell(im, x + .4, y + .4, r_, r_, '#b9c6d2'); ell(im, x, y, r_ * .86, r_ * .86, '#dde5e8'); ell(im, x - r_ * .25, y - r_ * .3, r_ * .5, r_ * .5, '#fffaf0')
        fr.append(im)
    reg.add('smoke', strip(fr), 'bg', 6, 6)


def _s(k):
    im = new(4, 4)
    grid(im, 0, 0, (['.a..', 'aba.', '.a..'], ['aa', 'ab'], ['a'])[k], {'a': '#fffaf0' if k else '#dfeaf2', 'b': '#fffaf0' if k == 0 else '#cfdfec'})
    return im
