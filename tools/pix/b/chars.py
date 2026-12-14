# -*- coding: utf-8 -*-
"""B1: fiskaren (angler, 32×36, alla animationer i en remsa), Inga (4 uttryck) och morfar Torvald."""
import math
from lib import *

W, H = 32, 36

# ------------------------------------------------------------------ färger
LEG = {
    'R': 'r3', 'r': 'r4', 'D': 'r5', 'L': 'r2',          # mössans röda
    'W': 'n1', 'w': 'n3', 'v': 'n4',                    # mössans vita, tofsen
    'S': 'sk1', 's': 'sk2', 'c': 'r2', 'E': 'ink', 'e': 'n1', 'm': 'sk3', 'M': 'r4',   # hud, kinder, ögon, mun
    'h': 'b4', 'g': 'b5',                               # hår (brunt) under mössan
    'J': 'n7', 'j': 'n8', 'H': 'n6', 'K': 'n5', 'z': 'n9',  # täckjackan
    'P': 'pa1', 'p': 'pa2',                             # byxor
    'B': 'b4', 'b': 'b5', 'o': 'b3', 'O': 'b6',         # kängor
    'F': 'n2', 'f': 'n3',                               # kängornas pälskant
}

# ------------------------------------------------------------------ huvudet (mössa + ansikte), 17 brett
HAT = [
    '.....RRRRRR......',
    '...LRRRRRRRRr....',
    '..LRRRRRRRRRRr...',
    '.LRRWRRRWRRRWRr..',
    '.RWRRRWRRRWRRRr..',
    '.RRRRRRRRRRRRRRr.',
    'WWWWWWWWWWWWWWWWw',
    'RrRrRrRrRrRrRrRrr',
]
# rad 5 = ett andra mönsterband med vita prickar mellan raderna (stickat)
FACE = {
    'open': [
        '.hhSSSSSSSSSSSSS.',
        '.hgSSSSSSESSSESS.',
        '.hgsSSSSSESSSESSS',
        '..gsSSSScSSSSScS.',
        '...ssSSSSSSSmSS..',
        '.....ssSSSSSs....',
    ],
    'happy': [                  # glada stängda ögon ^ ^ och öppen mun
        '.hhSSSSSSSSSSSSS.',
        '.hgSSSSSSESSSESS.',
        '.hgsSSSSESESSESES',
        '..gsSSSScSSSSScS.',
        '...ssSSSSSSSMMSS.',
        '.....ssSSSSSs....',
    ],
    'focus': [                  # koncentrerad (rullar in): smala ögon, liten mun
        '.hhSSSSSSSSSSSSS.',
        '.hgSSSSSSSSSSSSS.',
        '.hgsSSSSEESSEESSS',
        '..gsSSSScSSSSScS.',
        '...ssSSSSSSmSSS..',
        '.....ssSSSSSs....',
    ],
}
POM = [
    '.WWW.',
    'WWWWw',
    'WWWww',
    '.wwv.',
]


def head_layer(ox, oy, face='open', pom_dx=0):
    """Huvud med mössa; (ox, oy) = mössans övre vänstra hörn. Ger tre lager (ansikte, mössa, tofs)."""
    fl = new(W, H)
    grid(fl, ox, oy + len(HAT), FACE[face], LEG)
    hl = new(W, H)
    grid(hl, ox, oy, HAT, LEG)
    pl = new(W, H)
    grid(pl, ox + 4 + pom_dx, oy - 3, POM, LEG)
    return fl, hl, pl


# ------------------------------------------------------------------ jackan
TORSO = [
    '...JJJJJJJJJ...',
    '..HJJJJJJJJJJj.',
    '.HHJJJJJJJJJJJj',
    '.HJJJJJJJJJJJJj',
    'Kjjjjjjjjjjjjjj',
    'HHJJJJJJJJJJJJj',
    'HJJJJJJJJJJJJJj',
    'HJJJJJJJJJJJJjj',
    '.jjjjjjjjjjjjj.',
]

def bucket_layer(x0=3, y0=27):
    """Plåthinken han sitter på: kant, två band, ljus från vänster."""
    lay_ = new(W, H)
    w_top = 11
    for j in range(9):
        y = y0 + j
        inset = (j + 1) // 4
        xa, xb = x0 + inset, x0 + w_top - 1 - inset
        for x in range(xa, xb + 1):
            f = (x - xa) / max(1, xb - xa)
            c = 'sv2' if f < 0.3 else ('sv3' if f < 0.8 else 'sv4')
            if x == xa:
                c = 'sv1'
            if j == 0:
                c = 'sv1' if f < 0.75 else 'sv2'
            elif j == 1:
                c = 'sv5' if 0 < f < 1 else 'sv3'          # insidan av kanten
            elif j in (4, 7):
                c = 'sv3' if f < 0.3 else ('sv4' if f < 0.8 else 'sv5')
            px(lay_, x, y, c)
    # en fiskstjärt som sticker upp ur hinken
    pts(lay_, [(x0 + 2, y0 - 1), (x0 + 1, y0 - 2), (x0 + 3, y0 - 2)], 'w4')
    px(lay_, x0 + 2, y0 - 2, 'w3')
    return lay_


# ------------------------------------------------------------------ ben
LEGS_SIT = [
    # x0 = 11, y0 = 26
    '.PPPPPPPPP...',
    'PPPPPPPPPPPP.',
    'pppppppppPPPP',
    '.......pPPPp.',
    '.......pPPPp.',
    '.......pPPPp.',
    '......FFFFFf.',
    '......BBBBBBo.',
    '......BBBBBBBB',
    '......OOOOOOOO',
]
LEGS_STAND = [
    # x0 = 9, y0 = 25
    '.PPPPPPPPPp..',
    '.PPPPPpPPPp..',
    '.PPPPp.pPPp..',
    '.pPPPp.pPPp..',
    '.pPPPp.pPPp..',
    '.pPPPp.pPPp..',
    '.FFFFf.FFFf..',
    '.BBBBBoBBBBo.',
    '.BBBBBBBBBBBB',
    '.OOOOOOOOOOOO',
]


# ------------------------------------------------------------------ armar
def limb(lay_, p0, p1, r=1.45, c='H', hi='K', lo='J'):
    """Tjock ärm från p0 till p1, ljus kant upptill/vänster och mörk nedtill/höger."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy or 1
    nx, ny = -dy, dx
    nl = math.sqrt(nx * nx + ny * ny) or 1
    nx, ny = nx / nl, ny / nl
    if ny > 0:   # normalen ska peka uppåt (mot ljuset)
        nx, ny = -nx, -ny
    for y in range(int(min(y0, y1) - r - 2), int(max(y0, y1) + r + 3)):
        for x in range(int(min(x0, x1) - r - 2), int(max(x0, x1) + r + 3)):
            t = ((x - x0) * dx + (y - y0) * dy) / L2
            t = max(0, min(1, t))
            qx, qy = x0 + t * dx, y0 + t * dy
            d = math.hypot(x - qx, y - qy)
            if d <= r:
                side = (x - qx) * nx + (y - qy) * ny
                cc = c
                if side > r * 0.45:
                    cc = hi
                elif side < -r * 0.45:
                    cc = lo
                px(lay_, x, y, LEG.get(cc, cc))


def mitt(lay_, x, y, up=False):
    """Vante 3×3 (ljus) med tumme."""
    rows = ['.WW', 'WWw', 'wwf'] if not up else ['WWf', 'WWw', '.w.']
    grid(lay_, x - 1, y - 1, rows, {'W': 'n1', 'w': 'n3', 'f': 'n4'})


def rod(im, p0, p1, bend=0.0):
    """Pimpelspöet: korkhandtag, mörk klinga och röd spets. bend > 0 böjer spetsen nedåt."""
    (x0, y0), (x1, y1) = p0, p1
    n = int(max(abs(x1 - x0), abs(y1 - y0))) * 2 + 1
    seen = []
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t + bend * (t ** 2) * 1.0
        p = (int(round(x)), int(round(y)))
        if p not in seen:
            seen.append(p)
    for k, (x, y) in enumerate(seen):
        if k < 3:
            c = 'b2'
        elif k >= len(seen) - 2:
            c = 'r3' if k == len(seen) - 1 else 'n1'
        else:
            c = 'b5' if k % 2 == 0 else 'b4'
        px(im, x, y, c)
    return seen[-1]


def reel_small(im, x, y, phase=None):
    """Liten rulle under handtaget (2×2) med vev; phase 0–3 = vevens läge."""
    pts(im, [(x, y), (x + 1, y)], 'sv2')
    pts(im, [(x, y + 1), (x + 1, y + 1)], 'sv4')
    if phase is not None:
        off = [(0, -1), (2, 0), (1, 2), (-1, 1)][phase]
        px(im, x + off[0], y + off[1], 'y3')


# ------------------------------------------------------------------ isborren
def auger(im, x, top, bottom, phase):
    """Handborr: T-handtag som roterar (bredd växlar), lodrät stång och spiral som går ned i isen."""
    # stång
    for y in range(top + 1, bottom - 6):
        px(im, x, y, 'sv3'); px(im, x + 1, y, 'sv4')
    # spiral (5 rader) – mönstret flyttas med phase så att den ser ut att snurra
    for j in range(bottom - 6, bottom + 1):
        k = (j + phase) % 3
        px(im, x, j, 'sv2' if k else 'sv4'); px(im, x + 1, j, 'sv3' if k else 'sv1')
        if k == 0:
            px(im, x - 1, j, 'sv3'); px(im, x + 2, j, 'sv4')
        elif k == 1:
            px(im, x + 2, j, 'sv3')
        else:
            px(im, x - 1, j, 'sv2')
    # T-handtaget
    half = [3, 1, 3, 1][phase]
    for dx in range(-half, half + 2):
        px(im, x + dx, top, 'b3' if dx < 1 else 'b4')
    px(im, x - half, top, 'b2')
    return (x - half, top), (x + half + 1, top)


def ice_chips(im, x, y, phase):
    sets = [[(-3, -1), (4, -2), (-2, -3)], [(-4, -2), (3, -1), (5, -3)], [(-3, -3), (4, -1), (-5, -1)],
            [(-2, -1), (5, -2), (3, -4)]]
    for dx, dy in sets[phase]:
        px(im, x + dx, y + dy, 'n1')
    px(im, x - 2, y, 'n2'); px(im, x + 3, y, 'n2'); px(im, x - 1, y, 'n3'); px(im, x + 2, y, 'n3')


# ------------------------------------------------------------------ bildrutorna
SIT_HEAD = (6, 7)       # mössans övre vänstra hörn när han sitter
STAND_HEAD = (8, 4)
SHOULDER_SIT = (13, 23)
SHOULDER_STAND = (17, 19)


def compose(layers):
    im = new(W, H)
    for lay_, ink in layers:
        if ink:
            outline(lay_, ink)
        im.alpha_composite(lay_)
    return im


def sit_frame(head_dy=0, pom_dx=0, face='open', hand=(21, 26), tip=(30, 30), bend=0.0, reel_phase=None,
              rod_hand=None):
    """Sittande på hinken. hand = närmaste vanten; rod_hand = vanten som håller spöet (om den andra vevar)."""
    hx, hy = SIT_HEAD
    fl, hl, pl = head_layer(hx, hy + head_dy, face, pom_dx)
    bk = bucket_layer()
    to = new(W, H); grid(to, 5, 21, TORSO, LEG)
    lg = new(W, H); grid(lg, 11, 26, LEGS_SIT, LEG)
    arm = new(W, H)
    elbow = (SHOULDER_SIT[0] + 2, max(hand[1] + 1, SHOULDER_SIT[1] + 2))
    limb(arm, SHOULDER_SIT, elbow)
    limb(arm, elbow, (hand[0] - 1, hand[1]))
    im = compose([(bk, 'ink'), (to, 'ink'), (lg, 'ink'), (fl, 'inkwarm'), (hl, 'ink'), (pl, 'ink')])
    rh = rod_hand or hand
    mt = new(W, H)
    if rod_hand:
        # bortre vanten håller spöet (lite mörkare, bakom)
        far = new(W, H)
        mitt(far, rh[0], rh[1])
        far = recolor(far, {'n1': 'n3', 'n3': 'n4', 'n4': 'n5'})
        im = compose([(im, None), (far, 'ink')])
    # spöet och rullen
    end = rod(im, (rh[0] - 3, rh[1] - 1), tip, bend)
    if reel_phase is not None:
        reel_small(im, rh[0] - 3, rh[1] + 1, None)
    mitt(mt, hand[0], hand[1])
    im = compose([(im, None), (arm, 'ink')])
    im = compose([(im, None), (mt, 'ink')])
    return im, end


def stand_frame(dy=0, pom_dx=0, face='happy', hands=((10, 9), (21, 9)), up=True, extra=None, lean=0):
    hx, hy = STAND_HEAD
    fl, hl, pl = head_layer(hx + lean, hy + dy, face, pom_dx)
    bk = bucket_layer()
    to = new(W, H); grid(to, 7 + lean, 17 + dy, TORSO, LEG)
    lg = new(W, H); grid(lg, 9, 26, LEGS_STAND, LEG)
    if dy:
        # knäna böjs lite: byxorna fylls ut uppåt
        pass
    sx, sy = SHOULDER_STAND
    sx += lean
    arm_far = new(W, H)
    arm_near = new(W, H)
    if up:
        # raka armar snett uppåt-utåt (hurra!)
        limb(arm_far, (sx - 7, sy + dy + 1), hands[0], c='J', hi='H', lo='j')
        limb(arm_near, (sx + 2, sy + dy + 1), hands[1])
    else:
        limb(arm_far, (sx - 3, sy + dy), (hands[0][0], hands[0][1] + 1), c='J', hi='H', lo='j')
        limb(arm_near, (sx, sy + dy + 1), (hands[1][0], hands[1][1] + 1))
    mt_far = new(W, H); mitt(mt_far, hands[0][0], hands[0][1], up)
    mt_near = new(W, H); mitt(mt_near, hands[1][0], hands[1][1], up)
    layers = [(bk, 'ink'), (arm_far, 'ink'), (mt_far, 'ink'), (lg, 'ink'), (to, 'ink'), (fl, 'inkwarm'),
              (hl, 'ink'), (pl, 'ink')]
    if extra:
        layers.append((extra, None))
    layers += [(arm_near, 'ink'), (mt_near, 'ink')]
    return compose(layers)


def angler_frames():
    frames = []
    # idle: andas (huvudet 0,0,1,1), tofsen gungar, spöet stilla
    tip0 = None
    for k in range(4):
        im, end = sit_frame(head_dy=[0, 0, 1, 1][k], pom_dx=[0, 1, 0, -1][k])
        if k == 0:
            tip0 = end
        frames.append(im)
    # jig: små ryck med spöet
    for k in range(4):
        hy = [0, -2, -1, 0][k]
        tipy = [30, 26, 28, 30][k]
        im, _ = sit_frame(head_dy=0, pom_dx=[0, -1, 0, 1][k], hand=(21, 26 + hy), tip=(30, tipy))
        frames.append(im)
    # reel: vevar, spöet böjt nedåt
    for k in range(4):
        ox, oy = [(0, -1), (1, 0), (0, 1), (-1, 0)][k]
        im, _ = sit_frame(head_dy=[0, 0, 1, 1][k], face='focus', hand=(18 + ox, 28 + oy), tip=(29, 33), bend=3.0,
                          reel_phase=k, rod_hand=(22, 26))
        frames.append(im)
    # cheer: står upp med händerna i luften
    for k in range(4):
        dy = [0, 1, 0, 1][k]
        lh = [(4, 7), (4, 9), (4, 6), (4, 9)][k]
        rh = [(28, 7), (28, 9), (28, 6), (28, 9)][k]
        frames.append(stand_frame(dy=dy, pom_dx=[0, 1, 0, -1][k], hands=(lh, rh)))
    # drill: står och vevar en isborr ned i isen till höger
    for k in range(4):
        ex = new(W, H)
        dy = [0, 1, 0, 1][k]
        l, r = auger(ex, 26, 19 + dy, 34, k)
        outline(ex, 'ink')
        ice_chips(ex, 26, 35, k)
        frames.append(stand_frame(dy=dy, pom_dx=[1, 0, -1, 0][k], face='focus', hands=(l, r), up=False,
                                  extra=ex, lean=1))
    return frames, tip0


# ------------------------------------------------------------------ porträtt 40×40
INGA_LEG = {
    'G': 'hr1', 'g': 'hr2', 'q': 'hr3',              # grått hår
    'S': 'sk1', 's': 'sk2', 'm': 'sk3', 'c': 'r2',
    'E': 'ink', 'e': 'n1', 'O': 'b5', 'o': 'b4',     # ögon, glasögonbågar (bruna)
    'L': 'w2',                                       # glasen (ljust blå)
    'R': 'r4', 'r': 'r5', 'Q': 'r3',                 # röd sjal
    'Y': 'y3', 'y': 'y4', 'T': 'b2', 't': 'b3',      # stickad tröja (senapsgul) + mönster
    'M': 'r4', 'W': 'n1', 'k': 'ink',
}

INGA_HEAD = [
    # 40 brett; huvudet med knut, glasögon och ansikte (uttrycket ritas ovanpå)
    '................gGGg....................',
    '...............gGGGGg...................',
    '...............gGGGGq...................',
    '................qggq....................',
    '............gGGGGGGGGGg.................',
    '..........gGGGGGGGGGGGGGg...............',
    '.........gGGGGGGGGGGGGGGGg..............',
    '........gGGGgGGGGGGgGGGGGGg.............',
    '.......gGGGgSSSSSSSSSSgGGGGg............',
    '.......gGGgSSSSSSSSSSSSSgGGg............',
    '.......gGgSSSSSSSSSSSSSSSgGq............',
    '......qgGSSSSSSSSSSSSSSSSSgq............',
    '......qgSSSSSSSSSSSSSSSSSSSq............',
    '......qgSSSSSSSSSSSSSSSSSSSq............',
    '......qgSSSSSSSSSSSSSSSSSSSq............',
    '......qSSSSSSSSSSSSSSSSSSSSs............',
    '......sSSSSSSSSSSSSSSSSSSSSs............',
    '.......sSSSSSSSSSSSSSSSSSSs.............',
    '.......sSSSSSSSSSSSSSSSSSSs.............',
    '........sSSSSSSSSSSSSSSSSs..............',
    '.........ssSSSSSSSSSSSSss...............',
    '...........ssSSSSSSSSss.................',
]


def inga(expr):
    im = new(40, 40)
    # kropp: stickad tröja med rundade axlar och flätmönster
    body = new(40, 40)
    cx = 19
    for y in range(26, 40):
        half = min(17, 7 + int((y - 25) * 2.2))
        if y >= 30:
            half = 17
        for x in range(cx - half, cx + half + 1):
            f = (x - (cx - half)) / (2 * half)
            c = 'Y'
            k = (x - cx) % 6
            if k in (0, 1) and y > 30:                 # flätor
                c = 'T' if (y + (k == 0)) % 2 == 0 else 'y'
            if f > 0.86 or (y >= 38):
                c = 'y'
            if f < 0.1 and y > 29:
                c = 'T' if y % 2 else 'Y'
            px(body, x, y, INGA_LEG[c])
    # sjal (röd) som en trekant över axlarna, knuten fram
    sj = new(40, 40)
    for y in range(24, 35):
        dy = y - 24
        w_ = 9 + int(dy * 0.9)
        for x in range(cx - w_, cx + w_ + 1):
            ax = abs(x - cx)
            if ax <= w_ - 2 * max(0, dy - 3) or ax > w_ - 2 and dy < 9:
                if dy > 3 and ax < w_ - 2 * max(0, dy - 3) - 0 and ax < 9 - dy:
                    pass
                c = 'R'
                if (x * 2 + y) % 5 == 0:
                    c = 'r'
                if dy <= 1 or x < cx - w_ + 2:
                    c = 'Q'
                if x > cx + w_ - 2:
                    c = 'r'
                px(sj, x, y, INGA_LEG[c])
    # sjalens spets mitt fram + knut
    for y in range(30, 36):
        for x in range(cx - (36 - y) // 2, cx + (36 - y) // 2 + 1):
            px(sj, x, y, INGA_LEG['R' if (x + y) % 4 else 'r'])
    grid(sj, cx + 2, 27, ['QQR', 'RRr', '.rr', '.r.'], INGA_LEG)
    hd = new(40, 40)
    grid(hd, 3, 3, INGA_HEAD, INGA_LEG)
    # glasögon: runda bågar
    gl = new(40, 40)
    for cx in (14, 22):
        for dx, dy in ((-1, -2), (0, -2), (1, -2), (-2, -1), (2, -1), (-2, 0), (2, 0), (-2, 1), (2, 1), (-1, 2), (0, 2), (1, 2)):
            px(gl, cx + dx, 16 + dy, 'b5')
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                px(gl, cx + dx, 16 + dy, 'w2')
        px(gl, cx - 1, 15, 'n1')
    pts(gl, [(17, 15), (18, 15), (19, 15)], 'b5')       # näsbrygga
    px(gl, 11, 15, 'b5')
    # ögon bakom glasen
    ey = new(40, 40)
    if expr == 'happy':
        for cx in (14, 20):
            pts(ey, [(cx - 1, 16), (cx, 15), (cx + 1, 16)], 'ink')
    elif expr == 'neutral':
        for cx in (14, 20):
            pts(ey, [(cx, 16), (cx, 17)], 'ink')
    elif expr == 'think':
        for cx in (14, 20):
            pts(ey, [(cx + 1, 15), (cx + 1, 16)], 'ink')
    elif expr == 'wow':
        for cx in (14, 20):
            pts(ey, [(cx, 15), (cx, 16), (cx, 17)], 'ink')
            px(ey, cx - 1, 16, 'ink')
    # kinder, näsa, mun
    fc = new(40, 40)
    px(fc, 18, 18, 'sk3'); px(fc, 19, 19, 'sk3')
    for cx in (11, 23):
        pts(fc, [(cx, 20), (cx + 1, 20)], 'r2')
    if expr == 'happy':
        pts(fc, [(15, 21), (16, 22), (17, 22), (18, 22), (19, 22), (20, 22), (21, 21)], 'ink')
        pts(fc, [(17, 23), (18, 23), (19, 23)], 'r4')
        pts(fc, [(16, 23), (20, 23)], 'ink')
        pts(fc, [(17, 24), (18, 24), (19, 24)], 'ink')
    elif expr == 'neutral':
        pts(fc, [(16, 22), (17, 23), (18, 23), (19, 23), (20, 22)], 'ink')
    elif expr == 'think':
        pts(fc, [(17, 23), (18, 23), (19, 22), (20, 22)], 'ink')
        # finger mot hakan
        grid(fc, 25, 21, ['SS', 'SSs', 'sS'], INGA_LEG)
        # liten tankebubbla
        pts(fc, [(31, 8), (32, 6)], 'n2')
        grid(fc, 32, 2, ['.WW.', 'WWWW', '.WW.'], INGA_LEG)
    elif expr == 'wow':
        grid(fc, 17, 21, ['.k.', 'kMk', 'kMk', '.k.'], INGA_LEG)
        # glittriga stjärnor runt
        for sx, sy in ((5, 5), (33, 8), (31, 3)):
            pts(fc, [(sx, sy - 1), (sx - 1, sy), (sx, sy), (sx + 1, sy), (sx, sy + 1)], 'y2')
            px(fc, sx, sy, 'y1')
    # ögonbryn
    br = new(40, 40)
    if expr == 'think':
        pts(br, [(12, 12), (13, 12), (14, 12), (21, 11), (22, 11), (23, 12)], 'hr3')
    elif expr == 'wow':
        pts(br, [(12, 11), (13, 11), (14, 11), (21, 11), (22, 11), (23, 11)], 'hr3')
    else:
        pts(br, [(12, 12), (13, 12), (14, 12), (21, 12), (22, 12), (23, 12)], 'hr3')
    im = compose_p([(body, 'inkwarm'), (sj, 'inkwarm'), (hd, 'inkwarm')])
    for l_ in (gl, ey, br, fc):
        im.alpha_composite(l_)
    return im


def compose_p(layers):
    im = new(40, 40)
    for lay_, ink in layers:
        if ink:
            outline(lay_, ink)
        im.alpha_composite(lay_)
    return im


def torvald():
    """Inramat gammalt foto av morfar Torvald: vitt skägg, samma mössa, pipa, i träram."""
    im = new(40, 40)
    # träram
    for y in range(40):
        for x in range(40):
            edge = min(x, y, 39 - x, 39 - y)
            if edge < 4:
                c = ['b6', 'b4', 'b3', 'b5'][edge]
                if edge == 1 and (x + y) % 5 == 0:
                    c = 'b5'
                if edge == 2 and x < 39 - y and x <= y:
                    c = 'b2'      # ljus från vänster
                px(im, x, y, c)
            else:
                # foto: varm sepiaton, mörkare i hörnen (vinjett)
                d = math.hypot(x - 19.5, y - 17)
                c = 'b1' if d < 15 else ('b2' if d < 20 else 'b3')
                if (x + y) % 2 == 0 and (13.5 <= d < 15 or 19 <= d < 20.5):
                    c = 'b2' if d < 17 else 'b3'
                px(im, x, y, c)
    # figuren: sepia (bruna toner, men mössan i blekt rött)
    T = {
        'R': '#c9705a', 'r': '#a4513f', 'W': '#f6e6cc', 'w': '#dcc3a0',
        'S': '#e8bf92', 's': '#c99b70', 'B': '#fbf3e6', 'b': '#dccdb6', 'E': 'b6',
        'J': '#6b5a4a', 'j': '#54463a', 'P': 'b5', 'p': 'b6', 'k': 'b6', 'm': '#a77b55',
    }
    rows = [
        '.............WWW..............',
        '............WWWww.............',
        '.........RRRRRRRRRR...........',
        '.......RRRRRRRRRRRRRr.........',
        '......RRWRRRWRRRWRRRRr........',
        '......RWRWRWRWRWRWRWRr........',
        '.....WWWWWWWWWWWWWWWWWw.......',
        '.....RrRrRrRrRrRrRrRrRr.......',
        '......SSSSSSSSSSSSSSSSs.......',
        '......SSbbbSSSSSbbbSSSs.......',
        '......SSSEESSSSSEESSSSs.......',
        '......SSSSSSSmSSSSSSSSs.......',
        '......sBBSSSSmmSSSSBBBs.......',
        '......BBBBBBBBBBBBBBBBB.......',
        '......BBBBBBbbbbbBBBBBB.......',
        '......BBBBBBBBBBBBBBBBB.......',
        '.......BBBBBBBBBBBBBBB........',
        '.......bBBBBBBBBBBBBBb........',
        '........bBBBBBBBBBBBb.........',
        '.....JJJJbBBBBBBBBBbJJJJ......',
        '...JJJJJJJbBBBBBBbJJJJJJJJ....',
        '..JJJJJJJJJjbBBbjJJJJJJJJJJ...',
        '.JJJJJJJJJJJjbbjJJJJJJJJJJJJ..',
        '.JJJJJJJJJJJJjjJJJJJJJJJJJJJ..',
        'JJJJJJJJJJJJJJJJJJJJJJJJJJJJJ.',
        'JJJJJJJJJJJJJJJJJJJJJJJJJJJJJ.',
        'jJJJJJJJJJJJJJJJJJJJJJJJJJJJj.',
        'jjJJJJJJJJJJJJJJJJJJJJJJJJJjj.',
        'jjjJJJJJJJJJJJJJJJJJJJJJJJjjj.',
        'jjjjJJJJJJJJJJJJJJJJJJJJJjjjj.',
        'jjjjJJJJJJJJJJJJJJJJJJJJJjjjj.',
        'jjjjJJJJJJJJJJJJJJJJJJJJJjjjj.',
    ]
    fig = new(40, 40)
    grid(fig, 5, 4, rows, T)
    # klipp figuren till fotot (innanför ramen)
    for y in range(40):
        for x in range(40):
            if min(x, y, 39 - x, 39 - y) < 4:
                fig.putpixel((x, y), CLEAR)
    outline(fig, 'b6')
    for y in range(40):
        for x in range(40):
            if min(x, y, 39 - x, 39 - y) < 4:
                fig.putpixel((x, y), CLEAR)
    im.alpha_composite(fig)
    # pipan: skaft från mungipan och ett huvud med glöd, rök som ringlar upp
    pts(im, [(25, 17), (26, 17), (27, 18), (28, 18)], 'b6')
    grid(im, 28, 15, ['kkkk', 'kPPk', 'kPpk', '.kk.'], {'k': 'b6', 'P': 'b4', 'p': 'b5'})
    px(im, 29, 15, 'r3'); px(im, 30, 15, 'y3')
    for x_, y_ in ((30, 13), (31, 12), (31, 11), (30, 10), (30, 9), (31, 8)):
        px(im, x_, y_, '#fbf3e6')
    # spik och snöre upptill
    px(im, 19, 1, 'sv2'); px(im, 20, 1, 'sv4')
    return im


# ------------------------------------------------------------------ bygg
def build(put, anchor):
    frames, tip = angler_frames()
    anims = {'idle': [0, 4, 3], 'jig': [4, 4, 6], 'reel': [8, 4, 10], 'cheer': [12, 4, 6], 'drill': [16, 4, 10]}
    put('angler', 'chars/angler.png', frames, fps=3, anims=anims)
    anchor('angler', tip=list(tip), feet=[14, 35])
    for name, (a, n, fps) in anims.items():
        strip_preview('b_angler_%s' % name, frames[a:a + n], scale=6, bg=('#e8f1f7', '#c3d6e6'))
        gif('b_angler_%s' % name, frames[a:a + n], scale=6, fps=fps, bg='#c3d6e6')
    strip_preview('b_angler_all', frames, scale=4, bg=('#e8f1f7', '#1f3159'), perrow=4)
    ps = []
    for e in ('happy', 'neutral', 'think', 'wow'):
        im = inga(e)
        put('inga_' + e, 'chars/inga_%s.png' % e, im)
        ps.append(im)
    tv = torvald()
    put('torvald', 'chars/torvald.png', tv)
    ps.append(tv)
    preview('b_portraits', ps, scale=6, cols=5, bg='#4a6fa5')
