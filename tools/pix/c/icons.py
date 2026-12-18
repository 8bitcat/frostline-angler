# -*- coding: utf-8 -*-
"""C3: ikoner 16×16 (kontur ink), star_big 24×24 och små 8×8. Kör: python tools/pix/c/icons.py

Varje ikon byggs av masker (mängder av pixlar), skuggas med ljus uppifrån vänster (shade) och får till sist en
1 px bläckkontur runt allt (outline). Inre linjer ritas med 'ink' direkt."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *  # noqa: F401,F403
from cutil import (new, px, col, rect, paint, rmask, disc, erode, ring, edge, shift, lpts, solid, outline, sheet,
                   check_alpha, save, Image)

S = 16


def box(x0, y0, x1, y1):
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def thick(pts, r=1):
    """Gör en linje tjockare: varje punkt blir ett (2r+1)-kors/kvadrat."""
    m = set()
    for (x, y) in pts:
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                m.add((x + dx, y + dy))
    return m


def path(*pts):
    m = set()
    for a, b in zip(pts, pts[1:]):
        m |= lpts(a[0], a[1], b[0], b[1])
    return m


def poly(pts):
    """Fylld polygon (jämn-udda-regeln på pixelmitter)."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    m = set()
    for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
        for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
            cx, cy = x + 0.5, y + 0.5; inside = False
            for i in range(len(pts)):
                (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % len(pts)]
                if (y1 > cy) != (y2 > cy) and cx < (x2 - x1) * (cy - y1) / (y2 - y1) + x1:
                    inside = not inside
            if inside:
                m.add((x, y))
    return m


def star_pts(cx, cy, ro, ri, n=5, rot=-90):
    pts = []
    for k in range(n * 2):
        r = ro if k % 2 == 0 else ri
        a = math.radians(rot + k * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def shade(im, m, hi, mid, lo, deep=None):
    """Fyll m: överkant/vänsterkant ljus, underkant/högerkant mörk (ljus uppifrån vänster)."""
    for (x, y) in m:
        c = mid
        if (x, y + 1) not in m or (x + 1, y) not in m:
            c = lo
        if (x, y - 1) not in m or (x - 1, y) not in m:
            c = hi if c == mid else c
        px(im, x, y, c)
    if deep:
        for (x, y) in m:
            if (x, y + 1) not in m and (x + 1, y) not in m:
                px(im, x, y, deep)


def fin(im, c='ink'):
    outline(im, c)
    return im


def sep(im, front, back):
    """Bläcklinje där en främre form ligger över en bakre."""
    for (x, y) in front:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q in back and q not in front:
                px(im, q[0], q[1], 'ink')


# ---------------------------------------------------------------- ikonerna
def i_coin(sz=16):
    im = new(S, S)
    c = 7.5
    m = disc(c, c, 6.6)
    shade(im, m, 'y2', 'y3', 'y4')
    paint(im, ring(disc(c, c, 4.6)), 'y4')
    paint(im, {p for p in ring(disc(c, c, 4.6)) if p[0] + p[1] < 14}, 'y5')
    paint(im, erode(disc(c, c, 4.6)), 'y2')
    # präglad fisk i mitten
    paint(im, {(5, 7), (6, 6), (6, 7), (6, 8), (7, 7), (8, 6), (8, 7), (8, 8), (9, 7), (10, 7)}, 'y4')
    px(im, 3, 5, 'y1'); px(im, 4, 4, 'y1'); px(im, 5, 3, 'y1')
    return fin(im)


def fish_mask(cx, cy, rx, ry, tail):
    body = disc(cx, cy, rx, ry)
    t = set()
    x0 = int(cx - rx)
    for k in range(tail):
        x = x0 - k
        half = k + 1
        for y in range(int(cy - half), int(cy + half) + 1):
            if k == tail - 1 and abs(y + 0.5 - cy) < 1.0:
                continue
            t.add((x, y))
    return body, t


def i_fish():
    im = new(S, S)
    body, tail = fish_mask(9.0, 8.0, 5.3, 3.4, 4)
    fins = {(8, 3), (9, 3), (9, 4), (10, 4), (7, 4), (8, 4)} - body
    fins2 = {(8, 11), (9, 11), (9, 12)} - body
    paint(im, fins | fins2, 'r3')
    paint(im, tail, 'w4'); paint(im, {p for p in tail if p[1] < 8}, 'w3')
    for (x, y) in body:
        c = 'w4' if y <= 5 else ('w3' if y <= 7 else ('n1' if y >= 9 else 'w2'))
        px(im, x, y, c)
    for x in range(6, 12):
        px(im, x, 6, 'w2')
    for (x, y) in ((6, 5), (8, 5)):
        px(im, x, y, 'w5')
    px(im, 12, 7, 'ink'); px(im, 11, 6, 'n1')
    paint(im, {(10, 8), (10, 9)}, 'w5')
    return fin(im)


def i_book():
    im = new(S, S)
    cover = box(2, 1, 12, 13)
    pages = box(4, 13, 13, 14) | box(13, 2, 13, 14)
    paint(im, pages, 'n2')
    for y in range(3, 14, 2):
        px(im, 13, y, 'n3')
    shade(im, cover, 'n5', 'n6', 'n7')
    paint(im, box(2, 1, 3, 13), 'n7'); paint(im, box(2, 1, 2, 13), 'n8')
    # guldfisk på pärmen och guldram
    paint(im, {(6, 7), (7, 6), (7, 7), (7, 8), (8, 6), (8, 7), (8, 8), (9, 6), (9, 7), (9, 8), (10, 7), (5, 6), (5, 8)}, 'y3')
    px(im, 9, 6, 'y1')
    for x in range(5, 12):
        px(im, x, 3, 'y4'); px(im, x, 11, 'y4')
    # bokmärke
    paint(im, {(10, 13), (10, 14), (11, 14)}, 'r3')
    return fin(im)


def i_map():
    im = new(S, S)
    pan = [box(1, 3, 5, 12), shift(box(6, 3, 9, 12), 0, 1), box(10, 3, 14, 12)]
    for k, p in enumerate(pan):
        shade(im, p, 'b1', 'b1' if k != 1 else 'b2', 'b2')
    # sjö, streckad väg och ett rött kryss
    lake = disc(5.5, 7.5, 3.2, 2.2) | disc(8, 9, 1.6)
    paint(im, lake, 'w3'); paint(im, edge(lake, 'b'), 'w4')
    px(im, 4, 6, 'w2')
    for (x, y) in ((9, 7), (10, 6), (11, 7)):
        px(im, x, y, 'r4')
    paint(im, {(11, 5), (13, 5), (12, 6), (11, 7), (13, 7)} - {(11, 7)}, 'r3')
    px(im, 12, 6, 'r3'); px(im, 11, 5, 'r3'); px(im, 13, 5, 'r3'); px(im, 11, 7, 'r3'); px(im, 13, 7, 'r3')
    for x in range(1, 15):
        if x in (5, 6, 9, 10):
            px(im, x, 12 if x < 7 else 13, 'b3')
    return fin(im)


def i_home():
    im = new(S, S)
    walls = box(3, 8, 12, 14)
    roof = poly([(0.5, 8.5), (7.5, 1.5), (8.5, 1.5), (15.5, 8.5)])
    chim = box(10, 1, 11, 5)
    shade(im, chim, 'r2', 'r4', 'r5')
    paint(im, roof, 'r5')
    paint(im, {p for p in roof if p[1] <= 4 or (p[1] <= 5 and (p[0] + p[1]) % 3 == 0)}, 'n1')
    paint(im, edge(roof, 'b'), 'r6')
    shade(im, walls, 'r2', 'r3', 'r4')
    for y in range(9, 15):
        px(im, 3, y, 'n1'); px(im, 12, y, 'n2')
    paint(im, box(5, 9, 7, 11), 'y2'); px(im, 5, 9, 'y1'); paint(im, {(6, 9), (6, 10), (6, 11), (5, 10), (7, 10)}, 'y4')
    paint(im, box(9, 10, 10, 14), 'b4'); px(im, 10, 12, 'y3')
    return fin(im)


def i_kiosk():
    im = new(S, S)
    body = box(2, 7, 13, 14)
    shade(im, body, 'b2', 'b3', 'b4')
    paint(im, box(4, 8, 11, 10), 'n8'); paint(im, box(4, 8, 11, 8), 'ink2')
    paint(im, box(3, 11, 12, 11), 'b1')
    px(im, 5, 10, 'y3'); px(im, 9, 9, 'w3'); px(im, 10, 9, 'w3')
    awn = box(1, 3, 14, 6)
    for (x, y) in awn:
        px(im, x, y, 'r3' if (x // 2) % 2 == 0 else 'n1')
    for x in range(1, 15):
        px(im, x, 3, 'r2' if (x // 2) % 2 == 0 else 'n1')
    for x in range(1, 15):
        if x % 2 == 1:
            px(im, x, 7, 'r4' if (x // 2) % 2 == 0 else 'n2')
    # träfisk på taket
    paint(im, {(6, 1), (7, 0), (7, 1), (7, 2), (8, 1), (9, 1), (5, 0), (5, 2)}, 'b4')
    paint(im, box(2, 2, 13, 2), 'b5')
    return fin(im)


def i_shop():
    im = new(S, S)
    handle = {p for p in ring(disc(7.5, 8.5, 5.5)) if p[1] <= 8} | {p for p in ring(disc(7.5, 8.5, 4.5)) if p[1] <= 8}
    paint(im, handle, 'b4')
    paint(im, {p for p in ring(disc(7.5, 8.5, 5.5)) if p[1] <= 6 and p[0] < 8}, 'b3')
    yarn = disc(5, 7.5, 2.3)
    shade(im, yarn, 'r2', 'r3', 'r4'); px(im, 4, 6, 'r1')
    tail = {(10, 4), (11, 4), (11, 5), (10, 6), (11, 6), (12, 3), (9, 3), (10, 5), (11, 7), (10, 7)}
    paint(im, tail, 'w3'); px(im, 9, 3, 'w2')
    bask = poly([(0.5, 8.5), (15.5, 8.5), (13.5, 15.0), (2.5, 15.0)])
    for (x, y) in bask:
        c = 'b3' if (x + (y // 2)) % 3 else 'b4'
        if y % 2 == 0:
            c = 'b3' if (x // 2) % 2 else 'b2'
        px(im, x, y, c)
    paint(im, box(1, 8, 14, 9), 'b2'); paint(im, box(1, 9, 14, 9), 'b4')
    paint(im, edge(bask, 'b'), 'b5')
    sep(im, bask, yarn | tail)
    return fin(im)


def i_quest():
    im = new(S, S)
    paper = box(3, 2, 12, 14)
    shade(im, paper, 'n1', 'n1', 'n3')
    paint(im, box(3, 2, 12, 2), 'n2')
    for k, y in enumerate((5, 8, 11)):
        paint(im, box(5, y, 6, y + 1), 'n3' if k else 'a4')
        paint(im, box(8, y + 1, 11, y + 1), 'n4')
    px(im, 5, 5, 'a3')
    paint(im, {(4, 4), (5, 5), (6, 4), (7, 3)} - {(4, 4)}, 'a4')
    paint(im, box(7, 0, 8, 1), 'r3'); px(im, 7, 0, 'r2')
    return fin(im)


def head(cx, cy, hat, band):
    face = disc(cx, cy, 3.4)
    hatm = {p for p in disc(cx, cy - 1, 3.6) if p[1] <= cy - 1}
    return face, hatm


def i_friends():
    im = new(S, S)
    # bakre vän (blå mössa, grön jacka)
    fb, hb = head(10.5, 7, 'n6', 'n1')
    bb = box(7, 11, 14, 14) - {(7, 11), (14, 11)}
    paint(im, bb, 'a4'); paint(im, edge(bb, 't'), 'a3')
    paint(im, fb, 'b1'); paint(im, edge(fb, 'b'), 'b2')
    paint(im, hb, 'n6'); paint(im, {p for p in hb if p[1] == 6}, 'n1'); px(im, 10, 2, 'n1')
    back = fb | hb | bb
    # främre vän (morfars röda mössa, mörkblå jacka)
    ff, hf = head(5.5, 8.5, 'r3', 'n1')
    bf = box(1, 12, 10, 15) - {(1, 12), (10, 12)}
    bf = {p for p in bf if p[1] <= 14}
    front = ff | hf | bf
    sep(im, front, back)
    paint(im, bf, 'n7'); paint(im, edge(bf, 't'), 'n6')
    paint(im, ff, 'b1'); paint(im, edge(ff, 'b'), 'b2')
    paint(im, hf, 'r3'); paint(im, {p for p in hf if p[1] == 7}, 'n1'); paint(im, {p for p in hf if p[1] == 5 and p[0] % 2}, 'n1')
    px(im, 5, 3, 'n1'); px(im, 6, 3, 'n2')
    px(im, 4, 9, 'ink'); px(im, 7, 9, 'ink'); px(im, 9, 7, 'ink'); px(im, 12, 7, 'ink')
    px(im, 3, 10, 'r2'); px(im, 8, 10, 'r2')
    return fin(im)


def i_gear():
    im = new(S, S)
    c = 7.5
    m = disc(c, c, 5.0)
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        tx, ty = c + 5.6 * math.cos(a), c + 5.6 * math.sin(a)
        m |= disc(tx, ty, 1.5)
    hole = disc(c, c, 2.0)
    m -= hole
    shade(im, m, 'sv2', 'sv3', 'sv4')
    paint(im, ring(disc(c, c, 3.4)) - hole, 'sv4')
    paint(im, {p for p in ring(disc(c, c, 3.4)) if p[0] + p[1] > 15} - hole, 'sv2')
    paint(im, {(x, y) for (x, y) in ring(disc(c, c, 3.0)) if (x, y) not in hole and any((x + dx, y + dy) in hole for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}, 'ink')
    return fin(im)


def i_gift():
    im = new(S, S)
    boxm = box(2, 8, 13, 14); lid = box(1, 6, 14, 8)
    shade(im, boxm, 'r2', 'r3', 'r4')
    shade(im, lid, 'r2', 'r3', 'r4')
    paint(im, box(1, 8, 14, 8), 'r5')
    paint(im, box(7, 6, 8, 14), 'y3'); paint(im, box(7, 6, 7, 14), 'y2')
    loopL = ring(disc(5, 3.5, 2.6)); loopR = ring(disc(10, 3.5, 2.6))
    paint(im, loopL | loopR, 'y3'); paint(im, {p for p in loopL | loopR if p[1] <= 2}, 'y2')
    paint(im, box(7, 4, 8, 5), 'y4')
    return fin(im)


def xmask(a, b, w=1):
    return {(x, y) for x in range(a, b + 1) for y in range(a, b + 1) if abs(x - y) <= w or abs(x + y - (a + b)) <= w}


def i_close():
    im = new(S, S)
    m = xmask(3, 12, 1)
    shade(im, m, 'n1', 'n1', 'n3')
    return fin(im)


def i_cross():
    im = new(S, S)
    m = xmask(2, 13, 1)
    shade(im, m, 'r2', 'r3', 'r4')
    return fin(im)


def arrow_r_mask():
    m = box(1, 6, 8, 9)
    for x in range(8, 15):
        half = 14.5 - x
        for y in range(16):
            if abs(y + 0.5 - 8) <= half:
                m.add((x, y))
    return {p for p in m if 1 <= p[1] <= 14}


def i_arrow_r():
    im = new(S, S)
    shade(im, arrow_r_mask(), 'n1', 'n1', 'n3')
    return fin(im)


def i_arrow_l():
    im = new(S, S)
    shade(im, {(15 - x, y) for (x, y) in arrow_r_mask()}, 'n1', 'n1', 'n3')
    return fin(im)


def i_back():
    im = new(S, S)
    rows = ["....w.........",
            "...ww.........",
            "..wwwwwwwww...",
            ".wwwwwwwwwwww.",
            "..wwwwwwwwwwww",
            "...ww.....wwww",
            "....w......www",
            "...........www",
            "..........wwww",
            "....wwwwwwwww.",
            "....wwwwwwww..",
            "....wwwwww...."]
    m = {(x + 1, y + 2) for y, r in enumerate(rows) for x, c in enumerate(r) if c == 'w'}
    shade(im, m, 'n1', 'n1', 'n3')
    return fin(im)


def i_check():
    im = new(S, S)
    m = thick(path((2, 8), (5, 11), (12, 4)), 1)
    m = {p for p in m if 1 <= p[0] <= 14 and 1 <= p[1] <= 14}
    shade(im, m, 'a2', 'a3', 'a5')
    return fin(im)


def i_lock():
    im = new(S, S)
    sh = {p for p in disc(7.5, 6.5, 4.6) - disc(7.5, 6.5, 2.6) if p[1] <= 7}
    shade(im, sh, 'sv2', 'sv3', 'sv4')
    body = rmask(2, 7, 12, 8, 1)
    shade(im, body, 'y2', 'y3', 'y4', 'y5')
    sep(im, body, sh)
    paint(im, {(7, 9), (8, 9), (7, 10), (8, 10), (7, 11), (8, 12), (7, 12)} - {(8, 12)}, 'ink')
    px(im, 3, 8, 'y1')
    return fin(im)


def i_plus():
    im = new(S, S)
    m = box(6, 2, 9, 13) | box(2, 6, 13, 9)
    shade(im, m, 'a2', 'a3', 'a5')
    return fin(im)


def i_play():
    im = new(S, S)
    m = set()
    for x in range(3, 14):
        half = (13.6 - x) * 0.62
        for y in range(16):
            if abs(y + 0.5 - 8) <= half:
                m.add((x, y))
    shade(im, m, 'a2', 'a3', 'a5')
    return fin(im)


def i_pause():
    im = new(S, S)
    shade(im, box(3, 2, 6, 13), 'n1', 'n1', 'n3')
    shade(im, box(9, 2, 12, 13), 'n1', 'n1', 'n3')
    return fin(im)


def i_retry():
    """Pil i en cirkel medsols; spetsen uppe till höger pekar i färdriktningen."""
    im = new(S, S)
    cx, cy = 7.0, 8.0
    m = set()
    for (x, y) in disc(cx, cy, 6.2) - disc(cx, cy, 3.7):
        a = math.degrees(math.atan2(y + 0.5 - cy, x + 0.5 - cx)) % 360
        if not (a > 296 or a < 25):
            m.add((x, y))
    m |= poly([(7.8, 5.9), (11.3, 0.2), (14.2, 5.6)])
    m = {p for p in m if 1 <= p[1] <= 14 and 1 <= p[0] <= 14}
    shade(im, m, 'n1', 'n1', 'n3')
    return fin(im)

def i_restore():
    im = new(S, S)
    tray = box(1, 9, 3, 14) | box(12, 9, 14, 14) | box(1, 12, 14, 14)
    arr = box(6, 1, 9, 7) | poly([(2.5, 6.5), (13.5, 6.5), (8.0, 12.0)])
    shade(im, tray, 'n2', 'n2', 'n4')
    shade(im, arr, 'w1', 'w2', 'w4')
    return fin(im)


def i_share():
    im = new(S, S)
    tray = box(1, 8, 3, 14) | box(12, 8, 14, 14) | box(1, 12, 14, 14)
    arr = box(6, 5, 9, 10) | poly([(2.5, 6.0), (13.5, 6.0), (8.0, 0.5)])
    shade(im, tray, 'n2', 'n2', 'n4')
    shade(im, arr, 'a2', 'a3', 'a5')
    return fin(im)


def i_info():
    im = new(S, S)
    m = disc(7.5, 7.5, 6.6)
    shade(im, m, 'n5', 'n6', 'n7')
    px(im, 4, 3, 'n4'); px(im, 3, 4, 'n4')
    paint(im, box(7, 3, 8, 4), 'n1')
    paint(im, box(7, 6, 8, 11) | box(6, 6, 6, 6) | box(6, 11, 9, 11), 'n1')
    return fin(im)


def i_globe():
    im = new(S, S)
    m = disc(7.5, 7.5, 6.6)
    shade(im, m, 'w3', 'w4', 'w5')
    land = disc(5, 5, 2.4, 3.0) | disc(10.5, 10, 2.3, 1.8) | {(6, 9), (6, 10), (7, 10), (9, 3), (10, 3), (10, 4)}
    land &= m
    paint(im, land, 'a4'); paint(im, {p for p in land if (p[0], p[1] - 1) not in land}, 'a3')
    paint(im, {p for p in land if p[1] <= 3}, 'n1')
    px(im, 3, 4, 'w2'); px(im, 4, 3, 'w2')
    return fin(im)


def i_music():
    im = new(S, S)
    m = box(5, 2, 6, 10) | box(11, 1, 12, 9) | box(5, 1, 12, 3) - {(5, 1), (6, 1)}
    m |= disc(4, 11.5, 2.3, 1.9) | disc(10, 10.5, 2.3, 1.9)
    m = {p for p in m if p[1] >= 1}
    shade(im, m, 'n1', 'n1', 'n3')
    return fin(im)


def i_sound():
    im = new(S, S)
    spk = box(1, 6, 3, 9) | poly([(3.0, 6.0), (8.5, 1.5), (8.5, 14.5), (3.0, 10.0)])
    shade(im, spk, 'n1', 'n1', 'n3')
    w1 = {p for p in ring(disc(8, 8, 3.6)) if p[0] >= 10 and 5 <= p[1] <= 10}
    w2 = {p for p in ring(disc(8, 8, 6.4)) if p[0] >= 12 and 3 <= p[1] <= 12}
    paint(im, w1 | w2, 'n1')
    return fin(im)


def i_bell():
    im = new(S, S)
    m = set()
    prof = {2: 1.6, 3: 2.6, 4: 3.2, 5: 3.5, 6: 3.7, 7: 3.9, 8: 4.1, 9: 4.5, 10: 5.4, 11: 6.3}
    for y, hw in prof.items():
        for x in range(16):
            if abs(x + 0.5 - 8) <= hw:
                m.add((x, y))
    shade(im, m, 'y2', 'y3', 'y4', 'y5')
    paint(im, box(2, 11, 13, 11), 'y4')
    px(im, 6, 4, 'y1'); px(im, 5, 6, 'y1'); px(im, 5, 7, 'y1')
    knob = box(7, 1, 8, 1)
    paint(im, knob, 'y4')
    clap = disc(8, 13, 1.6)
    paint(im, clap, 'y5')
    return fin(im)


def heart_mask(s=1.0, cx=8.0, top=4.0):
    m = disc(cx - 2.8 * s, top + 2.4 * s, 3.3 * s) | disc(cx + 2.8 * s, top + 2.4 * s, 3.3 * s)
    m |= poly([(cx - 6.0 * s, top + 3.2 * s), (cx + 6.0 * s, top + 3.2 * s), (cx, top + 10.0 * s)])
    return m


def i_heart():
    im = new(S, S)
    m = heart_mask(1.0, 8.0, 2.5)
    m = {p for p in m if 1 <= p[0] <= 14 and 1 <= p[1] <= 14}
    shade(im, m, 'r2', 'r3', 'r4', 'r5')
    px(im, 4, 4, 'r1'); px(im, 3, 5, 'r1'); px(im, 4, 5, 'r2')
    return fin(im)


def i_more():
    im = new(S, S)
    for cx in (3.0, 8.0, 13.0):
        shade(im, disc(cx, 8.0, 1.9), 'n1', 'n1', 'n3')
    return fin(im)


def i_star(empty=False, size=16):
    im = new(size, size)
    c = size / 2
    ro = c - 1.2
    m = poly(star_pts(c, c + 0.6, ro, ro * 0.45))
    m = {p for p in m if 1 <= p[0] <= size - 2 and 1 <= p[1] <= size - 2}
    if empty:
        shade(im, m, 'n4', 'n5', 'n6')
        inner = erode(m)
        paint(im, {p for p in inner if p[1] > c + 1}, 'n6')
    else:
        shade(im, m, 'y1', 'y2', 'y4', 'y5')
        inner = erode(m)
        paint(im, {p for p in inner if p[0] + p[1] > size + 2}, 'y3')
        if size > 16:
            for (x, y) in ((int(c) - 2, int(c) - 2), (int(c) - 3, int(c) - 1), (int(c) - 1, int(c) - 3)):
                px(im, x, y, 'n1')
        else:
            px(im, 6, 6, 'n1')
    return fin(im)


def i_trophy():
    im = new(S, S)
    cup = {p for p in disc(7.5, 3.0, 5.2, 6.0) if 1 <= p[1] <= 8}
    hl = {p for p in ring(disc(2.5, 4.5, 2.4)) if p[0] <= 3}
    hr = {(15 - x, y) for (x, y) in hl}
    paint(im, hl | hr, 'y4')
    stem = box(7, 9, 8, 11)
    base = box(4, 12, 11, 14)
    shade(im, cup, 'y1', 'y2', 'y4', 'y5')
    paint(im, box(3, 1, 12, 1), 'y3')
    shade(im, stem, 'y3', 'y3', 'y4')
    shade(im, base, 'b2', 'b3', 'b4')
    paint(im, box(6, 12, 9, 12), 'y3')
    px(im, 5, 3, 'n1'); px(im, 5, 4, 'y1')
    return fin(im)


def i_clock():
    im = new(S, S)
    m = disc(7.5, 7.5, 6.6)
    paint(im, m, 'r3'); paint(im, {p for p in ring(m) if p[0] + p[1] < 15}, 'r2'); paint(im, {p for p in ring(m) if p[0] + p[1] > 15}, 'r4')
    f = erode(m, 2)
    paint(im, f, 'n1'); paint(im, {p for p in f if (p[0] + p[1]) > 17}, 'n2')
    for (x, y) in ((7, 3), (12, 7), (7, 12), (3, 7), (8, 3), (8, 12), (12, 8), (3, 8)):
        if (x, y) in f:
            px(im, x, y, 'n4')
    paint(im, path((7, 7), (7, 4)) | path((8, 8), (10, 8)), 'ink')
    px(im, 7, 8, 'ink'); px(im, 8, 7, 'r4')
    return fin(im)


def i_drill():
    im = new(S, S)
    handle = box(1, 1, 14, 2)
    shade(im, handle, 'b2', 'b3', 'b4')
    paint(im, box(1, 1, 3, 2) | box(12, 1, 14, 2), 'r3'); px(im, 1, 1, 'r2'); px(im, 12, 1, 'r2')
    shaft = box(7, 3, 8, 6)
    shade(im, shaft, 'sv2', 'sv3', 'sv5')
    blade = set()
    for y in range(6, 15):
        w = 3 if y < 13 else (2 if y == 13 else 1)
        for x in range(8 - w, 8 + w):
            blade.add((x, y))
    for (x, y) in blade:
        k = (x + y) % 4
        px(im, x, y, ('sv1', 'sv3', 'sv4', 'sv5')[k])
    return fin(im)


def i_line():
    im = new(S, S)
    ln = path((1, 1), (4, 4)) | path((7, 8), (11, 10), (12, 11))
    paint(im, ln, 'n3')
    bob = disc(5.5, 5.5, 2.7)
    paint(im, {p for p in bob if p[0] + p[1] <= 11}, 'r3')
    paint(im, {p for p in bob if p[0] + p[1] > 11}, 'n1')
    paint(im, {p for p in bob if p[0] + p[1] == 11}, 'ink')
    px(im, 4, 4, 'r1'); px(im, 7, 7, 'n3')
    hook = {(12, 12), (12, 13), (11, 14), (10, 14), (9, 13), (9, 12), (12, 11)}
    paint(im, hook, 'sv3'); px(im, 9, 12, 'sv2'); px(im, 8, 11, 'sv2')
    return fin(im)


def i_bait():
    im = new(S, S)
    pts = path((2, 12), (3, 13), (5, 13), (6, 11), (6, 9), (7, 7), (9, 6), (11, 7), (12, 9), (13, 10))
    pts |= {(13, 10), (13, 11)}
    m = thick(pts, 0) | {(x + 1, y) for (x, y) in pts} | {(x, y - 1) for (x, y) in pts}
    m = {p for p in m if 1 <= p[0] <= 14 and 1 <= p[1] <= 14}
    shade(im, m, 'r1', 'r2', 'r3')
    for (x, y) in ((4, 13), (6, 10), (8, 6), (11, 7), (13, 10)):
        if (x, y) in m:
            px(im, x, y, 'r3')
    px(im, 14, 11, 'ink') if (14, 11) in m else None
    px(im, 3, 11, 'r1')
    return fin(im)


def i_reel():
    im = new(S, S)
    foot = box(3, 1, 9, 2) | box(5, 2, 7, 4)
    shade(im, foot, 'sv2', 'sv3', 'sv4')
    m = disc(6.5, 9.5, 5.2)
    shade(im, m, 'sv2', 'sv3', 'sv4', 'sv5')
    paint(im, ring(disc(6.5, 9.5, 3.4)), 'sv4')
    paint(im, erode(disc(6.5, 9.5, 3.4)), 'w2')
    paint(im, disc(6.5, 9.5, 1.2), 'y3')
    arm = thick(path((7, 9), (12, 7)), 0) | thick(path((7, 10), (12, 8)), 0)
    paint(im, arm, 'sv4')
    knob = disc(13, 6.5, 1.8)
    shade(im, knob, 'r2', 'r3', 'r4')
    sep(im, knob, m)
    return fin(im)


def i_smoke():
    im = new(S, S)
    body, tail = fish_mask(9.0, 11.5, 5.0, 2.6, 3)
    paint(im, tail, 'b3')
    for (x, y) in body:
        px(im, x, y, 'y4' if y <= 10 else ('b2' if y <= 12 else 'b1'))
    for x in range(6, 12):
        px(im, x, 10, 'y3')
    paint(im, {(7, 11), (9, 11), (11, 12)}, 'b4')
    px(im, 12, 11, 'ink')
    # rök
    puff = disc(5, 6, 1.9) | disc(7, 4.5, 1.8) | disc(5.5, 2.5, 1.5) | disc(10.5, 6.5, 1.5) | disc(11.5, 4.5, 1.3)
    puff = {p for p in puff if p[1] >= 1 and p not in body}
    shade(im, puff, 'n1', 'n2', 'n3')
    return fin(im)


def i_aurora():
    im = new(S, S)
    sky = rmask(1, 1, 14, 14, 2)
    for (x, y) in sky:
        px(im, x, y, 'n9' if y < 4 else 'n8')
    for x in range(1, 15):
        yc = 6 + round(1.6 * math.sin(x * 0.7))
        for y in range(yc - 3, yc + 2):
            if (x, y) in sky:
                c = 'a3' if y >= yc - 1 else ('a4' if y == yc - 2 else 'p3')
                if y == yc + 1:
                    c = 'a5'
                px(im, x, y, c)
    for (x, y) in ((3, 2), (11, 2), (8, 11), (13, 10)):
        px(im, x, y, 'n1')
    snow = {p for p in sky if p[1] >= 12 - (1 if 4 <= p[0] <= 9 else 0)}
    paint(im, snow, 'n2'); paint(im, edge(snow, 't'), 'n1')
    return fin(im)


def i_crown():
    im = new(S, S)
    m = box(2, 9, 13, 13)
    m |= poly([(1.5, 3.5), (5.5, 9.5), (1.5, 9.5)]) | poly([(14.5, 3.5), (10.5, 9.5), (14.5, 9.5)])
    m |= poly([(4.5, 9.5), (8.0, 2.0), (11.5, 9.5)])
    shade(im, m, 'y2', 'y3', 'y4', 'y5')
    paint(im, box(2, 12, 13, 12), 'y4')
    for (x, y) in ((2, 3), (8, 1), (13, 3)):
        paint(im, {(x, y), (x - 1 if x > 8 else x, y)} if x != 8 else {(7, 1), (8, 1)}, 'y1')
    for x in (4, 7, 11):
        paint(im, {(x, 10), (x + 1, 10)}, 'r3'); px(im, x, 10, 'r2')
    return fin(im)


def i_scale():
    im = new(S, S)
    rng = ring(disc(7.5, 2.0, 1.8))
    paint(im, rng, 'sv3')
    bod = rmask(3, 4, 10, 8, 2)
    shade(im, bod, 'sv2', 'sv3', 'sv4', 'sv5')
    dial = disc(7.5, 7.5, 2.6)
    paint(im, dial, 'n1')
    paint(im, path((8, 8), (9, 6)), 'r4')
    px(im, 7, 8, 'ink')
    hook = {(7, 12), (7, 13), (8, 14), (9, 14), (10, 13)}
    paint(im, hook, 'sv3')
    return fin(im)


def i_bucket(kind='fish'):
    im = new(S, S)
    b = poly([(1.5, 6.0), (14.5, 6.0), (12.5, 15.0), (3.5, 15.0)])
    handle = {p for p in ring(disc(7.5, 6.5, 6.0)) if p[1] <= 5}
    paint(im, handle, 'sv4')
    if kind == 'fish':
        tail = {(9, 2), (10, 3), (11, 2), (12, 1), (10, 4), (11, 4), (10, 5), (11, 5), (8, 1), (8, 2)}
        paint(im, tail, 'w3'); px(im, 8, 1, 'w2'); px(im, 12, 1, 'w4')
        head_ = disc(5, 5, 1.6)
        paint(im, head_, 'w4')
        shade(im, b, 'sv2', 'sv3', 'sv4', 'sv5')
        paint(im, box(2, 6, 13, 7), 'sv2'); paint(im, box(2, 7, 13, 7), 'sv4')
        paint(im, {p for p in b if p[1] == 11}, 'sv4')
        sep(im, b, tail | head_)
    else:
        coins = disc(5, 5.5, 2.2) | disc(9.5, 4.5, 2.2) | disc(7.5, 3.0, 1.9) | disc(12, 5.5, 1.8)
        coins = {p for p in coins if p[1] <= 6}
        for (x, y) in coins:
            px(im, x, y, 'y2' if (x + y) % 3 else 'y3')
        paint(im, edge(coins, 'b') | edge(coins, 'r'), 'y4')
        px(im, 7, 2, 'y1'); px(im, 4, 4, 'y1'); px(im, 9, 3, 'y1')
        for (x, y) in b:
            c = 'b2' if (x // 2) % 2 == 0 else 'b3'
            if (x, y + 1) not in b or (x + 1, y) not in b:
                c = 'b4'
            px(im, x, y, c)
        paint(im, {p for p in b if p[1] in (8, 12)}, 'sv4')
        paint(im, box(2, 6, 13, 6), 'b1')
        sep(im, b, coins)
    return fin(im)


def i_sell():
    im = new(S, S)
    tag = poly([(1.0, 8.0), (5.0, 3.5), (14.5, 3.5), (14.5, 12.5), (5.0, 12.5)])
    shade(im, tag, 'b1', 'b1', 'b2', 'b3')
    hole = {(5, 7), (5, 8)}
    for p in hole:
        px(im, p[0], p[1], (0, 0, 0, 0))
    paint(im, {(4, 7), (4, 8), (6, 7), (6, 8), (5, 6), (5, 9)}, 'b3')
    coin = disc(10.5, 8.0, 2.8)
    shade(im, coin, 'y2', 'y3', 'y4')
    px(im, 9, 7, 'y1')
    im2 = fin(im)
    for p in hole:
        px(im2, p[0], p[1], 'ink')
    return im2


def i_hammer():
    im = new(S, S)
    handle = thick(path((3, 13), (9, 7)), 0) | thick(path((4, 13), (10, 7)), 0) | thick(path((3, 12), (9, 6)), 0)
    shade(im, handle, 'b2', 'b3', 'b4')
    headm = set()
    for (x, y) in thick(path((8, 2), (13, 7)), 1):
        headm.add((x, y))
    headm |= {(13, 8), (14, 7)}
    headm = {p for p in headm if 1 <= p[0] <= 14 and 1 <= p[1] <= 14}
    sep(im, headm, handle)
    shade(im, headm, 'sv2', 'sv3', 'sv4', 'sv5')
    return fin(im)


def i_flag():
    im = new(S, S)
    pole = box(3, 1, 4, 13)
    flag = set()
    for x in range(5, 14):
        off = round(0.8 * math.sin((x - 5) * 0.8))
        for y in range(2 + off, 8 + off):
            flag.add((x, y))
    shade(im, flag, 'r2', 'r3', 'r4')
    paint(im, {p for p in flag if p[0] % 3 == 0 and (p[0], p[1] - 1) not in flag}, 'r1')
    shade(im, pole, 'b2', 'b3', 'b4')
    paint(im, box(2, 0, 5, 1) & set(), 'y3')
    px(im, 3, 1, 'y2'); px(im, 4, 1, 'y3')
    snow = box(1, 13, 7, 14) - {(1, 13), (7, 13)}
    shade(im, snow, 'n1', 'n1', 'n3')
    return fin(im)


def i_wood():
    im = new(S, S)
    logs = [(4.0, 11.0), (11.0, 11.0), (7.5, 5.0)]
    for k, (cx, cy) in enumerate(logs):
        m = disc(cx, cy, 3.4)
        if k == 2:
            sep(im, m, disc(4, 11, 3.4) | disc(11, 11, 3.4))
        paint(im, m, 'b5')
        paint(im, {p for p in ring(m) if p[0] + p[1] < cx + cy}, 'b4')
        i1 = erode(m)
        paint(im, i1, 'b1')
        paint(im, ring(disc(cx, cy, 1.6)), 'b2')
        px(im, int(cx), int(cy), 'b3')
    return fin(im)


def i_chart():
    im = new(S, S)
    sheet_ = box(3, 2, 12, 13)
    paint(im, sheet_, 'b1')
    water = disc(7.5, 7.5, 4.2, 3.6) & sheet_
    paint(im, water, 'w3')
    paint(im, ring(disc(7.5, 7.5, 2.4, 2.0)), 'w4')
    paint(im, disc(8, 8, 0.9), 'w5')
    px(im, 4, 4, 'f2'); px(im, 11, 11, 'f2'); px(im, 4, 11, 'f2')
    px(im, 10, 4, 'r3'); px(im, 10, 3, 'n3')
    rolls = box(1, 1, 14, 2) | box(1, 13, 14, 14)
    for (x, y) in rolls:
        px(im, x, y, 'b2' if y in (1, 13) else 'b4')
    paint(im, {(1, 1), (1, 13), (14, 1), (14, 13)}, 'b3')
    return fin(im)


def i_polar():
    im = new(S, S)
    moon = disc(6.5, 8.5, 5.4) - disc(9.0, 6.8, 4.4)
    shade(im, moon, 'y1', 'y2', 'y4')
    star = poly(star_pts(11.5, 4.5, 3.6, 1.3, 4, -90))
    shade(im, star, 'n1', 'y1', 'y3')
    px(im, 13, 11, 'n1')
    return fin(im)


def i_snow():
    im = new(S, S)
    sh = set()
    for y in range(1, 15):
        if y <= 9:
            hw = 6.0
        else:
            hw = 6.0 - (y - 9) * 1.25
        for x in range(16):
            if abs(x + 0.5 - 8) <= hw:
                sh.add((x, y))
    shade(im, sh, 'w3', 'w4', 'w5', 'w6')
    c = (7, 7)
    fl = path((7, 3), (7, 11)) | path((4, 5), (10, 9)) | path((10, 5), (4, 9))
    fl |= {(6, 3), (8, 3), (6, 11), (8, 11)}
    paint(im, {(x + 0, y) for (x, y) in fl}, 'n1')
    px(im, 7, 7, 'w2')
    return fin(im)


def i_streak():
    im = new(S, S)
    logs = thick(path((2, 13), (13, 10)), 0) | thick(path((2, 14), (13, 11)), 0) | thick(path((2, 10), (13, 13)), 0) | thick(path((2, 11), (13, 14)), 0)
    logs = {p for p in logs if p[1] <= 14}
    shade(im, logs, 'b2', 'b3', 'b5')
    flame = poly([(7.5, 0.5), (12.5, 7.0), (11.5, 11.5), (3.5, 11.5), (2.5, 7.0)]) | disc(7.5, 8.5, 4.4)
    flame = {p for p in flame if p[1] <= 11}
    paint(im, flame, 'r3'); paint(im, edge(flame, 'r') | edge(flame, 'b'), 'r4')
    mid = {p for p in poly([(7.5, 3.5), (10.5, 8.0), (9.5, 11.5), (5.5, 11.5), (4.5, 8.0)]) if p in flame}
    paint(im, mid, 'y3')
    core = {p for p in disc(7.5, 9.5, 1.7) if p in mid}
    paint(im, core, 'y1')
    sep(im, flame, logs)
    return fin(im)


# ---------------------------------------------------------------- 1.1 Ishavsfjorden
def i_iap_fjord():
    """Sjökort: Ishavsfjorden – ett vikt kort med havet som går in mellan snöiga fjäll, och fyren vid mynningen."""
    im = new(S, S)
    pan = [box(1, 2, 5, 13), shift(box(6, 2, 9, 13), 0, 1), box(10, 2, 14, 13)]
    for k, p in enumerate(pan):
        shade(im, p, 'b1', 'b1' if k != 1 else 'b2', 'b2')
    paper = pan[0] | pan[1] | pan[2]
    fj = {(x, y) for (x, y) in thick(path((1, 11), (4, 10), (7, 8), (10, 6), (13, 4)), 1) if (x, y) in paper}
    fj |= box(1, 10, 3, 13) & paper
    paint(im, fj, 'w4'); paint(im, edge(fj, 't'), 'w3'); paint(im, box(1, 12, 2, 13) & paper, 'w5')
    for (x0, y0, w) in ((3, 6, 3), (10, 9, 3)):
        m = poly([(x0 - w + 0.5, y0 + 2.5), (x0 + 0.5, y0 - 1.5), (x0 + w + 1.5, y0 + 2.5)]) & paper
        m -= fj
        paint(im, m, 'sv4'); paint(im, {p for p in m if p[1] <= y0}, 'n1')
    # fyren
    paint(im, {(12, 10), (12, 12)}, 'r3'); paint(im, {(12, 11)}, 'n1'); px(im, 12, 9, 'y2'); px(im, 13, 9, 'y1')
    return fin(im)


def i_iap_fjordpaket():
    """Fjordpaketet: en trälåda med sill (sillbiten), isbrytarborrens gula handtag och ett mynt."""
    im = new(S, S)
    crate = box(1, 8, 12, 14)
    # två sillar som sticker upp ur lådan
    for (cx, tilt) in ((4.0, -1), (8.0, 1)):
        body = {p for p in disc(cx, 5.5, 1.6, 3.6) if p[1] <= 8}
        paint(im, body, 'sv2'); paint(im, {p for p in body if p[0] < cx - 0.5}, 'w4'); px(im, int(cx), 2, 'ink')
    paint(im, box(10, 3, 13, 4), 'y3'); paint(im, box(10, 3, 10, 4), 'ink2'); paint(im, box(11, 5, 11, 8), 'n6')
    shade(im, crate, 'b2', 'b3', 'b4')
    for y in (10, 12):
        paint(im, box(1, y, 12, y), 'b4')
    paint(im, box(1, 8, 12, 8), 'b2')
    coin = disc(12.0, 12.0, 3.0)
    sep(im, coin, crate)
    shade(im, coin, 'y2', 'y3', 'y4')
    px(im, 11, 11, 'y1')
    return fin(im)


def knit_mask():
    dome = {p for p in disc(7.5, 9.5, 6.2, 6.6) if p[1] <= 9}
    band = box(1, 9, 14, 12)
    pom = disc(7.5, 2.6, 2.3)
    return dome, band, pom


def i_hat(kind):
    """Mössorna i garderoben: samma stickade form (utom päls- och djuphavsmössan) i mössans färger."""
    im = new(S, S)
    dome, band, pom = knit_mask()
    if kind in ('red', 'blue', 'gold', 'light', 'pass'):
        hi, mid, lo = {'red': ('r2', 'r3', 'r4'), 'blue': ('w3', 'w4', 'w5'), 'gold': ('y2', 'y3', 'y4'),
                       'light': ('r2', 'r3', 'r4'), 'pass': ('a3', 'a4', 'a5')}[kind]
        shade(im, dome, hi, mid, lo)
        if kind == 'light':
            paint(im, {p for p in dome if p[1] in (5, 8)}, 'n1')
        else:
            dot = 'y1' if kind in ('gold', 'pass') else 'n1'
            paint(im, {p for p in erode(dome) if (p[0] * 2 + p[1] * 3) % 7 == 0}, dot)
        paint(im, {p for p in band if p[1] <= 10}, 'y1' if kind == 'gold' else 'y2' if kind == 'pass' else 'n1')
        paint(im, {p for p in band if p[1] == 10}, 'y2' if kind == 'gold' else 'y3' if kind == 'pass' else 'n2')
        paint(im, {p for p in band if p[1] >= 11}, mid)
        paint(im, {p for p in band if p[1] >= 11 and p[0] % 2}, lo)
        sep(im, band, dome)
        pc = {'red': ('n1', 'n1', 'n3'), 'blue': ('n1', 'n1', 'n3'), 'gold': ('n1', 'y1', 'y2'),
              'light': ('y1', 'y2', 'y3'), 'pass': ('y1', 'y2', 'y3')}[kind]
        shade(im, pom, *pc)
        sep(im, pom, dome)
        if kind == 'gold':
            px(im, 2, 3, 'y1'); px(im, 13, 5, 'y1'); px(im, 13, 4, 'n1')
    elif kind == 'fur':
        dome = {p for p in disc(7.5, 8.0, 6.0, 6.0) if p[1] <= 8}
        shade(im, dome, 'b3', 'b4', 'b5')
        paint(im, {p for p in erode(dome) if (p[0] * 3 + p[1] * 5) % 7 == 0}, 'b5')
        brim = box(1, 7, 14, 10) - {(1, 7), (14, 7)}
        flaps = box(1, 10, 3, 14) | box(12, 10, 14, 14)
        flaps -= {(1, 14), (14, 14)}
        shade(im, brim | flaps, 'b1', 'b2', 'b3')
        paint(im, {p for p in brim | flaps if (p[0] * 5 + p[1] * 3) % 6 == 0}, 'b3')
        sep(im, brim, dome)
    elif kind == 'deep':
        dome = {p for p in disc(7.5, 9.0, 6.4, 7.0) if p[1] <= 10}
        shade(im, dome, 'n7', 'n8', 'n9')
        paint(im, {p for p in erode(dome) if p[0] % 3 == 1 and p[1] > 4}, 'n9')
        cuff = box(1, 10, 14, 13)
        paint(im, cuff, 'n7'); paint(im, {p for p in cuff if p[0] % 2}, 'n8')
        paint(im, {p for p in cuff if p[1] == 11}, 'w4')
        sep(im, cuff, dome)
        im = fin(im)
        paint(im, {(9, 2), (10, 1), (11, 1), (12, 1), (13, 2)}, 'ink')
        paint(im, {(13, 3), (14, 3), (13, 4), (14, 4)}, 'a3'); px(im, 13, 3, 'a1')
        return im
    return fin(im)


def i_wardrobe():
    """Garderoben: en jacka (fiskarens blå täckjacka) på en galge."""
    im = new(S, S)
    paint(im, {(7, 0), (8, 0), (9, 1), (8, 2), (7, 2)}, 'sv3')
    hanger = path((7, 3), (1, 6)) | path((8, 3), (14, 6))
    paint(im, hanger, 'b3')
    coat = box(3, 5, 12, 14) | box(1, 6, 2, 12) | box(13, 6, 14, 12)
    coat -= {(3, 5), (12, 5)}
    shade(im, coat, 'n5', 'n6', 'n7')
    paint(im, box(1, 12, 2, 12) | box(13, 12, 14, 12), 'n1')     # vita muddar
    paint(im, {(6, 5), (7, 6), (8, 6), (9, 5)}, 'n8')             # kragen
    paint(im, box(7, 7, 8, 14) & coat, 'n7'); paint(im, box(7, 7, 7, 14) & coat, 'sv2')   # dragkedja
    paint(im, box(3, 10, 12, 10) & coat, 'n5')
    sep(im, {(x, y) for (x, y) in coat if x in (2, 13)}, {(x, y) for (x, y) in coat if x in (3, 12)})
    return fin(im)


def i_badge_new(size=11):
    """Märket «Nytt»: en röd-orange stjärnsol med en vit prick, utan bokstäver (läggs på knappar)."""
    im = new(size, size)
    c = size / 2
    m = poly(star_pts(c, c, c - 0.6, c * 0.62, 8, -90))
    m = {p for p in m if 1 <= p[0] <= size - 2 and 1 <= p[1] <= size - 2}
    shade(im, m, 'r2', 'r3', 'r4')
    paint(im, {p for p in erode(m) if p[0] + p[1] > size}, 'r4')
    k = int(c)
    paint(im, {(k - 1, k - 1), (k, k - 1), (k - 1, k), (k, k)}, 'n1')
    px(im, k - 1, k - 1, 'n1'); px(im, k, k, 'n2')
    return fin(im)


def i_event_fjord():
    """Händelsen «Fjorden öppnar»: ett kalenderblad med en fisk."""
    im = new(S, S)
    page = rmask(1, 3, 14, 12, 1)
    shade(im, page, 'n1', 'n1', 'n3')
    paint(im, box(1, 3, 14, 5) & page, 'r3'); paint(im, box(1, 3, 14, 3) & page, 'r2'); paint(im, box(1, 5, 14, 5), 'r4')
    for x in (4, 11):
        paint(im, {(x, 1), (x, 2), (x, 3)}, 'sv3'); px(im, x, 1, 'sv2')
    body, tail = fish_mask(9.0, 10.5, 3.6, 2.2, 3)
    paint(im, tail, 'w4')
    for (x, y) in body:
        px(im, x, y, 'w4' if y <= 9 else ('w3' if y <= 10 else 'n2'))
    px(im, 11, 10, 'ink'); px(im, 7, 9, 'w5')
    return fin(im)


def i_boathouse():
    """Sjöboden vid fjorden: röd bod med vita knutar och stor port, på stolpar över vattnet."""
    im = new(S, S)
    walls = box(3, 7, 12, 12)
    roof = poly([(1.0, 7.5), (7.5, 1.5), (8.5, 1.5), (15.0, 7.5)])
    paint(im, roof, 'b5'); paint(im, {p for p in roof if p[1] <= 3 or (p[1] == 4 and p[0] % 2)}, 'n1')
    paint(im, edge(roof, 'b'), 'b6')
    for (x, y) in walls:
        px(im, x, y, 'r5' if x % 2 == 0 else 'r4')
    paint(im, box(3, 7, 3, 12) | box(12, 7, 12, 12), 'n1')       # vita knutar
    paint(im, box(6, 8, 9, 12), 'b5'); paint(im, box(7, 8, 8, 12), 'b4'); paint(im, box(6, 8, 9, 8), 'n1')
    px(im, 7, 10, 'y3')
    for x in (4, 7, 11):
        paint(im, box(x, 13, x, 14), 'b4')
    water = box(1, 14, 14, 14)
    paint(im, {p for p in water if p[0] not in (4, 7, 11)}, 'w3')
    paint(im, {p for p in water if p[0] % 4 == 1 and p[0] not in (4, 7, 11)}, 'w1')
    return fin(im)


def i_iap_garderob():
    """Garderobsköpet: en hög mössor (blå bakom, guld framför) med en gnista."""
    im = new(S, S)
    back = i_hat('blue').crop((0, 0, S, S))
    front = i_hat('gold')
    sm = back.resize((12, 12), Image.NEAREST)
    im.alpha_composite(sm, (0, 0))
    fr = front.resize((12, 12), Image.NEAREST)
    im.alpha_composite(fr, (4, 4))
    paint(im, {(13, 1), (12, 2), (13, 2), (14, 2), (13, 3)}, 'y1'); px(im, 13, 2, 'n1')
    return im


def i_iap_guldrulle():
    """Guldrullen (1.2, köpet «dubbla mynt»): rullen i guld med ett mynt och en gnista."""
    im = new(S, S)
    foot = box(3, 1, 9, 2) | box(5, 2, 7, 4)
    shade(im, foot, 'y2', 'y3', 'y4')
    m = disc(6.5, 9.5, 5.2)
    shade(im, m, 'y1', 'y2', 'y3', 'y4')
    paint(im, ring(disc(6.5, 9.5, 3.4)), 'y4')
    paint(im, erode(disc(6.5, 9.5, 3.4)), 'y2')
    paint(im, disc(6.5, 9.5, 1.2), 'y5')
    arm = thick(path((7, 9), (12, 7)), 0) | thick(path((7, 10), (12, 8)), 0)
    paint(im, arm, 'y4')
    knob = disc(13, 6.5, 1.8)
    shade(im, knob, 'r2', 'r3', 'r4')
    sep(im, knob, m)
    out = fin(im)
    paint(out, {(13, 0), (12, 1), (13, 1), (14, 1), (13, 2)}, 'y1'); px(out, 13, 1, 'n1')
    paint(out, {(1, 3), (0, 4), (1, 4), (2, 4), (1, 5)}, 'n1')
    return out


def i_sagenbete():
    """Sägenbetet (1.2, Isfiskepasset): en guldjigg med en liten krona, månadens sägenfisk nappar oftare."""
    im = new(S, S)
    lina = {(8, 0), (8, 1), (8, 2), (8, 3)}
    paint(im, lina, 'sv3')
    kropp = disc(8.0, 9.0, 3.4, 4.6)
    shade(im, kropp, 'y1', 'y2', 'y3', 'y4')
    paint(im, {(7, 7), (7, 8)}, 'n1')
    krok = {(8, 14), (9, 15), (10, 15), (11, 14), (11, 13)}
    paint(im, krok, 'sv4')
    out = fin(im)
    paint(out, {(5, 3), (7, 2), (9, 2), (11, 3)}, 'y2'); paint(out, {(6, 4), (7, 4), (8, 4), (9, 4), (10, 4)}, 'y3')
    paint(out, {(13, 6), (12, 7), (13, 7), (14, 7), (13, 8)}, 'y1'); px(out, 13, 7, 'n1')
    return out


def i_iap_isfiskepass():
    """Isfiskepasset (1.2): en biljett med en fisk och en guldstjärna."""
    im = new(S, S)
    bil = box(1, 3, 14, 12)
    shade(im, bil, 'a2', 'a3', 'a4')
    paint(im, {(x, y) for (x, y) in bil if x == 5 and y % 2 == 0}, 'a5')   # perforeringen
    fisk = disc(10.0, 7.5, 2.6, 1.6) | {(6, 6), (6, 7), (6, 8), (7, 7)}
    paint(im, fisk, 'n1')
    px(im, 11, 7, 'ink')
    out = fin(im)
    paint(out, {(3, 6), (2, 7), (3, 7), (4, 7), (3, 8)}, 'y2'); px(out, 3, 7, 'y1')
    return out


NEW12 = ['iap_guldrulle', 'hat_pass', 'face_fox', 'sagenbete', 'iap_isfiskepass']


def i_face(kind):
    """Följeslagarna i garderoben: huvudet rakt framifrån."""
    im = new(S, S)
    if kind == 'cat':
        head = disc(7.5, 9.0, 6.2, 5.2)
        ears = poly([(1.5, 7.5), (2.5, 1.5), (6.5, 5.0)]) | poly([(13.5, 7.5), (12.5, 1.5), (8.5, 5.0)])
        shade(im, head | ears, 'y2', 'y3', 'y4')
        paint(im, {(3, 4), (3, 5), (12, 4), (12, 5)}, 'r2')
        paint(im, {(7, 5), (8, 5), (7, 6), (8, 6), (5, 5), (10, 5)}, 'r4')       # ränder i pannan
        paint(im, disc(7.5, 11.5, 2.8, 1.8), 'n1')
        for x in (5, 10):
            paint(im, {(x, 8), (x, 9)}, 'g2'); px(im, x, 9, 'ink')
        paint(im, {(7, 10), (8, 10)}, 'r2'); paint(im, {(7, 11), (8, 12)}, 'r4')
        out = fin(im)
        for (x, y) in ((1, 11), (2, 12), (14, 11), (13, 12)):
            px(out, x, y, 'n3')
        return out
    if kind == 'dog':
        head = disc(7.5, 9.0, 6.0, 5.4)
        ears = poly([(2.0, 6.5), (3.5, 0.5), (6.5, 4.5)]) | poly([(13.0, 6.5), (11.5, 0.5), (8.5, 4.5)])
        shade(im, head | ears, 'sv3', 'sv4', 'sv5')
        paint(im, {(4, 3), (4, 4), (11, 3), (11, 4)}, 'r2')
        mask = disc(7.5, 11.0, 4.6, 3.6) | box(7, 5, 8, 9) | disc(5, 8.5, 1.6) | disc(10, 8.5, 1.6)
        mask &= head
        paint(im, mask, 'n1'); paint(im, edge(mask, 'b'), 'n3')
        for x in (5, 10):
            paint(im, {(x, 8)}, 'w3'); px(im, x, 9, 'ink')
        paint(im, {(7, 11), (8, 11), (7, 12), (8, 12)}, 'ink'); px(im, 7, 11, 'sv3')
        paint(im, {(7, 13), (8, 13)}, 'r3')
        return fin(im)
    if kind == 'fox':   # Polarräven Frost (1.2): vit med blågrå skuggor, stora spetsiga öron och spetsig nos
        head = disc(7.5, 9.0, 6.0, 4.8) | poly([(4.0, 10.0), (7.5, 14.5), (11.0, 10.0)])
        ears = poly([(1.0, 7.0), (2.5, 0.0), (6.5, 4.5)]) | poly([(14.0, 7.0), (12.5, 0.0), (8.5, 4.5)])
        shade(im, head | ears, 'n1', 'sv2', 'sv3')
        paint(im, {(3, 3), (3, 4), (12, 3), (12, 4), (3, 5), (12, 5)}, 'r1')
        for x in (5, 10):
            paint(im, {(x, 8)}, 'w4'); px(im, x, 9, 'ink')
        paint(im, {(7, 13), (8, 13)}, 'ink')
        return fin(im)
    # sälungen
    head = disc(7.5, 8.5, 6.6, 6.0)
    shade(im, head, 'n1', 'n2', 'n3')
    for (x, y) in ((4, 4), (11, 3), (12, 7)):
        px(im, x, y, 'sv4')
    for x in (4, 10):
        paint(im, box(x, 7, x + 1, 8), 'ink'); px(im, x, 7, 'n1')
    paint(im, {(7, 10), (8, 10), (7, 11), (8, 11)}, 'ink'); px(im, 7, 10, 'sv3')
    paint(im, {(6, 12), (9, 12)}, 'n4')
    out = fin(im)
    for (x, y) in ((1, 10), (1, 12), (14, 10), (14, 12)):
        px(out, x, y, 'n4')
    return out


NEW11 = ['iap_fjord', 'iap_fjordpaket', 'iap_garderob', 'wardrobe', 'event_fjord', 'boathouse',
         'hat_red', 'hat_blue', 'hat_fur', 'hat_light', 'hat_deep', 'hat_gold', 'face_cat', 'face_dog', 'face_seal']


# ---------------------------------------------------------------- små 8×8
def small(rows, legend):
    im = new(8, 8)
    h_ = len(rows); w = len(rows[0])
    ox, oy = (8 - w) // 2, (8 - h_) // 2
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != '.':
                px(im, ox + i, oy + j, legend[c])
    return fin(im)


L = {'y': 'y2', 'Y': 'y3', 'o': 'y4', 'l': 'y1', 'u': 'w3', 'U': 'w4', 'w': 'n1', 's': 'n3', 'r': 'r3', 'R': 'r4',
     'v': 'sv2', 'V': 'sv3', 'x': 'sv4', 'a': 'a3', 'A': 'a5', 'k': 'ink', 'e': 'r2', 't': 'w2', 'g': 'n4'}

SMALL = {
    's_coin': [".yyy.", "yllYy", "ylYYo", "yYYYo", ".ooo."],
    's_fish': ["..UU..", "U.uuuU", "UUuukU", "U.wwww"],
    's_star': ["..y..", ".yly.", "yyyYY", ".yYo.", ".y.o."],
    's_lock': [".vv.", "v..x", "YYYY", "ylko", "YYYo"],
    's_check': ["....a", "...aA", "a.aA.", "AaA..", ".A..."],
    's_clock': [".www.", "wwkws", "wwkks", "wwwws", ".sss."],
    's_streak': ["..r..", ".rYr.", "rYlYr", "rYYYR", ".RRR."],
    's_line': ["..s.", "..s.", "..V.", "V.V.", ".VV."],
    's_crown': ["y.y.y", "yYlYy", "YYYYY", "oooo."],   # 1.2: månadens sägenfisk i journalen
}


def build():
    names = ('coin fish book map home kiosk shop quest friends gear gift close back arrow_l arrow_r check cross lock '
             'plus play pause retry restore info globe music sound bell heart more share star star_empty trophy clock '
             'drill line bait reel smoke aurora crown scale bucket sell hammer flag wood chart coinbag polar snow '
             'streak').split()
    fn = {'star': lambda: i_star(False), 'star_empty': lambda: i_star(True), 'bucket': lambda: i_bucket('fish'),
          'coinbag': lambda: i_bucket('coins')}
    out = {}
    for n in names:
        f = fn.get(n) or globals()['i_' + n]
        out[n] = f()
    out['star_big'] = i_star(False, 24)
    out['star_big_empty'] = i_star(True, 24)
    for n, rows in SMALL.items():
        out[n] = small(rows, L)
    # 1.1 (läggs sist, så att allt som fanns förut står kvar likadant)
    for n in NEW11:
        if n.startswith('hat_'):
            out[n] = i_hat(n[4:])
        elif n.startswith('face_'):
            out[n] = i_face(n[5:])
        else:
            out[n] = globals()['i_' + n]()
    out['badge_new'] = i_badge_new()
    for n in NEW12:   # 1.2
        out[n] = i_hat(n[4:]) if n.startswith('hat_') else i_face(n[5:]) if n.startswith('face_') else globals()['i_' + n]()
    man = {}
    for n, im in out.items():
        check_alpha(im, n)
        man[n] = {'file': save(im, 'icons/%s.png' % n), 'w': im.width, 'h': im.height, 'frames': 1, 'fps': 1}
    return out, man


def previews(io):
    big = [v for k, v in io.items() if v.width == 16]
    sheet('c_icons', big, scale=5, cols=13)
    sheet('c_icons_extra', [io['star_big'], io['star_big_empty']] + [v for k, v in io.items() if v.width == 8], scale=6, cols=10)
    sheet('c_icons_11', [io[n] for n in NEW11] + [io['badge_new']], scale=6, cols=8)


if __name__ == '__main__':
    io, man = build()
    previews(io)
    print(len(io), 'ikoner')
