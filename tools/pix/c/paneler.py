# -*- coding: utf-8 -*-
"""Paneler, knappar, mätare, gåvokort, spänningsmätaren och RULLA IN – omritade dec 2026. Samma mått, slice och
kakelperioder som förut (12 för slice 10, 16 för slice 8), så att spelets nine() fungerar oförändrat."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import save, check_alpha, stretch_ok
from panels import previews  # noqa: F401  (provbilderna är desamma)
from form import Duk, R, mix
from ikoner import glimt, fisk
import numpy as np


def rund(w, h, x0=0, y0=0, r=3, W=None, H=None):
    """Mask: rektangel med rundade hörn."""
    m = np.zeros((H or h, W or w), bool); m[y0:y0 + h, x0:x0 + w] = True
    ins = {2: [1], 3: [2, 1], 4: [3, 1, 1], 5: [3, 2, 1], 8: [5, 3, 2, 1, 1], 0: []}[r]
    for i, k in enumerate(ins):
        for y in (y0 + i, y0 + h - 1 - i): m[y, x0:x0 + k] = False; m[y, x0 + w - k:x0 + w] = False
    return m


def inat(m):
    p = np.pad(m, 1); return m & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]


def kant(m, s):
    p = np.pad(m, 1); return m & ~{'t': p[:-2, 1:-1], 'b': p[2:, 1:-1], 'l': p[1:-1, :-2], 'r': p[1:-1, 2:]}[s]


def bas(w, h, r, ytter, fyll):
    d = Duk(w, h); m = rund(w, h, r=r); d.fyll(m, ytter); i = inat(m); d.fyll(i, fyll); return d, i


def avst(x, y, n=32): return min(x, y, n - 1 - x, n - 1 - y)


def paper():
    d, i = bas(32, 32, 3, '#7c4a2a', '#fff3da')
    d.fyll(kant(i, 'r'), '#ecd2a0'); d.fyll(kant(i, 'b'), '#dcb880'); d.fyll(kant(i, 't') | kant(i, 'l'), '#fffcf0')
    for y in range(32):
        for x in range(32):
            if avst(x, y) == 3: d.px('#ecd4a4', (x, y))
            if avst(x, y) > 4 and ((x - 10) % 12, (y - 10) % 12) in ((2, 3), (3, 3), (8, 9)): d.px('#fbebcc', (x, y))
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):                      # hörnprydnad: fyrkant och två prickar
        f = lambda x, y: (31 - x if a else x, 31 - y if b else y)
        d.px('#c89858', f(3, 3), f(4, 4)); d.px('#d8b070', f(3, 4), f(4, 3), f(5, 4), f(4, 5), f(6, 3), f(3, 6)); d.px('#fff3da', f(5, 3), f(3, 5))
    return d.bild()


ADER = [  # två plankor à 16 bildpunkter: (rad, från, längd, ton)
    [(2, 1, 6, 'm'), (2, 10, 3, 'l'), (3, 6, 7, 'm'), (4, 12, 3, 'm'), (4, 2, 3, 'l'), (5, 7, 6, 'm')],
    [(2, 5, 5, 'm'), (3, 0, 4, 'l'), (3, 9, 5, 'm'), (4, 4, 4, 'm'), (5, 11, 4, 'l'), (5, 1, 5, 'm')]]


def wood():
    d, i = bas(32, 32, 3, '#46281c', '#c98e52')
    for y in range(1, 31):
        k, p = (y - 1) % 8, (y - 1) // 8 % 2
        for x in range(1, 31):
            if not i[y, x]: continue
            u = (x - 8) % 16; c = ['#ba7f47', '#b37841'][p]
            for r, s, l, t in ADER[p]:
                if r == k and s <= u < s + l: c = '#a86e3a' if t == 'm' else '#c48a50'
            if k == 0: c = '#d09a5c'
            if k == 6: c = '#9a6234'
            if k == 7: c = '#6e4226'
            d.px(c, (x, y))
    d.fyll(kant(i, 't'), '#f0c890'); l = kant(i, 'l'); d.fyll(l, '#dca868'); d.fyll(kant(i, 'r') | kant(i, 'b'), '#6e4226')
    for x, y in ((3, 3), (27, 3), (3, 27), (27, 27)): d.px('#5e3a22', (x, y + 2), (x + 1, y + 2), (x + 2, y + 1)); d.px('#fff0c0', (x, y)); d.px('#d4d2ce', (x + 1, y), (x, y + 1)); d.px('#868890', (x + 1, y + 1))
    return d.bild()


def maska(x, y, c):
    """Slätstickning: ett V per 3 kolumner och 3 rader (period 12 i båda led)."""
    u, v = x % 6, y % 4; return c[0] if (v, u) in ((0, 0), (0, 5), (1, 1), (1, 4), (2, 2), (2, 3)) else c[2] if (v, u) in ((3, 0), (3, 5), (0, 2), (0, 3)) else c[1]


def knit():
    d, i = bas(32, 32, 4, '#5a1c26', '#c23e3a')
    for y in range(32):
        for x in range(32):
            if not i[y, x]: continue
            o = avst(x, y); t = (x if avst(x, 16) >= avst(16, y) else y)
            if o <= 7:
                c = maska(x, y, ('#fffcf4', '#fff6e6', '#efe6da')); q = t % 6
                if o == 1 and t % 2 == 0: c = '#e8604c'
                if o in (3, 5) and q in (1, 5) or o == 4 and q in (0, 2, 4) and q != 0: c = '#d84a40'
                if o == 4 and q == 3: c = '#ae3038'
                if o == 7: c = '#8c2636'
            else:
                c = maska(x, y, ('#d24c44', '#c6423d', '#b83838')); a, b = (x - 4) % 12, (y - 4) % 12
                if (a, b) in ((6, 4), (6, 8), (4, 6), (8, 6)): c = '#a83036'
                if (a, b) == (6, 6): c = '#e07868'
            d.px(c, (x, y))
    d.fyll(kant(i, 'b') | kant(i, 'r'), '#d6ccc6')
    return d.bild()


def ice():
    d, i = bas(32, 32, 4, '#2a5a94', '#b4e4f2')
    for y in range(32):
        for x in range(32):
            if not i[y, x]: continue
            o, s, u = avst(x, y), (x + y) % 12, x % 12; c = '#b4e4f2'
            if s in (3, 4) and 2 <= u <= 8 or s == 6 and 4 <= u <= 7: c = '#c8eef6'
            if s == 9 and u in (9, 10): c = '#9cd6ea'
            t = x if avst(x, 16) >= avst(16, y) else y
            if o <= 1: c = '#ffffff'
            elif o == 2: c = '#eefbfc' if t % 3 else '#ffffff'
            elif o == 3: c = '#eefbfc' if t % 6 in (0, 1, 3) else '#d4f2f8'
            elif o == 4: c = '#d4f2f8' if t % 6 in (0, 1, 2) else c
            elif o == 5 and t % 12 == 1: c = '#d4f2f8'
            d.px(c, (x, y))
    d.fyll(kant(i, 'b'), '#6cbce0'); d.fyll(kant(i, 'r'), '#a4daee')
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
        for x, y in ((4, 4), (5, 5), (6, 6), (7, 7), (6, 4), (4, 6), (7, 5), (5, 7), (8, 6), (6, 8)): d.px('#ffffff', (31 - x if a else x, 31 - y if b else y))
    return d.bild()


def dark():
    d, i = bas(32, 32, 4, '#3a2018', '#7a4a2c'); d.fyll(i, '#a26c40'); j = inat(i); d.fyll(kant(i, 'b') | kant(i, 'r'), '#54301e'); d.fyll(j, '#7a4a2c'); d.fyll(kant(j, 't'), '#6a3e26'); d.fyll(kant(j, 'b'), '#86542f')
    for x, y in ((3, 3), (27, 3), (3, 27), (27, 27)): d.px('#fff0a0', (x, y)); d.px('#e0ac3c', (x + 1, y), (x, y + 1)); d.px('#8a5a20', (x + 1, y + 1))
    return d.bild()


def ribbon():
    d = Duk(48, 22); r = R['rod']
    for s in (0, 1):
        f = lambda a, m: m[:, ::-1] if s else m
        t = np.zeros((22, 48), bool)
        for y in range(7, 21): t[y, (max(0, 4 - abs(y - 16)) if y >= 12 else 0):12] = True
        t = f(s, t); d.fyll(t, r[5]); i = inat(t); d.fyll(i, r[3]); d.fyll(kant(i, 't'), r[4]); d.fyll(kant(i, 'b'), r[4])
        v = np.zeros((22, 48), bool)
        for k in range(4): v[16 + k, 7 + k:11] = True
        d.fyll(f(s, v), '#3c1018')
    m = np.zeros((22, 48), bool); m[2:17, 6:42] = True; d.fyll(m, r[5]); i = inat(m); d.fyll(i, '#dc5044')
    for y, c in ((3, '#ffb09c'), (4, '#ee6e5a'), (5, '#f6c848'), (13, '#dc9e30'), (14, '#c23e3a'), (15, '#a83036')): d.fyll(i & d.rekt(0, y, 48, 1), c)
    d.fyll(kant(i, 'l') & d.rekt(0, 4, 48, 11), '#ee6e5a'); d.fyll(kant(i, 'r') & d.rekt(0, 4, 48, 11), '#a83036')
    return d.bild()


def bubble():
    d = Duk(32, 32); m = rund(32, 28, r=5, H=32)
    for y in range(26, 32): k = y - 26; m[y, 5 - k // 2:11 - k] = True
    d.fyll(m, '#6e4028'); i = inat(m); d.fyll(i, '#fffaec'); b = kant(i, 'b'); b[:, :10] &= False; d.fyll(b, '#ecd2a0'); d.fyll(kant(i, 'r') & d.rekt(20, 0, 12, 24), '#f6e4c0'); d.fyll(kant(i, 't'), '#ffffff')
    return d.bild()


BTN = {  # blänk, ljus, yta, skugga, sida, sidans nederkant, kontur
    'green': '#eefcb8 #c2ec7c #a4d85c #82be48 #4e8c3a #386c30 #1e3a28', 'terra': '#ffc4b0 #f0786a #dc5044 #c03c3c #8c2838 #6a1e2c #42141e',
    'yellow': '#fffbd8 #fff0a4 #fbdc68 #eebc44 #c8882c #9c641e #54300f', 'cream': '#ffffff #fffaee #fff0d6 #ecd6ac #c0986a #9a7248 #5a3a26',
    'blue': '#b4d8f0 #6c9cd0 #4c78b4 #3c6098 #2a4470 #203456 #161c3a'}


def button(k, ned=False):
    b, l, y, s, sd, su, ko = BTN[k].split(); t = 2 if ned else 0; d = Duk(32, 24)
    al = rund(32, 24 - t, 0, t, 4, 32, 24); d.fyll(al, ko); ai = inat(al); d.fyll(ai, sd); d.fyll(kant(ai, 'b'), su)
    f = inat(rund(32, 21, 0, t, 4, 32, 24 + 2)[:24]); d.fyll(f, y)
    d.fyll(kant(f, 'b'), s); d.fyll(kant(f, 'r') & d.rekt(0, t + 3, 32, 30), s); d.fyll(f & d.rekt(0, t + 1, 32, 2), l); d.fyll(kant(f, 't'), b); d.fyll(kant(f, 'l') & d.rekt(0, 0, 9, 24), l)
    d.px('#ffffff', (3, t + 3), (4, t + 2), (5, t + 2)); d.px(b, (3, t + 4))
    return d.bild()


def btn_round(ned=False):
    d = Duk(24, 24); cy = 11 + (2 if ned else 0); full = d.ell(12, cy, 10.4, 10.4)
    if not ned: sida = d.ell(12, cy + 2, 10.4, 10.4) | full; d.kontur(sida, '#46281c'); d.fyll(sida, '#8a5430')
    d.kontur(full, '#46281c'); d.fyll(d.ell(12, cy, 10.4, 10.4), '#d8a262')
    if not ned: d.fyll(sida & ~full, '#8a5430')
    d.fyll(full & ~d.ell(12.7, cy + .8, 10.2, 10.2), '#f6d8a0'); d.fyll(full & ~d.ell(11.3, cy - .8, 10.2, 10.2), '#b47a42')
    inn = d.ell(12, cy, 8.4, 8.4); d.fyll(inn, '#fff0d2'); d.fyll(inn & ~d.ell(12.5, cy + .8, 8.3, 8.3), '#dcb880'); d.fyll(inn & d.rekt(0, cy + 3, 24, 9), '#f8e2b8')
    return d.bild()


def dot():
    d = Duk(7, 7); m = d.ell(3.5, 3.5, 2.6, 2.6); d.kontur(m, '#5a1c26'); d.fyll(m, '#e8503e'); d.px('#b83038', (4, 5), (5, 4), (5, 5), (3, 5)); d.px('#ffd0c0', (2, 2)); d.px('#ff9080', (3, 2), (2, 3)); return d.bild()


def bar_bg():
    d, i = bas(16, 8, 2, '#46281c', '#5a3a2a'); d.fyll(kant(i, 't'), '#3a2018'); d.fyll(kant(i, 'b'), '#74503a'); return d.bild()


def bar_fill():
    d = Duk(16, 8)
    for y, c in enumerate(('#eefcb8', '#c2ec7c', '#a4d85c', '#a4d85c', '#82be48', '#5e9c3c')): d.fyll(d.rekt(0, 1 + y, 16, 1), c)
    d.fyll(d.rekt(15, 2, 1, 5), '#5e9c3c'); d.bort((0, 1), (15, 1), (0, 6), (15, 6)); return d.bild()


KORT = {'card': ('#7c4a2a', '#fff3da', '#dcb880', '#d84a40', '#ae3038', '#fff4e2'), 'card_today': ('#8a5a1c', '#fff8cc', '#eebc44', '#f6c848', '#dc9e30', '#ffffff'),
        'card_taken': ('#7a6e66', '#e8e0d2', '#c4b8a6', '#a89c8e', '#90857a', '#d8cec0'), 'card_big': ('#5e3814', '#fff6d6', '#eebc44', '#7a4eaa', '#563480', '#ffe478')}


def card(k):
    ko, y, s, b1, b2, st = KORT[k]; d, i = bas(30, 40, 4, ko, y); d.fyll(kant(i, 'r'), s)
    d.fyll(i & d.rekt(0, 34, 30, 6), b1); d.fyll(i & d.rekt(0, 34, 30, 1), st); d.fyll(i & d.rekt(0, 38, 30, 1), b2)
    for x in range(3, 28, 4): d.px(st, (x, 36), (x + 1, 37), (x - 1, 37))
    d.fyll(kant(i, 't'), '#ffffff' if k != 'card_taken' else '#f4eee2')
    if k in ('card_today', 'card_big'):
        j = inat(i); q = j & ~inat(j) & d.rekt(0, 0, 30, 34); d.fyll(q, '#f6c848'); d.fyll(kant(i, 'l') & d.rekt(0, 3, 9, 31), '#ffe478'); d.fyll(kant(i, 'r') & d.rekt(0, 3, 30, 31), '#dc9e30'); glimt(d, (25, 5))
    if k == 'card_big':
        for x, yy in ((4, 29), (25, 29)): d.px('#a474d0', (x, yy), (x - 1, yy), (x + 1, yy), (x, yy - 1), (x, yy + 1)); d.px('#ffe478', (x, yy))
    if k == 'card_taken': d.form(d.kap([(9, 19), (13, 23.4), (21.4, 13.4)], 2), 'gron')
    return d.bild()


def tension_bg():
    d = Duk(20, 120); m = rund(18, 116, 1, 2, 4, 20, 120); d.form(m, 'tra', platt=.3, rund=3)
    for y in range(8, 112, 9): d.px('#a0683a', (2, y), (2, y + 1), (2, y + 2), (17, y + 4), (17, y + 5)); d.px('#e6b476', (3, y + 5), (3, y + 6), (16, y))
    d.fyll(d.rekt(5, 5, 10, 110), '#46281c'); d.fyll(d.rekt(6, 6, 8, 108), '#4a3026'); d.fyll(d.rekt(6, 6, 8, 2), '#2e1a18')
    for k in range(11):
        y = min(113, 6 + round(10.8 * k)); n = 2 if k % 5 == 0 else 1; d.px('#6e4028', *[(4 - i, y) for i in range(n)], *[(15 + i, y) for i in range(n)])
    for x, y in ((2, 4), (16, 4), (2, 114), (16, 114)): d.px('#fff0a0', (x, y)); d.px('#e0ac3c', (x + 1, y), (x, y + 1)); d.px('#8a5a20', (x + 1, y + 1))
    s = d.mjuk([(1.4, 3), (4, .8), (10, .6), (16, .8), (18.6, 3), (15, 3.4), (12, 5), (9, 3.4), (6, 4.8), (4, 3.2)]); d.fyll(s, '#fffaf0'); d.fyll(kant(s, 'b'), '#cddce6')
    return d.bild()


def reel_btn(ned=False):
    t = 2 if ned else 0; d = Duk(64, 40); al = rund(64, 40 - t, 0, t, 8, 64, 40); d.fyll(al, '#46281c'); ai = inat(al); d.fyll(ai, '#7a4a2a'); d.fyll(kant(ai, 'b'), '#5a341e')
    f = inat(rund(64, 36, 0, t, 8, 64, 42)[:40]); d.fyll(f, '#c98e52')
    for y in range(40):
        k = (y - t - 1) % 8
        for x in range(64):
            if not f[y, x]: continue
            u = (x + (y - t) // 8 * 7) % 16; c = '#e0ae70' if k == 0 else '#7a4a2a' if k == 7 else '#a86e3c' if k == 6 else None
            for r, s, l, q in ADER[(y - t - 1) // 8 % 2]:
                if r == k and s <= u < s + l: c = '#b47a42' if q == 'm' else '#d6a066'
            if c: d.px(c, (x, y))
    d.fyll(kant(f, 't'), '#f6d8a0'); d.fyll(kant(f, 'b'), '#8a5430')
    x, y = 32, 17.5 + t; d.form(d.ell(x, y, 16.2, 16.2), 'gron', rund=3); d.form(d.ell(x, y, 13.2, 13.2), 'sten', rund=3)
    d.fyll(d.ell(x, y, 10.2, 10.2), '#383a48')
    for r, c in ((9.4, '#7cb4e0'), (8.2, '#4c8cc8'), (7, '#7cb4e0'), (5.8, '#4c8cc8')): d.fyll(d.ell(x, y, r, r), c)
    sk = d.poly([(x, y), (x + 14, y - 6), (x + 14, y + 14), (x - 6, y + 14)]) & d.ell(x, y, 9.4, 9.4) & ~d.ell(x, y, 4.4, 4.4); d.ton(sk, -.22)
    d.form(d.ell(x, y, 4, 4), 'sten')
    for i in range(6): a = i * math.pi / 3 + (.5 if ned else 0); d.px('#383a48', (int(x + 11.7 * math.cos(a)), int(y + 11.7 * math.sin(a))))
    sx, sy = (1, 1) if ned else (1, -1); ex, ey = x + 11 * sx, y + 9 * sy
    d.form(d.kap([(x, y), (ex, ey)], 1.4), 'sten', bias=-.1); d.form(d.ell(x, y, 2.3, 2.3), 'guld'); d.form(d.ell(ex, ey, 4, 4), 'rod'); d.px('#ffffff', (int(ex) - 2, int(ey) - 2)); d.px('#ffffff', (22, 9 + t), (23, 8 + t), (24, 7 + t))
    return d.bild()


def build():
    out = {}; man = {}
    def add(n, im, **kw):
        check_alpha(im, n); out[n] = im; man[n] = dict(file=save(im, 'ui/%s.png' % n), w=im.width, h=im.height, frames=1, fps=1, **kw)
        if 'slice' in kw and not kw.get('tile'): b = stretch_ok(im, kw['slice']); assert not b, (n, b[:6])
    for n, f, s in (('paper', paper, 10), ('wood', wood, 8), ('knit', knit, 10), ('ice', ice, 10)): add('panel_' + n, f(), slice=s, tile=True)
    add('panel_dark', dark(), slice=8); add('ribbon', ribbon(), slice=12); add('bubble', bubble(), slice=10)
    for k in BTN: add('btn_' + k, button(k), slice=8); add('btn_%s_down' % k, button(k, True), slice=8)
    add('btn_round', btn_round()); add('btn_round_down', btn_round(True)); add('dot', dot()); add('bar_bg', bar_bg(), slice=3); add('bar_fill', bar_fill(), slice=3)
    for k in KORT: add(k, card(k))
    add('tension_bg', tension_bg()); add('reel_btn', reel_btn()); add('reel_btn_down', reel_btn(True))
    return out, man
