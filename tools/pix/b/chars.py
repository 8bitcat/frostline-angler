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


def head_layer(ox, oy, face='open', pom_dx=0, hat=None, t=0):
    """Huvud med mössa; (ox, oy) = mössans övre vänstra hörn. Ger tre lager (ansikte, mössa, tofs).
    hat = en av de nya mössorna i HATS (1.1); None = den röda tofsmössan."""
    fl = new(W, H)
    grid(fl, ox, oy + len(HAT), FACE[face], LEG)
    if hat:
        hl, pl = HATS[hat](ox, oy, pom_dx, t)
        return fl, hl, pl
    hl = new(W, H)
    grid(hl, ox, oy, HAT, LEG)
    pl = new(W, H)
    grid(pl, ox + 4 + pom_dx, oy - 3, POM, LEG)
    return fl, hl, pl


# ------------------------------------------------------------------ 1.1: fem nya mössor
# Varje mössa ritas i samma två lager som den röda (mössan + tofsen/toppen, var för sig med bläckkontur), så att
# figuren byggs exakt som förut. Alla täcker den röda mössans pixlar helt (mössan, tofsen i alla tre lägen och
# konturerna), så att en överläggsbild räcker: build() räknar fram den och kontrollerar att inget behöver suddas.
HEADPOS = []          # mössans övre vänstra hörn i varje ruta (fylls av angler_frames)


def knit_hat(ox, oy, pom_dx, leg, rows=None, pom=None, pleg=None):
    hl = new(W, H)
    grid(hl, ox, oy, rows or HAT, leg)
    pl = new(W, H)
    grid(pl, ox + 4 + pom_dx, oy - 3, pom or POM, pleg or leg)
    return hl, pl


def hat_blue(ox, oy, pom_dx, t):
    """Blå stickad mössa med vita snöflingeprickar och vit tofs."""
    leg = dict(LEG, R='w4', r='w5', L='w3', D='w6', W='n1', w='n3', v='n4')
    rows = ['.....RRRRRR......',
            '...LRRRRRRRRr....',
            '..LRRRWRRRRRRr...',
            '.LRRWWWRRRRWRRr..',
            '.RRRRWRRRRWWWRr..',
            '.RRRRRRRRRRRWRRr.',
            'WWWWWWWWWWWWWWWWw',
            'RrRrRrRrRrRrRrRrr']
    return knit_hat(ox, oy, pom_dx, leg, rows)


def hat_light(ox, oy, pom_dx, t):
    """Fyrmössan: röd- och vitrandig som fyren, med en gul tofs som lyser som fyrljuset."""
    leg = dict(LEG, Y='y2', y='y3', Q='y1')
    rows = ['.....RRRRRR......',
            '...LRRRRRRRRr....',
            '..WWWWWWWWWWWw...',
            '.LRRRRRRRRRRRRr..',
            '.WWWWWWWWWWWWWw..',
            '.RRRRRRRRRRRRRRr.',
            'WWWWWWWWWWWWWWWWw',
            'RrRrRrRrRrRrRrRrr']
    pom = ['.QQY.',
           'QQYYy',
           'QYYyy',
           '.yyy.']
    return knit_hat(ox, oy, pom_dx, leg, rows, pom, leg)


def hat_gold(ox, oy, pom_dx, t):
    """Guldmössan: guldstickad med glittrande prickar; gnistorna läggs på i HAT_FX."""
    leg = dict(LEG, R='y3', r='y4', L='y2', D='y5', W='y1', w='y2', v='y3')
    rows = ['.....RRRRRR......',
            '...LRRRRRRRRr....',
            '..LRRRRRRRRRRr...',
            '.LRRWRRRWRRRWRr..',
            '.RWRRRWRRRWRRRr..',
            '.RRRRRRRRRRRRRRr.',
            'WWWWWWWWWWWWWWWWw',
            'RrRrRrRrRrRrRrRrr']
    pleg = dict(LEG, W='n1', w='y1', v='y2')
    return knit_hat(ox, oy, pom_dx, leg, rows, POM, pleg)


def hat_fur(ox, oy, pom_dx, t):
    """Pälsmössa (öronlappsmössa): rund pälstopp, tjockt pälsbräm och en öronlapp som hänger ner bakom kinden."""
    hl = new(W, H)
    cx = ox + 8.0
    # toppen (mörkare päls) – hög nog att täcka den röda tofsen
    for y in range(oy - 3, oy + 3):
        for x in range(ox, ox + 17):
            if ((x + 0.5 - cx) / 7.6) ** 2 + ((y + 0.5 - (oy + 2.2)) / 5.6) ** 2 <= 1.0:
                c = 'b4'
                if (x + 0.5 - cx) + (y + 0.5 - oy) * 1.2 < -5:
                    c = 'b3'
                elif (x + 0.5 - cx) > 4.5:
                    c = 'b5'
                if (x * 3 + y * 5) % 7 == 0:
                    c = 'b5' if c != 'b5' else 'b6'
                px(hl, x, y, c)
    # brämet: tjock ljus päls runt pannan
    for y in range(oy + 2, oy + 8):
        for x in range(ox - 1, ox + 18):
            if (y == oy + 2 and x in (ox - 1, ox + 17)) or (y == oy + 7 and x in (ox - 1, ox + 17)):
                continue
            c = 'b2'
            if y == oy + 2 or x < ox + 1:
                c = 'b1'
            if y == oy + 7 or x > ox + 15:
                c = 'b3'
            if (x * 5 + y * 3) % 6 == 0 and y > oy + 2:
                c = 'b3' if c != 'b3' else 'b4'
            px(hl, x, y, c)
    # öronlappen bakom kinden (vänster = bakhuvudet)
    for y in range(oy + 8, oy + 12):
        for x in range(ox - 1, ox + 3):
            if y == oy + 11 and x in (ox - 1, ox + 2):
                continue
            px(hl, x, y, 'b2' if x < ox + 1 else 'b3')
    px(hl, ox + 1, oy + 9, 'b4'); px(hl, ox, oy + 10, 'b4')
    return hl, new(W, H)


def hat_deep(ox, oy, pom_dx, t):
    """Djuphavsmössan: mörkt marinblå hög mössa med uppvikt kant; lockbetet läggs på i HAT_FX."""
    hl = new(W, H)
    cx = ox + 8.0
    for y in range(oy - 3, oy + 6):
        for x in range(ox, ox + 17):
            if ((x + 0.5 - cx) / 8.6) ** 2 + ((y + 0.5 - (oy + 3.0)) / 6.4) ** 2 <= 1.0:
                c = 'n8'
                if (x + 0.5 - cx) + (y + 0.5 - oy) * 0.9 < -5.5:
                    c = 'n7'
                elif (x + 0.5 - cx) > 5:
                    c = 'n9'
                if (x - ox) % 3 == 1 and y > oy - 2 and c == 'n8':
                    c = 'n9'        # stickade ränder
                px(hl, x, y, c)
    # uppvikt kant (resår) med en smal isblå rand
    for y in range(oy + 5, oy + 8):
        for x in range(ox, ox + 17):
            c = 'n7' if (x - ox) % 2 == 0 else 'n8'
            if y == oy + 6:
                c = 'w4' if (x - ox) % 2 == 0 else 'w5'
            if x == ox:
                c = 'n6'
            px(hl, x, y, c)
    return hl, new(W, H)


def hat_pass(ox, oy, pom_dx, t):
    """Passmössan (1.2, Isfiskepasset): grönblå stickad mössa med ett guldrandigt band och guldtofs."""
    leg = dict(LEG, R='a4', r='a5', L='a3', D='a6', W='y2', w='y4', v='y5')
    rows = ['.....RRRRRR......',
            '...LRRRRRRRRr....',
            '..LRRWRRRRWRRr...',
            '.LRRRRRRRRRRRRr..',
            '.RWRRRRWRRRRRWr..',
            '.RRRRRRRRRRRRRRr.',
            'WWWWWWWWWWWWWWWWw',
            'RrRrRrRrRrRrRrRrr']
    return knit_hat(ox, oy, pom_dx, leg, rows)


HATS = {'blue': hat_blue, 'fur': hat_fur, 'light': hat_light, 'deep': hat_deep, 'gold': hat_gold, 'pass': hat_pass}


def fx_gold(im, ox, oy, k):
    """Guldmössan gnistrar: små korsstjärnor som tänds på olika ställen runt mössan."""
    spots = [(-2, 1), (17, -1), (14, -3), (-1, 5), (18, 4), (2, -2)]
    for i, (dx, dy) in enumerate(spots):
        ph = (k + i * 3) % 6
        x, y = ox + dx, oy + dy
        if ph == 0:
            for ddx, ddy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                px(im, x + ddx, y + ddy, 'y1' if (ddx or ddy) else 'n1')
        elif ph == 1:
            px(im, x, y, 'y2')
    # en glimt på själva mössan
    gl = [(3, 2), (9, 4), (12, 1), (6, 5)][k % 4]
    px(im, ox + gl[0], oy + gl[1], 'n1')


def fx_deep(im, ox, oy, k):
    """Djuphavsmössans lockbete: ett spö som böjer sig fram från toppen med en lysande kula (som marulken)."""
    sp = [(ox + 12, oy - 3), (ox + 13, oy - 4), (ox + 14, oy - 4), (ox + 15, oy - 4), (ox + 16, oy - 3)]
    for x, y in sp:
        px(im, x, y, 'ink')
    bx, by = ox + 16, oy - 2
    glow = k % 2 == 0
    grid(im, bx - 1, by - 1, ['.k..', 'kAak', 'kaak', '.kk.'], {'k': 'ink', 'A': 'a1' if glow else 'a2', 'a': 'a3'})
    if glow:
        px(im, bx + 2, by - 1, 'a2'); px(im, bx + 3, by + 1, 'a2')


HAT_FX = {'gold': fx_gold, 'deep': fx_deep}
PET_FOOT = (-7, 36)   # följeslagarens fotpunkt (nederkant mitt) i fiskarens koordinater: drawFoot(ax + x, ay + y)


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
              rod_hand=None, hat=None, t=0):
    """Sittande på hinken. hand = närmaste vanten; rod_hand = vanten som håller spöet (om den andra vevar)."""
    hx, hy = SIT_HEAD
    fl, hl, pl = head_layer(hx, hy + head_dy, face, pom_dx, hat, t)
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


def stand_frame(dy=0, pom_dx=0, face='happy', hands=((10, 9), (21, 9)), up=True, extra=None, lean=0, hat=None, t=0):
    hx, hy = STAND_HEAD
    fl, hl, pl = head_layer(hx + lean, hy + dy, face, pom_dx, hat, t)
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


def angler_frames(hat=None):
    """De 20 rutorna. hat = en ny mössa (HATS) i stället för den röda; HEADPOS får mössans övre vänstra hörn per ruta."""
    frames = []
    HEADPOS.clear()
    # idle: andas (huvudet 0,0,1,1), tofsen gungar, spöet stilla
    tip0 = None
    for k in range(4):
        im, end = sit_frame(head_dy=[0, 0, 1, 1][k], pom_dx=[0, 1, 0, -1][k], hat=hat, t=len(frames))
        HEADPOS.append((SIT_HEAD[0], SIT_HEAD[1] + [0, 0, 1, 1][k]))
        if k == 0:
            tip0 = end
        frames.append(im)
    # jig: små ryck med spöet
    for k in range(4):
        hy = [0, -2, -1, 0][k]
        tipy = [30, 26, 28, 30][k]
        im, _ = sit_frame(head_dy=0, pom_dx=[0, -1, 0, 1][k], hand=(21, 26 + hy), tip=(30, tipy), hat=hat, t=len(frames))
        HEADPOS.append(SIT_HEAD)
        frames.append(im)
    # reel: vevar, spöet böjt nedåt
    for k in range(4):
        ox, oy = [(0, -1), (1, 0), (0, 1), (-1, 0)][k]
        im, _ = sit_frame(head_dy=[0, 0, 1, 1][k], face='focus', hand=(18 + ox, 28 + oy), tip=(29, 33), bend=3.0,
                          reel_phase=k, rod_hand=(22, 26), hat=hat, t=len(frames))
        HEADPOS.append((SIT_HEAD[0], SIT_HEAD[1] + [0, 0, 1, 1][k]))
        frames.append(im)
    # cheer: står upp med händerna i luften
    for k in range(4):
        dy = [0, 1, 0, 1][k]
        lh = [(4, 7), (4, 9), (4, 6), (4, 9)][k]
        rh = [(28, 7), (28, 9), (28, 6), (28, 9)][k]
        frames.append(stand_frame(dy=dy, pom_dx=[0, 1, 0, -1][k], hands=(lh, rh), hat=hat, t=len(frames)))
        HEADPOS.append((STAND_HEAD[0], STAND_HEAD[1] + dy))
    # drill: står och vevar en isborr ned i isen till höger
    for k in range(4):
        ex = new(W, H)
        dy = [0, 1, 0, 1][k]
        l, r = auger(ex, 26, 19 + dy, 34, k)
        outline(ex, 'ink')
        ice_chips(ex, 26, 35, k)
        frames.append(stand_frame(dy=dy, pom_dx=[1, 0, -1, 0][k], face='focus', hands=(l, r), up=False,
                                  extra=ex, lean=1, hat=hat, t=len(frames)))
        HEADPOS.append((STAND_HEAD[0] + 1, STAND_HEAD[1] + dy))
    if hat in HAT_FX:
        for k, f in enumerate(frames):
            HAT_FX[hat](f, HEADPOS[k][0], HEADPOS[k][1], k)
    return frames, tip0



# ------------------------------------------------------------------ 1.1: följeslagarna (sitter till vänster om fiskaren, vända mot honom)
def shade_ell(im, cx, cy, rx, ry, hi, mid, lo, cut=None):
    """Ellips med ljus uppifrån vänster: hi i övre vänstra kanten, lo nere till höger."""
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1.0 and (cut is None or cut(x, y)):
                k = dx * 0.6 + dy * 0.8
                px(im, x, y, hi if k < -0.55 else (lo if k > 0.5 else mid))


def pet_cat(frame):
    """Katten Morris: rödrandig, sitter med svansen runt tassarna. Ruta 1 = blinkar och viftar med svansspetsen."""
    im = new(16, 15)
    b = new(16, 15)
    shade_ell(b, 6.5, 10.0, 4.6, 3.6, 'tb1', 'tb2', 'tb3')            # bakdel
    shade_ell(b, 9.5, 8.5, 3.0, 4.2, 'tb1', 'tb2', 'tb3')             # bröst
    shade_ell(b, 11.2, 4.6, 3.6, 3.0, 'tb1', 'tb2', 'tb3')            # huvud
    grid(b, 8, 0, ['L....l', 'LL..lL', 'LLLLLL'], {'L': 'tb2', 'l': 'tb3'})   # öron
    px(b, 9, 1, 'pk2'); px(b, 13, 1, 'pk2')
    rect(b, 10, 10, 3, 3, 'tb2'); rect(b, 12, 10, 1, 3, 'tb3')        # framben
    # vitt bröst, nos och tassar
    for x, y in ((12, 6), (13, 6), (12, 7), (11, 8), (12, 8), (11, 9), (14, 5), (14, 6), (13, 5)):
        px(b, x, y, 'n1')
    rect(b, 10, 12, 3, 1, 'n1'); px(b, 9, 12, 'n2')
    # svansen ligger runt framtassarna och spetsen viftar
    tail = [(2, 12), (3, 13), (4, 13), (5, 13), (6, 13), (7, 13), (8, 13), (9, 13)]
    for x, y in tail:
        px(b, x, y, 'tb2')
    px(b, 9, 13, 'tb4'); px(b, 10, 13, 'tb4' if frame == 0 else CLEAR)
    if frame == 1:
        px(b, 10, 12, 'tb4'); px(b, 9, 13, 'tb2')
    # ränder
    for x, y in ((4, 8), (4, 9), (6, 7), (6, 8), (3, 11), (8, 6), (10, 2), (11, 2), (12, 2), (5, 12), (7, 12)):
        px(b, x, y, 'tb4')
    outline(b, 'ink')
    im.alpha_composite(b)
    # öga, nos
    if frame == 0:
        px(im, 13, 4, 'ink'); px(im, 12, 4, 'g2')
    else:
        px(im, 13, 4, 'tb4'); px(im, 12, 4, 'tb4')
    px(im, 15, 5, 'pk3')
    return im


DOG = [
    '..........K...K...',
    '.........KpK.KpK..',
    '.........KKKKKKK..',
    '........KHHKKKKKW.',
    '........KHKKKEWWWW',
    '........KKKKWWWWWN',
    '........KKKWWWWWw.',
    '.......KKKKWWWww..',
    '..TT...KKKKWWWW...',
    '.T..T.KKKKKWWWW...',
    '.T.WT.KKKKKWWWW...',
    '..TTKKKKKKKWWWW...',
    '.KKKKKKKKKgWWWW...',
    'KHKKKKKKKKgWWWWw..',
    'KKKKKKKKKgWWWWWw..',
    '.KKKKKKKgWWWWWWw..',
    '.WWWWWWgWWWwWWWw..',
    '..wwwww..www.www..',
]
DOG_LEG = {'K': 'sv4', 'H': 'sv3', 'g': 'sv5', 'T': 'sv3', 'W': 'n1', 'w': 'n3', 'E': 'sv4', 'N': 'ink', 'p': 'pk2'}


def pet_dog(frame):
    """Hunden Lajka: husky med grå mantel, vit mask och ringlad svans. Ruta 1 = blinkar och viftar på svansen."""
    rows = list(DOG)
    if frame == 1:     # svansen lyfts en rad
        tail = [r[:5] for r in rows[8:12]]
        for i in range(8, 12):
            rows[i] = '.....' + rows[i][5:]
        for i, t in enumerate(tail):
            rows[7 + i] = ''.join(t[j] if t[j] != '.' else rows[7 + i][j] for j in range(5)) + rows[7 + i][5:]
        rows[11] = '....' + rows[11][4:] if rows[11][4] == 'K' else rows[11]
        rows[11] = rows[11][:4] + 'K' + rows[11][5:]
    im = new(20, 20)
    b = new(20, 20)
    grid(b, 1, 1, rows, DOG_LEG)
    outline(b, 'ink')
    im.alpha_composite(b)
    px(im, 14, 5, 'w3' if frame == 0 else 'sv5')        # isblått öga (blinkar)
    if frame == 0:
        px(im, 15, 5, 'n1')
    px(im, 18, 7, 'r3')                                 # tungan
    return im


SEAL = [
    '.............WWWW..',
    '............WWWWWWW',
    '......WWWW..WWWWWWW',
    '....WWWWWWWWWWWWWWW',
    '..WWWWWWWWWWWWWWWWW',
    'F.WWWWWWWWWWWWWWWW.',
    'FFWWWWWWWWWWWWWWW..',
    'FWWWWWWWWWWWWWWW...',
    '..WWWWWWWWWFFWW....',
    '...........FF......',
]


def pet_seal(frame):
    """Sälungen Pricken: vit med grå prickar, ligger på magen med huvudet uppe. Ruta 1 = blinkar och lyfter bakfenorna."""
    rows = list(SEAL)
    if frame == 1:
        rows[4] = 'F' + rows[4][1:]; rows[5] = 'FF' + rows[5][2:]; rows[6] = 'F.' + rows[6][2:]; rows[7] = '.W' + rows[7][2:]
    m = new(20, 12)
    grid(m, 0, 1, rows, {'W': 'n2', 'F': 'n3'})
    b = new(20, 12)
    # skuggning per kolumn: ljus ovankant, mörk underkant
    for x in range(20):
        ys = [y for y in range(12) if m.getpixel((x, y))[3] and m.getpixel((x, y)) == col('n2')]
        for i, y in enumerate(ys):
            c = 'n1' if i <= len(ys) * 0.4 else ('n2' if i < len(ys) - 1 else 'n3')
            px(b, x, y, c)
        for y in range(12):
            if m.getpixel((x, y)) == col('n3'):
                px(b, x, y, 'n3')
    for x, y in ((5, 6), (8, 5), (10, 8), (4, 8), (12, 6), (7, 8), (15, 3)):
        px(b, x, y, 'sv4')                                    # prickar
    outline(b, 'ink')
    im = new(20, 12)
    im.alpha_composite(b)
    if frame == 0:
        grid(im, 15, 3, ['ek', 'kk'], {'k': 'ink', 'e': 'n1'})    # stora mörka ögon
    else:
        pts(im, [(15, 4), (16, 4)], 'ink')
    pts(im, [(19, 4), (19, 5)], 'ink')                      # nosen
    pts(im, [(17, 6), (18, 6)], 'n4')                       # munnen
    pts(im, [(13, 6), (14, 7)], 'n3')                       # hakan mot kroppen
    return im


def pet_fox(frame):
    """Polarräven Frost (1.2, Isfiskepasset): vit vinterpäls med blågrå skuggor, sitter med den yviga svansen runt
    tassarna som katten. Ruta 1 = blinkar och viftar med svansen."""
    im = new(16, 15)
    b = new(16, 15)
    shade_ell(b, 6.5, 10.0, 4.6, 3.6, 'n1', 'sv2', 'sv3')            # bakdel
    shade_ell(b, 9.5, 8.5, 3.0, 4.2, 'n1', 'sv2', 'sv3')             # bröst
    shade_ell(b, 11.2, 4.6, 3.6, 3.0, 'n1', 'sv2', 'sv3')            # huvud
    grid(b, 8, 0, ['L....l', 'LL..lL', 'LLLLLL'], {'L': 'sv2', 'l': 'sv3'})   # spetsiga öron
    px(b, 9, 1, 'pk2'); px(b, 13, 1, 'pk2')
    rect(b, 10, 10, 3, 3, 'sv2'); rect(b, 12, 10, 1, 3, 'sv3')        # framben
    for x, y in ((14, 5), (14, 6), (13, 6), (12, 7)):                  # nosen spetsigare och ljus
        px(b, x, y, 'n1')
    px(b, 15, 6, 'sv2')
    rect(b, 10, 12, 3, 1, 'n1')
    # yvig svans runt tassarna, två rader tjock
    for x in range(1, 10):
        px(b, x, 13, 'sv2'); px(b, x, 12, 'n1' if x < 8 else 'sv2')
    px(b, 1, 11, 'n1'); px(b, 2, 11, 'n1')
    if frame == 1:
        px(b, 0, 11, 'n1'); px(b, 1, 10, 'n1'); px(b, 1, 13, CLEAR)
    outline(b, 'sv5')
    im.alpha_composite(b)
    if frame == 0:
        px(im, 13, 4, 'ink'); px(im, 12, 4, 'w4')
    else:
        px(im, 13, 4, 'sv4'); px(im, 12, 4, 'sv4')
    px(im, 15, 5, 'ink')
    return im


PETS = {'pet_cat': pet_cat, 'pet_dog': pet_dog, 'pet_seal': pet_seal, 'pet_fox': pet_fox}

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


def sigge(expr):
    """Sigge, fiskaren vid fjorden (1.1): gul sydväst och oljerock, vitt helskägg, rödbrusig näsa.
    Samma storlek, inramning och fyra uttryck som Inga (happy, neutral, think, wow), så att koden kan byta dem."""
    cx = 19.5
    # oljerocken: breda axlar, gul med veck, uppfälld krage
    body = new(40, 40)
    for y in range(27, 40):
        half = min(18, 8 + int((y - 26) * 2.6))
        for x in range(int(cx - half), int(cx + half) + 1):
            f = (x - (cx - half)) / (2 * half)
            c = 'y3'
            if f < 0.12:
                c = 'y2'
            elif f > 0.86 or y >= 38:
                c = 'y4'
            if (x in (9, 30) and y > 30) or (x in (13, 26) and y > 33):
                c = 'y4'                       # veck i den styva oljerocken
            px(body, x, y, c)
    coll = new(40, 40)
    for y in range(24, 33):
        for dx in range(0, 6):
            k = y - 24
            if dx <= min(5, 1 + k // 2):
                px(coll, int(cx) - 7 - dx + (k // 3), y, 'y2' if dx < 2 else 'y3')
                px(coll, int(cx) + 8 + dx - (k // 3), y, 'y3' if dx < 2 else 'y4')
    # huvudet
    hd = new(40, 40)
    shade_face = lambda x, y: 'sk2' if (x < 12 or x > 27) else 'sk1'
    for y in range(9, 30):
        for x in range(9, 31):
            if ((x + 0.5 - cx) / 9.0) ** 2 + ((y + 0.5 - 18.5) / 9.6) ** 2 <= 1.0:
                px(hd, x, y, shade_face(x, y))
    # vita hårtofsar vid tinningarna
    for (x, y) in ((10, 15), (10, 16), (11, 16), (10, 17), (29, 15), (29, 16), (28, 16), (29, 17)):
        px(hd, x, y, 'hr1')
    # helskägget
    br = new(40, 40)
    for y in range(19, 36):
        for x in range(8, 32):
            w_ = 10.2 - max(0, y - 26) * 0.95
            if abs(x + 0.5 - cx) <= w_ and (y >= 22 or abs(x + 0.5 - cx) >= 7.2):
                c = 'hr1'
                if (x % 3 == 1 and y > 25 and (y + x) % 4 != 0) or abs(x + 0.5 - cx) > w_ - 1:
                    c = 'hr2'          # skäggstrån
                if y >= 32 or (x + 0.5 - cx) > w_ - 1.5 and y > 26:
                    c = 'hr3' if y >= 33 else 'hr2'
                px(br, x, y, c)
    # sydvästen: rund kulle och ett brett brätte som hänger ner på sidorna
    hat = new(40, 40)
    for y in range(2, 14):
        for x in range(9, 31):
            if ((x + 0.5 - cx) / 9.8) ** 2 + ((y + 0.5 - 11.0) / 8.6) ** 2 <= 1.0 and y <= 12:
                k = (x + 0.5 - cx) / 9.8 + (y + 0.5 - 11.0) / 8.6 * 0.8
                c = 'y2' if k < -0.75 else ('y4' if k > 0.45 else 'y3')
                if x == 19 and 4 <= y <= 11:
                    c = 'y4'                   # sömmen
                px(hat, x, y, c)
    for x in range(3, 37):
        d = (x + 0.5 - cx)
        top = 11.2 + 0.0105 * d * d
        thick = 2.2 + 0.07 * abs(d)
        for y in range(int(top), int(top + thick) + 1):
            if top - 0.5 <= y + 0.5 <= top + thick:
                c = 'y2' if y + 0.5 < top + 1.0 else 'y3'
                if y + 0.5 > top + thick - 1.0:
                    c = 'y4' if abs(d) < 9 else 'y5'   # undersidan syns på sidorna
                if d > 12:
                    c = 'y4' if c == 'y3' else c
                px(hat, x, y, c)
    im = compose_p([(body, 'inkwarm'), (coll, 'inkwarm'), (hd, 'inkwarm'), (br, 'inkwarm'), (hat, 'inkwarm')])
    # skugga under brättet, knappar
    for x in range(12, 28):
        if im.getpixel((x, 14))[:3] == col('sk1')[:3]:
            px(im, x, 14, 'sk2')
    for y in (36, 38):
        px(im, 19, y, 'b5'); px(im, 20, y, 'b4')
    # ansiktet
    fc = new(40, 40)
    ey = 17
    if expr == 'happy':
        for ex in (15, 23):
            pts(fc, [(ex - 1, ey + 1), (ex, ey), (ex + 1, ey + 1)], 'ink')
    elif expr == 'neutral':
        for ex in (15, 23):
            pts(fc, [(ex, ey), (ex, ey + 1)], 'ink')
    elif expr == 'think':
        for ex in (15, 23):
            pts(fc, [(ex + 1, ey - 1), (ex + 1, ey)], 'ink')
    elif expr == 'wow':
        for ex in (15, 23):
            pts(fc, [(ex, ey - 1), (ex, ey), (ex, ey + 1)], 'ink'); px(fc, ex - 1, ey, 'ink')
    # yviga vita ögonbryn
    by = {'think': (15, 14), 'wow': (14, 14)}.get(expr, (15, 15))
    pts(fc, [(13, by[0]), (14, by[0]), (15, by[0]), (16, by[0] - 1 if expr != 'neutral' else by[0])], 'hr3')
    pts(fc, [(22, by[1]), (23, by[1]), (24, by[1]), (25, by[1])], 'hr3')
    pts(fc, [(14, by[0] - 1), (23, by[1] - 1), (24, by[1] - 1)], 'hr1')
    # rödbrusig potatisnäsa och kinder
    grid(fc, 18, 18, ['.ss.', 'sRRs', 'sRrs', '.ss.'], {'s': 'sk2', 'R': 'r2', 'r': 'sk3'})
    px(fc, 19, 19, 'r1')
    for x in (12, 13, 26, 27):
        px(fc, x, 20, 'r2')
    # mustasch ovanpå skägget
    for x in range(13, 27):
        d = abs(x + 0.5 - 20)
        if d < 7:
            px(fc, x, 22, 'hr1'); px(fc, x, 23, 'hr2' if d > 4 else 'hr1')
    px(fc, 13, 24, 'hr2'); px(fc, 26, 24, 'hr2')
    # munnen under mustaschen
    if expr == 'happy':
        grid(fc, 17, 24, ['kkkkkk', '.kMMk.', '..kk..'], {'k': 'inkwarm', 'M': 'r4'})
    elif expr == 'neutral':
        pts(fc, [(18, 24), (19, 24), (20, 24), (21, 24)], 'inkwarm')
    elif expr == 'think':
        pts(fc, [(19, 24), (20, 24), (21, 25)], 'inkwarm')
        # handen kliar skägget
        grid(fc, 25, 26, ['.SS.', 'SSSs', 'SSss', '.ss.'], {'S': 'sk1', 's': 'sk2'})
        pts(fc, [(31, 8), (32, 6)], 'n2')
        grid(fc, 32, 1, ['.WW.', 'WWWW', '.WW.'], {'W': 'n1'})
    elif expr == 'wow':
        grid(fc, 18, 24, ['.k.', 'kMk', '.k.'], {'k': 'inkwarm', 'M': 'r4'})
        for sx, sy in ((4, 5), (35, 4), (33, 9)):
            pts(fc, [(sx, sy - 1), (sx - 1, sy), (sx, sy), (sx + 1, sy), (sx, sy + 1)], 'y2')
            px(fc, sx, sy, 'y1')
    im.alpha_composite(fc)
    if expr == 'think':
        outline_only = new(40, 40)
        grid(outline_only, 25, 26, ['.SS.', 'SSSs', 'SSss', '.ss.'], {'S': 'sk1', 's': 'sk2'})
        outline(outline_only, 'inkwarm')
        im.alpha_composite(outline_only)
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


def hat_overlay(base, var, name, k):
    """Det som skiljer mössvarianten från originalet. Fel om varianten skulle behöva sudda en pixel."""
    out = new(W, H)
    b, v = base.load(), var.load()
    o = out.load()
    for y in range(H):
        for x in range(W):
            if b[x, y] != v[x, y]:
                assert v[x, y][3] == 255, 'mössan %s ruta %d täcker inte (%d,%d)' % (name, k, x, y)
                o[x, y] = v[x, y]
    return out


# ------------------------------------------------------------------ bygg
def build(put, anchor):
    frames, tip = angler_frames()
    anims = {'idle': [0, 4, 3], 'jig': [4, 4, 6], 'reel': [8, 4, 10], 'cheer': [12, 4, 6], 'drill': [16, 4, 10]}
    put('angler', 'chars/angler.png', frames, fps=3, anims=anims)
    base_pos = [list(p) for p in HEADPOS]
    # 1.1: mössorna som överläggsbilder (samma storlek, rutor och animationer som fiskaren)
    hat_rows = []
    for hat in HATS:
        var, _ = angler_frames(hat)
        assert [list(p) for p in HEADPOS] == base_pos
        ov = [hat_overlay(b, v, hat, k) for k, (b, v) in enumerate(zip(frames, var))]
        put('angler_hat_' + hat, 'chars/angler_hat_%s.png' % hat, ov, fps=3, anims=anims)
        hat_rows.append(var)
    anchor('angler', tip=list(tip), feet=[14, 35], hat=base_pos, pet=list(PET_FOOT))
    # följeslagarna
    pv = []
    for name, fn in PETS.items():
        fr = [fn(0), fn(1)]
        put(name, 'chars/%s.png' % name, fr, fps=2)
        strip_preview('b_%s' % name, fr, scale=8, bg=('#e8f1f7', '#c3d6e6'))
        # med fiskaren, så som spelet ritar dem (drawFoot i fiskarens koordinater + PET_FOOT)
        sc = new(56, 40)
        blit(sc, frames[0], 20, 2)
        blit(sc, fr[0], 20 + PET_FOOT[0] - fr[0].width // 2, 2 + PET_FOOT[1] - fr[0].height)
        pv.append(sc)
    preview('b_pets', pv, scale=5, cols=3, bg='#e8f1f7')
    sel = [0, 5, 9, 13, 17]
    strip_preview('b_angler_hats', [frames[k] for k in sel] + [r[k] for r in hat_rows for k in sel], scale=4,
                  bg=('#e8f1f7', '#c3d6e6'), perrow=len(sel))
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
    sg = []
    for e in ('happy', 'neutral', 'think', 'wow'):
        im = sigge(e)
        put('sigge_' + e, 'chars/sigge_%s.png' % e, im)
        sg.append(im)
    preview('b_portraits_sigge', [ps[0]] + sg, scale=6, cols=5, bg='#4a6fa5')
