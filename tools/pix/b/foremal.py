# -*- coding: utf-8 -*-
"""Beten, borrar, rullar, pimpeln och effekterna – omritade dec 2026 med formverktyget."""
import math, random, sys, os
from lib import *
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'c'))
from form import Duk, R
import ikoner as K

INK = '#2a1c1e'
KROK = [(8, 11), (8, 13.6), (9.6, 14.4), (11.4, 13.4), (11.4, 12)]


def krok(d, dx=0, dy=0): d.form(d.kap([(x + dx, y + dy) for x, y in KROK], .5), 'gra')


def b_mask(d): K.mask(d)


def b_raka(d):
    d.linje([(11, 5), (14, 2), (15, 4)], '#cc5c2c'); d.linje([(10, 4), (12, 1)], '#cc5c2c')
    d.form(d.poly([(4, 12), (1.6, 14.6), (6.6, 14.4)]), 'orange'); m = d.form(d.kap([(10.6, 6.4), (7, 4.6), (4, 7), (4, 11)], [2.9, 2.8, 2.3, 1.6]), 'orange')
    for a, b in (((8, 1), (7, 7)), ((5, 2), (6, 7)), ((1, 6), (6, 8)), ((1, 9), (6, 10))): d.linje([a, b], R['orange'][3], m)
    for x, y in ((7, 8), (9, 9), (11, 9)): d.linje([(x, y), (x - 1, y + 2)], '#cc5c2c')
    d.px(INK, (11, 5), (12, 5)); d.px('#ffffff', (11, 5))


def b_blank(d):
    d.form(d.ell(8, 2, 1.3, 1.2), 'sten'); m = d.form(d.mjuk([(8, 2.8), (11.4, 6.6), (8, 12), (4.6, 6.6)]), 'sten', rund=3); d.fyll(d.poly([(9.6, 3), (12, 7), (8, 12.6), (8, 9)]), '#d84a40', m); d.px('#ff9a84', (9, 5), (9, 6)); d.px('#ffffff', (6, 5), (6, 6)); d.px(INK, (8, 5)); krok(d, 0, 1)


def b_jigg(d):
    krok(d); d.form(d.mjuk([(11, 7), (15, 4), (13.6, 7.4), (15, 10.4)]), 'gron'); m = d.form(d.mjuk([(1.6, 7.6), (5, 4.4), (10, 5), (12.6, 7.4), (9, 10), (4, 10.2)]), 'gron'); d.fyll(d.mjuk([(1.4, 9), (12, 8.4), (9, 11), (4, 11)]), '#fff6b8', m); d.px(INK, (4, 7)); d.px('#ffffff', (4, 6)); d.px(R['gron'][4], (7, 6), (9, 7), (10, 6)); d.px('#ffffff', (6, 5))


def b_fluga(d):
    krok(d, -1, 0); d.form(d.mjuk([(8, 7), (5, 1.6), (9, 2.4)]), 'lila'); d.form(d.mjuk([(9, 7), (14.4, 2.4), (13, 6.4)]), 'lila', bias=.1)
    for q in ((13, 10), (14, 9), (14, 11)): d.linje([(11, 9), q], '#7a4eaa')
    m = d.form(d.kap([(3.6, 9), (11, 8.6)], [2.2, 1.6]), 'gron')
    for x in (6, 8, 10): d.linje([(x, 6), (x, 12)], '#f6c848', m)
    d.px('#d84a40', (2, 8), (3, 8)); d.px('#ffffff', (2, 8))


def b_sill(d):
    krok(d, 0, .6); m = d.form(d.mjuk([(1.6, 8), (5, 4), (11, 3.6), (13.8, 6), (13.4, 10.6), (6, 11.6)]), 'is', rund=4); d.fyll(d.mjuk([(3, 4), (12, 2), (14, 6), (4, 7)]), R['bla'][2], m); d.px('#7cb4e0', (6, 5), (8, 4), (9, 4)); d.form(d.ell(12.6, 7.4, 2, 3.6), 'rosa'); d.fyll(d.ell(12.8, 7.4, 1, 2.2), '#fff0ec'); d.px('#d0648a', (12, 7), (13, 7)); d.px('#ffffff', (5, 8), (7, 8), (9, 8), (6, 9))


GULIS = ['#ffffff', '#eefcf8', '#b8ecf4', '#6cc4e4', '#2f7cb8', '#1e4672']
DRILLS = {'drill_hand': ('tra', 'sten', None), 'drill_iron': ('brun', 'gra', None), 'drill_steel': ('rod', ['#ffffff', '#f2f0ea', '#d4d8e0', '#aeb4c4', '#8088a0', '#383a48'], '#fff4e2'),
          'drill_polar': ('is', 'guld', '#ffe478'), 'drill_ice': ('natt', GULIS, '#f6c848')}


def drill(n):
    d = Duk(16, 16); K.borr(d, *DRILLS[n][:2], prick=DRILLS[n][2])
    if n in ('drill_polar', 'drill_ice'): K.glimt(d, (13, 4))
    return d.bild()


def reel(n):
    d = Duk(16, 16); K.rulle(d, {'reel_1': 'tra', 'reel_2': 'sten', 'reel_3': 'guld'}[n], {'reel_1': 'papper', 'reel_2': 'is', 'reel_3': 'bla'}[n], {'reel_1': 'rod', 'reel_2': 'brun', 'reel_3': 'vit'}[n]); return d.bild()


def lure():
    o = []
    for k in range(2):
        d = Duk(5, 9); d.px('#aeaeb0', (2, 0)); d.px('#ff9a84', (1, 1)); d.px('#e8604c', (2, 1), (1, 2), (2, 2)); d.px('#ae3038', (3, 1), (3, 2)); d.px('#fff4e2', (1, 3), (2, 3)); d.px('#c2c4cc', (3, 3))
        d.px('#8088a0', (2, 4), (2, 5), (2, 6), (1, 7), (0, 6), (0, 5)); d.px('#ffbccc', (3, 4), (3, 5)); d.px('#f490ac', (3, 6), (4 - k, 7)); d.px('#d0648a', (3 if k else 4, 8)); o.append(d.bild())
    return o


def splash():
    rng = random.Random(5); P = [(rng.uniform(.6, 3.4) * (-1) ** i, rng.uniform(7.5, 13.5), i % 3) for i in range(24)]; o = []
    for k in range(6):
        d = Duk(24, 16); t = .4 + k * .52
        h, b = [6, 9, 8, 6, 3, 1][k], [4, 6, 8, 9.6, 10.6, 11.4][k]
        if k < 5:
            for s in (-1, 1):                                   # kronans två vingar kröker sig utåt
                m = d.mjuk([(12 + s * (b - 3.4), 16), (12 + s * (b - 1.6), 15.6 - h * .6), (12 + s * (b + .9), 15.6 - h), (12 + s * (b + .4), 15.6 - h * .4), (12 + s * b * .95, 16)]); d.fyll(m, '#a8e4f0' if s < 0 else '#6cc4e4')
                d.px('#ffffff', *[(x, y) for y in range(16) for x in range(24) if m[y, x] and (y == 0 or not m[y - 1, x])])
            d.fyll(d.ell(12, 16, b - 1, 2.2), '#6cc4e4'); d.fyll(d.ell(12, 16, b - 2.4, 1.3), '#e4f8f4')
        if k < 3: m = d.kap([(12, 15), (12, [9, 4, 7][k])], [2, 1]); d.fyll(m, '#a8e4f0'); d.fyll(m & d.rekt(0, 0, 12, 16), '#ffffff')
        for vx, vy, c in P:
            x, y = 12 + vx * t * 1.1, 15 - (vy * t - 3.7 * t * t)
            if 0 <= y < 15 and 0 < x < 23: d.px('#ffffff' if c else '#a8e4f0', (int(x), int(y))); (c == 1 and k < 4) and d.px('#6cc4e4', (int(x), int(y) + 1))
        if k == 5: d.px('#ffffff', *[(x, 15) for x in (2, 3, 4, 7, 8, 14, 15, 19, 20, 21)]); d.px('#a8e4f0', *[(x, 14) for x in (5, 6, 12, 17)])
        o.append(d.bild())
    return o


def bubble():
    o = []
    for k in range(4):
        d = Duk(6, 6); a = [0, .25, 0, -.25][k]; m = d.ell(3, 3, 2.75 + a, 2.75 - a); i = d.ell(3, 3, 1.45, 1.45); d.fyll(m & ~i, '#6cc4e4'); d.fyll((m & ~i) & d.poly([(0, 0), (6, 0), (0, 6)]), '#d8f6f8'); d.px('#ffffff', (2, 1), (1, 2)); d.px('#a8e4f0', (4, 4)); o.append(d.bild())
    return o


def sparkle():
    o = []
    for k in range(4):
        d = Duk(9, 9); L = [1, 3, 4, 2][k]
        if k in (1, 2): d.px('#f6d050', (3, 3), (5, 3), (3, 5), (5, 5))
        for i in range(L, 0, -1): d.px('#fff0a0' if i < max(2, L - 1) else '#f6c848', (4 + i, 4), (4 - i, 4), (4, 4 + i), (4, 4 - i))
        d.px('#ffffff', (4, 4)); k in (1, 2) and d.px('#ffffff', (3, 4), (5, 4), (4, 3), (4, 5)); o.append(d.bild())
    return o


def star():
    o = []
    for sx in (1, .68, .28, .68):
        d = Duk(12, 12); d.form(d.poly([(6 + (x - 6) * sx, y) for x, y in K.stj(6, 6.4, 5.4, 2.7)]) if sx > .5 else d.rekt(5, 1, 2, 9), 'guld', rund=2.4)
        if sx == 1: d.px('#ffffff', (5, 4))
        o.append(d.bild())
    return o


def coin():
    o = []
    for b in (3, 2, 1, 2):
        d = Duk(8, 8); d.form(d.ell(4, 4, b, 3) if b > 1 else d.rekt(3, 1, 2, 6), 'guld', rund=2)
        if b == 3: d.px(R['guld'][3], (4, 3), (4, 4), (3, 4)); d.px('#ffffff', (2, 2))
        o.append(d.bild())
    return o


def ripple():
    o = []
    for k in range(4):
        d = Duk(20, 6); a, b = [(3, 1.2), (5.4, 1.8), (7.6, 2.3), (9.4, 2.8)][k]; m = d.ell(10, 3, a, b) & ~d.ell(10, 3, a - 1.3, b - .9)
        for y in range(6):
            for x in range(20):
                if m[y, x] and not (k == 3 and x % 3 == 0): d.px('#ffffff' if y < 3 and k < 3 else '#a8e4f0' if x < 12 else '#6cc4e4', (x, y))
        o.append(d.bild())
    return o


def snap():
    o = []
    for k in range(4):
        d = Duk(16, 16)
        if k == 0:
            d.linje([(8, 1), (8, 14)], '#eef0ea'); d.fyll(d.poly(K.stj(8.5, 8, 4.4, 1.5, 4)), '#fff0a0'); d.fyll(d.poly(K.stj(8.5, 8, 2.6, 1.2, 4)), '#ffffff')
        else:
            for s in (-1, 1):                      # lindelarna krullar sig iväg
                P = [(8 + s * (k * 1.6 * math.sin(q * 1.1 + k * .6)), 8 + s * (1 + k + q)) for q in range(0, 7)]; d.linje(P, '#ffffff' if k < 3 else '#a4bed4')
            if k < 3:
                for a in range(8): r0, r1 = (2, 4) if k == 1 else (5, 7); c, q = math.cos(a * math.pi / 4 + .4), math.sin(a * math.pi / 4 + .4); d.linje([(8 + r0 * c, 8 + r0 * q), (8 + r1 * c, 8 + r1 * q)], '#fff0a0' if a % 2 else '#f6c848')
        o.append(d.bild())
    return o


def build_items(put):
    ims = []
    for n, f in (('mask', b_mask), ('raka', b_raka), ('blank', b_blank), ('jigg', b_jigg), ('fluga', b_fluga), ('sill', b_sill)):
        d = Duk(16, 16); f(d); ims.append(put('bait_' + n, 'items/bait_%s.png' % n, d.bild()))
    for n in DRILLS: ims.append(put(n, 'items/%s.png' % n, drill(n)))
    for n in ('reel_1', 'reel_2', 'reel_3'): ims.append(put(n, 'items/%s.png' % n, reel(n)))
    preview('b_items', ims, scale=8, cols=7, bg='#c3d6e6'); put('lure', 'items/lure.png', lure(), fps=4)


def build_fx(put):
    y = 0; ark = Image.new('RGBA', (150, 90), h('#2e78ab'))
    for n, f, fps in (('splash', splash, 14), ('bubble', bubble, 6), ('sparkle', sparkle, 10), ('star', star, 10), ('coin', coin, 10), ('ripple', ripple, 8), ('snap', snap, 12)):
        fr = f(); s = put('fx_' + n, 'fx/fx_%s.png' % n, fr, fps=fps); ark.alpha_composite(s, (0, y)); y += s.height + 1
    ark.resize((900, 540), Image.NEAREST).save(os.path.join(PREV, 'b_fx.png'))
