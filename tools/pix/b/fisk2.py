# -*- coding: utf-8 -*-
"""Omritningen (Opus 5.6, 2026-12-23): alla 88 fiskar med en ny ritare. Artfärgerna (SPECIES) och kroppskurvorna (FORMS)
kommer från fish.py, men allt annat är nytt: större bild, fyra simrutor där kroppen böjer sig, sex toner i kroppen med
fjäll i kanterna, fenor med strålar och ljus kant, gällock, läppar och ögon med blänk.

    python tools/pix/b/build.py fish"""
import math, random
from lib import *
import fish as F1

SIZES = {'S': (24, 13), 'M': (34, 17), 'L': (44, 20), 'XL': (56, 26)}
FH = {'S': 1.45, 'M': 2.0, 'L': 2.6, 'XL': 3.3}          # fenornas höjd, i bildpunkter per enhet i FORMS
WARM = (0x2a, 0x1c, 0x2e)
VITT = col('n1')


def mx(a, b, t):
    a = col(a); b = col(b)
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3)) + (255,)


def dk(c, t=.25): return mx(c, WARM + (255,), t)
def lt(c, t=.3): return mx(c, VITT, t)


class Fisk:
    """En ruta av en fisk. u = 0 vid stjärtroten och 1 vid nosen, v = 0 vid ryggen och 1 vid buken."""

    def __init__(s, fid, form, sz, frame):
        s.sp = F1.SPECIES[fid]; s.sz = sz; s.frame = frame
        s.F = dict(F1.FORMS[form]); s.F.update(s.sp.get('geo') or {})
        s.W, s.H = SIZES[sz]
        s.rng = random.Random(fid)
        s.fh = FH[sz]
        s.sway = (0, 1, 0, -1)[frame] * {'S': .8, 'M': 1.1, 'L': 1.4, 'XL': 1.8}[sz]
        W, H, F = s.W, s.H, s.F
        s.x1 = W - 2                                       # nosen
        w = int(round((W - 2) * (F.get('wfrac') or 1) * (1.12 if F.get('wfrac') else 1)))
        s.tl = max(0, int(round(w * F['tail'] * 1.12)))
        s.x0 = s.x1 - w + 1 + s.tl                          # stjärtroten
        s.len = s.x1 - s.x0 + 1
        s.cy = H * F['cy']; s.hb = H * F['hb'] * (.97 if F.get('wfrac') else .92)
        s.im = new(W, H); s.bak = new(W, H)
        s.body = {}
        for x in range(s.x0, s.x1 + 1):
            u = s.u(x); c = s.c(u)
            t = c - s.hb * F1.interp(F['T'], u); b = c + s.hb * F1.interp(F['B'], u)
            if u > .93: k = (u - .93) / .07; t += k * .5; b -= k * .5     # rundad nos
            r = [y for y in range(1, H - 1) if t <= y + .5 <= b] or [int(c)]
            s.body[x] = (r[0], r[-1])

    def u(s, x): return (x + .5 - s.x0) / s.len
    def x(s, u): return int(round(s.x0 + u * s.len - .5))
    def c(s, u): return s.cy + s.sway * max(0., .55 - u) ** 1.5 * 2.2 if s.F['tt'] != 'eel' else s.cy + s.sway * 1.1 * math.sin((1 - u) * 5.2) * (1 - u)
    def v(s, x, y): t, b = s.body[x]; return (y + .5 - t) / (b - t + 1)
    def inne(s, x, y): return x in s.body and s.body[x][0] <= y <= s.body[x][1]
    def sida(s, u0=.05, u1=None):
        u1 = s.F['gill'] - .02 if u1 is None else u1
        for x in range(s.x0, s.x1 + 1):
            if u0 <= s.u(x) <= u1:
                for y in range(s.body[x][0], s.body[x][1] + 1): yield x, y, s.u(x), s.v(x, y)

    # ---------- fenorna ----------
    def fena(s, x, y, c, edge, ray):
        px(s.bak, x, y, lt(c, .28) if edge else dk(c, .22) if ray else c)

    def stjart(s):
        tt, sp = s.F['tt'], s.sp; c = sp.get('tail', sp['fin']); glow = sp.get('glowfins')
        if tt == 'eel':
            for x in range(max(1, s.x0 - 3), s.x0 + 1):
                d = s.x0 - x; m = s.c(0)
                for y in range(int(m - 1.2 + d * .3), int(m + 2.2 - d * .3)): px(s.bak, x, y, glow or c)
            return
        t, b = s.body[s.x0]; ph = (b - t + 1) / 2; m = (t + b + 1) / 2
        span = s.hb * s.F['span'] * (1.0 if s.sway == 0 else .8) * 1.12
        for x in range(max(1, s.x0 - s.tl), s.x0 + 1):
            d = min(1., (s.x0 - x) / max(1, s.tl)); mid = m + s.sway * .75 * d
            for y in range(1, s.H - 1):
                q = y + .5 - mid; a = abs(q)
                if tt == 'shark':
                    ut = ph + (span * (1.25 if q < 0 else .75) - ph) * d ** .9; inn = max(0., (d - .3) / .7) * ut * .86
                elif tt == 'fork':
                    ut = ph + (span - ph) * d ** .8; inn = max(0., (d - .42) / .58) * ut * .72
                elif tt == 'notch':
                    ut = ph + (span - ph) * d ** .75; inn = max(0., (d - .72) / .28) * ut * .4
                else:
                    ut = ph + (span * .95 - ph) * min(1., d * 1.8); inn = 0
                    if d > .55: ut *= math.sqrt(max(.05, 1 - ((d - .55) / .5) ** 2))
                if inn <= a <= ut:
                    kant = a > ut - 1 or (d > .85 and s.sz != 'S')
                    stral = int(a / max(1., ut) * (3 if s.sz in 'SM' else 5)) % 2 == 1 and d > .2
                    if glow and kant: px(s.bak, x, y, glow)
                    else: s.fena(x, y, c, kant and q < 0, stral or (kant and q > 0))

    def ryggfena(s, u0, u1, hh, stil):
        c = s.sp.get('dfin', s.sp['fin']); glow = s.sp.get('glowfins'); xa, xb = s.x(u0), s.x(u1); n = max(1, xb - xa)
        for x in range(xa, xb + 1):
            if x not in s.body: continue
            t = (x - xa) / n; i = xb - x
            if stil == 'spiny': k = (.5 + .55 * math.sin(math.pi * min(1, .25 + t * .8))) * (1 if i % 3 != 1 else .66)
            elif stil == 'sail': k = .55 + .5 * math.sin(math.pi * (.15 + t * .75))
            elif stil == 'peak': k = (.4 + t * .95) if t < .8 else 1.1 - (t - .8) * 2.2
            elif stil in ('low', 'fringe'): k = min(1, .5 + t * 4, .5 + (1 - t) * 4)
            else: k = .45 + t * .75 if t < .75 else 1.0 - (t - .75) * 1.8
            hgt = max(1, int(round(hh * s.fh * .8 * k)))
            for q in range(1, hgt + 1):
                y = s.body[x][0] - q; xx = x - (q // 3 if stil not in ('fringe', 'low') else 0)
                if y < 1: break
                top = q == hgt
                if glow and top: px(s.bak, xx, y, glow)
                else: s.fena(xx, y, c, top, i % 3 == (0 if stil == 'spiny' else 1))

    def bukfenor(s):
        c = s.sp.get('low', s.sp['fin']); glow = s.sp.get('glowfins'); F = s.F
        def ned(xa, xb, hh, sned=1):
            n = max(1, xb - xa)
            for x in range(xa, xb + 1):
                if x not in s.body: continue
                t = (x - xa) / n; hgt = max(1, int(round(hh * (.55 + .6 * t if t < .7 else 1.25 - (t - .7) * 1.6))))
                for q in range(1, hgt + 1):
                    y = s.body[x][1] + q
                    if y > s.H - 2: break
                    if glow and q == hgt: px(s.bak, x - q // 2 * sned, y, glow)
                    else: s.fena(x - q // 2 * sned, y, c, q == hgt, (xb - x) % 3 == 1)
        if F.get('anal'):
            u0, u1, hh = F['anal']; ned(max(s.x0, s.x(u0)), s.x(u1), hh * s.fh * .72, 0 if F['tt'] == 'round' else 1)
        if F.get('pelvic'):
            x = s.x(F['pelvic']); ned(x - (1 if s.sz == 'S' else 2 if s.sz in 'ML' else 4), x, 1.15 * s.fh * .8)
        if F.get('adip') and s.sp.get('adip', True):
            x = s.x(F['adip']); a = s.sp.get('dfin', s.sp['fin'])
            for dx, dy in ((0, 1), (-1, 1), (-1, 2)) if s.sz != 'S' else ((0, 1),):
                if x + dx in s.body: px(s.bak, x + dx, s.body[x + dx][0] - dy, a)

    # ---------- kroppen ----------
    def kropp(s):
        sp = s.sp; back, side, belly, shade = sp['back'], sp['side'], sp['belly'], sp.get('shade', sp['side'])
        fj = sp.get('scales', s.F['tt'] not in ('eel', 'round'))
        flat = s.F.get('flateyes')
        for x, (t, b) in s.body.items():
            u = s.u(x)
            for y in range(t, b + 1):
                v = s.v(x, y)
                if fj and u < s.F['gill']: v += (.045 if (x + 2 * (y % 2)) % 4 < 2 else -.045)
                if flat: c = lt(back, .14) if v < .2 else back if v < .5 else side if v < .82 else shade
                elif v < .13: c = lt(back, .2)
                elif v < .34: c = back
                elif v < .46: c = mx(back, side, .55)
                elif v < .68: c = side
                elif v < .88: c = belly
                else: c = mx(shade, belly, .25)
                px(s.im, x, y, c)
        if fj and s.sz != 'S':                                # fjällen: små bågar på sidan
            for x, y, u, v in s.sida(.06):
                if .3 < v < .72 and (x + 2 * (y % 2)) % 4 == 0: px(s.im, x, y, dk(get(s.im, x, y), .13))
        gl = sp.get('sheen')
        if gl and not flat:                                   # glansen längs sidan, bruten mot stjärten och huvudet
            for x in range(s.x0, s.x1 + 1):
                u = s.u(x); t, b = s.body[x]; n = b - t + 1
                if .1 < u < .72 and n >= 4 and not ((u < .24 or u > .6) and x % 3 == 0):
                    y = t + int(n * .4); px(s.im, x, y, mx(gl, get(s.im, x, y), .15))
                    if s.sz in ('L', 'XL') and .3 < u < .55: px(s.im, x, y + 1, mx(gl, get(s.im, x, y + 1), .5))

    def huvud(s):
        sp, F = s.sp, s.F; g = s.x(F['gill'])
        if F.get('nogill'): return
        n = s.body[g][1] - s.body[g][0] + 1; mid = (s.body[g][0] + s.body[g][1]) / 2
        for y in range(s.body[g][0] + 1, s.body[g][1]):       # gällocket: en mörk båge med ljus kant framför
            q = (y - mid) / max(1, n / 2); x = g - int(round((1 - q * q) * (1 if s.sz == 'S' else 1.6 if s.sz == 'M' else 2.4)))
            if s.inne(x, y): px(s.im, x, y, dk(get(s.im, x, y), .34))
            if s.sz != 'S' and s.inne(x + 1, y) and abs(q) < .75: px(s.im, x + 1, y, lt(get(s.im, x + 1, y), .3))
        if s.sz in ('L', 'XL'):                                # kinden
            for y in range(s.body[g][0], s.body[g][1] + 1):
                if .5 < s.v(g, y) < .7:
                    for x in range(g + 2, g + 5):
                        if s.inne(x, y): px(s.im, x, y, lt(get(s.im, x, y), .16))

    def brostfena(s):
        sp, F = s.sp, s.F; c = sp.get('low', sp['fin']); glow = sp.get('glowfins')
        x0 = s.x(F['gill']) - (1 if s.sz == 'S' else 2); t, b = s.body[x0]; y0 = t + int((b - t) * (.62 if not F.get('flateyes') else .5))
        L = {'S': 3, 'M': 4, 'L': 6, 'XL': 8}[s.sz] + (2 if F.get('bigpect') else 0); up = s.frame in (1, 2)
        for i in range(L):
            w = 1 + int(i * (.55 if F.get('bigpect') else .4)); 
            for j in range(w + 1):
                x, y = x0 - i, y0 + (i // 3 if up else i // 2) + j
                if not s.inne(x, y) and y > s.H - 2: continue
                px(s.im, x, y, glow if glow and i == L - 1 else dk(c, .38) if j == w else lt(c, .25) if j == 0 else c)

    def oga(s):
        sp, F = s.sp, s.F; iris = sp.get('iris', 'sv2'); pup = sp.get('pupil', 'ink')
        def boll(cx, cy, r):
            """r = 1 (S), 2 (M/L), 3 (XL och storögda)"""
            n = r + 2 if r < 3 else 5
            for j in range(n):
                for i in range(n):
                    if n > 3 and i in (0, n - 1) and j in (0, n - 1): continue
                    px(s.im, cx + i, cy + j, iris if n > 3 or (i, j) != (0, 0) else iris)
            p0 = 1; pn = n - 2 if n > 3 else 2
            for j in range(p0, p0 + pn):
                for i in range(p0, p0 + pn): px(s.im, cx + i, cy + j, pup)
            px(s.im, cx + 1, cy + 1, VITT)
            if sp.get('glassy') and n > 3: px(s.im, cx + n - 2, cy + n - 2, lt(iris, .4))
        if F.get('flateyes'):
            for k in F['flateyes']:
                x = s.x(k) - 1; y = s.body[x][0] - 1
                for i in range(-1, 3):
                    px(s.im, x + i, y, sp['back']); px(s.im, x + i, y + 1, sp['back'])
                px(s.im, x, y, iris); px(s.im, x + 1, y, 'ink'); px(s.im, x, y - 1, lt(sp['back'], .2)); px(s.im, x + 1, y - 1, lt(sp['back'], .2)); px(s.im, x, y, VITT)
            return
        x = s.x(F['eye'][0]); t, b = s.body[x]; y = t + int(round((b - t) * F['eye'][1]))
        if F.get('tinyeye'):
            for dx, dy, c in ((0, 0, pup), (1, 0, pup), (0, 1, pup), (1, 1, pup), (0, 0, VITT), (-1, 0, iris), (0, -1, iris), (-1, 1, iris)): px(s.im, x + dx, y + dy, c)
            return
        r = {'S': 1, 'M': 1, 'L': 2, 'XL': 2}[s.sz] + (1 if sp.get('bigeye') else 0)
        n = r + 2 if r < 3 else 5
        if s.sz == 'S' and F['tt'] == 'eel':
            px(s.im, x, y, 'ink'); px(s.im, x - 1, y, iris); return
        boll(x - n // 2, max(t + (0 if s.sz == 'S' else 1), y - n // 3), r)

    def mun(s):
        F, sp = s.F, s.sp; t, b = s.body[s.x1]; y = t + int(round((b - t) * min(.7, F['mouth'])))
        n = {'S': 2, 'M': 3, 'L': 4, 'XL': 5}[s.sz] + int(round(F.get('mlen', 0) * s.len * .55))
        for i in range(n):
            x = s.x1 - i; yy = y + (1 if i >= n - 1 and n > 3 else 0)
            if s.inne(x, yy): px(s.im, x, yy, dk(get(s.im, x, yy), .62))
        if s.sz != 'S':                                          # underläppen fångar ljus
            for i in range(1, n - 1):
                if s.inne(s.x1 - i, y + 1): px(s.im, s.x1 - i, y + 1, lt(get(s.im, s.x1 - i, y + 1), .3))
        if sp.get('teeth'):
            for i in range(0, n, 2):
                px(s.im, s.x1 - i, y + (1 if i % 4 else -1), VITT); px(s.im, s.x1 - i, y + 1, VITT)

    # ---------- mönstren (under gällocket och ögat) ----------
    def monster(s):
        for n, p in s.sp.get('pat', []):
            f = getattr(s, 'm_' + n, None)
            if f: f(**p)

    def P(s, x, y, c, t=1.):
        if s.inne(x, y): px(s.im, x, y, mx(get(s.im, x, y), c, t))

    def m_bands(s, n=6, c='ink', short=False, depth=None, wide=False):
        d = depth or (.62 if short else .8); bw = {'S': 1, 'M': 2, 'L': 2, 'XL': 3}[s.sz]
        for i in range(n):
            x0 = s.x(.1 + i * (s.F['gill'] - .16) / max(1, n - 1)); dd = d * (.82 if i % 2 else 1)
            for x in range(x0 - bw // 2, x0 - bw // 2 + bw):
                if x not in s.body: continue
                for y in range(s.body[x][0], s.body[x][1] + 1):
                    v = s.v(x, y); 
                    if v > dd or (v > dd - .16 and bw > 1 and x == x0 - bw // 2): continue
                    px(s.im, x + (1 if .3 < v < .6 and s.sz != 'S' else 0), y, mx(get(s.im, x, y), c, .55 if v < .14 else .82))

    def pts(s, n, r0, r1, u0=.08, u1=None, mind=3):
        cand = [(x, y) for x, y, u, v in s.sida(u0, u1) if r0 <= v <= r1]; s.rng.shuffle(cand); ut = []
        for x, y in cand:
            if all(abs(x - a) + abs(y - b) >= mind for a, b in ut): ut.append((x, y))
            if len(ut) >= n: break
        return ut

    def m_spots(s, c, n=10, rows=(.2, .7), front=False):
        big = s.sz in ('L', 'XL')
        for i, (x, y) in enumerate(s.pts(int(n * 1.35), *rows, u0=.45 if front else .06, mind=3 if s.sz == 'S' else 4)):
            s.P(x, y, c)
            if big: s.P(x + 1, y, c, .8 if i % 3 else 1)
            if s.sz == 'XL' and i % 2: s.P(x, y + 1, c, .8); s.P(x + 1, y + 1, c, .6)

    def m_redspots(s, c, n=4):
        for x, y in s.pts(n + 1, .42, .62, mind=5):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): s.P(x + dx, y + dy, 'y1', .55)
            s.P(x, y, c)

    def m_speckle(s, c, n=10):
        for x, y in s.pts(int(n * 1.8), .04, .68, u1=.92, mind=2): s.P(x, y, c, .8)

    def m_mottle(s, c, n=6):
        for i, (x, y) in enumerate(s.pts(n + 2, .05, .7, u1=.9, mind=4 if s.sz in 'SM' else 5)):
            form = ((0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (-1, 1)) if s.sz != 'S' else ((0, 0), (1, 0))
            for dx, dy in form[:3 + i % 4]: s.P(x + dx, y + dy, c, .62)

    def m_marble(s, c, n=10):
        for i, (x, y) in enumerate(s.pts(n, .06, .7, u1=.9, mind=5)):
            for k in range(3 + i % 3): s.P(x + k, y + (k + i) % 2, c, .7)

    def m_blotch(s, c, n=4):
        for i in range(n + 1): 
            x = s.x(.14 + i * .56 / n)
            for dx in (0, 1): 
                y = s.body[x][0] + int((s.body[x][1] - s.body[x][0]) * .46); s.P(x + dx, y, c, .8); s.P(x, y - 1, c, .5)

    def m_rowspots(s, c, n=5):
        for i in range(n + 2):
            x = s.x(.1 + i * .7 / (n + 1)); t, b = s.body[x]; s.P(x, (t + b) // 2, c); s.P(x + 1, (t + b) // 2, c, .6)

    def m_stripe(s, c):
        for x in range(s.x(.06), s.x(s.F['gill'] - .03) + 1):
            t, b = s.body[x]; y = t + int((b - t + 1) * .42); s.P(x, y, c, .9); s.P(x, y + 1, lt(c, .4), .5)

    def m_lateral(s, c):
        for x in range(s.x(.02), s.x(s.F['gill'] - .02) + 1):
            u = s.u(x); t, b = s.body[x]; y = t + int((b - t + 1) * (.5 - .16 * max(0, (u - .45) / .4))); s.P(x, y, c, .75 if x % 4 else .4)

    def m_shoulder(s, c):
        x = s.x(s.F['gill'] - .12); t, b = s.body[x]; y = t + int((b - t) * .42)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)): s.P(x + dx, y + dy, c, .85)

    def m_sun(s, c, c2):
        x = s.x(.45); t, b = s.body[x]; y = (t + b) // 2
        for dx in range(-3, 4):
            for dy in range(-2, 3):
                r = abs(dx) + abs(dy); 
                if r <= 1: s.P(x + dx, y + dy, c2)
                elif r == 2 or (r == 3 and (dx == 0 or dy == 0)): s.P(x + dx, y + dy, c, .85)

    def m_moon(s, c, c2):
        x = s.x(.42); t, b = s.body[x]; y = (t + b) // 2 - 1
        for dx, dy, k in ((0, -2, c2), (1, -2, c2), (-1, -1, c), (0, -1, c), (-1, 0, c), (-1, 1, c), (0, 1, c), (0, 2, c2), (1, 2, c2), (2, 2, c2)): s.P(x + dx, y + dy, k)

    def m_reeds(s, c, c2):
        for i in range(9):
            x = s.x(.08 + i * .075)
            for y in range(s.body[x][0], s.body[x][1]):
                v = s.v(x, y)
                if v < (.8 if i % 2 else .58): s.P(x + (1 if v > .45 else 0), y, c, .75)
            s.P(x + 1, s.body[x][0] + 1, c2, .7)

    def m_rivets(s, c, c2):
        for i in range(6):
            x = s.x(.12 + i * .11); t, b = s.body[x]
            for q in (.3, .66): y = t + int((b - t) * q); s.P(x, y, c); s.P(x + 1, y + 1, c2, .6)

    def m_glowdots(s, c, c2, n=5, low=False):
        for i in range(n):
            x = s.x(.14 + i * .58 / max(1, n - 1)); t, b = s.body[x]; y = t + int((b - t) * (.78 if low else .5))
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): s.P(x + dx, y + dy, c, .45)
            s.P(x, y, c2)

    def m_stars(s, c, c2, n=4):
        for i, (x, y) in enumerate(s.pts(n, .2, .75, mind=6)):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): s.P(x + dx, y + dy, c, .75 if i % 2 == 0 else .3)
            s.P(x, y, c2)

    def m_aurora(s):
        ton = ['a2', 'a3', 'w3', 'p2', 'p3']
        for x, y, u, v in s.sida(.02):
            k = v * 4.2 + .9 * math.sin(x * .42) + .4 * math.sin(x * .9)
            if .1 < v < .84: s.P(x, y, ton[int(max(0, min(4, k)))], .82)

    def m_frost(s, c, c2, n=6):
        for i, (x, y) in enumerate(s.pts(n, .1, .7, mind=5)):
            s.P(x, y, c); 
            if s.sz != 'S':
                for dx, dy in ((1, 1), (-1, -1), (1, -1), (-1, 1)): s.P(x + dx, y + dy, c2, .7 if i % 2 else 0)

    def m_cracks(s, c, c2):
        for i in range(3):
            x = s.x(.16 + i * .2); y = s.body[x][0] + 1
            for k in range(7):
                s.P(x, y, c, .9); s.P(x + 1, y, c2, .7); x += (1, 0, 1, -1)[(k + i) % 4]; y += 1

    def m_xspots(s, c, n=8):
        for i, (x, y) in enumerate(s.pts(n + 3, .06, .45, mind=5)):
            s.P(x, y, c, .85)
            if i % 2: s.P(x + 1, y + 1, c, .7); s.P(x + 1, y - 1, c, .45)

    def m_skeleton(s, c, c2, faint=False):
        k = .6 if faint else .9
        for x in range(s.x(.04), s.x(s.F['gill'])):
            t, b = s.body[x]; m = (t + b) // 2; s.P(x, m, c, k)
            if (x - s.x0) % 3 == 0:
                for q in range(1, (b - t) // 2): s.P(x - q // 2, m - q, c2, k * .8); s.P(x - q // 2, m + q, c2, k * .8)

    def m_armor(s, c, c2):
        for i in range(6):
            x0 = s.x(.08 + i * .115)
            for y in range(s.body[x0][0], s.body[x0][1] + 1):
                v = s.v(x0, y); x = x0 - int(round((1 - (2 * v - 1) ** 2) * 2)); s.P(x, y, c, .7); s.P(x + 1, y, c2, .55 if v < .6 else .15)

    def m_scars(s, c, c2):
        for i in range(3):
            x = s.x(.35 + i * .09); t, b = s.body[x]
            for k in range(4): s.P(x + k // 2, t + 3 + k, c if k % 3 else c2, .9)

    def m_tubercles(s, c, c2):
        for x, y in s.pts(12, .1, .72, u1=.8, mind=4): s.P(x, y, c); s.P(x + 1, y + 1, c2, .6)

    def m_gillslits(s, c):
        for i in range(4):
            x = s.x(s.F['gill'] - .02 - i * .045); t, b = s.body[x]
            for y in range(t + int((b - t) * .38), t + int((b - t) * .74)): s.P(x, y, c, .85)

    def m_glitter(s, n=16, pal=None): s.glitter = (n, pal or ['y1', 'n1', 'w1', 'p1', 'a1'])
    def m_sparkle(s, c, n=3): s.glitter = (n + 1, [c])
    def m_bigsheen(s, c):
        for x in range(s.x(.2), s.x(.66)): 
            t, b = s.body[x]; y = t + int((b - t) * .36)
            if x % 7: s.P(x, y, c); s.P(x, y + 1, c, .45)

    # fenornas mönster: körs på fenlagret
    def fenmonster(s):
        for n, p in s.sp.get('pat', []):
            im = s.bak
            pix = [(x, y) for y in range(s.H) for x in range(s.W) if get(im, x, y)[3] and not s.inne(x, y)]
            ovan = [(x, y) for x, y in pix if x > s.x0 and y < s.body[min(s.x1, x)][0]]
            kant = [(x, y) for x, y in pix if any(not get(im, x + a, y + b)[3] and not s.inne(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
            if n == 'finedge':
                for x, y in kant: px(im, x, y, p['c'])
            elif n == 'lowedge':
                for x, y in kant:
                    if x > s.x0 and y > s.cy and x > min((a for a, b in kant if b == y), default=0): px(im, x, y, p['c'])
            elif n == 'finspeck':
                for x, y in pix:
                    if (x * 3 + y * 5) % 7 == 0: px(im, x, y, p['c'])
            elif n == 'finspot' and ovan:
                xm = max(x for x, y in ovan if y < s.H); f = [q for q in ovan if s.F['dorsal'][0][0] <= s.u(q[0]) <= s.F['dorsal'][0][0] + .09]
                for x, y in f[:4]: px(im, x, y, mx(get(im, x, y), p['c'], .8))
            elif n == 'sailspots':
                for x, y in ovan:
                    if (x + y * 2) % 5 == 0: px(im, x, y, p['c'])
                    elif (x + y * 2) % 5 == 2 and y % 2: px(im, x, y, p['c2'])
            elif n == 'adiptip' and s.F.get('adip'):
                x = s.x(s.F['adip']); px(im, x - 1, s.body[x][0] - 2, p['c']); px(im, x - 1, s.body[x][0] - 1, p['c'])

    # det som ligger ovanpå konturen
    def over(s):
        im = s.ut
        for n, p in s.sp.get('pat', []):
            if n in ('crown', 'crownsmall'):
                x = s.x(s.F['gill'] + (.03 if s.sz != 'XL' else .0)); y = s.body[x][0]; c, c2 = p['c'], p['c2']; c3 = p.get('c3', 'y4')
                rows = ['o.o.o', 'oxoxo', 'xrxbx', 'ddddd'] if s.sz in 'ML' else ['o..o..o', 'xo.x.ox', 'xxoxoxx', 'xrxbxrx', 'ddddddd']
                if n == 'crownsmall': rows = ['o.o.o', 'xxxxx', 'ddddd']
                lay_ = new(s.W, s.H + 6); grid(lay_, x - len(rows[0]) // 2, y - len(rows) + 1 + 3, rows, {'o': c2, 'x': c, 'd': c3, 'r': 'r3', 'b': 'w4'})
                outline(lay_, 'ink'); blit(im, lay_, 0, -3)
            elif n == 'horns':
                for u in (.66, .8, .9): 
                    x = s.x(u); y = s.body[x][0]; px(im, x, y - 1, p['c']); px(im, x, y - 2, lt(p['c'], .4))
            elif n == 'bumps':
                for i in range(5): 
                    x = s.x(.22 + i * .13); px(im, x, s.body[x][0] - 1, p['c']); px(im, x + 1, s.body[x][0] - 1, lt(p['c'], .3))
            elif n == 'moss':
                for i in range(p.get('n', 4) + 2):
                    x = s.x(.12 + i * .62 / (p.get('n', 4) + 1)); y = s.body[x][0]
                    for dx, dy, c in ((0, 0, p['c']), (1, 0, p['c']), (0, -1, p['c2']), (0, 1, dk(p['c']))): px(im, x + dx, y + dy, c)
            elif n == 'lure':
                x = s.x(.86); y = s.body[x][0]; f = (0, 0, 1, 1)[s.frame]
                for a, b in ((0, -1), (0, -2), (1, -3), (2, -4 + f)): px(im, x + a, max(0, y + b), p['stalk'])
                for a, b, c in ((3, -4, p['c']), (4, -4, p['c2']), (3, -3, p['c2']), (4, -3, p['c']), (5, -3, dk(p['c'])), (3, -5, p['c']), (4, -2, dk(p['c']))): px(im, x + a, max(0, y + b + f), c)
            elif n == 'goldbarbel': 
                x = s.x1 - 3; y = s.body[x][1]
                for k in range(3): px(im, x - k // 2, y + 1 + k, p['c'])
        if s.F.get('barbel') or s.sp.get('barbel'):
            x = s.x1 - {'S': 2, 'M': 3, 'L': 4, 'XL': 5}[s.sz]; y = s.body[x][1]
            for k in range(1 if s.sz == 'S' else 3): px(im, x - (k == 2), y + 1 + k, dk(s.sp['back'], .3))
        gl = getattr(s, 'glitter', None)
        if gl:
            for i, (x, y) in enumerate(s.pts(gl[0], .06, .9, mind=4)):
                if (i + s.frame) % 4 == 0:
                    c = gl[1][i % len(gl[1])]; px(im, x, y, c)
                    if s.sz in ('L', 'XL'):
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            if s.inne(x + dx, y + dy): px(im, x + dx, y + dy, mx(get(im, x + dx, y + dy), c, .5))
                elif (i + s.frame) % 2 == 0: px(im, x, y, mx(get(im, x, y), gl[1][i % len(gl[1])], .6))

    def rita(s):
        s.stjart()
        for d in s.F['dorsal']: s.ryggfena(*d)
        s.bukfenor(); s.fenmonster()
        s.kropp(); s.monster(); s.huvud(); s.brostfena(); s.oga(); s.mun()
        if s.F.get('flateyes'):                                # brämet syns som en egen, ljusare kant
            for x, (t, b) in s.body.items():
                if .04 < s.u(x) < .85: s.P(x, t, dk(s.sp['back'], .3)); s.P(x, b, dk(s.sp['back'], .3))
        s.ut = new(s.W, s.H); s.ut.alpha_composite(s.bak); s.ut.alpha_composite(s.im)
        outline(s.ut, s.sp.get('ink', 'ink'))
        s.over()
        return s.ut


def rita(fid, form, sz): return [Fisk(fid, form, sz, k).rita() for k in range(4)]


def build(put):
    zon = {}
    for f in F1.load_fish_list():
        fr = rita(f['id'], f['form'], f['stl'])
        put('fish_' + f['id'], 'fish/fish_%s.png' % f['id'], fr, fps=5)
        zon.setdefault(f['zon'], []).append(fr[0])
    alla = [i for z in sorted(zon) for i in zon[z]]
    preview('b_fiskar_1', alla[:44], 4, 6, '#2f74a8'); preview('b_fiskar_2', alla[44:], 4, 6, '#2f74a8')
