# -*- coding: utf-8 -*-
"""B3: beten, isborrar, rullar, kroken (lure) och effekterna (fx_*)."""
import math, random
from lib import *


def icon(rows, legend, ink='ink', size=16):
    im = new(size, size)
    grid(im, 0, 0, rows, legend)
    outline(im, ink)
    return im


def thick_path(im, pts_, r, base, hi, lo, ring=None, ring_every=3):
    """Tjock böjd linje genom punkterna (worm, räka): ljus kant upptill, mörk nedtill, ev. ringar."""
    seg = []
    for (x0, y0), (x1, y1) in zip(pts_, pts_[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 3) + 1
        for i in range(n):
            t = i / n
            seg.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    seg.append(pts_[-1])
    acc = 0.0
    lens = [0.0]
    for (a, b), (c, d) in zip(seg, seg[1:]):
        acc += math.hypot(c - a, d - b)
        lens.append(acc)
    for y in range(im.height):
        for x in range(im.width):
            best, bi = 1e9, 0
            for i, (sx, sy) in enumerate(seg):
                d = (x + 0.5 - sx) ** 2 + (y + 0.5 - sy) ** 2
                if d < best:
                    best, bi = d, i
            rr = r(lens[bi] / acc) if callable(r) else r
            if best <= rr * rr:
                sx, sy = seg[bi]
                dy = (y + 0.5) - sy
                dx = (x + 0.5) - sx
                c = base
                if dy + dx * 0.4 < -rr * 0.35:
                    c = hi
                elif dy + dx * 0.4 > rr * 0.4:
                    c = lo
                if ring and int(lens[bi]) % ring_every == 0 and 0.08 < lens[bi] / acc < 0.92:
                    c = ring
                px(im, x, y, c)


# ------------------------------------------------------------------ beten
def bait_mask():
    im = new(16, 16)
    path = [(4.0, 13.0), (3.5, 9.5), (6.5, 7.5), (9.5, 9.0), (12.0, 7.0), (11.5, 3.5), (9.0, 2.5)]
    thick_path(im, path, lambda t: 1.35 if t < 0.85 else 1.35 - (t - 0.85) * 4, 'pk2', 'pk1', 'pk3',
               ring='pk3', ring_every=3)
    # bältet (klitellum) lite mörkare
    outline(im, 'ink')
    px(im, 9, 3, 'ink')          # öga/huvud-prick
    px(im, 4, 9, 'n1'); px(im, 7, 7, 'n1')   # blänk
    return im


def bait_raka():
    """Räka i C-form: huvudet uppe till höger, stjärten med solfjäder nere, ben på insidan, långa antenner."""
    im = new(16, 16)
    cx, cy, R = 7.6, 8.4, 4.3
    path = []
    for i in range(12):
        a = math.radians(-30 - i * 18)
        path.append((cx + R * math.cos(a), cy + R * math.sin(a)))
    thick_path(im, path, lambda t: 2.7 - 1.7 * t, 'or2', 'or1', 'or3', ring='or3', ring_every=2)
    # stjärtfenan
    tx, ty = path[-1]
    grid(im, int(tx) - 1, int(ty), ['TTT', 'TtT', 'T.T'], {'T': 'or2', 't': 'or3'})
    # ben på insidan av bågen
    for k, (lx, ly) in enumerate(((10, 9), (9, 10), (8, 11))):
        px(im, lx, ly, 'r2')
        px(im, lx + 1, ly + (k % 2), 'r2')
    outline(im, 'ink')
    hx, hy = path[0]
    hx, hy = int(round(hx)), int(round(hy))
    px(im, hx - 1, hy - 1, 'ink')      # öga
    px(im, hx - 2, hy - 2, 'n1')       # blänk
    pts(im, [(hx + 2, hy - 1), (hx + 3, hy - 2), (hx + 3, hy - 3), (hx + 3, hy - 4), (hx + 2, hy - 5)], 'r4')
    pts(im, [(hx + 2, hy + 1), (hx + 3, hy + 2), (hx + 4, hy + 2)], 'r4')
    return im


BLANK = [
    '................',
    '......kk........',
    '.....k..k.......',
    '......kk........',
    '......WLL.......',
    '.....WWLLM......',
    '....LWWLLMM.....',
    '....LWLLLMM.....',
    '....LLLLMMd.....',
    '....LLLMMMd.....',
    '.....LMMMd......',
    '.....MMMdd......',
    '......Mdd.......',
    '.......r........',
    '.......s........',
    '.......s..s.....',
]


def bait_blank():
    im = new(16, 16)
    body = new(16, 16)
    grid(body, 0, 0, [r if i >= 4 and i <= 12 else '.' * 16 for i, r in enumerate(BLANK)],
         {'W': 'sv1', 'L': 'sv2', 'M': 'sv3', 'd': 'sv4', 'r': 'r3', 's': 'sv5', 'k': 'sv4'})
    outline(body, 'ink')
    im.alpha_composite(body)
    # ring och trekrok (tunna, utan kontur)
    for i, r in enumerate(BLANK):
        if i < 4 or i > 12:
            for j, ch in enumerate(r):
                if ch == 'k':
                    px(im, j, i, 'sv4')
                elif ch == 's':
                    px(im, j, i, 'n6')
                elif ch == 'r':
                    px(im, j, i, 'r3')
    px(im, 7, 13, 'r3')
    pts(im, [(8, 15), (9, 15)], 'n6')
    # röd prick på skeden (klassisk blänke)
    px(im, 7, 9, 'r3'); px(im, 7, 8, 'r4')
    return im


JIGG = [
    '................',
    '................',
    '................',
    '................',
    '................',
    '....DDDDDD...TT.',
    '..DDdddddDDDTTT.',
    '.DeYYyYYYYYYT...',
    '..YYYYYYYYYYTT..',
    '...BBBBBBBB..TT.',
    '................',
]


def bait_jigg():
    im = new(16, 16)
    body = new(16, 16)
    grid(body, 0, 0, JIGG, {'D': 'a5', 'd': 'a4', 'Y': 'g1', 'y': 'y1', 'e': 'ink', 'B': 'y2', 'T': 'a4'})
    outline(body, 'ink')
    im.alpha_composite(body)
    # glitter
    for x, y in ((5, 7), (8, 8), (10, 6), (7, 6)):
        px(im, x, y, 'n1')
    px(im, 9, 7, 'y2'); px(im, 2, 7, 'n1')
    # öga på nosen (lina) och trekrok under buken
    pts(im, [(0, 6), (0, 7)], 'sv4')
    pts(im, [(7, 10), (7, 11), (7, 12), (7, 13), (8, 14), (9, 14), (10, 13), (10, 12)], 'n6')
    px(im, 9, 12, 'n6')
    return im


FLY = [
    '................',
    '.....p....p.....',
    '....pPp..pPp....',
    '....pPPp.pPp....',
    '.....pPPpPp.....',
    '......pPPp......',
    '.....ttPPh......',
    '..aaAAAAAAhh....',
    '.aAAaAaAAAAhh...',
    '..aaaaaAAAhh....',
    '.....tt..h......',
    '................',
]


def bait_fluga():
    im = new(16, 16)
    body = new(16, 16)
    grid(body, 1, 1, FLY, {'p': 'p3', 'P': 'p2', 'a': 'a5', 'A': 'a3', 'h': 'p4', 't': 'a2'})
    outline(body, 'ink')
    im.alpha_composite(body)
    # ränder på kroppen och glöd runt
    for x in (4, 6, 8):
        px(im, x, 9, 'a1')
    for x, y in ((1, 4), (14, 6), (2, 12), (13, 2)):
        px(im, x, y, 'a1')
    px(im, 14, 3, 'p1')
    # kroken
    pts(im, [(11, 11), (11, 12), (11, 13), (10, 14), (9, 14), (8, 14), (7, 13)], 'n6')
    return im


# ------------------------------------------------------------------ isborrar
DRILL = [
    '................',
    '.HHHHHHH........',
    '.hcHHHch........',
    '....SS..........',
    '.....SS.........',
    '......SS........',
    '.......SS.......',
    '........SB......',
    '.......BbBB.....',
    '........BBbE....',
    '.......bBBBbB...',
    '........EBbBBb..',
    '.........bBBBb..',
    '..........EBb...',
    '...........bE...',
    '................',
]
DRILLS = {
    'drill_hand': {'H': 'b2', 'h': 'b4', 'c': 'b3', 'S': 'sv3', 'B': 'sv2', 'b': 'sv4', 'E': 'sv1'},
    'drill_iron': {'H': 'b5', 'h': 'b6', 'c': 'b4', 'S': 'st3', 'B': 'st3', 'b': 'st4', 'E': 'st2'},
    'drill_steel': {'H': 'r3', 'h': 'r5', 'c': 'n1', 'S': 'sv2', 'B': 'sv1', 'b': 'sv3', 'E': 'n1'},
    'drill_polar': {'H': 'w2', 'h': 'y4', 'c': 'y2', 'S': 'w1', 'B': 'w1', 'b': 'w3', 'E': 'y2'},
    # 1.1: Isbrytarborren – svart handtag med varningsgula ändar, isblå glaciärskär
    'drill_ice': {'H': 'n8', 'h': 'ink2', 'c': 'y3', 'S': 'n6', 'B': 'w2', 'b': 'w4', 'E': 'n1'},
}


def drill(name):
    leg = DRILLS[name]
    rows = [r[:8] + '.' * 8 if i >= 7 else r for i, r in enumerate(DRILL)]
    im = new(16, 16)
    grid(im, 0, 0, rows, leg)
    # borrens spiral: ett diagonalt band med ränder tvärs över (ser ut som skruvgängor)
    for y in range(16):
        for x in range(16):
            t = ((x - 7.5) + (y - 7.5)) / 2.0          # längs diagonalen
            d = ((x - 7.5) - (y - 7.5)) / 1.414        # tvärs över
            if 0.3 <= t <= 6.2:
                wdt = 2.1 if t < 5.2 else 2.1 - (t - 5.2) * 1.6
                if abs(d) <= wdt:
                    k = int(t * 1.414 + d * 0.9) % 3
                    c = leg['E'] if k == 0 else (leg['B'] if k == 1 else leg['b'])
                    if abs(d) < 0.5:
                        c = leg['S']
                    px(im, x, y, c)
    outline(im, 'ink')
    if name == 'drill_steel':
        px(im, 6, 5, 'n1'); px(im, 8, 7, 'n1')     # blank stång
    if name == 'drill_polar':
        px(im, 1, 1, 'y3'); px(im, 7, 1, 'y3')     # guldkanter på handtaget
        for x, y in ((9, 9), (12, 11), (11, 13)):
            px(im, x, y, 'y3')
        px(im, 14, 2, 'n1'); px(im, 13, 3, 'w1'); px(im, 15, 3, 'w1'); px(im, 14, 4, 'w1')  # gnistra
    if name == 'drill_iron':
        px(im, 9, 10, 'r5')   # lite rost
    if name == 'drill_ice':
        px(im, 1, 1, 'y3'); px(im, 7, 1, 'y3')                        # gula ändar
        px(im, 2, 1, 'n6')                                            # blänk på handtaget
        # isflisor som sprätter från spetsen och ett frostblänk
        for x, y in ((14, 12), (15, 14), (13, 15), (9, 15)):
            px(im, x, y, 'w1')
        px(im, 14, 2, 'n1'); px(im, 13, 3, 'w2'); px(im, 15, 3, 'w2'); px(im, 14, 4, 'w2'); px(im, 14, 3, 'w1')
    return im


SILL = [
    '................',
    '................',
    '..........kk....',
    '.........k..k...',
    '........RRk.....',
    '......PPRpRR....',
    '....BBBBPPpRR...',
    '...BBbBBBPpRR...',
    '..SSSSSSSSPpR...',
    '..sSSSSSSSPpR...',
    '...ssssSSPpR....',
    '.....ssssPR.....',
    '........ss......',
    '................',
    '................',
    '................',
]


def bait_sill():
    """Sillbiten: en avskuren bit sill på kroken – blå rygg, silversida och rosa snittyta."""
    im = new(16, 16)
    body = new(16, 16)
    rows = [''.join(ch if ch not in 'k' else '.' for ch in r) for r in SILL]
    grid(body, 0, 0, rows, {'B': 'w5', 'b': 'w6', 'S': 'sv1', 's': 'sv3', 'P': 'pk2', 'p': 'pk3', 'R': 'r3'})
    outline(body, 'ink')
    im.alpha_composite(body)
    # fjällglans och ett litet öga på krokens ögla
    for x in (4, 6, 8):
        px(im, x, 8, 'w1')
    px(im, 5, 6, 'w4')
    # kroken genom biten: öglan upptill, skaftet ned genom snittet och en udd under
    for x, y in ((10, 2), (11, 2), (9, 3), (12, 3), (10, 4)):
        px(im, x, y, 'sv4')
    pts(im, [(12, 12), (12, 13), (11, 14), (10, 14), (9, 13)], 'n6')
    px(im, 9, 12, 'n6')
    return im


# ------------------------------------------------------------------ rullar
REELS = {
    'reel_1': ('b2', 'b3', 'b4', 'b5', 'sv3', 'b1'),
    'reel_2': ('sv1', 'sv2', 'sv3', 'sv4', 'n6', 'n1'),
    'reel_3': ('y2', 'y3', 'y4', 'y5', 'r4', 'y1'),
}


def reel(name):
    """Rulle från sidan: en skiva med lindad lina, nav och en vevarm med knopp uppe till höger."""
    c1, c2, c3, c4, hub, hi = REELS[name]
    im = new(16, 16)
    cx, cy = 6.5, 9.0
    for y in range(16):
        for x in range(16):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            a = math.atan2(y + 0.5 - cy, x + 0.5 - cx)
            lit = -math.cos(a + math.radians(45))      # ljus uppifrån vänster
            if d <= 5.6:
                if d > 4.4:
                    c = c1 if lit > 0.35 else (c2 if lit > -0.45 else c3)      # kanten
                elif d > 2.4:
                    c = 'n2' if (int(d * 2.2) % 2 == 0) else 'n3'          # lindad lina
                    if lit < -0.3:
                        c = 'n3' if c == 'n2' else 'n4'
                elif d > 1.2:
                    c = c2 if lit > 0 else c3
                else:
                    c = hub
                px(im, x, y, c)
    # fot (fästet mot spöet) under
    grid(im, 4, 14, ['.ccc.', 'ccccc'], {'c': c3})
    # vevarm från navet upp till höger och en knopp
    pts(im, [(7, 8), (8, 7), (9, 6), (10, 5), (11, 4)], c4)
    pts(im, [(8, 8), (9, 7), (10, 6), (11, 5)], c2)
    knob = 'b3' if name != 'reel_1' else 'r4'
    grid(im, 11, 1, ['KK', 'Kk', 'kk'], {'K': knob if name != 'reel_3' else 'n1', 'k': 'b5' if name != 'reel_3' else 'n3'})
    outline(im, 'ink' if name != 'reel_1' else 'inkwarm')
    px(im, int(cx - 3), int(cy - 3), hi)
    return im


# ------------------------------------------------------------------ kroken i vattnet
LURE = (['..o..',
         '.RRr.',
         '.Rrr.',
         '..sP.',
         '..sP.',
         's.sP.',
         's.sP.',
         '.ss.p',
         '.....'],
        ['..o..',
         '.RRr.',
         '.Rrr.',
         '..sP.',
         '..sP.',
         's.sP.',
         's.sP.',
         '.ssp.',
         '..p..'])


def lure_frames():
    leg = {'o': 'sv3', 'R': 'r3', 'r': 'r4', 's': 'sv2', 'P': 'pk2', 'p': 'pk3'}
    out = []
    for rows in LURE:
        im = new(5, 9)
        grid(im, 0, 0, rows, leg)
        px(im, 1, 1, 'r2')
        out.append(im)
    return out


# ------------------------------------------------------------------ effekter
def fx_splash():
    """Plask: en krona av vatten som reser sig ur hålet och droppar som flyger upp och faller."""
    frames = []
    rng = random.Random(11)
    parts = []
    for i in range(28):
        side = -1 if i % 2 else 1
        vx = side * rng.uniform(0.5, 3.6)
        vy = rng.uniform(8.0, 13.5)
        parts.append((vx, vy, rng.choice(['n1', 'w1', 'n1', 'w2']), 2 if rng.random() < 0.5 else 1))
    for k in range(6):
        im = new(24, 16)
        t = 0.45 + k * 0.5
        # kronan: höga kanter, låg mitt
        crown_h = [5, 7, 6, 4, 2, 0][k]
        crown_w = [6, 8, 10, 12, 13, 0][k]
        for x in range(12 - crown_w // 2, 12 + crown_w // 2):
            dx = abs(x + 0.5 - 12) / max(1, crown_w / 2)
            hgt = int(round(crown_h * (dx ** 2))) if dx > 0.45 else (2 if k < 4 else 1)
            for y in range(16 - hgt, 16):
                c = 'n1' if y < 16 - hgt + 1 else ('w1' if y < 14 else 'w2')
                px(im, x, y, c)
            if dx > 0.7 and k < 4 and (x % 2 == 0):
                px(im, x + (1 if x > 12 else -1), 15 - hgt, 'w1')
        for vx, vy, c, sz in parts:
            x = 12 + vx * t
            y = 15 - (vy * t - 3.9 * t * t)
            if y > 14.5 or y < 0:
                continue
            px(im, int(round(x)), int(y), c)
            if sz == 2:
                px(im, int(round(x)), int(y) + 1, 'w2')
        # vattenpelaren i mitten (de två första rutorna)
        if k < 2:
            for y in range([9, 4][k], [16, 10][k]):
                px(im, 11, y, 'n1'); px(im, 12, y, 'w1')
            px(im, 11, [8, 3][k], 'w1')
        if k >= 4:
            for x in range(12 - 7 - k, 12 + 7 + k):
                if (x + k) % 3 == 0:
                    px(im, x, 15, 'w1')
        frames.append(im)
    return frames


def fx_bubble():
    frames = []
    for k in range(4):
        im = new(6, 6)
        rx = [2.5, 2.3, 2.5, 2.7][k]
        ry = [2.5, 2.7, 2.5, 2.3][k]
        for y in range(6):
            for x in range(6):
                d = ((x + 0.5 - 3) / rx) ** 2 + ((y + 0.5 - 3) / ry) ** 2
                if 0.45 < d <= 1.05:
                    px(im, x, y, 'w2' if (x + y) < 6 else 'w4')
        px(im, 2, 1 if ry > 2.4 else 2, 'n1')
        px(im, 1, 2, 'n1')
        frames.append(im)
    return frames


def fx_sparkle():
    frames = []
    for k, (L_, diag) in enumerate([(1, False), (3, False), (4, True), (2, True)]):
        im = new(9, 9)
        c = 4
        for i in range(1, L_ + 1):
            col_ = 'y1' if i < L_ else 'y3'
            for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)):
                px(im, c + dx, c + dy, col_)
        if diag:
            for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                px(im, c + dx, c + dy, 'y2')
        px(im, c, c, 'n1')
        frames.append(im)
    return frames


def star_poly(cx, cy, R, r, sx=1.0, rot=-90):
    pts_ = []
    for i in range(10):
        a = math.radians(rot + i * 36)
        rr = R if i % 2 == 0 else r
        pts_.append((cx + math.cos(a) * rr * sx, cy + math.sin(a) * rr))
    return pts_


def in_poly(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xi:
                inside = not inside
    return inside


def fx_star():
    frames = []
    for k, sx in enumerate([1.0, 0.65, 0.3, 0.65]):
        im = new(12, 12)
        poly = star_poly(6, 6.4, 5.2, 2.2, sx)
        for y in range(12):
            for x in range(12):
                if in_poly(x + 0.5, y + 0.5, poly):
                    c = 'y2'
                    if (x + 0.5 - 6) * (1 if k != 2 else 0) + (y + 0.5 - 6.4) > 1.2:
                        c = 'y3'
                    if (x + 0.5 - 6) + (y + 0.5 - 6.4) < -2.5:
                        c = 'y1'
                    px(im, x, y, c)
        outline(im, 'y5')
        if k == 0:
            px(im, 4, 4, 'n1')
        frames.append(im)
    return frames


def fx_coin():
    frames = []
    for k, w in enumerate([6, 4, 2, 4]):
        im = new(8, 8)
        x0 = 4 - w / 2
        for y in range(1, 7):
            for x in range(8):
                rx = w / 2
                d = ((x + 0.5 - 4) / max(0.5, rx)) ** 2 + ((y + 0.5 - 4) / 3) ** 2
                if d <= 1.0:
                    c = 'y3'
                    if x + 0.5 < 4 - rx * 0.3 and y < 4:
                        c = 'y2'
                    if x + 0.5 > 4 + rx * 0.4 or y >= 6:
                        c = 'y4'
                    px(im, x, y, c)
        outline(im, 'y5')
        if w >= 4:
            # präglat märke (liten fisk-/stjärnprick) och blänk
            px(im, 4, 3, 'y4'); px(im, 4, 4, 'y4')
            px(im, 3 if w == 6 else 3, 2, 'y1')
        else:
            px(im, 4, 3, 'y1')
        frames.append(im)
    return frames


def fx_ripple():
    frames = []
    for k in range(4):
        im = new(20, 6)
        rx = [2.5, 5.0, 7.2, 9.0][k]
        ry = [1.0, 1.5, 2.0, 2.4][k]
        for i in range(200):
            a = i / 200 * 2 * math.pi
            x = int(round(9.5 + math.cos(a) * rx))
            y = int(round(2.5 + math.sin(a) * ry))
            if k == 3 and (x % 2):
                continue
            c = 'n1' if math.sin(a) < 0 else ('w1' if k < 2 else 'w2')
            px(im, x, y, c)
        frames.append(im)
    return frames


def fx_snap():
    frames = []
    for k in range(4):
        im = new(16, 16)
        if k == 0:
            # spänd lina med en vit blixt i mitten
            for y in range(1, 15):
                px(im, 8, y, 'n2')
            pts(im, [(8, 7), (8, 8), (7, 7), (9, 8)], 'n1')
            pts(im, [(6, 7), (10, 8)], 'y1')
        else:
            spread = k * 2
            # övre och nedre halvan fjädrar iväg i en båge
            for i in range(6):
                t = i / 5
                ox = int(round(spread * t * t))
                px(im, 8 - ox, 7 - i - (k - 1), 'n1' if k < 3 else 'n3')
                px(im, 8 + ox, 8 + i + (k - 1), 'n1' if k < 3 else 'n3')
            # pling-strålar
            if k < 3:
                L_ = 2 + k
                for dx, dy in ((1, -1), (-1, 1), (1, 1), (-1, -1)):
                    for s in range(1, L_):
                        if k == 2 and s == 1:
                            continue
                        px(im, 8 + dx * s, 7 + dy * s + (1 if dy > 0 else 0), 'y1' if s < L_ - 1 else 'n1')
                px(im, 8, 7, 'n1'); px(im, 8, 8, 'n1')
            else:
                for x, y in ((3, 4), (13, 11), (12, 3), (4, 12)):
                    px(im, x, y, 'n3')
        frames.append(im)
    return frames


# ------------------------------------------------------------------ bygg
def build_items(put):
    ims = []
    for name, fn in (('bait_mask', bait_mask), ('bait_raka', bait_raka), ('bait_blank', bait_blank),
                     ('bait_jigg', bait_jigg), ('bait_fluga', bait_fluga), ('bait_sill', bait_sill)):
        im = fn()
        put(name, 'items/%s.png' % name, im)
        ims.append(im)
    for name in ('drill_hand', 'drill_iron', 'drill_steel', 'drill_polar', 'drill_ice'):
        im = drill(name)
        put(name, 'items/%s.png' % name, im)
        ims.append(im)
    for name in ('reel_1', 'reel_2', 'reel_3'):
        im = reel(name)
        put(name, 'items/%s.png' % name, im)
        ims.append(im)
    preview('b_items', ims, scale=8, cols=5, bg='#c3d6e6')
    preview('b_items_dark', ims, scale=4, cols=12, bg='#1f3159')
    lf = lure_frames()
    put('lure', 'items/lure.png', lf, fps=4)
    strip_preview('b_lure', lf, scale=12, bg=('#2e78ab', '#1d4f80'))


def build_fx(put):
    specs = [('fx_splash', fx_splash, 14), ('fx_bubble', fx_bubble, 6), ('fx_sparkle', fx_sparkle, 10),
             ('fx_star', fx_star, 10), ('fx_coin', fx_coin, 10), ('fx_ripple', fx_ripple, 8),
             ('fx_snap', fx_snap, 12)]
    for name, fn, fps in specs:
        fr = fn()
        put(name, 'fx/%s.png' % name, fr, fps=fps)
        strip_preview('b_' + name, fr, scale=8, bg=('#2e78ab', '#1d4f80'))
