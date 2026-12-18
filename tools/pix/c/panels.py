# -*- coding: utf-8 -*-
"""C2: paneler, knappar, mätare, kort, spänningsmätaren och RULLA IN-knappen. Kör: python tools/pix/c/panels.py

Material: journalpapper (krämvitt med blå linjer och röd marginal), hyvlade plankor med spikar, stickat
röd/vitt som morfars mössa, frostig is, mörk polarnatt, röd tygbanderoll. Kaklade paneler (tile) har mönster
med period 12 (slice 10) eller 16 (slice 8) så att mitten och kanterna går ihop utan söm."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *  # noqa: F401,F403
from cutil import (new, px, col, rect, paint, rmask, disc, erode, ring, edge, shift, lpts, line, solid, nine,
                   stretch_ok, sheet, check_alpha, save, mix, PREV, Image)


PAPPER = ('#fff4dc', '#f2e0b8', '#e0c890', '#c8a468', '#9c7a48')


# ---------------------------------------------------------------- journalpapper (pergament)
def panel_paper():
    W = 32
    im = new(W, W)
    body = rmask(0, 0, W, W, 2)
    # vikta hörn: uppe till höger och nere till vänster
    cut_tr = {(x, y) for x in range(W) for y in range(W) if (31 - x) + y <= 4}
    cut_bl = {(x, y) for x in range(W) for y in range(W) if x + (31 - y) <= 4}
    body -= cut_tr | cut_bl
    paint(im, body, 'b5')                       # Drömgården: pergament med 1 px mörkbrun kant
    inner = erode(body)
    paint(im, inner, PAPPER[0])
    # ljus överkant, mörkare under- och högerkant
    paint(im, edge(inner, 'b'), PAPPER[2]); paint(im, edge(inner, 'r'), PAPPER[1])
    paint(im, edge(inner, 't') - edge(inner, 'r'), 'n1')
    # svaga linjer var 4:e rad (period 4 -> kaklas sömlöst i 12-rutan) och röd marginal
    for y in range(5, 27, 4):
        for x in range(2, 30):
            if (x, y) in inner and (x, y) not in edge(inner, 'r'):
                px(im, x, y, PAPPER[1])
    for y in range(2, 30):
        if (6, y) in inner:
            px(im, 6, y, 'r2')
    # flikarna (det vikta hörnet speglat över vecket)
    for cut, c in ((cut_tr, 27), (cut_bl, -27)):
        flap = set()
        for (x, y) in cut:
            if c > 0 and (31 - x) + y <= 3:
                flap.add((y + c, x - c))
            if c < 0 and x + (31 - y) <= 3:
                flap.add((y + c, x - c))
        paint(im, flap, PAPPER[1])
        for (x, y) in ring(flap | set()):
            pass
        # kontur runt fliken (bara mot pappret, vecket är redan bläck)
        for (x, y) in flap:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if q in inner and q not in flap:
                    px(im, q[0], q[1], PAPPER[3])
    return im


# ---------------------------------------------------------------- hyvlade plankor
def panel_wood():
    W = 32
    im = new(W, W)
    body = rmask(0, 0, W, W, 2)
    paint(im, body, 'inkwarm')
    inner = erode(body)
    for (x, y) in inner:
        k = (y - 1) % 8                 # plankor 8 px: 0 ljus överkant, 1–6 trä, 7 fog (period 8 delar 16)
        plank = (y - 1) // 8
        u = (x - 8 + plank * 7) % 16     # period 16 i sidled (slice 8: mitten 16 px)
        c = 'b3'
        if k == 0:
            c = 'b2'
        elif k == 7:
            c = 'b5'
        elif k == 6:
            c = 'b4' if u % 5 else 'b3'
        else:
            # långa ådringslinjer som böljar lite
            g = (k + (u // 6)) % 3
            if g == 0 and u not in (5, 6):
                c = 'b4' if k in (2, 4) else 'b3'
            if k == 1 and u in (1, 2, 3, 9, 10):
                c = 'b2'
            if k == 3 and u == 12 and plank % 2 == 0:
                c = 'b5'                 # liten kvist
            if k == 4 and u in (11, 14):
                c = 'b4'
        px(im, x, y, c)
    # ljus vänsterkant, mörk höger- och nederkant (ljuset uppifrån vänster)
    for (x, y) in edge(inner, 'l'):
        if (y - 1) % 8 != 7:
            px(im, x, y, 'b2')
    for (x, y) in edge(inner, 'r') | edge(inner, 'b'):
        px(im, x, y, 'b5')
    for (x, y) in edge(inner, 't'):
        px(im, x, y, 'b1')
    # spikar i hörnen
    for (nx, ny) in ((3, 3), (27, 3), (3, 27), (27, 27)):
        px(im, nx, ny, 'sv1'); px(im, nx + 1, ny, 'sv3'); px(im, nx, ny + 1, 'sv3'); px(im, nx + 1, ny + 1, 'sv5')
        px(im, nx + 2, ny + 1, 'b5'); px(im, nx + 1, ny + 2, 'b5')
    return im


# ---------------------------------------------------------------- stickat röd/vitt
def knit_px(x, y, pal):
    """Slätstickning: kolumner av staplade V (6 px breda, 4 px höga; period 6/4 delar 12). pal = (ljus, mellan, mörk)."""
    hi, mid, dk = pal
    u, v = x % 6, y % 4
    return ((hi, mid, dk, dk, mid, hi),
            (mid, hi, mid, mid, hi, mid),
            (dk, mid, hi, hi, mid, dk),
            (dk, dk, mid, mid, dk, dk))[v][u]


RED = ('r2', 'r3', 'r4')
WHITE = ('n1', 'n2', 'n3')


def panel_knit():
    W = 32
    im = new(W, W)
    body = rmask(0, 0, W, W, 3)
    paint(im, body, 'ink')
    inner = erode(body)
    for (x, y) in inner:
        dx, dy = min(x, 31 - x), min(y, 31 - y)
        o = min(dx, dy) - 1               # 0 = ytterst innanför konturen
        if o <= 6:
            t = x if dy <= dx else y      # läget längs kanten
            c = knit_px(x, y, WHITE)
            z = 2 + abs((t % 4) - 2)      # sicksack (period 4)
            if o == z:
                c = 'r3' if (t % 4) != 2 else 'r4'
            if o == 6 and (t % 4) == 0:
                c = 'r3'                  # prickrad
            if o == 0 and (t % 2) == 0:
                c = 'n2'
        elif o == 7:
            c = 'r5'
        else:
            c = knit_px(x, y, RED)
            # lugnt mönster i mitten: små snöstjärnor i mörkare rött (period 12)
            a, b = (x - 4) % 12, (y - 4) % 12
            if (a, b) in ((6, 4), (6, 8), (4, 6), (8, 6)):
                c = 'r4'
            if (a, b) == (6, 6):
                c = 'r1'
        px(im, x, y, c)
    return im


# ---------------------------------------------------------------- frostig is
def panel_ice():
    W = 32
    im = new(W, W)
    body = rmask(0, 0, W, W, 3)
    paint(im, body, 'n7')
    inner = erode(body)
    for (x, y) in inner:
        dx, dy = min(x, 31 - x), min(y, 31 - y)
        o = min(dx, dy) - 1
        t = x if dy <= dx else y
        c = 'w2'
        # mitten: diagonala blanka strimmor och svaga sprickor (period 12 i båda led)
        d = (x + y) % 12
        if d == 0:
            c = 'w1'
        elif d == 1 and (x % 12) in (2, 3, 4, 5, 6):
            c = 'w1'
        if (x - y) % 12 == 7 and (x % 12) in (8, 9, 10):
            c = 'n3'
        # rimfrost i kanten: tät ytterst, glesare inåt (period 3/6/12 längs kanten)
        if o == 0:
            c = 'n1'
        elif o == 1:
            c = 'w1' if t % 3 else 'n1'
        elif o == 2:
            c = 'w1' if t % 3 == 1 or t % 6 == 4 else c
        elif o == 3:
            c = 'w1' if t % 6 == 1 else ('n3' if t % 12 == 7 else c)
        elif o == 4:
            c = 'w1' if t % 12 == 1 else c
        px(im, x, y, c)
    # frostfjädrar i hörnen
    feather = [(2, 5), (3, 4), (4, 3), (5, 2), (3, 6), (4, 6), (6, 3), (6, 4), (5, 5), (4, 7), (7, 4), (6, 6)]
    for (fx, fy) in feather:
        for (x, y) in ((fx, fy), (31 - fx, fy), (fx, 31 - fy), (31 - fx, 31 - fy)):
            if (x, y) in inner:
                px(im, x, y, 'n1' if (fx + fy) < 9 else 'w1')
    # ljus överkant, lite mörkare nederkant
    for (x, y) in edge(inner, 'b'):
        px(im, x, y, 'w3')
    return im


# ---------------------------------------------------------------- mörkt trä (HUD-rutor, förr polarnatt)
def panel_dark():
    """Drömgården-stilen: band och skyltar är trä. Mörka plankor så att den ljusa texten syns, guldnitar i hörnen."""
    W = 32
    im = new(W, W)
    body = rmask(0, 0, W, W, 3)
    paint(im, body, 'ink')
    a = erode(body); paint(im, a, 'b4')
    b = erode(a); paint(im, b, 'b5')
    paint(im, edge(b, 't'), 'b4')
    paint(im, edge(a, 'b') | edge(a, 'r'), 'b6')
    for (x, y) in ((4, 4), (27, 4), (4, 27), (27, 27)):
        px(im, x, y, 'y2'); px(im, x + 1, y, 'y4'); px(im, x, y + 1, 'y4'); px(im, x + 1, y + 1, 'y5')
    return im


# ---------------------------------------------------------------- banderoll
def ribbon():
    W, H = 48, 22
    im = new(W, H)
    # bakre flikar med V-skåra (skåran bara på raderna 12–20 så att raderna 10–11 tål utdragning)
    tail = set()
    for y in range(7, 21):
        notch = max(0, 4 - int(abs(y - 16)))  if y >= 12 else 0
        for x in range(notch, 11):
            tail.add((x, y)); tail.add((W - 1 - x, y))
    paint(im, tail, 'ink')
    ti = erode(tail)
    paint(im, ti, 'r4')
    paint(im, edge(ti, 'b'), 'r5'); paint(im, edge(ti, 't'), 'r5')
    # veckets skugga där bandet viker sig bakåt
    for (x, y) in ((7, 16), (8, 16), (9, 16), (8, 17), (9, 17), (9, 18)):
        px(im, x, y, 'r6'); px(im, W - 1 - x, y, 'r6')
    # huvudbandet
    band = {(x, y) for x in range(6, W - 6) for y in range(2, 17)}
    paint(im, band, 'ink')
    bi = erode(band)
    for (x, y) in bi:
        c = {3: 'r2', 4: 'r3', 5: 'r1', 13: 'r1', 14: 'r4', 15: 'r4'}.get(y, 'r3')
        px(im, x, y, c)
    for y in range(3, 16):
        px(im, 7, y, 'r4' if y > 4 else 'r2'); px(im, W - 8, y, 'r5')
    return im


# ---------------------------------------------------------------- pratbubbla
def bubble():
    W = 32
    im = new(W, W)
    body = rmask(0, 0, W, 27, 4)
    tail = set()
    for y in range(24, 32):
        k = y - 24
        x0 = 5 - k // 2
        x1 = 11 - k
        for x in range(x0, x1 + 1):
            tail.add((x, y))
    m = body | tail
    paint(im, m, 'ink')
    inner = erode(m)
    paint(im, inner, 'n1')
    paint(im, {(x, y) for (x, y) in edge(inner, 'b') if x >= 10}, 'n3')
    paint(im, {(x, y) for (x, y) in edge(inner, 'r') if y < 24}, 'n2')
    return im


# ---------------------------------------------------------------- knappar
BTN = {  # ljus överkant, yta, nederkant av ytan, sida, sidans mörka del
    'green': ('a2', 'a3', 'a4', 'a5', 'a6'),
    'terra': ('r2', 'r3', 'r4', 'r5', 'r6'),
    'yellow': ('y1', 'y2', 'y3', 'y4', 'y5'),
    'cream': ('n1', 'n2', 'n3', 'n4', 'n5'),
    'blue': ('n5', 'n6', 'n7', 'n8', 'n9'),
}


def button(kind, down=False):
    """32×24, slice 8. Ytan är 20 px hög och står på en 4 px tjock kant; nedtryckt flyttas ytan 2 px ned
    och kanten blir 2 px (spelet flyttar texten 2 px)."""
    hi, face, low, side, side2 = BTN[kind]
    W, H = 32, 24
    im = new(W, H)
    t = 2 if down else 0
    allm = rmask(0, t, W, H - t, 3)
    paint(im, allm, 'ink')
    fm = rmask(0, t, W, 20, 3)
    fi = erode(fm)
    paint(im, fi, face)
    paint(im, edge(fi, 't'), hi)
    paint(im, {(x, y) for (x, y) in fi if (x, y - 1) in edge(fi, 't') and (x - 1, y) in fi and (x + 1, y) in fi}, face)
    paint(im, edge(fi, 'b'), low)
    paint(im, {(x, y) for (x, y) in edge(fi, 'l') if (x, y) not in edge(fi, 'b')}, hi)
    paint(im, {(x, y) for (x, y) in edge(fi, 'r') if (x, y) not in edge(fi, 't')}, low)
    # sidan (tjockleken)
    sm = erode(allm) - fm
    paint(im, sm, side)
    paint(im, {(x, y) for (x, y) in sm if (x, y + 1) not in sm or x < 3 or x > 28}, side2)
    # en liten isglimt uppe till vänster (bara i hörnrutan)
    px(im, 3, t + 2, 'n1' if kind != 'cream' else 'w1'); px(im, 4, t + 2, hi); px(im, 3, t + 3, hi)
    return im


def btn_round(down=False):
    """24×24: en träbricka (ändträ med årsringar). Ikonen 16×16 ritas i (4, 3), nedtryckt (4, 5)."""
    W = 24
    im = new(W, W)
    cy = 11.0 + (2 if down else 0)
    face = disc(12, cy, 10.5)
    side = set() if down else shift(face, 0, 2)
    allm = face | side
    paint(im, allm, 'inkwarm')
    outline_px = set()
    for (x, y) in allm:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in allm:
                outline_px.add((x, y)); break
    fi = face - outline_px
    paint(im, fi, 'b1')
    # bark/kant
    paint(im, ring(fi), 'b3')
    paint(im, {p for p in ring(fi) if p[0] + p[1] < 12 + cy - 4}, 'b2')
    # årsringar (svaga)
    for r, c in ((7.5, 'b2'), (4.5, 'b2')):
        rr = ring(disc(12, cy, r))
        paint(im, {p for p in rr if (p[0] * 7 + p[1] * 3) % 5 != 0}, c)
    px(im, 12, int(cy), 'b2'); px(im, 11, int(cy), 'b2')
    # ljusglimt uppe till vänster
    for p in ((6, int(cy) - 6), (7, int(cy) - 7), (5, int(cy) - 5)):
        if p in fi:
            px(im, p[0], p[1], 'n1')
    if not down:
        for (x, y) in side - face:
            if (x, y) not in outline_px:
                px(im, x, y, 'b4')
        for (x, y) in side - face:
            if (x, y - 1) in face and (x, y) not in outline_px:
                px(im, x, y, 'b5')
    return im


def dot():
    im = new(7, 7)
    m = disc(3.5, 3.5, 3.6)
    paint(im, m, 'ink')
    i = erode(m)
    paint(im, i, 'r3')
    paint(im, {(x, y) for (x, y) in i if x + y >= 7}, 'r4')
    px(im, 2, 2, 'r1')
    return im


def bar_bg():
    im = new(16, 8)
    m = rmask(0, 0, 16, 8, 1)
    paint(im, m, 'ink')
    i = erode(m)
    for (x, y) in i:
        px(im, x, y, {1: 'ink2', 6: 'w6'}.get(y, 'w7'))
    return im


def bar_fill():
    im = new(16, 8)
    m = rmask(0, 1, 16, 6, 1)
    for (x, y) in m:
        px(im, x, y, {1: 'a1', 2: 'a2', 3: 'a3', 4: 'a3', 5: 'a4', 6: 'a5'}[y])
    for y in range(2, 6):
        px(im, 15, y, 'a5')
    px(im, 15, 6, 'a6'); px(im, 14, 6, 'a5')
    return im


# ---------------------------------------------------------------- gåvokort (stickade)
def card(kind='card'):
    W, H = 30, 40
    im = new(W, H)
    body = rmask(0, 0, W, H, 3)
    paint(im, body, 'ink')
    inner = erode(body)
    pal = {'card': (('n1', 'n1', 'n2'), RED, 'n3'),
           'card_today': (('y1', 'y1', 'y2'), ('y3', 'y3', 'y4'), 'y4'),
           'card_taken': (('n2', 'n2', 'n3'), ('n3', 'n4', 'n4'), 'n4'),
           'card_big': (('n1', 'n1', 'n2'), ('y2', 'y3', 'y4'), 'y4')}[kind]
    body_pal, cuff_pal, rim = pal
    for (x, y) in inner:
        if y >= 33:                                   # muddkant: resår (lodräta ränder)
            c = cuff_pal[1] if (x // 2) % 2 == 0 else cuff_pal[2]
            if y == 33:
                c = cuff_pal[0]
            if y == 38:
                c = cuff_pal[2]
        else:
            c = knit_px(x, y, body_pal)
        px(im, x, y, c)
    # vit sicksack-rad i muddkanten (som mössans mönsterrad)
    for x in range(1, 29):
        y = 35 + (1 if x % 4 in (1, 3) else (0 if x % 4 == 0 else 2))
        if (x, y) in inner:
            px(im, x, y, 'n1' if kind != 'card_taken' else 'n2')
    paint(im, edge(inner, 'r') | {p for p in edge(inner, 'b')}, rim)
    if kind == 'card_today':
        # guldglöd: dubbel kant och gnistor
        paint(im, {p for p in ring(inner) if p[1] < 33}, 'y3')
        for (x, y) in ((25, 3), (26, 4), (24, 4), (25, 5), (25, 2)):
            px(im, x, y, 'n1')
        px(im, 4, 30, 'n1'); px(im, 24, 29, 'y4')
    if kind == 'card_big':
        # större guldmönster: rombnät i guld över hela kortet, guldram, stjärnor och rutmönster i muddkanten
        for (x, y) in inner:
            if y < 33 and not (x < 12 and y < 10):
                if (x + y) % 8 == 0 or (x - y) % 8 == 0:
                    px(im, x, y, 'y2')
                if (x + y) % 8 == 0 and (x - y) % 8 == 0:
                    px(im, x, y, 'y4')
        for (x, y) in ring(erode(inner)):
            if y < 32:
                px(im, x, y, 'y3' if (x + y) % 2 == 0 else 'y2')
        for (cx, cy) in ((24, 5), (5, 27), (24, 27)):
            for (dx, dy) in ((0, -2), (0, 2), (-2, 0), (2, 0)):
                px(im, cx + dx, cy + dy, 'y3')
            for (dx, dy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                px(im, cx + dx, cy + dy, 'y4')
            px(im, cx, cy, 'r3')
        for x in range(1, 29):
            for y in range(34, 38):
                if (x + y) % 4 == 0 and (x, y) in inner:
                    px(im, x, y, 'r3')
    if kind == 'card_taken':
        # bock
        chk = [(8, 19), (9, 20), (10, 21), (11, 22), (12, 21), (13, 20), (14, 19), (15, 18), (16, 17), (17, 16),
               (18, 15), (19, 14), (20, 13), (21, 12)]
        m = set()
        for (x, y) in chk:
            m |= {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}
        mo = set()
        for (x, y) in m:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    mo.add((x + dx, y + dy))
        paint(im, mo, 'a6'); paint(im, m, 'a4')
        paint(im, {(x, y) for (x, y) in m if (x, y - 1) not in m}, 'a3')
    return im


# ---------------------------------------------------------------- spänningsmätaren
def tension_bg():
    """20×120: träram, fönstret x 6..13, y 6..113 (spelet ritar fyllning, fält och nål där)."""
    W, H = 20, 120
    im = new(W, H)
    frame = rmask(0, 1, W, H - 1, 3)
    paint(im, frame, 'inkwarm')
    fi = erode(frame)
    for (x, y) in fi:
        c = 'b3'
        if (x in (2, 16) and (y * 7) % 11 < 5) or (x in (3, 17) and (y * 5) % 13 < 3):
            c = 'b4'
        px(im, x, y, c)
    paint(im, edge(fi, 'l'), 'b2'); paint(im, edge(fi, 't'), 'b2')
    paint(im, edge(fi, 'r') | edge(fi, 'b'), 'b5')
    # fönstret med bläckkant
    rect(im, 5, 5, 10, 110, 'ink')
    rect(im, 6, 6, 8, 108, 'w7')
    rect(im, 6, 6, 8, 1, 'ink2')
    # skalstreck var tionde del på båda sidor
    for k in range(11):
        y = 6 + round(108 * k / 10)
        y = min(113, y)
        L = 3 if k % 5 == 0 else 2
        for i in range(L):
            px(im, 4 - i, y, 'b5'); px(im, 15 + i, y, 'b5')
    # mässingsnitar
    for (x, y) in ((2, 3), (16, 3), (2, 115), (16, 115)):
        px(im, x, y, 'y2'); px(im, x + 1, y, 'y4'); px(im, x, y + 1, 'y4'); px(im, x + 1, y + 1, 'y5')
    # snö på överkanten
    snow = {(x, 0) for x in range(3, 16)} | {(x, 1) for x in range(2, 18)} | {(x, 2) for x in range(4, 9)} | {(12, 2), (13, 2)}
    for (x, y) in snow:
        px(im, x, y, 'n1')
    for (x, y) in snow:
        if (x, y + 1) not in snow and y < 2:
            pass
    for x in range(3, 16):
        if (x, 0) in snow:
            pass
    px(im, 2, 0, 'n3'); px(im, 16, 0, 'n3'); px(im, 1, 1, 'n3'); px(im, 18, 1, 'n3')
    for x in (5, 6, 7, 12):
        px(im, x, 2, 'n2')
    return im


# ---------------------------------------------------------------- RULLA IN
def reel_btn(down=False):
    """64×40: en träplatta med en stor metallrulle och en vev med röd knopp. Nedtryckt: 2 px ned och veven
    har vridit sig ett kvarts varv."""
    W, H = 64, 40
    im = new(W, H)
    t = 2 if down else 0
    allm = rmask(0, t, W, H - t, 8)
    paint(im, allm, 'inkwarm')
    fm = rmask(0, t, W, 35, 8)
    fi = erode(fm)
    for (x, y) in fi:
        k = (y - t - 1) % 5
        c = ('b2', 'b3', 'b3', 'b3', 'b4')[k]
        if k in (1, 2) and ((x * 3 + (y - t) * 7) % 17) < 3:
            c = 'b4'
        px(im, x, y, c)
    paint(im, edge(fi, 't'), 'b1')
    paint(im, edge(fi, 'b') | edge(fi, 'r'), 'b5')
    side = erode(allm) - fm
    paint(im, side, 'b5')
    paint(im, {(x, y) for (x, y) in side if (x, y + 1) not in side}, 'b6')
    # norrskensgrön ring runt rullen (visar att det är en knapp)
    cx, cy = 32, 17.0 + t
    g = disc(cx, cy, 17)
    paint(im, g, 'inkwarm')
    paint(im, erode(g), 'a4')
    paint(im, {p for p in erode(g) if (p[0] - cx) + (p[1] - cy) < -10}, 'a3')
    paint(im, {p for p in erode(g) if (p[0] - cx) + (p[1] - cy) > 12}, 'a5')
    # rullen: metallskiva med spår
    r = disc(cx, cy, 14)
    paint(im, r, 'ink')
    ri = erode(r)
    paint(im, ri, 'sv3')
    for (x, y) in ri:
        d = ((x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2) ** 0.5
        if d > 11.5:
            c = 'sv2' if (x - cx) + (y - cy) < 0 else 'sv4'
        elif d > 10.5:
            c = 'sv5'
        elif d > 4:
            # linan lindad på spolen: fina ränder
            c = 'n3' if int(d * 2) % 2 == 0 else 'n4'
            if (x - cx) + (y - cy) < -6:
                c = 'n2' if int(d * 2) % 2 == 0 else 'n3'
        else:
            c = 'sv2'
        px(im, x, y, c)
    paint(im, ring(disc(cx, cy, 4.2)), 'sv5')
    # nav i mässing
    hub = disc(cx, cy, 2.6)
    paint(im, hub, 'y3'); px(im, cx - 1, int(cy) - 1, 'y1'); px(im, cx, int(cy), 'y5')
    # glans
    for (x, y) in ((cx - 9, int(cy) - 8), (cx - 8, int(cy) - 9), (cx - 10, int(cy) - 7), (cx - 7, int(cy) - 10)):
        px(im, x, y, 'sv1')
    # veven: arm från navet till en röd träknopp
    ang = (1, -1) if not down else (1, 1)
    ex, ey = cx + 11 * ang[0], int(cy) + 9 * ang[1]
    arm = lpts(cx, int(cy), ex, ey) | lpts(cx + 1, int(cy), ex + 1, ey)
    paint(im, {(x, y + 1) for (x, y) in arm}, 'ink')
    paint(im, arm, 'sv4')
    paint(im, lpts(cx, int(cy) - 1, ex, ey - 1) & set(), 'sv2')
    knob = disc(ex + 0.5, ey + 0.5, 4.2)
    paint(im, knob, 'ink')
    ki = erode(knob)
    paint(im, ki, 'r3')
    paint(im, {p for p in ki if (p[0] - ex) + (p[1] - ey) > 1}, 'r4')
    px(im, ex - 1, ey - 1, 'r1'); px(im, ex, ey - 1, 'r2')
    return im


# ---------------------------------------------------------------- bygg
def build():
    out = []; man = {}

    def add(name, im, **kw):
        check_alpha(im, name)
        out.append((name, im))
        man[name] = dict(file=save(im, 'ui/%s.png' % name), w=im.width, h=im.height, frames=1, fps=1, **kw)

    add('panel_paper', panel_paper(), slice=10, tile=True)
    add('panel_wood', panel_wood(), slice=8, tile=True)
    add('panel_knit', panel_knit(), slice=10, tile=True)
    add('panel_ice', panel_ice(), slice=10, tile=True)
    add('panel_dark', panel_dark(), slice=8)
    add('ribbon', ribbon(), slice=12)
    add('bubble', bubble(), slice=10)
    for k in ('green', 'terra', 'yellow', 'cream', 'blue'):
        add('btn_' + k, button(k), slice=8)
        add('btn_%s_down' % k, button(k, True), slice=8)
    add('btn_round', btn_round())
    add('btn_round_down', btn_round(True))
    add('dot', dot())
    add('bar_bg', bar_bg(), slice=3)
    add('bar_fill', bar_fill(), slice=3)
    for k in ('card', 'card_today', 'card_taken', 'card_big'):
        add(k, card(k))
    add('tension_bg', tension_bg())
    add('reel_btn', reel_btn())
    add('reel_btn_down', reel_btn(True))
    # utdragna 9-slice måste tåla utdragning
    for name, im in out:
        m = man[name]
        if 'slice' in m and not m.get('tile'):
            bad = stretch_ok(im, m['slice'])
            if bad:
                raise ValueError('%s tål inte utdragning: %s' % (name, bad[:6]))
    return dict(out), man


def previews(po, man):
    names = list(po)
    sheet('c_panels_raw', [po[n] for n in names if not n.startswith('card') and n not in ('tension_bg', 'reel_btn', 'reel_btn_down')], scale=5, cols=8)
    # paneler utdragna i olika storlekar som spelet gör
    big = []
    for n in ('panel_paper', 'panel_wood', 'panel_knit', 'panel_ice', 'panel_dark', 'bubble'):
        big.append(nine(po[n], man[n]['slice'], 70, 46, man[n].get('tile', False)))
    for n in ('ribbon',):
        big.append(nine(po[n], man[n]['slice'], 90, 22))
    for k in ('green', 'terra', 'yellow', 'cream', 'blue'):
        big.append(nine(po['btn_' + k], 8, 70, 24)); big.append(nine(po['btn_%s_down' % k], 8, 70, 24))
    big.append(nine(po['bar_bg'], 3, 70, 8))
    bb = nine(po['bar_bg'], 3, 70, 8); bb.alpha_composite(nine(po['bar_fill'], 3, 44, 8), (1, 0)); big.append(bb)
    sheet('c_panels_9', big, scale=4, cols=4)
    sheet('c_cards', [po[n] for n in ('card', 'card_today', 'card_taken', 'card_big', 'reel_btn', 'reel_btn_down', 'tension_bg')], scale=4, cols=7)


if __name__ == '__main__':
    po, man = build()
    previews(po, man)
    print(len(po), 'bilder')
