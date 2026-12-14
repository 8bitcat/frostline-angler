# -*- coding: utf-8 -*-
"""C4: logotypen, appikonen (128×128 ×8 -> 1024, RGB), icon_180 och startbilden 2732×2732.
Kör: python tools/pix/c/logo.py"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *  # noqa: F401,F403
from cutil import (new, px, col, rect, paint, rmask, disc, erode, ring, edge, shift, lpts, mix, save, check_alpha,
                   PREV, ASSETS, rnd, Image)
import fonts
from icons import poly, thick, path, sep

LW, LH = 192, 64


# ---------------------------------------------------------------- bokstäverna
def glyph_mask(font, text, spacing=1):
    """Text -> mask (mängd pixlar) i font_big, y = 0 vid versaltoppen."""
    m = set(); x = 0
    sp = font.strip.load()
    for ch in text:
        gx, w = font.pos[ch]
        if ch != ' ':
            for j in range(font.h):
                for i in range(w):
                    if sp[gx + i, j][3]:
                        m.add((x + i, j - font.top))
        x += w + spacing
    return m, x - spacing


def scale2x(m):
    """EPX/Scale2x på en mask: dubbel storlek med mjukare diagonaler."""
    out = set()
    xs = [p[0] for p in m]; ys = [p[1] for p in m]
    for y in range(min(ys) - 1, max(ys) + 2):
        for x in range(min(xs) - 1, max(xs) + 2):
            P = (x, y) in m
            A = (x, y - 1) in m; B = (x + 1, y) in m; Cc = (x - 1, y) in m; D = (x, y + 1) in m
            e0 = Cc if (Cc == A and Cc != D and A != B) else P
            e1 = A if (A == B and A != Cc and B != D) else P
            e2 = Cc if (D == Cc and D != B and Cc != A) else P
            e3 = B if (B == D and B != A and D != Cc) else P
            for (dx, dy, e) in ((0, 0, e0), (1, 0, e1), (0, 1, e2), (1, 1, e3)):
                if e:
                    out.add((2 * x + dx, 2 * y + dy))
    return out


def aurora_band(im, x0, x1, y_of, length, seed=3, alpha_ok=False):
    """Norrskensgardin: för varje kolumn en lodrät strimma nedåt från y_of(x), ljusast nederst."""
    r = rnd(seed)
    for x in range(x0, x1):
        top = y_of(x)
        L = length(x)
        for k in range(L):
            y = top + k
            t = k / max(1, L - 1)
            if t < 0.12:
                c = 'p4' if t < 0.06 else 'p3'
            elif t < 0.45:
                c = 'a5'
            elif t < 0.75:
                c = 'a4'
            elif t < 0.93:
                c = 'a3'
            else:
                c = 'a2'
            # strimmor: vissa kolumner är kortare/glesare upptill
            if t < 0.3 and (x * 7 + k * 3) % 5 == 0:
                continue
            if 0 <= y < im.height and 0 <= x < im.width:
                px(im, x, y, c)


def logo():
    f = fonts.load('font_big')
    m1, w1 = glyph_mask(f, 'Frostline', 1)
    m2, w2 = glyph_mask(f, 'Angler', 1)
    M1 = scale2x(m1); M2 = scale2x(m2)
    W1, W2 = 2 * w1, 2 * w2
    im = new(LW, LH)
    x1 = (LW - W1) // 2
    y1 = 4
    x2 = LW - (LW - W1) // 2 - W2 + 2
    y2 = 33
    L1 = {(x + x1, y + y1) for (x, y) in M1}
    L2 = {(x + x2, y + y2) for (x, y) in M2}
    letters = L1 | L2
    # norrskensglöd bakom (opak, strimmig)
    def env(x):
        return max(0.0, math.sin(math.pi * (x - 4) / (LW - 8))) ** 0.7
    aurora_band(im, 4, LW - 4,
                lambda x: 2 + round(9 * (1 - env(x)) + 2.5 * math.sin(x * 0.045) + 1.5 * math.sin(x * 0.13)),
                lambda x: max(0, round((8 + 15 * env(x)) + 3 * math.sin(x * 0.07 + 1.0) * env(x))))
    # djup (snidat): skuggkropp nedåt-höger
    depth = set()
    for d in ((1, 1), (2, 2), (1, 2), (0, 2), (2, 3), (1, 3)):
        depth |= {(x + d[0], y + d[1]) for (x, y) in letters}
    depth -= letters
    # spöet med lina och fisk från A:et
    ax = min(x for (x, y) in L2); ay = min(y for (x, y) in L2 if x < ax + 6)
    tipx, tipy = ax - 22, ay - 6
    rod = thick(lpts(ax + 4, ay + 6, tipx, tipy), 0) | {(x, y + 1) for (x, y) in lpts(ax + 4, ay + 6, tipx + 1, tipy)}
    rod -= letters
    lin = lpts(tipx, tipy + 1, tipx, tipy + 13)
    fish_rows = ["..kk..",
                 ".kwwk.",
                 ".kuuk.",
                 "kuUuuk",
                 "kuUktk",
                 "kuUuuk",
                 "kuUuuk",
                 ".kuUk.",
                 ".kuuk.",
                 "..kk..",
                 ".krrk.",
                 "krkkrk",
                 "kk..kk"]
    leg = {'k': 'ink', 'w': 'n1', 'u': 'w3', 'U': 'w4', 't': 'n1', 'r': 'r3'}
    fx, fy = tipx - 2, tipy + 13
    # allt bläck först
    allm = letters | depth | rod
    for (x, y) in allm:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (x + dx, y + dy) not in allm:
                    px(im, x + dx, y + dy, 'ink')
    paint(im, depth, 'n7')
    paint(im, {(x, y) for (x, y) in depth if (x, y - 1) in depth and (x, y + 1) not in depth}, 'n8')
    # fyllning: vit överst, frostblå nedåt
    def fillcol(y, top, hgt):
        t = (y - top) / hgt
        return 'n1' if t < 0.35 else ('w1' if t < 0.6 else ('w2' if t < 0.85 else 'w3'))
    for (x, y) in L1:
        px(im, x, y, fillcol(y, y1, 22))
    for (x, y) in L2:
        px(im, x, y, fillcol(y, y2, 22))
    paint(im, {(x, y) for (x, y) in letters if (x + 1, y) not in letters or (x, y + 1) not in letters}, 'w3')
    paint(im, {(x, y) for (x, y) in letters if (x, y + 1) not in letters and (x + 1, y) not in letters}, 'w4')
    # rimfrost: små snötoppar och istappar
    r = rnd(11)
    tops = sorted((x, y) for (x, y) in letters if (x, y - 1) not in letters)
    for (x, y) in tops:
        if r() < 0.35:
            px(im, x, y - 1, 'n1')
    bots = sorted((x, y) for (x, y) in L1 if (x, y + 1) not in letters and (x, y + 1) not in depth)
    for (x, y) in bots:
        if r() < 0.12:
            L = 1 + int(r() * 3)
            for k in range(1, L + 1):
                px(im, x, y + k, 'w2' if k < L else 'w1')
    for (x, y) in L1 | L2:
        if r() < 0.03 and (x, y + 2) in letters:
            px(im, x, y, 'n1')
    # glitter
    for (x, y) in ((x1 + 3, y1 + 2), (x2 + 5, y2 + 3), (x1 + W1 - 6, y1 + 3)):
        px(im, x, y, 'n1')
    # spö, lina, fisk
    paint(im, rod, 'b3'); paint(im, {(x, y) for (x, y) in rod if (x, y - 1) not in rod}, 'b2')
    paint(im, lpts(ax + 2, ay + 4, ax + 4, ay + 6) - letters, 'b5')
    for (x, y) in lin:
        px(im, x, y, 'n3')
    for j, row in enumerate(fish_rows):
        for i, c in enumerate(row):
            if c != '.':
                px(im, fx + i, fy + j, leg[c])
    check_alpha(im, 'logo')
    return im


# ---------------------------------------------------------------- appikonen
def scene(N=128):
    im = Image.new('RGBA', (N, N), col('n9'))
    r = rnd(5)
    # himmel med ditherade band
    for y in range(0, 66):
        for x in range(N):
            if y < 18:
                c = 'n9'
            elif y < 22:
                c = 'n8' if (x + y) % 2 else 'n9'
            elif y < 40:
                c = 'n8'
            elif y < 44:
                c = 'n7' if (x + y) % 2 else 'n8'
            else:
                c = 'n7'
            px(im, x, y, c)
    for k in range(40):
        x, y = int(r() * N), int(r() * 46)
        px(im, x, y, 'n1' if k % 3 else 'n3')
    for (x, y) in ((20, 8), (101, 12), (112, 34)):
        for d in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            px(im, x + d[0], y + d[1], 'n3')
        px(im, x, y, 'n1')
    # norrsken
    aurora_band(im, 0, N, lambda x: 6 + round(6 * math.sin(x * 0.05 + 0.4) + 3 * math.sin(x * 0.15)),
                lambda x: 22 + round(6 * math.sin(x * 0.09 + 2.0)), seed=8)
    # skog och kullar vid horisonten
    for x in range(N):
        hy = 58 - round(3 * math.sin(x * 0.07) + 2 * math.sin(x * 0.21))
        for y in range(hy, 66):
            px(im, x, y, 'n6' if y < hy + 2 else 'n7')
    for k in range(14):
        tx = 4 + k * 9 + int(r() * 4)
        th = 8 + int(r() * 6)
        base = 64
        for j in range(th):
            hw = int(j * 0.45) + (1 if j > 2 else 0)
            for i in range(-hw, hw + 1):
                if 0 <= tx + i < N:
                    px(im, tx + i, base - th + j, 'f4' if i > -hw + 1 else 'f3')
        px(im, tx, base - th, 'n2'); px(im, tx - 1, base - th + 3, 'n2'); px(im, tx + 1, base - th + 5, 'n3')
    # isen / snön
    for y in range(64, N):
        for x in range(N):
            c = 'n2'
            if y < 67:
                c = 'n3' if (x // 3 + y) % 2 else 'n2'
            elif (x * 3 + y * 7) % 37 == 0:
                c = 'n1'
            elif y > 115 and (x + y) % 2 == 0:
                c = 'n3'
            px(im, x, y, c)
    for k in range(8):
        y = 72 + k * 7
        x0 = int(r() * 100)
        for x in range(x0, x0 + 10 + int(r() * 14)):
            px(im, x, y, 'n1' if k % 2 else 'n3')
    # stugan till vänster
    cab_x, cab_y = 8, 47
    walls = rmask(cab_x + 2, cab_y + 8, 22, 12, 0)
    roof = poly([(cab_x - 1.0, cab_y + 9.0), (cab_x + 13.0, cab_y - 1.0), (cab_x + 27.0, cab_y + 9.0)])
    chim = {(x, y) for x in range(cab_x + 18, cab_x + 21) for y in range(cab_y - 2, cab_y + 4)}
    smoke = set()
    for k in range(5):
        smoke |= disc(cab_x + 19.5 + 2 * math.sin(k * 1.3), cab_y - 4 - k * 3.2, 1.6 + k * 0.25)
    for (x, y) in smoke:
        px(im, x, y, 'n4' if (x + y) % 3 else 'n5')
    allc = walls | roof | chim
    for (x, y) in allc:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (x + dx, y + dy) not in allc:
                    px(im, x + dx, y + dy, 'ink')
    paint(im, chim, 'r5')
    for (x, y) in walls:
        px(im, x, y, 'r3' if (y - cab_y) % 3 else 'r4')
    paint(im, {(x, y) for (x, y) in walls if x in (cab_x + 2, cab_x + 23)}, 'n1')
    paint(im, roof, 'n1'); paint(im, edge(roof, 'b'), 'n3')
    paint(im, {(x, y) for (x, y) in roof if y >= cab_y + 7}, 'r6')
    paint(im, {(x, y) for x in range(cab_x + 6, cab_x + 11) for y in range(cab_y + 11, cab_y + 16)}, 'y2')
    paint(im, {(cab_x + 8, y) for y in range(cab_y + 11, cab_y + 16)} | {(x, cab_y + 13) for x in range(cab_x + 6, cab_x + 11)}, 'y4')
    px(im, cab_x + 6, cab_y + 11, 'y1')
    paint(im, {(x, y) for x in range(cab_x + 15, cab_x + 19) for y in range(cab_y + 12, cab_y + 20)}, 'b4')
    # gult fönsterljus på snön
    for (x, y) in {(x, y) for x in range(cab_x + 4, cab_x + 14) for y in range(cab_y + 20, cab_y + 23)}:
        if (x + y) % 2 == 0:
            px(im, x, y, 'y1')
    # hålet i isen (sett snett ovanifrån)
    hx, hy = 66.0, 101.0
    ridge = disc(hx, hy, 41, 17)
    for (x, y) in ridge:
        px(im, x, y, 'n1' if y < hy else 'n3')
    paint(im, {(x, y) for (x, y) in ring(ridge) if y > hy}, 'n4')
    ice = disc(hx, hy, 36, 14)
    paint(im, ice, 'w2'); paint(im, {(x, y) for (x, y) in ice if y > hy + 6}, 'w3')
    paint(im, {(x, y) for (x, y) in ring(ice) if y < hy}, 'w1')
    water = disc(hx, hy + 1, 31, 11)
    for (x, y) in water:
        d = ((x + 0.5 - hx) / 31) ** 2 + ((y + 0.5 - hy - 1) / 11) ** 2
        px(im, x, y, 'w7' if d < 0.55 else 'w6')
    paint(im, {(x, y) for (x, y) in ring(water) if y < hy}, 'ink2')
    for (x, y) in ring(disc(hx + 2, hy + 3, 17, 5.5)):
        if (x + y) % 3:
            px(im, x, y, 'w5')
    # iskross runt kanten
    for k in range(26):
        a = r() * 2 * math.pi
        x = int(hx + 39 * math.cos(a)); y = int(hy + 15.5 * math.sin(a))
        px(im, x, y, 'w1'); px(im, x + 1, y, 'w2')
    # linan
    fish_head = (int(71 + 32 * math.cos(math.radians(-68))), int(66 + 32 * math.sin(math.radians(-68))))
    for (x, y) in lpts(fish_head[0], fish_head[1], N - 1, 0):
        px(im, x, y, 'n1')
    # fisken på väg upp (röding: mörk rygg, silversida, orange buk, röda fenor med vit kant)
    ang = math.radians(-68)
    ca, sa = math.cos(ang), math.sin(ang)
    cx, cy = 71.0, 66.0
    Lb = 31.0
    BEND = 0.005
    body = {}
    for y in range(N):
        for x in range(N):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            v += BEND * (u ** 2) - 2.0          # lite böjd
            if -Lb <= u <= Lb:
                hh = 10.5 * math.sqrt(max(0.0, 1 - (u / Lb) ** 2))
                if u < -Lb + 6:
                    hh = max(hh, 2.0)
                if abs(v) <= hh:
                    body[(x, y)] = ('b', u, v, hh)
            # stjärtfenan
            if -Lb - 10 <= u < -Lb + 3:
                k = (-Lb + 3 - u)
                spread = 2 + k * 0.62
                if abs(v) <= spread and not (u < -Lb - 5 and abs(v) < 2.5):
                    body.setdefault((x, y), ('t', u, v, spread))
            # ryggfena och bukfena
            if -7 <= u <= 5 and -15 <= v <= -9 and v >= -9 - (6 - abs(u + 1)) * 1.0:
                body.setdefault((x, y), ('f', u, v, 0))
            if -10 <= u <= -2 and 7 <= v <= 12 and v <= 7 + (4 - abs(u + 6)) * 1.3:
                body.setdefault((x, y), ('f', u, v, 0))
    fm = set(body)
    for (x, y) in fm:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (x + dx, y + dy) not in fm:
                    px(im, x + dx, y + dy, 'ink')
    for (x, y), (kind, u, v, hh) in body.items():
        if kind == 'b':
            t = v / max(1.0, hh)
            if t < -0.55:
                c = 'w6'
            elif t < -0.25:
                c = 'w5'
            elif t < 0.15:
                c = 'sv2'
            elif t < 0.45:
                c = 'sv3' if u > 14 else 'r2'
            else:
                c = 'r3' if u <= 14 else 'sv4'
            if -0.42 < t < -0.25 and ((x + y) % 4 == 0):
                c = 'n4'                      # prickar
            if -0.1 < t < 0.05:
                c = 'sv1'                     # fjällglans
            if u > 19 and abs(u - 19.5) < 0.8 and t > -0.6:
                c = 'w6'                      # gällocket
        elif kind == 't':
            c = 'w5' if abs(v) < hh * 0.55 else 'r3'
            if abs(v) > hh - 1.2:
                c = 'n1'
        else:
            c = 'r3' if abs(v) < 11 else 'n1'
        px(im, x, y, c)
    # ögat
    eu, ev = 22.0, -3.5
    vr = ev - (BEND * eu ** 2 - 2.0)
    ex = int(cx + eu * ca - vr * sa)
    ey = int(cy + eu * sa + vr * ca)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            px(im, ex + dx, ey + dy, 'n1')
    for d in ((0, 0), (1, 0), (0, 1), (1, 1)):
        px(im, ex + d[0], ey + d[1], 'ink')
    px(im, ex, ey, 'w4')
    # stänk och glitter
    for (x, y) in ((40, 84), (44, 80), (90, 84), (95, 79), (36, 90), (98, 88), (48, 76), (86, 77)):
        px(im, x, y, 'n1'); px(im, x, y + 1, 'w3')
    for (x, y) in ((96, 52), (30, 60), (104, 70)):
        for d in ((0, -2), (0, -1), (0, 1), (0, 2), (-2, 0), (-1, 0), (1, 0), (2, 0)):
            px(im, x + d[0], y + d[1], 'y2' if abs(sum(d)) == 2 else 'y1')
        px(im, x, y, 'n1')
    return im.convert('RGB')


def splash(lg):
    N = 342
    im = Image.new('RGBA', (N, N), col('n9'))
    r = rnd(21)
    for k in range(120):
        x, y = int(r() * N), int(r() * N)
        px(im, x, y, 'n3' if k % 4 else 'n1')
    aurora_band(im, 0, N, lambda x: 52 + round(12 * math.sin(x * 0.03 + 0.5) + 4 * math.sin(x * 0.11)),
                lambda x: 30 + round(8 * math.sin(x * 0.05 + 1.0)), seed=4)
    # mörkare under så att loggan står tydligt
    im.alpha_composite(lg, ((N - lg.width) // 2, (N - lg.height) // 2 + 6))
    big = im.resize((N * 8, N * 8), Image.NEAREST)
    o = (N * 8 - 2732) // 2
    return big.crop((o, o, o + 2732, o + 2732)).convert('RGB')


def build():
    lg = logo()
    man = {'logo': {'file': save(lg, 'logo/logo.png'), 'w': lg.width, 'h': lg.height, 'frames': 1, 'fps': 1}}
    ic = scene(128)
    i1024 = ic.resize((1024, 1024), Image.NEAREST)
    assert i1024.mode == 'RGB'
    save(i1024, 'logo/icon_1024.png')
    i180 = i1024.resize((180, 180), Image.LANCZOS)
    save(i180, 'logo/icon_180.png')
    sp = splash(lg)
    save(sp, 'logo/splash.png')
    # appikonen och startbilden laddas inte av spelet (bara 'appicon' i manifestet) och står därför inte i sprites
    return lg, ic, man


def previews(lg, ic):
    os.makedirs(PREV, exist_ok=True)
    out = Image.new('RGBA', (LW * 2 + 12, LH + 8), col('n9'))
    out.alpha_composite(lg, (4, 4))
    sky = Image.new('RGBA', (LW + 4, LH + 8), col('w3'))
    out.paste(sky, (LW + 8, 0)); out.alpha_composite(lg, (LW + 10, 4))
    out.resize((out.width * 4, out.height * 4), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'c_logo.png'))
    # appikonen stor + i små storlekar (som på hemskärmen)
    i1024 = Image.open(os.path.join(ASSETS, 'logo', 'icon_1024.png'))
    sheet_ = Image.new('RGB', (512 + 8 + 180 + 8 + 120 + 8 + 60 + 8 + 40 + 8, 520), (40, 44, 52))
    sheet_.paste(i1024.resize((512, 512), Image.LANCZOS), (4, 4))
    x = 524
    for s in (180, 120, 60, 40):
        sheet_.paste(i1024.resize((s, s), Image.LANCZOS), (x, 4)); x += s + 8
    sheet_.save(os.path.join(PREV, 'c_appicon.png'))
    Image.open(os.path.join(ASSETS, 'logo', 'splash.png')).resize((683, 683), Image.LANCZOS).save(os.path.join(PREV, 'c_splash.png'))


if __name__ == '__main__':
    lg, ic, man = build()
    previews(lg, ic)
    print('logo', lg.size)
