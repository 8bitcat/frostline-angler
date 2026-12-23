# -*- coding: utf-8 -*-
"""Isen, hålen, saxarna, vattnet och de nio bottnarna – omritade 2026-12-23."""
from n_bas import *

VATTEN = {   # ytan → djupet
    'z1': ['#7ed0ea', '#64bfe2', '#51aedb', '#439fd2', '#3a90c6', '#3180b8', '#2a70a8'],
    'z2': ['#6cb8ae', '#58a69c', '#4a9689', '#3f8678', '#357567', '#2d6458', '#26544c'],
    'z3': ['#3f86c0', '#3275b0', '#28649e', '#21548a', '#1c4574', '#1a375f', '#1a2b4c'],
    'z4': ['#6fb0d4', '#619fc6', '#558fb8', '#4c80aa', '#46729c', '#41658e', '#3b587e'],
    'z5': ['#b4ecf4', '#98dff0', '#7dd1ea', '#66c1e2', '#54b0d9', '#459fce', '#398dbf'],
    'z6': ['#45457c', '#393668', '#322b5c', '#2d2450', '#281f46', '#231b3b', '#1e1830'],
    'z7': ['#a6e2d2', '#88d2c6', '#70c1ba', '#5cafae', '#4c9ca2', '#408a94', '#367884'],
    'z8': ['#74bcae', '#5ea99e', '#4d968c', '#42847a', '#3a7269', '#34605a', '#2e4f4c'],
    'z9': ['#37708c', '#2c5d7a', '#264b67', '#223c55', '#202f45', '#1e2538', '#1c1c2c'],
}


def vatten(z, i):
    R = VATTEN[z]; H_ = 300; im = new(W, H_); f = [vag(i * 20 + k, 4, 1.7) for k in range(8)]; g = [vag(i * 31 + k, 4, 1.2) for k in range(8)]
    gr = [0, 15, 42, 78, 122, 172, 226, 999]
    for y in range(H_):
        for x in range(W):
            k = 0
            while y > gr[k + 1] + f[k](x) * (1 + k * .5): k += 1
            c = R[k]
            d = gr[k + 1] + f[k](x) * (1 + k * .5) - y
            if 0 <= d < 3 + g[k](x) and k < 6: c = mix(R[k], R[k + 1], .5)            # en mellanton gör övergången mjuk utan raster
            px(im, x, y, c)
    r = random.Random(i + 70)                                                      # ljusstrimmor som silar ned från isen
    styrka = {'z6': .07, 'z9': .08, 'z3': .1}.get(z, .16)
    for q in range(7):
        x0 = r.randrange(W); br = r.randint(5, 13); L_ = r.randint(90, 190)
        for y in range(4, L_):
            t = y / L_; b = br * (1 + t * .8); s = styrka * (1 - int(t * 4) / 4)
            for x in range(int(b)): pxw(im, x0 + y * .28 + x, y, mix(getw(im, x0 + y * .28 + x, y), '#fff8ec', s))
    for q in range(26):                                                             # glitter: korta vågstreck, tätast uppe
        y = int(4 + 130 * r.random() ** 2.2); x = r.randrange(W); w = r.randint(3, 9); c = mix(getw(im, x, y), '#fff8ec', .32 * (1 - y / 170))
        for k in range(w): pxw(im, x + k, y + (1 if k in (0, w - 1) else 0), c)
    return im


FH = 170      # bilden är 170 hög; marken ligger längst ned och höga växter får plats uppåt
class Botten:
    """Botten: tre avlägsna åsar i vattnets egna toner, sedan marken och växterna. y = 119 är skärmens knapprad."""
    def __init__(s, z, i): s.z = z; s.R = VATTEN[z]; s.im = new(W, FH); s.i = i; s.r = random.Random(900 + i)
    def as_(s, y, A_, c, seed, topp=None):
        f = vag(seed, 5, A_)
        for x in range(W):
            t = y + 50 + f(x)
            for yy in range(int(t), FH): px(s.im, x, yy, topp if topp and yy < t + 1 else c)
        return f
    def mark(s, y, A_, ton, seed, prick=60):
        f = vag(seed, 5, A_); s.f = lambda x: y + 50 + f(x); g = vag(seed + 3, 5, 1.6)
        for x in range(W):
            t = s.f(x)
            for yy in range(int(t), FH):
                d = yy - t; c = ton[0] if d < 1 else ton[1] if d < 4 + g(x) else ton[2] if d < 11 + g(x + 40) * 1.5 else ton[3] if d < 20 + g(x + 90) * 2 else ton[4]
                px(s.im, x, yy, c)
        for q in range(prick):                                                       # småsten och räfflor
            x = s.r.randrange(W); yy = int(s.f(x) + 3 + s.r.random() * 24)
            if yy < FH:
                c = getw(s.im, x, yy); w = s.r.randint(2, 6)
                if q % 3: 
                    for k in range(w): pxw(s.im, x + k, yy, dk(c, .16))
                else: pxw(s.im, x, yy, lt(c, .35)); pxw(s.im, x + 1, yy, dk(c, .3)); pxw(s.im, x, yy + 1, dk(c, .3))
    def y(s, x): return int(s.f(x))
    def blad(s, x, hh, sv, ton, bred=1, fas=0., y=None):
        """Ett växande blad: svajar, ljus vänsterkant."""
        y = s.y(x) + 1 if y is None else y
        for q in range(hh):
            t = q / hh; xx = x + math.sin(t * 2.6 + fas) * sv * t; b = max(1, round(bred * (1 - t * .7)))
            for k in range(b + 1): pxw(s.im, xx + k, y - q, ton[0] if k == 0 and t > .3 else ton[1] if k < b else ton[2])
    def tuva(s, x, hh, n, ton, sprid=1.):
        for k in range(n):
            a = (k - (n - 1) / 2) / n * 2 * sprid; hk = int(hh * (1 - abs(a) * .35) * s.r.uniform(.75, 1))
            for q in range(hk): t = q / hk; pxw(s.im, x + k - n // 2 + a * t * t * hh * .4, s.y(x) + 1 - q, ton[2] if t < .3 else ton[1] if t < .7 else ton[0])


ST = {'ljus': ('#d8d4c0', '#aeb0a8', '#7f8a94', '#586678'), 'bla': ('#7fa8c8', '#55809f', '#3b5e84', '#2a4264'), 'mork': ('#5a6a9a', '#3e4a78', '#2c345c', '#201f40'),
      'gron': ('#9cb890', '#6f9480', '#4c6f68', '#345050'), 'is': ('#fffdf6', '#d4eef4', '#9cd0e6', '#66a8cc')}


def botten(z, i):
    b = Botten(z, i); im, r, R = b.im, b.r, b.R
    b.as_(44, 9, mix(R[4], R[5], .5), i * 7 + 1); b.as_(66, 7, mix(R[5], R[6], .4), i * 7 + 2, mix(R[4], R[5], .4)); b.as_(80, 5, mix(R[6], '#1c1a30', .12), i * 7 + 3, mix(R[5], R[6], .3))
    if z == 'z1':
        b.mark(92, 4, ('#f2e4b8', '#dccb9a', '#b8ae8c', '#8e9088', '#6c7680'), 3, 90)
        for x, rx, ry in ((30, 11, 7), (43, 6, 4), (140, 14, 9), (156, 7, 5), (236, 10, 7)): sten(im, x, b.y(x) + 5, rx, ry, ST['ljus'], x, ('#a8c860', '#6f9a48'))
        for x in range(8, W, 19): b.tuva(x, r.randint(8, 17), r.randint(3, 6), ('#cbe070', '#86b84a', '#4c7a3a'))
        for x, hh in ((88, 40), (93, 32), (99, 46), (190, 36), (196, 48), (203, 30)): b.blad(x, hh, 5, ('#b4d860', '#74a844', '#477838'), 1, x)
        for x in (64, 118, 174, 220):                                               # snäckor och en kräfta
            y = b.y(x) + 3; grid(im, x, y - 3, ['.aab.', 'abcbd', 'abcbd', '.ddd.'], {'a': '#ffe6d0', 'b': '#f0b898', 'c': '#d08a70', 'd': '#8a5a50'})
        kx = 118 + 58; y = b.y(kx) + 1; grid(im, kx + 10, y - 5, ['aa......aa', '.a.b..b.a.', '.aaaccaaa.', '..acccca..', '.a.a..a.a.'], {'a': '#e07050', 'b': '#2a1c1e', 'c': '#b84a38'})
    elif z == 'z2':
        for q in range(26): x = r.randrange(W); b.f = lambda x: 138; b.blad(x, r.randint(60, 140), 3, (mix(R[4], '#8ab060', .3),) * 3, 1, q)
        b.mark(98, 3, ('#8ca04c', '#66783a', '#4a5830', '#363e28', '#282c22'), 4)
        for q in range(20):
            x = int(q * W / 20 + r.randint(-4, 4)); hh = r.randint(70, 150); b.blad(x, hh, r.choice((-4, 3, 5)), ('#d2e478', '#8cb848', '#4e7a34'), 2, q)
            if q % 3 == 0:                                                         # kaveldun
                t = .8; xx = x + math.sin(t * 2.6 + q) * 3 * t; y = b.y(x) - int(hh * t)
                for k in range(11): pxw(im, xx, y - k, '#c07a48'); pxw(im, xx + 1, y - k, '#9a5a34'); pxw(im, xx + 2, y - k, '#6a3a26')
        for x in range(4, W, 13): b.tuva(x, r.randint(12, 26), r.randint(4, 7), ('#c0dc68', '#74a040', '#3e6430'), 1.4)
        for x in (52, 150, 226): sten(im, x, b.y(x) + 6, 9, 6, ST['gron'], x, ('#a8c860', '#6f9a48'))
        for x in (24, 108, 190):                                                   # näckrosblad på väg upp
            y = b.y(x) - 30; ell(im, x, y, 7, 2.2, '#4e7a34', True); ell(im, x - 1, y - .7, 6, 1.4, '#9cc858', True)
    elif z == 'z3':
        b.mark(98, 3, ('#6a86b4', '#46608e', '#33476e', '#263453', '#1c243e'), 5)
        for x, rx, ry in ((22, 24, 18), (52, 11, 8), (112, 16, 12), (132, 9, 6), (196, 30, 23), (232, 13, 10), (252, 8, 5)): sten(im, x, b.y(x) + 8, rx, ry, ST['bla'], x, ('#7fb088', '#4a7a6c'))
        for k in range(46):                                                        # den sjunkna stocken
            y = b.y(74) - 7 + k * .16
            for q in range(7): pxw(im, 66 + k, y + q, ('#a8846a', '#8a6650', '#8a6650', '#6c4c42', '#6c4c42', '#4e3638', '#3a2a34')[q])
            if k % 9 == 4: pxw(im, 66 + k, y + 2, '#4e3638'); pxw(im, 67 + k, y + 3, '#4e3638')
        ell(im, 66, b.y(74) - 3.5, 2.6, 4, '#c8a484'); ell(im, 66, b.y(74) - 3.5, 1.4, 2.4, '#8a6650')
        for x, hh in ((86, 22), (90, 15), (150, 30), (154, 22), (159, 34), (244, 24)): b.blad(x, hh, 4, ('#6a9a98', '#42706e', '#2c4c56'), 1, x)
    elif z == 'z4':
        b.mark(96, 4, ('#f2f6f4', '#cfdde4', '#a8bece', '#8198b2', '#5e7496'), 6, 110)
        for x, rx, ry in ((36, 12, 8), (124, 9, 6), (208, 15, 10), (226, 7, 5)): sten(im, x, b.y(x) + 5, rx, ry, ('#fffdf6', '#dfe6ea', '#a9bccc', '#7890ac'), x)
        for x, hh in ((14, 26), (60, 34), (72, 20), (100, 30), (150, 38), (162, 24), (188, 28), (246, 34)):      # silverormbunkar
            for q in range(hh):
                t = q / hh; xx = x + math.sin(t * 2 + x) * 2; y = b.y(x) - q; pxw(im, xx, y, '#e8f4f8' if t > .5 else '#b4d0e2')
                if q % 3 == 1 and q > 3:
                    L_ = int((1 - t) * 6) + 1
                    for k in range(1, L_ + 1): pxw(im, xx - k, y - k // 2, '#fffdf6' if k == L_ else '#c4dcea'); pxw(im, xx + k, y - k // 2, '#8fb2cc')
        for q in range(16): 
            x, y = r.randrange(W), r.randint(60, 140); pxw(im, x, y, '#fffdf6')
            for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)): pxw(im, x + a, y + c, mix(getw(im, x + a, y + c), '#fffdf6', .45))
    elif z == 'z5':
        b.mark(98, 3, ('#fffdf6', '#d6f0f6', '#a4d8ea', '#74badb', '#4c98c4'), 7, 70)
        def kristall(x, hh, br, lut):
            y = b.y(x) + 3
            for q in range(hh):
                t = q / hh; w = br * (1 if t < .72 else (1 - t) / .28); xx = x + lut * q
                for k in range(int(-w), int(w) + 1): pxw(im, xx + k, y - q, '#fffdf6' if k < -w * .4 else '#c4eef6' if k < w * .1 else '#86cfe8' if k < w * .7 else '#4c9cc8')
            for q in range(hh): t = q / hh; w = br * (1 if t < .72 else (1 - t) / .28); pxw(im, x + lut * q + int(w) + 1, y - q, '#2f78ac'); pxw(im, x + lut * q - int(w) - 1, y - q, '#5aa8d0')
        for x, n in ((26, 5), (84, 3), (150, 6), (212, 4), (250, 3)):
            for k in range(n): kristall(x + (k - n / 2) * 7, r.randint(16, 30) + (18 if k == n // 2 else 0), r.choice((2, 3)), (k - n / 2) * .14)
        for x0 in (58, 116, 184):                                                   # källorna bubblar
            for k in range(-6, 7): pxw(im, x0 + k, b.y(x0) + (1 if abs(k) < 4 else 0), '#2f78ac')
            for k in range(8):
                y = b.y(x0) - 5 - k * 11; x = x0 + math.sin(k * 1.4) * 3; q = 1 + k // 3
                ell(im, x, y, q + .6, q + .6, '#e4fafc', True); 
                if q > 1: ell(im, x + .4, y + .4, q - .4, q - .4, mix(R[4], '#e4fafc', .3), True); pxw(im, x - 1, y - 1, '#fffdf6')
    elif z == 'z6':
        for x0, br, hh in ((-6, 34, 70), (74, 22, 48), (150, 30, 82), (222, 24, 56)):    # klippor vid avgrunden
            n = PNoise(x0 + 90, W, 5)
            for x in range(x0 - br, x0 + br):
                t = abs(x - x0) / br; z_ = hh * (1 - t ** 2.2) - n(x % W, 3) * 7
                for y in range(int(FH - z_), FH):
                    k = (x - x0) / br; d = y - (FH - z_)
                    pxw(im, x, y, '#6a5a9c' if d < 1.5 else '#463c74' if k < -.35 + n(x % W, y) * .4 else '#352c5c' if k < .3 else '#282148')
                    if (y + int(n(x % W, 9) * 6)) % 11 == 0 and d > 3: pxw(im, x, y, '#231c40')
        b.mark(108, 2, ('#5a4c8c', '#3e3468', '#2e264e', '#241e3e', '#1c1a30'), 8)
        for q in range(22):                                                        # lysande svampar
            x = q * 12 + r.randint(-3, 3); y = next((yy for yy in range(FH) if getw(im, x, yy)[:3] in ((0x6a, 0x5a, 0x9c), (0x5a, 0x4c, 0x8c))), 158); hh = r.randint(3, 8); L_ = ('#c8ffb0', '#7ce08a', '#3e9a78') if q % 2 else ('#ffd4ff', '#d08cf4', '#8a54c4')
            ell(im, x + .5, y - hh, 6, 4.6, mix(getw(im, x, y - hh - 5), L_[1], .22), True)
            for k in range(hh): pxw(im, x, y - k, L_[2])
            for k in range(-2, 4): pxw(im, x + k, y - hh, L_[1] if k < 2 else L_[2])
            for k in range(-1, 3): pxw(im, x + k, y - hh - 1, L_[0] if k < 1 else L_[1])
    elif z == 'z7':
        b.mark(94, 4, ('#f0e4bc', '#d2c8a0', '#a4ac98', '#76908e', '#547480'), 9, 90)
        for x, rx, ry in ((18, 17, 13), (40, 9, 6), (92, 22, 17), (118, 10, 7), (170, 12, 9), (222, 20, 15), (244, 9, 6)): sten(im, x, b.y(x) + 7, rx, ry, ('#c4d0d0', '#8ea4ac', '#667e90', '#465a72'), x, ('#b4c050', '#7a8c3a'))
        for x, hh in ((58, 36), (64, 48), (70, 30), (140, 40), (147, 52), (198, 34), (204, 46), (258, 38)): b.blad(x, hh, 5, ('#c8b44c', '#94883a', '#5e5c30'), 2, x)
        for x, c in ((52, '#f08a5a'), (130, '#e86a6a'), (184, '#f0b04c'), (234, '#e86a6a')):       # sjöstjärnor
            y = b.y(x) + 5; grid(im, x - 3, y - 4, ['...a...', '...a...', 'aabbbaa', '.abbbc.', '..bcb..', '.bc.cc.', '.c...c.'], {'a': lt(c, .35), 'b': c, 'c': dk(c, .3)})
        x = 156; y = b.y(x) + 2                                                      # ankaret
        for k in range(22): pxw(im, x, y - k, '#8a94a0'); pxw(im, x + 1, y - k, '#56606e')
        for k in range(-4, 6): pxw(im, x + k, y - 18, '#6c7684')
        for k in range(-7, 9): pxw(im, x + k, y - 6 + abs(k - .5) * -.55 + 5, '#7a8492'); pxw(im, x + k, y - 5 + abs(k - .5) * -.55 + 5, '#464e5c')
        ell(im, x + .8, y - 24, 2.6, 2.6, '#8a94a0'); ell(im, x + .8, y - 24, 1.2, 1.2, R[5])
    elif z == 'z8':
        for q in range(16):                                                        # bakre tång i dis
            x = int(q * W / 16 + r.randint(-3, 3)); b.f = lambda x: 142; c = mix(R[4], '#6a7a3a', .35); b.blad(x, r.randint(80, 140), 6, (lt(c, .1), c, dk(c, .1)), 2, q)
        b.mark(98, 4, ('#b4b080', '#8a8c68', '#646e5c', '#48544e', '#343e40'), 10)
        for q in range(11):                                                        # tångskogen: breda blad med blåsor
            x = int(q * W / 11 + r.randint(-5, 5)); hh = r.randint(80, 150); fas = q * 1.3; T = ('#d8c454', '#a08c38', '#665a2c') if q % 2 else ('#b8cc58', '#7c9440', '#4a5c30')
            for p in range(hh):
                t = p / hh; xx = x + math.sin(t * 4.2 + fas) * 5; y = b.y(x) - p; pxw(im, xx, y, T[1]); pxw(im, xx + 1, y, T[2])
                if p % 7 == 3:
                    s_ = 1 if (p // 7) % 2 else -1; L_ = int(9 * (1 - t * .5))
                    for k in range(1, L_): 
                        yy = y - k * .7 + (k / L_) ** 2 * 5; pxw(im, xx + s_ * k, yy, T[0] if k > 1 else T[1]); pxw(im, xx + s_ * k, yy + 1, T[1]); 
                        if k < L_ - 3: pxw(im, xx + s_ * k, yy + 2, T[2])
                if p % 14 == 7: ell(im, xx + .5, y, 1.7, 1.7, T[0], True); pxw(im, xx + 1, y + 1, T[2])
        for x, rx, ry in ((30, 12, 8), (106, 16, 11), (190, 11, 8), (240, 14, 10)): sten(im, x, b.y(x) + 6, rx, ry, ST['gron'], x, ('#e07a6a', '#a84a52'))
        for x in (62, 146, 214):                                                    # sjöborrar
            y = b.y(x) + 1; ell(im, x, y - 1, 4, 3.2, '#6a4a8c', True)
            for k in range(-5, 6, 2): pxw(im, x + k, y - 5 + abs(k) * .6, '#a884cc'); 
            pxw(im, x - 1, y - 3, '#c8a8e4'); pxw(im, x - 2, y - 2, '#a884cc')
    else:
        # valbenen: en lång båge av revben i dunklet
        for k in range(9):
            x = 96 + k * 11; hh = 40 - abs(k - 3.4) * 5.2
            for q in range(int(hh)):
                t = q / hh; xx = x + math.sin(t * math.pi * .62) * 9; pxw(im, xx, 100 - q, '#8fa4b0' if t > .3 else '#6a7f90'); pxw(im, xx + 1, 100 - q, '#4a5e72')
        b.mark(98, 4, ('#5a7488', '#3e5468', '#2e4054', '#243042', '#1c2232'), 11)
        for x in range(82, 200, 6): sten(im, x, b.y(x) + 2, 4, 3.4, ('#c4d0cc', '#8fa4b0', '#5e7486', '#3e5264'), x)
        sten(im, 214, b.y(214) + 6, 17, 13, ('#d4dcd4', '#9cb0b8', '#66808e', '#445a6c'), 5); ell(im, 220, b.y(214) - 5, 3.4, 2.8, '#1c2232'); ell(im, 208, b.y(214) - 3, 2, 2, '#2e4054')
        for x, rx, ry in ((16, 20, 15), (46, 10, 7), (252, 11, 8)): sten(im, x, b.y(x) + 8, rx, ry, ('#4e6a80', '#36506a', '#283a52', '#1e283c'), x)
        for x, y, q in ((40, 92, 6), (74, 62, 4), (236, 80, 7), (178, 58, 4)):          # lysande maneter
            for k in range(int(-q - 3), int(q + 4)):
                for j in range(int(-q), int(q)): 
                    if (k / (q + 3)) ** 2 + (j / q) ** 2 < 1: pxw(im, x + k, y + j, mix(getw(im, x + k, y + j), '#7ce8e0', .14))
            for j in range(q): 
                w = q * math.sqrt(1 - ((q - 1 - j) / q) ** 2)
                for k in range(int(-w), int(w) + 1): pxw(im, x + k, y - q // 2 + j, '#d4fff4' if k < -w * .3 and j < q * .7 else '#7ce0dc' if k < w * .5 else '#3f9cac')
            for k in range(-q + 2, q - 1, 2):
                for j in range(q + 3): pxw(im, x + k + math.sin(j * .8 + k), y - q // 2 + q + j, '#7ce0dc' if j < q - 1 else '#3f9cac')
    return im


def hal(k, ton=('#1a3462', '#142850', '#0f1c3c')):
    """Pimpelhålet 26×10: uppskottad snökant, blå iskant och mörkt vatten med en glimt som rör sig."""
    im = new(26, 10)
    ell(im, 13, 5.4, 12.6, 4.5, '#b9d2e2'); ell(im, 12.6, 4.9, 12.2, 4.3, '#fffdf6'); ell(im, 13, 5.2, 9.8, 3.3, '#8ccfe8'); ell(im, 13, 5.6, 9, 2.9, '#3e8abc'); ell(im, 13, 6, 8.4, 2.4, ton[0]); ell(im, 13, 6.5, 7, 1.6, ton[1])
    for i in range(3): px(im, 8 + i + k * 2, 5, '#a8e4f0')
    if k: px(im, 17 - k, 7, '#4fa6cf'); px(im, 18 - k, 7, '#4fa6cf')
    for x, y in ((2, 3), (22, 2), (4, 8), (20, 8)): px(im, x, y, '#dfeaf0')
    return im


def _zon(a): return vatten(a[1], a[0] + 1), botten(a[1], a[0] + 1)


def build(reg):
    # isen
    im = new(W, 46); f = [vag(50 + i, 4, 1.3) for i in range(8)]; r = random.Random(8)
    for x in range(W):
        for y in range(46):
            t = y + f[0](x) * .6; c = '#fbf7ee' if t < 7 else '#f3f4ef' if t < 17 + f[1](x) else '#e8eef0' if t < 28 + f[2](x) else '#dce8ee' if t < 38 + f[3](x) else '#cddfea'
            px(im, x, y, c)
    for i in range(30):                                                             # vinddrivna snövågor med skuggsida
        x0 = r.randrange(W); y = r.randint(3, 43); w = r.randint(9, 28)
        for k in range(w):
            z = math.sin(math.pi * k / w); pxw(im, x0 + k, y - z * 1.6, '#fffdf8'); pxw(im, x0 + k, y - z * 1.6 + 1, mix(getw(im, x0 + k, y), '#a9c6da', .42 if z > .3 else .2))
    for x0, y0, w in ((94, 6, 60), (196, 38, 54), (20, 41, 40)):                       # blank is som lyser igenom, med sprickor
        for k in range(w):
            z = math.sin(math.pi * k / w) * 3
            for q in range(int(z) + 1): pxw(im, x0 + k, y0 + q, '#b4dcec' if q else '#94c8de')
        for k in range(3, w - 4, 3): pxw(im, x0 + k, y0 + 1 + (k // 3) % 2, '#e8f8fc')
    for i in range(12): pxw(im, 74 + i * 5, 4 + i * .4 + (i % 2) * 2, '#bcd2e0'); pxw(im, 75 + i * 5, 4 + i * .4 + (i % 2) * 2, '#cfe0ea')      # spår från stugan
    for x in range(W):                                                               # skidspåret
        y = 40 + 2 * math.sin(x / W * TAU * 1 + 2)
        pxw(im, x, y, '#b9d0e0'); pxw(im, x, y + 3, '#b9d0e0'); pxw(im, x, y + 1, '#f6f8f6')
    reg.add('ice_top', im, 'ice')
    e = new(W, 14); g = vag(61, 6, 1.4); g2 = vag(62, 7, 1.2)                             # isens kant: genomskinlig is med bubblor, istappar under
    for x in range(W):
        n = 9 + g(x) * .9 + (2.6 if x % 11 in (4, 5) else 1.2 if x % 7 == 2 else 0)
        for y in range(14):
            if y > n: continue
            c = '#fffdf6' if y == 0 else '#dff4f8' if y < 2.6 + g2(x) * .4 else '#b0e0f0' if y < 5 + g2(x) else '#84cae6' if y < 8 else '#5eb0d8'
            if y > n - 1: c = '#4696c4'
            px(e, x, y, c)
    for i in range(30): x = r.randrange(W); y = r.randint(3, 7); pxw(e, x, y, '#f4fcfe'); pxw(e, x + 1, y + 1, '#6ebcdc') if i % 2 else None
    for x0 in (31, 118, 205):
        for q in range(7): pxw(e, x0 + (q * 2) // 3 + q % 2, 1 + q, '#fffdf6'); pxw(e, x0 + 1 + (q * 2) // 3 + q % 2, 1 + q, '#6ebcdc')
    reg.add('ice_edge', e, 'ice')

    h0 = [hal(k) for k in range(3)]
    reg.add('hole', strip(h0), 'ice', 3, 3, {'still': [0, 1, 1], 'ripple': [1, 2, 3]})
    m = new(26, 10)                                                                # platsen för nästa hål: en streckad ring i snön
    for i in range(20):
        a = i / 20 * TAU
        if i % 5 < 3: px(m, 13 + math.cos(a) * 9, 5.4 + math.sin(a) * 3.2, '#8fb4cc'); px(m, 13 + math.cos(a) * 9, 4.4 + math.sin(a) * 3.2, '#fffdf6')
    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): px(m, 13 + a, 5 + b, '#7ba2be')
    reg.add('hole_mark', m, 'ice')
    fr = []
    for k in range(5):
        q = new(26, 14); s_ = (k + 1) / 5
        ell(q, 13, 9.4, 5 + 7.4 * s_, 1.8 + 2.7 * s_, '#b9d2e2'); ell(q, 12.7, 8.9, 4.6 + 7.4 * s_, 1.6 + 2.7 * s_, '#fffdf6'); ell(q, 13, 9.4, 2.4 + 7 * s_, .8 + 2.4 * s_, '#8ccfe8'); ell(q, 13, 9.8, 1.6 + 6.8 * s_, .5 + 1.9 * s_, '#3e8abc' if k < 3 else '#1a3462')
        rr = random.Random(k)
        for i in range(8 if k < 4 else 3): x, y = 13 + rr.uniform(-10, 10), 6 - rr.random() * 5; px(q, x, y, '#fffdf6'); px(q, x + 1, y + 1, '#a8d4e8')
        fr.append(q)
    reg.add('hole_new', strip(fr), 'ice', 5, 8)

    def sax(k, frost=False):
        """Angeldonet: ett korslagt trästativ över hålet, rullen och den röda vimpeln (nere i vila, uppe vid napp)."""
        q = new(18, 26); T = ('#e8b878', '#c98e52', '#8a552f')
        for i in range(15): px(q, 2 + i, 23 - (1 if 4 < i < 11 else 0), T[0]); px(q, 2 + i, 24 - (1 if 4 < i < 11 else 0), T[2])
        for y in range(9, 23): px(q, 8, y, T[0]); px(q, 9, y, T[1]); px(q, 10, y, T[2])
        ell(q, 9.5, 18, 3.3, 3.3, '#5e6676'); ell(q, 9, 17.5, 2.4, 2.4, '#aab4c0'); px(q, 8, 16, '#fffdf6'); px(q, 9, 18, '#3a4050'); px(q, 13, 18, '#5e6676'); px(q, 13, 19, '#c23e3a')
        if k == 0:
            for i in range(6): px(q, 11 + i, 11 + i // 2, '#d0c8b8'); 
            for i in range(4): px(q, 14 + i % 3, 14 + i, '#e8604c'); px(q, 15 + i % 3, 14 + i, '#a83a38')
        else:
            for y in range(1, 10): px(q, 9, y, '#e8e0d0'); px(q, 10, y, '#a09888')
            w = (0, 1, 0, -1)[k]
            for y in range(6):
                for x in range(7 - abs(y - 2) // 2 - y // 3):
                    yy = 1 + y + (1 if (x + k) % 4 > 1 else 0); px(q, 11 + x, yy, '#ff9a84' if y == 0 or x == 0 else '#e8604c' if y < 4 else '#b03a3a')
        if frost:
            for x, y in ((8, 9), (9, 9), (7, 12), (8, 13), (6, 17), (7, 16), (12, 16), (3, 22), (4, 22), (12, 22), (13, 22), (14, 23), (9, 14), (16, 14), (15, 13)): px(q, x, y, '#e4f8fc'); px(q, x + 1, y, '#a8dcf0')
            for x, n in ((5, 3), (12, 2), (15, 2)): 
                for i in range(n): px(q, x, 24 + i - 1, '#c4ecf6')
        return outline(q)
    reg.add('tipup', strip([sax(k) for k in range(4)]), 'ice', 4, 6, {'wait': [0, 1, 1], 'bite': [1, 3, 6]}); reg.add('tipup_frozen', sax(0, True), 'ice')
    b = new(14, 14)
    for y in range(4, 13):
        w = 5.4 - (y - 4) * .16
        for x in range(int(7 - w), int(7 + w)): t = (x - 7) / w; px(b, x, y, '#e4e8ea' if t < -.6 else '#bcc6cc' if t < .05 else '#8e9aa6' if t < .6 else '#6a7684')
    for y in (6, 11): 
        for x in range(2, 12): px(b, x, y, dk(get(b, x, y), .25)) if get(b, x, y)[3] else None
    ell(b, 7, 4, 5.2, 1.8, '#5e6a78'); ell(b, 7, 4.2, 4.3, 1.2, '#7cc8e4'); grid(b, 4, 0, ['..a.a.', '.ab.ab', '.bb.bb', 'bb.bb.'], {'a': '#a8d8ee', 'b': '#4a90c0'})
    reg.add('bucket', outline(b), 'ice')

    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(9) as ex:                                              # nio zoner, en process var
        for z, (v, b_) in zip(VATTEN, ex.map(_zon, enumerate(VATTEN))): reg.add('water_' + z, v, 'water'); reg.add('floor_' + z, b_, 'water')
    ra = new(72, 150)                                                              # strålarna genom hålet
    for y in range(150):
        for x in range(72):
            t = y / 150; k = (x - 36) / (6 + y * .2)
            if abs(k) < 1 and math.sin(k * 7.5 + .6) > -.1 + t * .5: px(ra, x, y, A('#fff8e4', (150, 120, 90, 60, 30)[int(t * 4.99)] * (1 if abs(k) < .6 else .6)))
    reg.add('rays', ra, 'water', semi=True)
