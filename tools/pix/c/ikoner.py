# -*- coding: utf-8 -*-
"""Ikonerna 16×16, stjärnorna 24×24 och de små 8×8 – omritade dec 2026 med formverktyget (../form.py)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import save, check_alpha, sheet
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from form import Duk, R, mix

INK = '#2a1c1e'
I = {}


def ikon(*namn, w=16, **kw):
    def dek(f):
        for n in namn: I[n] = (f, w, n)
        return f
    return dek


def stj(cx, cy, ro, ri, n=5, rot=-90):
    return [(cx + (ro if i % 2 == 0 else ri) * math.cos(math.radians(rot + i * 180 / n)), cy + (ro if i % 2 == 0 else ri) * math.sin(math.radians(rot + i * 180 / n))) for i in range(2 * n)]


def rr(d, x0, y0, x1, y1):
    m = d.rekt(x0, y0, x1 - x0, y1 - y0)
    for y in (y0, y1 - 1): m[y, x0] = m[y, x1 - 1] = False
    return m


def glimt(d, *p):
    for x, y in p: d.px('#ffffff', (x, y)); d.px('#fff0a0', (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))


def mynt(d, x, y, r):
    d.form(d.ell(x, y, r, r), 'guld', rund=2)
    if r > 4: d.fyll(d.ell(x, y, r - 1.7, r - 1.7) & ~d.ell(x, y, r - 2.6, r - 2.6), R['guld'][3]); [d.px(R['guld'][4], (6 + i, y_)) for i, y_ in ((-1, 6), (-1, 9), (0, 7), (0, 8), (1, 7), (1, 8), (2, 6), (3, 6), (2, 9), (3, 9), (4, 7), (4, 8), (3, 7))]
    elif r > 2: d.px(R['guld'][3], (int(x), int(y)), (int(x), int(y) - 1))


def fisk(d, x, y, r, ramp, ton=1):
    m = d.ell(x + .4, y, r, r * .58) | d.poly([(x - r * .4, y), (x - r * 1.35, y - r * .7), (x - r * 1.35, y + r * .7)])
    d.fyll(m, R[ramp][ton]); return m


@ikon('coin')
def _(d, n): mynt(d, 8, 8, 6.3)


@ikon('fish')
def _(d, n):
    d.form(d.poly([(4.6, 8), (1, 4), (1.6, 8), (1, 12)]), 'bla'); d.form(d.poly([(6, 5), (10.4, 2.4), (11, 5)]), 'rod'); d.form(d.poly([(8, 11), (7, 13.6), (11, 11)]), 'rod')
    m = d.form(d.mjuk([(3.6, 8), (7, 4.6), (12, 5), (15, 8), (12, 11), (7, 11.4)]), 'bla')
    d.fyll(d.poly([(4, 8.6), (15, 8.6), (12, 12), (7, 12)]), '#eefcf8', m); d.fyll(d.poly([(5, 10), (14, 10), (12, 12), (7, 12)]), '#b8ecf4', m)
    d.px(INK, (12, 7)); d.px('#ffffff', (12, 6)); d.px(R['bla'][4], (10, 6), (10, 7), (10, 8)); d.px(R['bla'][0], (7, 5), (6, 6))


@ikon('book')
def _(d, n):
    d.form(d.rekt(3, 2, 11, 12), 'papper', platt=.6); d.linje([(12, 3), (12, 13)], R['papper'][3])
    d.form(rr(d, 2, 1, 12, 13), 'marin', rund=2); d.fyll(d.rekt(2, 2, 2, 11), R['marin'][4])
    d.fyll(d.rekt(5, 3, 6, 1), '#f6c848'); d.fyll(d.rekt(5, 10, 6, 1), '#dc9e30'); fisk(d, 8.4, 7, 2.4, 'guld', 1); d.px(INK, (9, 6)); d.form(d.rekt(10, 12, 1, 3), 'rod', kontur=False)


@ikon('map')
def _(d, n):
    m = d.form(d.poly([(1, 3), (6, 2), (10, 4), (15, 3), (15, 13), (10, 14), (6, 12), (1, 13)]), 'papper', platt=.7)
    d.fyll(d.rekt(6, 1, 4, 14), R['papper'][2], m)
    d.fyll(d.mjuk([(3, 7), (6, 5), (9, 6), (9, 9), (6, 10), (4, 10)]), '#4aa6d8', m); d.px('#b8ecf4', (5, 6), (6, 6), (4, 7)); d.px('#4e8c3a', (3, 4), (4, 4), (12, 12))
    d.px('#d84a40', (11, 5), (13, 5), (12, 6), (11, 7), (13, 7), (9, 11), (11, 10)); d.px(R['papper'][3], (13, 11), (12, 9), (3, 12))


def hus(d, ramp, torn=False):
    m = d.form(d.rekt(3, 7, 10, 7.4), ramp, platt=.6)
    for x in (5, 8, 11): d.linje([(x, 7), (x, 13)], R[ramp][3], m)


@ikon('home')
def _(d, n):
    d.form(d.rekt(10.4, 1.4, 2, 4), 'brun'); hus(d, 'rod')
    d.form(d.poly([(8, .8), (15, 7), (13, 8), (8, 4), (3, 8), (1, 7)]), 'vit')
    d.fyll(d.rekt(4, 9, 4, 3), '#46281c'); d.fyll(d.rekt(4, 9, 3, 3), '#ffe478'); d.px('#dc9e30', (5, 10), (6, 11)); d.fyll(d.rekt(9, 9, 3, 6), R['tra'][3]); d.fyll(d.rekt(9, 9, 1, 6), R['tra'][1]); d.px('#ffe478', (11, 12)); d.fyll(d.rekt(2, 14, 12, 1), '#fff4e2')


@ikon('kiosk')
def _(d, n):
    d.form(d.rekt(2.4, 6, 11.2, 8), 'tra', platt=.6); d.fyll(d.rekt(4, 7, 8, 3), '#46281c'); d.fyll(d.rekt(5, 8, 2, 2), '#4aa6d8'); d.px('#eefcf8', (6, 9)); d.fyll(d.rekt(9, 8, 2, 2), '#f6c848')
    d.fyll(d.rekt(2, 10, 12, 1), R['tra'][0]); d.linje([(3, 12), (12, 12)], R['tra'][3])
    m = d.form(d.poly([(3, 1), (13, 1), (15, 6), (1, 6)]) | d.ell(3, 6, 1.7, 1.5) | d.ell(6.4, 6, 1.7, 1.5) | d.ell(9.6, 6, 1.7, 1.5) | d.ell(13, 6, 1.7, 1.5), 'vit', platt=.5)
    for a, b in ((3.4, 1.4), (8, 8), (12.4, 14.6)): d.form(d.poly([(a - 1, 1), (a + 1, 1), (b + 1.6, 8), (b - 1.6, 8)]) & m, 'rod', kontur=False, platt=.5)


@ikon('shop')
def _(d, n):
    d.fyll(d.ell(8, 7, 5.4, 5.6) & ~d.ell(8, 7, 4, 4.4), R['tra'][3]); d.kontur(d.ell(8, 7, 5.4, 5.6), R['tra'][5]); d.fyll(d.ell(8, 7.4, 3.6, 4), INK)
    d.fyll(d.ell(8, 7, 5.4, 5.6) & ~d.ell(8, 7, 4, 4.4), R['tra'][2]); d.form(d.kap([(5.6, 7.6), (6.4, 4.8)], 1.1), 'rod'); d.form(d.ell(10, 6.4, 1.8, 1.8), 'guld')
    m = d.form(d.mjuk([(1.4, 7.8), (14.6, 7.8), (13.2, 14), (2.8, 14)], 3), 'tra', platt=.3)
    for y in (10, 12):
        for x in range(2 + y % 4 // 2 * 2, 15, 4): d.fyll(d.rekt(x, y, 2, 1), R['tra'][3], m)
    d.fyll(d.rekt(1, 8, 14, 1), R['tra'][0], m)


@ikon('quest')
def _(d, n):
    d.form(rr(d, 3, 2, 13, 14), 'tra', rund=2); d.fyll(d.rekt(4, 3, 8, 11), '#fffaec'); d.fyll(d.rekt(11, 4, 1, 10), R['papper'][2]); d.form(d.rekt(6, 1, 4, 2), 'sten')
    d.px('#4e8c3a', (5, 6), (6, 7), (7, 6), (8, 5)); d.px('#74b444', (5, 5), (6, 6), (7, 5))
    for y in (9, 11): d.px('#ae3038' if y == 9 else '#ac8658', (5, y)); d.fyll(d.rekt(7, y, 4, 1), '#ac8658')


@ikon('friends')
def _(d, n):
    for x, r, j, y in ((11, 'bla', 'gron', 0), (5.6, 'rod', 'marin', 1.4)):
        d.form(d.mjuk([(x - 4, 14.6), (x - 3, 10 + y), (x + 3, 10 + y), (x + 4, 14.6)]), j); d.form(d.ell(x, 7.4 + y, 3.4, 3), 'hud', platt=.5)
        d.form(d.mjuk([(x - 3.8, 6 + y), (x - 2, 2.6 + y), (x + 2, 2.6 + y), (x + 3.8, 6 + y)]), r); d.fyll(d.rekt(x - 3.6, 5 + y, 7.4, 1.2), '#fff4e2'); d.px('#fffcf4', (int(x), int(1.6 + y))); X = int(x); Y = int(8 + y); d.px(INK, (X - 1, Y), (X + 1, Y)); d.px('#f49a88', (X - 2, Y + 1), (X + 2, Y + 1))


@ikon('gear')
def _(d, n):
    m = d.ell(8, 8, 4.8, 4.8)
    for i in range(8): a = i * math.pi / 4; m |= d.kap([(8, 8), (8 + 5.6 * math.cos(a), 8 + 5.6 * math.sin(a))], 1.25)
    h = d.ell(8, 8, 2, 2); d.form(m & ~h, 'sten'); d.fyll(h, '#383a48'); d.px('#626472', (8, 9), (9, 8))


@ikon('gift')
def _(d, n):
    d.form(d.rekt(2.4, 7, 11.2, 7.4), 'rod', platt=.4); d.form(d.rekt(1.4, 4.8, 13.2, 3), 'rod', platt=.3, bias=-.15)
    d.form(d.rekt(7, 5, 2, 9.4), 'guld', kontur=False, platt=.6)
    for s in (-1, 1): m = d.form(d.ell(8 + 2.8 * s, 3, 2.5, 1.9, .35 * s), 'guld'); d.px(R['guld'][5], (int(8 + 2.6 * s), 3))
    d.form(d.ell(8, 4, 1.3, 1.3), 'guld', kontur=False)


VIT = ['#ffffff', '#fffaf0', '#fff4e2', '#d8dce4', '#b4bccc', '#4e3a3c']


def tecken(d, m, ramp=VIT): return d.form(m, ramp, platt=.25)


@ikon('close')
def _(d, n): tecken(d, d.kap([(4, 4), (12, 12)], 1.5) | d.kap([(12, 4), (4, 12)], 1.5))


@ikon('cross')
def _(d, n): tecken(d, d.kap([(4, 4), (12, 12)], 1.8) | d.kap([(12, 4), (4, 12)], 1.8), 'rod')


@ikon('arrow_r', 'arrow_l')
def _(d, n):
    m = d.poly([(8, 2), (14.6, 8), (8, 14), (8, 10.6), (1.6, 10.6), (1.6, 5.4), (8, 5.4)])
    tecken(d, m[:, ::-1] if n == 'arrow_l' else m)


@ikon('back')
def _(d, n): tecken(d, d.kap([(6, 5), (11, 5), (13.2, 7.6), (13, 10), (11, 12.4), (6, 12.4)], 1.3) | d.poly([(1.4, 5), (6.4, 1), (6.4, 9)]))


@ikon('check')
def _(d, n): tecken(d, d.kap([(3, 8.6), (6.4, 12), (13, 4.4)], 1.8), 'gron')


@ikon('lock')
def _(d, n):
    m = d.kap([(5, 8), (5, 5), (8, 2.8), (11, 5), (11, 8)], 1.2); d.form(m, 'sten'); d.form(rr(d, 3, 7, 13, 14), 'guld', platt=.2, rund=3)
    d.px('#5e3814', (7, 9), (8, 9), (7, 10), (8, 10), (7, 11), (7, 12), (8, 11), (8, 12))


@ikon('plus')
def _(d, n): tecken(d, d.rekt(6, 2, 4, 12) | d.rekt(2, 6, 12, 4), 'gron')


@ikon('play')
def _(d, n): tecken(d, d.mjuk([(4, 2), (4, 14), (14, 8)], 3), 'gron')


@ikon('pause')
def _(d, n): tecken(d, d.rekt(3, 2.4, 4, 11.2)); tecken(d, d.rekt(9, 2.4, 4, 11.2))


def ring(d, x, y, r, t, a0, a1): return d.kap([(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / 14)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / 14))) for i in range(15)], t)


@ikon('retry')
def _(d, n): tecken(d, ring(d, 7.6, 8.4, 4.7, 1.2, 50, 290) | d.poly([(9, .6), (14.4, 4), (9, 7.6)]))


@ikon('restore', 'share')
def _(d, n):
    d.form((d.rekt(1.6, 9, 12.8, 5.4)) & ~d.rekt(4, 8, 8, 3.4), 'vit', platt=.4)
    m = d.poly([(6.2, 1.4), (9.8, 1.4), (9.8, 5.6), (13, 5.6), (8, 11), (3, 5.6), (6.2, 5.6)]) if n == 'restore' else d.poly([(8, 1), (13, 6.4), (9.8, 6.4), (9.8, 11), (6.2, 11), (6.2, 6.4), (3, 6.4)])
    d.form(m, 'is' if n == 'restore' else 'gron', platt=.2)


@ikon('info')
def _(d, n): d.form(d.ell(8, 8, 6.3, 6.3), 'bla'); d.fyll(d.rekt(7, 4, 2, 2), '#ffffff'); d.fyll(d.rekt(6, 7, 3, 1), '#ffffff'); d.fyll(d.rekt(7, 7, 2, 5), '#ffffff'); d.fyll(d.rekt(6, 11, 4, 1), '#ffffff')


@ikon('globe')
def _(d, n):
    m = d.form(d.ell(8, 8, 6.3, 6.3), 'is', bias=.12); d.fyll(d.mjuk([(3, 4), (7, 2), (8, 5), (5, 8), (3, 7)]), '#74b444', m); d.fyll(d.mjuk([(8, 8), (12, 7), (13, 10), (10, 13), (9, 11)]), '#4e8c3a', m); d.fyll(d.mjuk([(4, 10), (6, 10), (6, 13), (5, 12)]), '#4e8c3a', m); d.px('#a4d85c', (4, 4), (5, 3), (10, 8), (9, 8)); d.px('#ffffff', (10, 3), (11, 4), (12, 5))


@ikon('music')
def _(d, n): tecken(d, d.poly([(5, 3), (13, 1.4), (13, 4.4), (7, 5.6), (7, 12), (5, 12)]) | d.rekt(11, 2, 2, 9) | d.ell(4.6, 12, 2.6, 2) | d.ell(10.8, 10.8, 2.6, 2))


@ikon('sound')
def _(d, n): tecken(d, d.poly([(1.6, 5.6), (4, 5.6), (8, 2), (8, 14), (4, 10.4), (1.6, 10.4)])); tecken(d, ring(d, 6.4, 8, 4.2, .7, -42, 42)); tecken(d, ring(d, 6.4, 8, 7.2, .7, -46, 46))


@ikon('bell')
def _(d, n): d.form(d.ell(8, 13.4, 1.8, 1.4), 'brun'); d.form(d.ell(8, 2.4, 1.3, 1.2), 'guld'); d.form(d.mjuk([(6, 3), (10, 3), (12, 7), (12.6, 10.6), (14, 12.4), (2, 12.4), (3.4, 10.6), (4, 7)]), 'guld'); d.linje([(3, 11), (12, 11)], R['guld'][3])


@ikon('heart')
def _(d, n): d.form(d.ell(5, 5.8, 3.4, 3.2) | d.ell(11, 5.8, 3.4, 3.2) | d.poly([(1.8, 7), (14.2, 7), (8, 14.4)]), 'rod', rund=5); d.px('#ffffff', (4, 4), (3, 5)); d.px('#ffd8d0', (5, 4), (4, 5))


@ikon('more')
def _(d, n):
    for x in (3, 8, 13): d.form(d.ell(x - .5, 8.5, 1.6, 1.6), VIT)


@ikon('star', 'star_empty')
def _(d, n): stjarna(d, 8, 8.6, 7.2, n == 'star')


def stjarna(d, x, y, r, full):
    m = d.form(d.poly(stj(x, y, r, r * .5)), 'guld' if full else ['#a8b0c8', '#8890ac', '#6a7294', '#525a7c', '#3e4464', '#282a44'], rund=r * .45)
    if full: d.px('#ffffff', (int(x) - 1, int(y - r * .45)), (int(x) - 2, int(y - r * .2)))


@ikon('star_big', 'star_big_empty', w=24)
def _(d, n): stjarna(d, 12, 12.8, 10.8, n == 'star_big')


@ikon('trophy')
def _(d, n):
    m = (d.ell(3.6, 4.8, 2.8, 2.6) | d.ell(12.4, 4.8, 2.8, 2.6)) & ~d.ell(3.6, 4.8, 1.3, 1.2) & ~d.ell(12.4, 4.8, 1.3, 1.2); d.form(m, 'guld')
    d.form(d.rekt(4, 12.4, 8, 2), 'brun'); d.form(d.rekt(7, 9, 2, 3.4), 'guld'); d.form(d.mjuk([(3.8, 1.4), (12.2, 1.4), (11.6, 6.6), (8, 10), (4.4, 6.6)], 4), 'guld'); d.px('#ffffff', (5, 3), (5, 4)); d.px(R['guld'][3], (8, 4), (8, 5), (7, 4))


@ikon('clock')
def _(d, n):
    d.form(d.ell(8, 8, 6.3, 6.3), 'rod'); d.fyll(d.ell(8, 8, 4.7, 4.7), '#fffaec'); d.fyll(d.ell(8, 8, 4.7, 4.7) & ~d.ell(7.4, 7.4, 4.7, 4.7), '#e6dcd0'); d.linje([(8, 8), (8, 5)], INK); d.linje([(8, 8), (10, 9)], INK); d.px('#d84a40', (8, 8)); d.px(R['papper'][3], (4, 8), (11, 8), (8, 11), (8, 4))


def borr(d, handtag, stal, k=0, prick=None):
    """Isborr på diagonalen: T-handtag upptill till vänster, spiral ner till höger."""
    d.form(d.kap([(4.6, 4.6), (9.6, 9.6)], 1.1), stal)
    d.form(d.kap([(9.6, 9.4), (13, 13)], [2.2, 1.3]), stal)
    for i in range(3): x = 7 + i * 2; d.linje([(x, 10 + i * 2 - (i > 1)), (x + 3, 8 + i * 2 - (i > 1))], R[stal][4] if isinstance(stal, str) else stal[4])
    d.px('#ffffff', (9, 7), (11, 9)); m = d.form(d.kap([(2.4, 6.6), (7, 2.4)], 1.4), handtag)
    if prick: d.px(prick, (2, 7), (7, 2), (6, 2), (3, 7))


@ikon('drill')
def _(d, n): borr(d, 'rod', 'sten')


@ikon('line')
def _(d, n):
    d.linje([(1, 3), (4, 4), (6, 6)], '#5a4a4e'); d.form(d.kap([(5, 4.6), (8, 7.6)], [2.2, 2.9]), 'vit'); d.form(d.kap([(5, 4.6), (6, 5.6)], [2.2, 2.4]), 'rod', kontur=False); m = d.kap([(10.5, 10), (13, 11.5), (13, 13), (11.5, 14), (9.5, 14), (8.5, 12.6)], .5); d.form(m, 'sten')


def mask(d, r='rosa'):
    m = d.form(d.kap([(3.2, 11.6), (4, 7.4), (7, 7), (8.4, 10.6), (11.4, 11), (12.8, 7.4), (11.6, 3.6)], [1.7, 1.8, 1.8, 1.8, 1.8, 1.7, 1.4]), r)
    for p in ((3, 9), (5, 7), (7, 9), (10, 11), (12, 9), (12, 6)): d.px(R[r][3], p)
    d.px(INK, (12, 3))


@ikon('bait', 'bait_mask')
def _(d, n): mask(d)


def rulle(d, ram, spole, knopp):
    d.form(d.rekt(5, 13, 6, 1.6), ram); d.form(d.ell(7.6, 8.4, 5.6, 5.6), ram, rund=2); d.fyll(d.ell(7.6, 8.4, 3.9, 3.9), R[ram][5]); d.form(d.ell(7.6, 8.4, 3.3, 3.3), spole, kontur=False, platt=.3)
    for r in (2.6,): d.fyll(d.ell(7.6, 8.4, r, r) & ~d.ell(7.6, 8.4, r - .8, r - .8), R[spole][3])
    d.linje([(8, 8), (12, 4)], R['sten'][5]); d.linje([(8, 7), (12, 3)], R['sten'][1]); d.form(d.ell(12.8, 3, 1.8, 1.8), knopp); d.form(d.ell(7.6, 8.4, 1, 1), 'guld', kontur=False)


@ikon('reel')
def _(d, n): rulle(d, 'sten', 'is', 'rod')


@ikon('smoke')
def _(d, n):
    for x, y, r in ((4.6, 5.6, 1.6), (6, 3, 2), (10.4, 5.8, 1.6), (12, 3, 1.7)): d.fyll(d.ell(x, y, r, r), '#e6e2dc'); d.fyll(d.ell(x - .5, y - .5, r - .6, r - .6), '#fffcf4')
    d.form(d.poly([(4, 11), (1, 8), (1, 14)]), 'orange'); m = d.form(d.mjuk([(3, 11), (7, 8.6), (12, 8.8), (15, 11), (12, 13.4), (7, 13.6)]), 'orange')
    for x in (6, 8, 10): d.linje([(x, 9), (x, 12)], R['orange'][3], m)
    d.px(INK, (12, 10))


@ikon('aurora')
def _(d, n):
    m = d.form(rr(d, 1, 1, 15, 15), 'natt', platt=1, bias=.35)
    for x in range(1, 15):
        y = int(5 + 2 * math.sin(x * .8))
        for j, c in enumerate(('#7a4eaa', '#4e8c3a', '#74b444', '#a4d85c', '#d0f088')): d.fyll(d.rekt(x, y - 2 + j + (x % 2 if j == 0 else 0), 1, 1), c, m)
    d.px('#ffffff', (3, 2), (11, 2), (8, 1)); d.fyll(d.mjuk([(0, 13), (5, 10), (10, 12), (16, 10), (16, 16), (0, 16)]), '#e8eef4', m); d.fyll(d.mjuk([(0, 14), (5, 12), (10, 14), (16, 12), (16, 17), (0, 17)]), '#b8c4dc', m)
    for x, y in ((4, 9), (12, 9)): d.px('#1e3a28', (x, y), (x, y + 1), (x - 1, y + 1), (x + 1, y + 1), (x, y - 1))


@ikon('crown')
def _(d, n): krona(d, 8, 8, 1)


def krona(d, x, y, s):
    p = [(-6, 5), (-6.6, -3), (-3, 1), (0, -5), (3, 1), (6.6, -3), (6, 5)]; d.form(d.poly([(x + a * s, y + b * s) for a, b in p]), 'guld', platt=.2)
    if s == 1:
        for a, b in ((-6, -4), (0, -6), (6, -4)): d.form(d.ell(x + a, y + b + .4, 1.1, 1.1), 'guld')
        d.linje([(3, 11), (12, 11)], R['guld'][3]); d.px('#d84a40', (7, 9), (8, 9)); d.px('#ff9a84', (7, 8), (8, 8)); d.px('#4aa6d8', (4, 9), (11, 9))


@ikon('scale')
def _(d, n):
    d.form(ring(d, 8, 2.8, 1.5, .6, 0, 360), 'sten'); d.form(d.ell(8, 8.2, 5, 4.6), 'sten'); d.fyll(d.ell(8, 8.2, 3.2, 3), '#fffaec'); d.linje([(8, 9), (9, 6)], '#d84a40'); d.px(INK, (7, 9)); d.px('#ac8658', (5, 8), (10, 9), (7, 5))
    d.form(d.kap([(8, 13), (9.4, 14)], .7), 'sten')


def hinken(d, topp):
    topp(); m = d.form(d.poly([(2, 6), (14, 6), (12.4, 14.4), (3.6, 14.4)]), 'sten', rund=5); d.fyll(d.rekt(2, 9, 12, 1), R['sten'][3], m); d.form(d.rekt(1.6, 5.6, 12.8, 1.8), 'sten', platt=.5, bias=-.2)


@ikon('bucket')
def _(d, n):
    def t():
        for x, l in ((5, -1), (10, 1)): d.form(d.poly([(x, 7), (x - 2.6, 1.6), (x, 2.6), (x + 2.6, 1.2)]), 'is', bias=.1)
    hinken(d, t)


@ikon('coinbag')
def _(d, n):
    for x, y in ((5, 4.6), (10.6, 4.4), (8, 3.4)): d.form(d.ell(x, y, 2.6, 2.2), 'guld')
    m = d.form(d.poly([(2, 6.4), (14, 6.4), (12.6, 14.4), (3.4, 14.4)]), 'tra', rund=5)
    for x in (5, 8, 11): d.linje([(x, 7), (x, 14)], R['tra'][4], m)
    for y in (7, 12): d.fyll(d.rekt(1, y, 14, 1), R['sten'][3], m); d.fyll(d.rekt(1, y, 6, 1), R['sten'][1], m)


@ikon('sell')
def _(d, n): d.form(d.poly([(1.4, 8), (5, 3.6), (14.4, 3.6), (14.4, 12.4), (5, 12.4)]), 'papper', platt=.4); d.px(R['papper'][5], (4, 7), (4, 8), (5, 7), (5, 8)); d.linje([(1, 4), (4, 7)], '#ae3038'); mynt(d, 10, 8, 3.2)


@ikon('hammer')
def _(d, n): d.form(d.kap([(3, 13.4), (9.4, 6)], 1.2), 'tra'); d.form(d.poly([(5.4, 4.2), (8.4, 1.4), (14.6, 7), (12, 10)]), 'sten')


@ikon('flag')
def _(d, n): d.form(d.ell(5, 14, 3.6, 1), 'vit'); d.form(d.rekt(4, 2, 1.6, 12), 'tra'); d.form(d.mjuk([(6.4, 2.4), (10, 3.2), (14.4, 2.2), (13.2, 5.4), (14.4, 9), (10, 9.6), (6.4, 8.8)], 3), 'rod')


@ikon('wood')
def _(d, n):
    for x, y in ((4.8, 11), (11.2, 11), (8, 5.4)): d.form(d.ell(x, y, 3.1, 3), 'brun'); d.fyll(d.ell(x, y, 2.3, 2.2), R['tra'][0]); d.fyll(d.ell(x, y, 1.6, 1.5) & ~d.ell(x, y, .8, .8), R['tra'][2])


@ikon('chart')
def _(d, n):
    d.form(d.rekt(3, 2.6, 10, 11), 'papper', platt=.8); d.fyll(d.mjuk([(4, 7), (7, 4), (11, 5), (12, 9), (8, 12), (5, 11)]), '#4aa6d8'); d.fyll(d.ell(8, 8, 1.9, 1.9), '#2f7cb8'); d.px('#b8ecf4', (6, 6), (7, 5)); d.px('#d84a40', (11, 4), (10, 11)); d.form(d.kap([(2.6, 2.4), (13.4, 2.4)], 1), 'tra'); d.form(d.kap([(2.6, 13.6), (13.4, 13.6)], 1), 'tra')


@ikon('polar')
def _(d, n): d.form(d.ell(6.8, 8.2, 5.4, 5.8) & ~d.ell(9.8, 6.4, 4.8, 5), 'guld'); d.linje([(12, 2), (12, 6)], '#fff0a0'); d.linje([(10, 4), (14, 4)], '#fff0a0'); d.px('#ffffff', (12, 4)); d.px('#fff0a0', (14, 10), (9, 8))


@ikon('snow')
def _(d, n):
    d.form(d.mjuk([(2, 1.6), (14, 1.6), (13.6, 9), (8, 14.6), (2.4, 9)], 3), 'is', bias=.2)
    for a in range(3): t = math.pi / 3 * a + math.pi / 2; c, s = 4.4 * math.cos(t), 4.4 * math.sin(t); d.linje([(round(7.5 - c), round(7 - s)), (round(7.5 + c), round(7 + s))], '#ffffff')
    d.px('#ffffff', (6, 4), (9, 4), (6, 10), (9, 10))


def laga(d, x, y, s):
    f = lambda k, dy=0: d.mjuk([(x, y - 6 * s * k + dy), (x + 3.2 * s * k, y - 1 * k + dy), (x + 3 * s * k, y + 3 * s * k + dy), (x, y + 4.4 * s * k + dy), (x - 3 * s * k, y + 3 * s * k + dy), (x - 3.6 * s * k, y - 1.4 * k + dy)])
    d.form(f(1), 'rod'); d.fyll(f(.68, 1.4 * s), '#f48638'); d.fyll(f(.42, 2.4 * s), '#ffe478')


@ikon('streak')
def _(d, n): d.form(d.kap([(2.6, 12), (13, 14)], 1.1), 'brun'); d.form(d.kap([(13.4, 12), (3, 14)], 1.1), 'tra'); laga(d, 8, 7.4, 1)


@ikon('iap_fjord')
def _(d, n):
    m = d.form(d.poly([(1, 2.4), (6, 1.6), (10, 2.6), (15, 1.8), (15, 13.4), (10, 14.4), (6, 13.4), (1, 14.2)]), 'papper', platt=.8); d.fyll(d.mjuk([(6, 0), (11, 0), (9, 6), (12, 9), (10, 16), (3, 16), (7, 9)]), '#4aa6d8', m)
    for x, y in ((3.6, 8), (12.6, 7)): d.fyll(d.poly([(x - 3, y + 2), (x, y - 5), (x + 3, y + 2)]), '#868890', m); d.fyll(d.poly([(x - 1.3, y - 2), (x, y - 5), (x + 1.3, y - 2)]), '#ffffff', m)
    d.fyll(d.rekt(12, 10, 2, 3), '#ffffff'); d.px('#d84a40', (12, 11), (13, 11), (12, 9), (13, 9)); d.px('#b8ecf4', (8, 11), (7, 12), (8, 5))


@ikon('iap_fjordpaket')
def _(d, n):
    for x in (4, 7): d.form(d.poly([(x, 9), (x - 1.8, 2), (x, 3), (x + 1.8, 2)]), 'bla')
    d.form(d.kap([(11, 9), (11, 3)], .9), 'marin'); d.form(d.kap([(9, 2.6), (13.4, 2.6)], 1.2), 'guld'); m = d.form(d.rekt(1.6, 7.4, 12, 7), 'tra', platt=.5); d.fyll(d.rekt(1, 9, 13, 1), R['tra'][4], m); d.fyll(d.rekt(1, 12, 13, 1), R['tra'][4], m); mynt(d, 12, 11.4, 2.9)


@ikon('iap_guldrulle')
def _(d, n): rulle(d, 'guld', 'bla', 'rod'); glimt(d, (2, 2), (13, 11))


def mossa(d, k, y=0.0, x=8.0, s=1.0):
    r, kant, boll = {'red': ('rod', 'vit', 'vit'), 'blue': ('bla', 'vit', 'vit'), 'light': ('rod', 'rod', 'guld'), 'gold': ('guld', 'vit', 'guld'), 'pass': ('gron', 'guld', 'guld'), 'deep': ('natt', 'natt', None), 'fur': ('brun', 'tra', None)}[k]
    if boll: d.form(d.ell(x, 2.8 + y, 1.9 * s, 1.8 * s), boll)
    m = d.form(d.mjuk([(x - 5.8 * s, 11 + y), (x - 5.4 * s, 7.4 + y), (x - 2.6 * s, 4.4 + y - (not boll) * 1.8), (x + 2.6 * s, 4.4 + y - (not boll) * 1.8), (x + 5.4 * s, 7.4 + y), (x + 5.8 * s, 11 + y)]), r); X, Y = int(x), int(y)
    if k == 'light': d.fyll(d.rekt(0, 6 + Y, 16, 2), '#fff4e2', m)
    if k in ('red', 'pass', 'gold'): d.px({'red': '#fff4e2', 'pass': '#ffe478', 'gold': '#ffffff'}[k], (X - 3, 8 + Y), (X, 8 + Y), (X + 3, 8 + Y), (X - 2, 6 + Y), (X + 1, 6 + Y))
    if k == 'blue': d.px('#ffffff', (X - 1, 7 + Y), (X - 2, 7 + Y), (X, 7 + Y), (X - 1, 6 + Y), (X - 1, 8 + Y), (X + 3, 8 + Y))
    if k == 'fur':
        for q in (-1, 1): d.form(d.mjuk([(x + q * 6.6, 9.6), (x + q * 3.4, 9.6), (x + q * 3.6, 13.6), (x + q * 5.4, 14.6), (x + q * 6.6, 13)]), 'tra')
    b = d.form(d.mjuk([(x - 6.6 * s, 9.6 + y), (x, 9.2 + y), (x + 6.6 * s, 9.6 + y), (x + 6.6 * s, 12.6 + y - (k == 'fur')), (x, 12.8 + y - (k == 'fur')), (x - 6.6 * s, 12.6 + y - (k == 'fur'))], 3), kant, platt=.5)
    if k != 'fur':
        for i in range(1, 16, 2): d.ton(d.rekt(i, 9, 1, 6), -.14, b)
    else: d.px(R['tra'][3], (4, 10), (7, 11), (10, 10), (12, 11), (3, 12), (12, 13))
    if k == 'deep': d.fyll(d.rekt(0, 11, 16, 1), '#6cc4e4', b); d.linje([(9, 2), (11, 1), (13, 2)], '#5c6aa8'); d.form(d.ell(13.4, 3.6, 1.4, 1.4), 'turkos')


@ikon('hat_red', 'hat_blue', 'hat_fur', 'hat_light', 'hat_deep', 'hat_gold', 'hat_pass')
def _(d, n): mossa(d, n[4:])


@ikon('iap_garderob')
def _(d, n): mossa(d, 'blue', -1.6, 6, .72); mossa(d, 'gold', 2, 9.4, .78); glimt(d, (13, 3))


@ikon('sagenbete')
def _(d, n):
    d.form(d.mjuk([(8, 5), (11, 8.4), (8, 13), (5, 8.4)], 5), 'guld'); d.px(INK, (8, 7)); d.fyll(d.poly([(6, 9), (10, 9), (8, 12)]), '#d84a40'); d.form(d.kap([(8, 13.4), (10, 14.2), (11.6, 12.6)], .5), 'sten'); krona(d, 8, 3, .52); glimt(d, (3, 5), (13, 9))


@ikon('iap_isfiskepass')
def _(d, n):
    m = d.form(rr(d, 1, 3, 15, 13) & ~d.ell(5.4, 2.6, 1.3, 1.3) & ~d.ell(5.4, 13.4, 1.3, 1.3), 'gron', platt=.5)
    for y in (5, 7, 9, 11): d.px('#366838', (5, y))
    fisk(d, 10.4, 8, 3, 'vit', 0); d.px(INK, (12, 7)); d.px('#ffe478', (3, 7), (2, 8), (3, 8), (4, 8), (3, 9)); d.px('#ffffff', (3, 8))


@ikon('wardrobe')
def _(d, n):
    d.form(d.kap([(8, 3.4), (8, 2), (9.4, 1.4)], .6), 'sten'); d.form(d.kap([(4, 5), (8, 3.4), (12, 5)], .8), 'tra')
    for s in (-1, 1): d.form(d.kap([(8 + 4.6 * s, 6.4), (8 + 5.6 * s, 12)], 1.4), 'bla'); d.px('#fff4e2', (int(8 + 5.6 * s), 13))
    m = d.form(d.mjuk([(4, 5), (12, 5), (12.4, 14.2), (3.6, 14.2)], 3), 'bla'); d.linje([(8, 5), (8, 14)], '#fff4e2', m); d.linje([(4, 9), (12, 9)], R['bla'][4], m); d.form(d.poly([(5.6, 4), (10.4, 4), (8, 7)]), 'guld', kontur=False)


@ikon('event_fjord')
def _(d, n):
    d.form(rr(d, 2, 3, 14, 14), 'papper', platt=.8); d.form(d.rekt(1.8, 2.8, 12.4, 3.2), 'rod', kontur=False)
    for x in (4.6, 11.4): d.form(d.rekt(x - .6, 1, 1.4, 3), 'sten')
    fisk(d, 8.4, 10, 3.8, 'bla', 1); d.fyll(d.rekt(7, 11, 5, 1), '#b8ecf4'); d.px(INK, (11, 9))


@ikon('boathouse')
def _(d, n):
    hus(d, 'rod'); d.form(d.poly([(8, .8), (15, 7), (13, 8), (8, 4), (3, 8), (1, 7)]), 'vit'); d.fyll(d.rekt(5, 8, 6, 5), R['tra'][4]); d.fyll(d.rekt(5, 8, 3, 5), R['tra'][2]); d.fyll(d.rekt(8, 8, 2, 5), R['tra'][3]); d.px('#ffe478', (7, 10), (8, 10)); d.fyll(d.rekt(1, 13, 14, 2), '#2f7cb8'); d.px('#b8ecf4', (2, 13), (3, 13), (6, 14), (7, 14), (11, 13), (12, 13)); d.px(R['tra'][4], (4, 13), (11, 13), (4, 14), (11, 14))


@ikon('face_cat', 'face_dog', 'face_fox', 'face_seal')
def _(d, n):
    r = {'cat': 'katt', 'dog': 'gra', 'fox': 'har', 'seal': 'har'}[n[5:]]
    if n != 'face_seal':
        for s in (-1, 1): d.form(d.poly([(8 + s * 6.6, 7.4), (8 + s * 5.6, 1), (8 + s * 1.6, 4.6)]), r); d.px('#f4a0a8', (int(8 + s * 5), 4), (int(8 + s * 5), 5))
    if n == 'face_fox': m = d.form(d.mjuk([(8, 3.6), (13, 5.6), (13.8, 9), (8, 14.8), (2.2, 9), (3, 5.6)]), r)
    else: m = d.form(d.ell(8, 9, 6.4 if n != 'face_seal' else 6.7, 5.4), r)
    if n == 'face_cat': d.px(R[r][4], (7, 4), (7, 5), (9, 4), (9, 5), (2, 8), (3, 8), (13, 8), (12, 8), (2, 10), (13, 10)); d.fyll(d.ell(8, 11.6, 2.9, 1.9), '#fffcf4'); d.px('#e8748a', (7, 10), (8, 10)); d.px('#8a4628', (7, 12), (8, 12)); ey = '#a4d85c'
    if n == 'face_dog': d.fyll((d.ell(5.4, 9, 2.4, 2.6) | d.ell(10.6, 9, 2.4, 2.6) | d.ell(8, 11.6, 4, 2.9)) & m, '#fffcf4'); d.fyll(d.ell(8, 13, 3, 1.6) & m, '#e6e2dc'); d.px(INK, (7, 10), (8, 10), (7, 11), (8, 11)); d.px('#e8604c', (7, 13), (8, 13)); ey = '#4aa6d8'
    if n == 'face_fox': d.px(INK, (7, 12), (8, 12), (7, 13), (8, 13)); d.px('#fffcf4', (7, 10), (8, 10)); ey = '#4aa6d8'
    if n == 'face_seal': d.fyll(d.ell(8, 11, 3.4, 2.2), '#ffffff'); d.px(INK, (7, 10), (8, 10)); d.px(R['har'][4], (7, 12), (8, 12), (5, 11), (10, 11)); d.px(R['har'][3], (6, 5), (9, 4), (10, 6)); d.px('#f8c0c0', (3, 11), (12, 11)); ey = INK
    for x in (5, 10): d.px(INK, (x, 8), (x, 9)); d.px(ey, (x + (1 if x == 5 else -1), 8), (x + (1 if x == 5 else -1), 9))
    if n == 'face_seal': d.px('#ffffff', (5, 8), (9, 8))


@ikon('badge_new', w=11)
def _(d, n): d.form(d.poly(stj(5.5, 5.5, 5, 3.4, 8)), 'rod'); d.px('#ffffff', (5, 3), (5, 4), (5, 5), (5, 7))


@ikon('s_coin', w=8)
def _(d, n): d.form(d.ell(4, 4, 3, 3), 'guld'); d.px(R['guld'][3], (4, 4), (4, 3)); d.px('#ffffff', (2, 2))


@ikon('s_fish', w=8)
def _(d, n): d.form(d.poly([(3, 4), (1, 2), (1, 6)]), 'bla'); d.form(d.ell(4.7, 4, 2.4, 1.8), 'bla'); d.px('#eefcf8', (3, 5), (4, 5), (5, 5)); d.px(INK, (5, 3))


@ikon('s_star', w=8)
def _(d, n): d.form(d.poly(stj(4, 4.3, 3.7, 1.9)), 'guld')


@ikon('s_lock', w=8)
def _(d, n): d.form(ring(d, 4, 3, 1.4, .5, 180, 360), 'sten'); d.form(d.rekt(1.6, 3.4, 5, 3.6), 'guld', platt=.4); d.px('#5e3814', (4, 4), (4, 5))


@ikon('s_check', w=8)
def _(d, n): d.form(d.kap([(1.8, 4.2), (3.4, 5.8), (6, 2.4)], .8), 'gron')


@ikon('s_clock', w=8)
def _(d, n): d.form(d.ell(4, 4, 3, 3), 'vit'); d.px(INK, (3, 2), (3, 3), (3, 4), (4, 4))


@ikon('s_streak', w=8)
def _(d, n): laga(d, 4, 4, .56)


@ikon('s_crown', w=8)
def _(d, n): krona(d, 4, 4, .5)


@ikon('s_line', w=8)
def _(d, n): d.px(R['sten'][5], *[(x, y) for x in (4, 6) for y in range(1, 6)], (5, 0), (4, 6), (5, 6), (2, 7), (3, 7), (4, 7), (1, 4), (1, 5), (1, 6), (2, 3), (3, 4)); d.px(R['sten'][1], (5, 1), (5, 2), (5, 3), (2, 4)); d.px(R['sten'][2], (5, 4), (5, 5), (2, 5), (2, 6), (3, 6))


def build():
    out = {}; man = {}
    for n, (f, w, _n) in I.items():
        if n == 'bait_mask': continue
        d = Duk(w, w); f(d, n); out[n] = d.bild()
        check_alpha(out[n], n); im = out[n]
        man[n] = {'file': save(im, 'icons/%s.png' % n), 'w': w, 'h': w, 'frames': 1, 'fps': 1}
    return out, man


def previews(io):
    sheet('c_icons', [v for v in io.values() if v.width == 16], scale=6, cols=14)
    sheet('c_icons_extra', [v for v in io.values() if v.width != 16], scale=8, cols=12)


if __name__ == '__main__':
    io, man = build(); previews(io); print(len(io), 'ikoner')
