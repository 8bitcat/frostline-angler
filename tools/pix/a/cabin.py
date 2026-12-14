# -*- coding: utf-8 -*-
"""A1 – morfars stuga i fem steg (dag och natt) och strandkiosken."""
from lib import *
from sky import nightify, night_mul

W, H = 80, 60
GROUND = 59          # nedersta raden = isens nivå (fotpunkten)
CHIMNEY = (56, 9)    # skorstenens topp (röken ritas med fotpunkt här)
SMOKEHOUSE = (16, 26)


# ---------------------------------------------------------------- hjälp
def is_snow(c):
    return c[3] and c[2] >= 150 and c[2] >= c[0] and c[1] >= 120 and abs(c[0] - c[1]) < 60


def smart_outline(lay, wood='inkwarm', snow='ink', green='inkgreen'):
    """1 px kontur; färgen väljs efter grannpixeln (snö/is = ink, gran = inkgreen, annars inkwarm)."""
    src = lay.copy(); a = src.load(); out = lay.load(); w, hh = lay.size
    cw, cs, cg = col(wood), col(snow), col(green)
    for y in range(hh):
        for x in range(w):
            if a[x, y][3]:
                continue
            best = None
            for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < hh and a[xx, yy][3]:
                    c = a[xx, yy]
                    if is_snow(c) or (c[2] > 140 and c[2] > c[0] + 30):
                        best = cs if best is None else best
                    elif c[1] > c[0] + 15 and c[1] > c[2]:
                        best = cg
                    else:
                        best = cw
            if best is not None:
                out[x, y] = best
    return lay


def put(lay, layer_im, oc=True):
    if oc:
        smart_outline(layer_im)
    lay.alpha_composite(layer_im)


def boards(im, x0, x1, y0, y1, base, hi, groove, bw=3, seed=0, worn=None, inside=None):
    """Lodräta brädor: ljus kant till vänster, mörk fog till höger, lite ådring."""
    rnd = random.Random(seed)
    worn = worn or {}
    for x in range(x0, x1 + 1):
        bi = (x - x0) // bw; bx = (x - x0) % bw
        for y in range(y0, y1 + 1):
            if inside and not inside(x, y):
                continue
            c = base
            if bx == 0:
                c = hi
            elif bx == bw - 1:
                c = groove
            elif ((x * 7 + y * 13 + bi * 5) % 29 == 0):
                c = groove
            if bi in worn and bx != bw - 1:
                c = mix(c, worn[bi], 0.45 if bx else 0.3)
            px(im, x, y, c)


def snow_cap(im, pts, shade_right=True):
    """Fyll en lista med (x, y) som snö: ljus överst/vänster."""
    S = set(pts)
    for (x, y) in pts:
        up = (x, y - 1) not in S
        c = 'n1' if up else 'n2'
        if not up and (x + 1, y) not in S and shade_right:
            c = 'n3'
        if not up and (x, y + 1) not in S:
            c = 'n3' if (x + y) % 2 else 'n2'
        px(im, x, y, c)


# ---------------------------------------------------------------- stugan
def gable_inside(x, y):
    """Gavelns form (framsidan): väggar x 26..47, y 33..57, triangel från y 22."""
    if 33 <= y <= 57:
        return 26 <= x <= 47
    if 22 <= y < 33:
        k = y - 22
        return 36 - k <= x <= 37 + k
    return False


def roof_quad():
    return [(37, 20), (54, 20), (66, 32), (48, 32)]


def cabin_body(stage):
    lay = new(W, H)
    worn = {1: 'b2', 4: 'r5', 6: 'b3'} if stage == 0 else {}
    # gavel (framsida, i ljuset)
    boards(lay, 26, 47, 22, 57, 'r3', 'r2', 'r4', seed=1, worn=worn, inside=gable_inside)
    # sidovägg (i skugga)
    boards(lay, 48, 63, 33, 57, 'r4', 'r3', 'r5', seed=2, worn=({2: 'b4'} if stage == 0 else {}))
    for x in range(48, 64):          # skugga under takfoten
        px(lay, x, 33, 'r6'); px(lay, x, 34, 'r5' if x % 3 else 'r6')
    for x in range(27, 47):          # gavelns takfotsskugga
        if gable_inside(x, 33):
            px(lay, x, 33, 'r4')
    # grund (stenfot) längst ned
    for x in range(26, 64):
        c = 'sv4' if x < 48 else 'sv5'
        px(lay, x, 57, c)
        if x % 4 == 0:
            px(lay, x, 57, 'sv3' if x < 48 else 'sv4')
    # vita knutar
    for y in range(33, 57):
        px(lay, 26, y, 'n1'); px(lay, 27, y, 'n2')
        px(lay, 46, y, 'n1'); px(lay, 47, y, 'n3')
        px(lay, 62, y, 'n3'); px(lay, 63, y, 'n4')
    # vindskivor (vita) längs gavelns takfall
    for y in range(21, 35):
        k = y - 22
        xl = 36 - k; xr = 37 + k
        px(lay, xl - 1, y, 'n2'); px(lay, xl, y, 'n3')
        px(lay, xr, y, 'n2'); px(lay, xr + 1, y, 'n3')
    # gavelventil
    grid(lay, 35, 26, ['.dd.', 'dDDd', '.dd.'], {'d': 'r6', 'D': 'ink'})
    # tak (snötäckt takfall över sidoväggen)
    roof = new(W, H)
    poly(roof, roof_quad(), 'n2')
    rp = set()
    for y in range(H):
        for x in range(W):
            if roof.getpixel((x, y))[3]:
                rp.add((x, y))
    for (x, y) in rp:
        u = (x - 48 - (y - 32) * 0) / 18.0
        t = (y - 20) / 12.0
        if (x, y - 1) not in rp:
            c = 'n1'
        elif t > 0.75 and bay(x, y) < (t - 0.75) * 3:
            c = 'n3'
        elif x > 60 and bay(x, y) < 0.35:
            c = 'n3'
        elif t < 0.4 and bay(x, y) < 0.5:
            c = 'n1'
        else:
            c = 'n2'
        px(lay, x, y, c)
    # takfotens kant (mörk takkant + vit vindskiva) under snön
    for x in range(47, 67):
        px(lay, x, 33, 'b6' if x > 48 else 'n3')
    # snön som hänger över takfoten
    for x in range(48, 66):
        if (x * 5) % 7 < 3:
            px(lay, x, 33, 'n2')
    # snö på gavelns vänstra takfall (ovanpå vindskivan)
    cap = []
    for y in range(18, 35):
        k = y - 22
        xl = 36 - k
        for d in (2, 3):
            cap.append((xl - d, y))
        if y <= 22:
            for x in range(xl - 1, 38):
                cap.append((x, y - 1))
    cap.append((23, 34)); cap.append((22, 35)); cap.append((23, 35))
    snow_cap(lay, cap)
    # nockens snövulst
    for x in range(36, 55):
        px(lay, x, 19, 'n1')
        if 38 <= x <= 52:
            px(lay, x, 18, 'n1' if x % 5 else 'n2')
    # istappar under takfoten
    for x, l in ((50, 2), (53, 1), (57, 3), (61, 1), (64, 2), (25, 1)):
        for j in range(l):
            px(lay, x, 34 + j, 'w2' if j == 0 else 'w1')
    # sidoväggen: dörr
    door_c = ('b4', 'b5', 'b3') if stage == 0 else ('b3', 'b4', 'b2')
    for y in range(41, 57):
        for x in range(53, 60):
            if x in (53, 59) or y == 41:
                px(lay, x, y, 'n3' if stage else 'n4')
            else:
                bx = (x - 54) % 2
                px(lay, x, y, door_c[2] if bx == 0 else door_c[0])
                if y in (45, 52):
                    px(lay, x, y, door_c[1])
    px(lay, 57, 49, 'y4'); px(lay, 57, 48, 'y3')
    if stage == 0:
        # snedslå på dörren och en planka som saknas
        for i in range(6):
            px(lay, 55 + i // 2, 51 - i, 'b5')
        for y in range(44, 53):
            px(lay, 50, y, 'ink2'); px(lay, 51, y, 'inkwarm' if y % 3 else 'ink2')
        px(lay, 50, 43, 'r6'); px(lay, 51, 53, 'r6')
        # spikhål / fläckar
        for (x, y) in ((30, 50), (41, 36), (44, 52), (60, 38)):
            px(lay, x, y, 'r5')
    return lay


def chimney(stage):
    lay = new(W, H)
    x0, x1, y0, y1 = 54, 57, 11, 25
    for y in range(y0, y1 + 1):
        row = (y - y0) // 2
        for x in range(x0, x1 + 1):
            c = 'r4' if x > x0 else 'r3'
            if (y - y0) % 2 == 1:
                c = 'r6' if x > x0 else 'r5'
            elif (x - x0 + row * 2) % 4 == 3:
                c = 'r6'
            if x == x1:
                c = mix(c, 'r6', 0.5)
            px(lay, x, y, c)
    for x in range(x0 - 1, x1 + 2):
        px(lay, x, y0 - 1, 'sv3' if x < x1 + 1 else 'sv4')
    # snö på huven
    for x in range(x0 - 1, x1 + 2):
        px(lay, x, y0 - 2, 'n1')
    px(lay, x0, y0 - 3, 'n1'); px(lay, x0 + 1, y0 - 3, 'n1'); px(lay, x0 + 2, y0 - 3, 'n2')
    if stage == 0:
        px(lay, x1, y0, CLEAR); px(lay, x1, y0 + 1, CLEAR)  # en tegelsten saknas
    # snöhög runt foten
    for x in range(x0 - 2, x1 + 3):
        px(lay, x, 24, 'n1'); px(lay, x, 25, 'n2')
    px(lay, x0 - 1, 23, 'n1'); px(lay, x0, 23, 'n1')
    return lay


def window_small(lay, stage, night):
    x0, y0, w, hh = 32, 37, 10, 9
    for y in range(y0, y0 + hh):
        for x in range(x0, x0 + w):
            if x in (x0, x0 + w - 1) or y in (y0, y0 + hh - 1):
                px(lay, x, y, 'n1' if (x == x0 or y == y0) else 'n3')
                continue
            if stage == 0:
                c = 'n7'
                if x == x0 + 1 + (y - y0 - 1) // 2 + 1:
                    c = 'n6'   # svag reflex
                if (x - x0) + (y - y0) < 4:
                    c = 'n3' if (x - x0) + (y - y0) < 3 else 'n4'   # rimfrost i hörnet
                if (x0 + w - 1 - x) + (y - y0) < 3:
                    c = 'n4'
                if night:
                    c = night_mul(c)
            else:
                lx = (x - x0) / w; ly = (y - y0) / hh
                if night:
                    c = 'y1' if lx + ly < 0.8 else 'y2'
                else:
                    c = 'y3' if lx + ly < 0.7 else 'y4'
                    if (x + y) % 3 == 0:
                        c = 'b4'
            px(lay, x, y, c)
    if stage >= 1:
        vl(lay, x0 + w // 2, y0 + 1, y0 + hh - 2, 'n2' if not night else 'y4')
        hl(lay, x0 + 1, x0 + w - 2, y0 + hh // 2, 'n2' if not night else 'y4')
    if stage == 0:
        # igensnöat: snödriva upp över halva fönstret
        for x in range(x0 - 1, x0 + w + 1):
            top = y0 + 5 + (0 if x in (x0 + 2, x0 + 3, x0 + 4) else 1) + (1 if x >= x0 + 8 else 0)
            for y in range(top, y0 + hh + 1):
                c = 'n1' if y == top else 'n2'
                px(lay, x, y, night_mul(c) if night else c)
    # snö på fönsterblecket
    hl(lay, x0 - 1, x0 + w, y0 + hh, 'n1' if not night else night_mul('n1'))


def window_big(lay, night):
    x0, y0, w, hh = 29, 36, 16, 13
    for y in range(y0, y0 + hh):
        for x in range(x0, x0 + w):
            if x in (x0, x0 + w - 1) or y in (y0, y0 + hh - 1) or x in (x0 + 7, x0 + 8) or y == y0 + 6:
                fr = 'n1' if (x == x0 or y == y0) else 'n2'
                if x == x0 + 8 or y == y0 + hh - 1:
                    fr = 'n3'
                if night:
                    fr = mix(night_mul(fr), 'y3', 0.35)
                px(lay, x, y, fr)
                continue
            # ruta: varmt ljus, ljusare upp till vänster, gardin i övre hörnen
            px_ = (x - x0 - 1) % 8; py = (y - y0 - 1) % 6
            if night:
                c = 'y1' if px_ + py < 5 else ('y2' if px_ + py < 9 else 'y3')
            else:
                c = 'y2' if px_ + py < 5 else ('y3' if px_ + py < 9 else 'y4')
                if px_ + py == 2:
                    c = 'y1'
            # vita spetsgardiner i de yttre övre hörnen
            ix = x - x0 - 1
            if y < y0 + 6 and ((ix == 0 and py < 4) or (ix == 1 and py < 2) or (ix == 13 and py < 4) or (ix == 12 and py < 2)):
                c = 'n1' if not night else 'y1'
                if py == 3 or (ix in (1, 12) and py == 1):
                    c = 'n3' if not night else 'y2'
            px(lay, x, y, c)
    # siluett av ett litet bord med en kaffepanna i nedre rutorna
    if True:
        hl(lay, x0 + 2, x0 + 5, y0 + 11, 'b5' if not night else 'b4')
        grid(lay, x0 + 10, y0 + 9, ['.k.', 'kkk', 'kkk'], {'k': 'b5' if not night else 'b4'})
    # snö på blecket
    hl(lay, x0 - 1, x0 + w, y0 + hh, 'n1' if not night else mix(night_mul('n1'), 'y2', 0.4))
    px(lay, x0 - 1, y0 + hh - 1, 'n1' if not night else night_mul('n1'))


def lantern(lay, night, x=61, y=38):
    # konsol + lykta
    hl(lay, x - 1, x + 2, y, 'b6')
    px(lay, x + 1, y + 1, 'b6')
    grid(lay, x, y + 2, ['.kk.', 'kggk', 'kGgk', 'kggk', '.kk.'],
         {'k': 'b6', 'g': 'y1' if night else 'y2', 'G': 'n1' if night else 'y1'})
    if not night:
        px(lay, x + 2, y + 4, 'y3')


def glow(lay, cx, cy, r, amount=0.4, c='y3', below_only=False, ry=None):
    """Varmt ljus på de pixlar som redan finns (väggar, snö) runt en ljuskälla, i tydliga steg."""
    p = lay.load()
    ry = ry or r
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            if not (0 <= x < lay.width and 0 <= y < lay.height):
                continue
            if below_only and y < cy:
                continue
            d = math.hypot((x + 0.5 - cx) / r, (y + 0.5 - cy) / ry)
            if d > 1 or not p[x, y][3]:
                continue
            q = p[x, y]
            if q[:3] in (col('ink')[:3], col('inkwarm')[:3], col('ink2')[:3]):
                continue
            lv = min(3, int((1 - d) * 4))      # 0..3 steg
            if lv == 0:
                continue
            p[x, y] = mix(q, c, amount * lv / 3.0)


def ground_drift(stage):
    lay = new(W, H)
    spans = [(21, 68)]
    if stage >= 3:
        spans.append((0, 22))
    if stage >= 4:
        spans.append((60, 79))
    for (a, b) in spans:
        for x in range(a, b + 1):
            e = min(x - a, b - x)
            hh = min(4.0, 1 + e * 0.5) + 0.8 * math.sin(x * 0.7) + 0.6 * math.sin(x * 1.9 + 1)
            if 24 <= x <= 28 or 46 <= x <= 49 or 61 <= x <= 64:
                hh += 1.2   # snön har drivit upp mot knutarna
            top = int(round(GROUND - hh))
            for y in range(top, GROUND + 1):
                c = 'n1' if y == top else ('n2' if y < GROUND - 1 or bay(x, y) < 0.5 else 'n3')
                if y == top + 1 and bay(x, y) < 0.3:
                    c = 'n1'
                px(lay, x, y, c)
    return lay


def smokehouse():
    lay = new(W, H)

    def inside(x, y):
        if 43 <= y <= 57:
            return 4 <= x <= 19
        if 35 <= y < 43:
            k = y - 35
            return 11 - k <= x <= 12 + k
        return False
    boards(lay, 4, 19, 35, 57, 'sv3', 'sv2', 'sv4', seed=5, inside=inside)
    for x in range(15, 20):
        for y in range(36, 58):
            if inside(x, y) and bay(x, y) < 0.4:
                px(lay, x, y, 'sv4')
    # dörr
    for y in range(47, 58):
        for x in range(7, 12):
            c = 'b5' if x in (7, 11) or y == 47 else ('b4' if x % 2 else 'b5')
            px(lay, x, y, c)
    px(lay, 10, 52, 'sv2')
    # torkställning med fisk på väggen
    hl(lay, 13, 18, 45, 'b5')
    for fx in (13, 15, 17):
        grid(lay, fx, 46, ['y', 'b', 'b', 'k'], {'y': 'y4', 'b': 'b3', 'k': 'b5'})
    # tak: vindskivor och snö
    cap = []
    for y in range(32, 45):
        k = y - 35
        xl = 11 - k; xr = 12 + k
        if y >= 35:
            px(lay, xl, y, 'sv5'); px(lay, xr, y, 'sv5')
            px(lay, xl - 1, y, 'sv5'); px(lay, xr + 1, y, 'sv5')
        for d in (2, 3):
            if y >= 33:
                cap.append((xl - d, y)); cap.append((xr + d, y))
    for x in range(9, 15):
        cap.append((x, 33)); cap.append((x, 34))
    for x in range(10, 14):
        cap.append((x, 32))
    snow_cap(lay, [(x, y) for (x, y) in cap if y <= 44])
    # plåtskorsten
    pipe = new(W, H)
    for y in range(28, 38):
        px(pipe, 15, y, 'sv2'); px(pipe, 16, y, 'sv4')
    grid(pipe, 13, 26, ['.nnnn.', 'ssssss', '.k..k.'], {'n': 'n1', 's': 'sv3', 'k': 'sv5'})
    px(pipe, 13, 27, 'sv2'); px(pipe, 18, 27, 'sv4')
    put(lay, pipe)
    return lay


def woodpile():
    lay = new(W, H)
    logs = [(18, 53), (22, 53), (26, 53), (20, 49), (24, 49)]
    for (x0, y0) in logs:
        grid(lay, x0, y0, ['.bb.', 'b12b', 'b23b', '.bb.'], {'b': 'b4', '1': 'b1', '2': 'b2', '3': 'b3'})
    for y in range(57, 58):
        hl(lay, 18, 29, y, 'b5')
    for (x0, y0) in ((20, 48), (24, 48)):
        hl(lay, x0, x0 + 3, y0, 'n1')
    hl(lay, 21, 26, 47, 'n1')
    return lay


def boat():
    lay = new(W, H)
    # liten roddbåt uppdragen upp-och-ned, snö på kölen
    for x in range(1, 18):
        t = (x - 1) / 16.0
        top = int(round(56 - 3.5 * math.sin(math.pi * min(1.0, 0.1 + t * 0.9))))
        for y in range(top, 59):
            c = 'b3' if y < 57 else 'b4'
            if (y - top) == 1 and bay(x, 0) < 0.6:
                c = 'b2'
            if y == 58:
                c = 'b5'
            if y == 56:
                c = 'b4'
            px(lay, x, y, c)
        for y in range(top - 2, top + 1):
            if y <= top - 1 or bay(x, y) < 0.5:
                px(lay, x, y, 'n1' if y == top - 2 else 'n2')
    grid(lay, 0, 54, ['b.', 'bb', 'bb', 'bb', 'b.'], {'b': 'b3'})
    return lay


def jetty():
    lay = new(W, H)
    for x in range(65, 80):
        px(lay, x, 52, 'b2' if x % 4 else 'b3')
        px(lay, x, 53, 'b3')
        px(lay, x, 54, 'b4')
        if (x * 3) % 7 < 3:
            px(lay, x, 51, 'n1')
    for px_ in (67, 73, 79):
        for y in range(55, 60):
            px(lay, px_, y, 'b4'); px(lay, px_ - 1, y, 'b3' if px_ < 79 else 'b4')
    return lay


def flagpole():
    lay = new(W, H)
    for y in range(13, 52):
        px(lay, 76, y, 'n2'); px(lay, 77, y, 'n4')
    px(lay, 76, 12, 'y2'); px(lay, 77, 12, 'y3'); px(lay, 76, 11, 'y1'); px(lay, 77, 11, 'y3')
    # vimpel som fladdrar åt vänster
    for i, x in enumerate(range(75, 63, -1)):
        w = 4 - i * 3.2 / 12
        wave = int(round(0.8 * math.sin(i * 0.8)))
        for j in range(int(round(w))):
            c = 'r3' if j == 0 else ('r4' if j < w - 1 else 'r5')
            px(lay, x, 14 + wave + j, c)
    return lay


def cabin(stage, night=False):
    im = new(W, H)
    if stage >= 3:
        put(im, smokehouse())
    if stage >= 4:
        put(im, boat())
    body = cabin_body(stage)
    if stage <= 1:
        window_small(body, stage, False)
    else:
        window_big(body, False)
    put(im, body)
    put(im, chimney(stage))
    if stage >= 4:
        put(im, jetty())
        put(im, flagpole())
    put(im, ground_drift(stage))
    if stage >= 4:
        put(im, woodpile())
    if stage >= 2:
        lantern(im, False)
    if night:
        im = nightify(im, 'n5')
        # fönster och lykta lyser och kastar gult ljus på väggen och snön
        if stage == 0:
            window_small(im, 0, True)
        elif stage == 1:
            window_small(im, 1, True)
            glow(im, 37, 41, 9, 0.3)
            glow(im, 37, 58, 11, 0.4, ry=5)
        else:
            window_big(im, True)
            glow(im, 37, 42, 13, 0.4)
            glow(im, 37, 58, 17, 0.6, ry=6)
            lantern(im, True)
            glow(im, 62.5, 42, 7, 0.45)
            glow(im, 62.5, 58, 8, 0.45, ry=4)
    return im


# ---------------------------------------------------------------- kiosken (52×48)
KW, KH = 52, 48


def kiosk(night=False):
    im = new(KW, KH)
    G = KH - 1
    # kroppen
    body = new(KW, KH)
    boards(body, 9, 42, 22, G - 1, 'b3', 'b2', 'b4', seed=9)
    for x in range(9, 43):           # skugga under markisen
        px(body, x, 27, 'b5')
    for y in range(22, G):           # högra sidan mörkare
        for x in range(39, 43):
            if bay(x, y) < 0.5:
                px(body, x, y, 'b4')
    # luckan (mörk insida med hylla och rökt fisk)
    for y in range(28, 37):
        for x in range(13, 39):
            px(body, x, y, 'b6' if (x + y) % 5 else 'inkwarm')
    hl(body, 13, 38, 32, 'b4')        # hylla
    for fx in range(14, 38, 4):
        grid(body, fx, 28, ['.b.', 'yyy', 'yyy', 'byb'], {'y': 'y4', 'b': 'b4'})
        px(body, fx + 1, 29, 'y3')
    for fx in range(15, 37, 5):       # burkar på nedre hyllan
        grid(body, fx, 34, ['ss', 'sS', 'ss'], {'s': 'sv3', 'S': 'sv2'})
    # disken
    hl(body, 11, 40, 37, 'b1'); hl(body, 11, 40, 38, 'b2'); hl(body, 11, 40, 39, 'b4')
    # en liten våg på disken
    grid(body, 32, 34, ['.ss.', 'ssss', '.k..'], {'s': 'sv2', 'k': 'sv4'})
    # tak
    for x in range(7, 45):
        px(body, x, 20, 'b4'); px(body, x, 21, 'b5')
    snow = []
    for x in range(6, 46):
        top = 18 if 8 <= x <= 43 else 19
        if (x * 3) % 7 == 0:
            top -= 1
        for y in range(top, 20):
            snow.append((x, y))
    snow_cap(body, snow)
    # skylt: målad träfisk på en stolpe på taket
    sign = new(KW, KH)
    for y in range(11, 18):
        px(sign, 26, y, 'b4'); px(sign, 27, y, 'b5')
    fish = new(KW, KH)
    cx, cy, rx, ry = 28.5, 7.0, 8.5, 3.6
    for y in range(2, 13):
        for x in range(18, 40):
            if in_ell(x, y, cx, cy, rx, ry) <= 1:
                t = (y + 0.5 - (cy - ry)) / (2 * ry)
                c = 'b1' if t < 0.3 else ('b2' if t < 0.7 else 'b3')
                if t >= 0.3 and t < 0.7 and (x + y) % 9 == 0:
                    c = 'b3'
                px(fish, x, y, c)
    grid(fish, 15, 3, ['kk...', 'bbk..', '.bbbb', '..bbb', '.bbbb', 'bbk..', 'kk...'],
         {'b': 'b2', 'k': 'b3'})            # kluven stjärt
    grid(fish, 25, 1, ['.bbb.', 'bbbbb'], {'b': 'b3'})   # ryggfena
    px(fish, 34, 6, 'ink'); px(fish, 35, 5, 'n1')        # öga
    vl(fish, 32, 5, 9, 'b4')                              # gällock
    hl(fish, 36, 37, 8, 'b4')                             # mun
    for x in range(21, 31, 3):
        px(fish, x, 6, 'b3'); px(fish, x + 1, 7, 'b3')    # fjäll
    put(sign, fish)
    hl(sign, 22, 31, 1, 'n1'); hl(sign, 24, 29, 0, 'n1')  # snö på fisken
    put(body, sign)
    put(im, body)
    # randig markis (röd/vit) med vågig kant
    aw = new(KW, KH)
    for y in range(21, 27):
        sl = (y - 21)
        for x in range(7 - sl // 3, 45 + sl // 3):
            stripe = ((x - 7) // 3) % 2
            c = ('r3' if stripe else 'n1') if y < 25 else ('r4' if stripe else 'n3')
            if y == 21:
                c = 'r2' if stripe else 'n1'
            px(aw, x, y, c)
    for x in range(5, 47):
        if ((x - 7) // 3) % 2 == 0 and (x - 7) % 3 == 1:
            px(aw, x, 27, 'n3')
        elif ((x - 7) // 3) % 2 == 1 and (x - 7) % 3 == 1:
            px(aw, x, 27, 'r4')
    put(im, aw)
    # hink med is till höger
    bk = new(KW, KH)
    grid(bk, 42, 35, [
        '..kkkk...',
        '.k....k..',
        'k.WwWw.k.',
        'wWwwWWww.',
        'sssssssss',
        '.SssssMs.',
        '.Sssss5s.',
        '.SssssMs.',
        '..SsssM..',
        '..ssss5..',
        '...sss...',
    ], {'w': 'w2', 'W': 'w1', 's': 'sv3', 'S': 'sv2', 'M': 'sv4', '5': 'sv5', 'k': 'sv5'})
    put(im, bk)
    # ställning med rökt fisk till vänster
    sh = new(KW, KH)
    RY = 30
    for y in range(RY, G):
        px(sh, 4, y, 'b3'); px(sh, 5, y, 'b4')
    hl(sh, 0, 9, RY, 'b3'); hl(sh, 0, 9, RY + 1, 'b4')
    for fx, l in ((1, 7), (3, 6), (7, 7), (9, 5)):
        for j in range(l):
            c = 'b5' if j == 0 else ('y4' if j < l - 2 else ('y5' if j == l - 2 else 'b4'))
            if j == 2:
                c = 'y3'
            px(sh, fx, RY + 2 + j, c)
        px(sh, fx - 1 if fx > 1 else fx + 1, RY + 2 + l - 1, 'b4')
    hl(sh, 0, 9, RY - 1, 'n1')
    put(im, sh)
    # snödriva vid foten
    dr = new(KW, KH)
    for x in range(0, KW):
        e = min(x, KW - 1 - x)
        hh = min(3.0, 0.5 + e * 0.4) + 0.6 * math.sin(x * 0.8)
        top = int(round(G - hh))
        for y in range(top, G + 1):
            px(dr, x, y, 'n1' if y == top else ('n2' if y < G or x % 2 else 'n3'))
    put(im, dr)
    # lykta under markisens vänstra hörn
    def lant(lay, lit):
        grid(lay, 9, 28, ['.k.', 'kgk', 'kGk', '.k.'], {'k': 'b6', 'g': 'y1' if lit else 'y2', 'G': 'n1' if lit else 'y1'})
    if not night:
        lant(im, False)
        return im
    im = nightify(im, 'n5')
    # natt: upplyst lucka och lysande lykta
    for y in range(28, 37):
        for x in range(13, 39):
            q = im.getpixel((x, y))
            d = abs(x - 26) / 13.0
            im.putpixel((x, y), mix(q, 'y2' if d < 0.6 else 'y3', 0.75 - d * 0.25))
    for fx in range(14, 38, 4):
        grid(im, fx, 28, ['.b.', 'yyy', 'yyy', 'byb'], {'y': 'y3', 'b': 'b4'})
    lant(im, True)
    glow(im, 26, 38, 18, 0.4, ry=12)
    glow(im, 10.5, 30, 8, 0.5)
    glow(im, 26, G, 22, 0.6, ry=5)
    return im


def build(reg):
    for s in range(5):
        reg.add('cabin_%d' % s, cabin(s), 'bg')
    for s in range(5):
        reg.add('cabin_n%d' % s, cabin(s, True), 'bg')
    reg.add('kiosk', kiosk(), 'bg')
    reg.add('kiosk_n', kiosk(True), 'bg')
    return {'points': {'chimney': list(CHIMNEY), 'smokehouse': list(SMOKEHOUSE)}}


def previews(reg):
    I = reg.images
    day = [I['cabin_%d' % s] for s in range(5)] + [I['kiosk']]
    nt = [I['cabin_n%d' % s] for s in range(5)] + [I['kiosk_n']]
    preview('a_cabins_day', day, scale=4, cols=3, bg='#c3d6e6')
    preview('a_cabins_night', nt, scale=4, cols=3, bg='#1f3159')
