# -*- coding: utf-8 -*-
"""A2 – isen och hålen: snöytan, iskanten, borrställen, hål, saxar och hinken."""
from lib import *
from cabin import smart_outline, put


# ---------------------------------------------------------------- isens yta (32×46, kaklas)
def ice_top():
    W, H = 32, 46
    im = new(W, H)
    k = TAU / W
    for y in range(H):
        for x in range(W):
            c = 'n2'
            if y < 3 and bay(x, y) < (3 - y) * 0.22:
                c = 'n3'      # långt bort, lite blåare
            px(im, x, y, c)
    # snödrivor: avlånga kullar, smalare långt bort (ljus ovansida, skuggrad under)
    for (cx, cy, rx, ry) in ((7, 7, 8, 1.2), (23, 15, 10, 1.8), (5, 38, 12, 2.6), (24, 41, 9, 2.0)):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                q = in_ell(x, y, cx, cy, rx, ry)
                if q > 1:
                    continue
                dy = (y + 0.5 - cy) / ry
                c = 'n1' if dy < 0.25 else 'n2'
                pxw(im, x, y, c)
        # skugga i drivans högra ände
        for x in range(int(cx + rx * 0.45), int(cx + rx * 0.85) + 1):
            pxw(im, x, int(cy + ry), 'n3')
    # blanka isfläckar (vinden har blåst bort snön)
    for (cx, cy, rx, ry, big) in ((18, 26, 7, 1.7, True), (12, 4, 3.5, 0.9, False)):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                q = in_ell(x, y, cx, cy, rx, ry)
                if q > 1:
                    continue
                dy = (y + 0.5 - cy) / ry
                c = 'w2'
                if dy > 0.35 and big:
                    c = 'w3'
                pxw(im, x, y, c)
        if big:
            hl(im, cx - 4, cx - 2, cy - 1, 'w1', wrap=True); pxw(im, cx, cy - 1, 'w1')
            hl(im, cx - 6, cx + 5, cy - 2, 'n3', wrap=True)
        else:
            pxw(im, cx - 1, cy - 1, 'w1')
    # skidspår: två parallella fåror tvärs över (mörk överkant, ljus underkant)
    for x in range(W):
        y0 = 31 + int(round(1.0 * math.sin(k * x + 0.7)))
        for off in (0, 3):
            pxw(im, x, y0 + off, 'n3')
            pxw(im, x, y0 + off + 1, 'n1')
    # några fotspår snett över
    for (x, y) in ((4, 21), (9, 23)):
        pxw(im, x, y, 'n3'); pxw(im, x + 1, y, 'n3'); pxw(im, x, y + 1, 'n1')
    # glitter i snön
    for (x, y) in ((9, 11), (29, 23), (15, 44), (3, 29), (26, 35)):
        pxw(im, x, y, 'w1')
    return im


# ---------------------------------------------------------------- iskanten (32×12, kaklas)
def ice_edge():
    W, H = 32, 12
    im = new(W, H)
    k = TAU / W
    bot = [7 + (1 if math.sin(2 * k * x + 0.5) > 0.3 else 0) for x in range(W)]
    for x in range(W):
        for y in range(bot[x] + 1):
            if y == 0:
                c = 'n1'
            elif y == 1:
                c = 'n2' if (x * 5) % 9 else 'n3'
            elif y == 2:
                c = 'w1'
            elif y == bot[x]:
                c = 'w4'           # isens mörkare undersida
            elif y >= bot[x] - 2:
                c = 'w3' if (x + y) % 5 else 'w2'
            else:
                c = 'w2'
            px(im, x, y, c)
    # ljusa lodräta strimmor i isen
    for x in (4, 11, 19, 29):
        for y in range(3, bot[x] - 1):
            px(im, x, y, 'w1' if y < 5 else 'w2')
    # luftbubblor
    for (x, y) in ((7, 4), (16, 5), (22, 3), (26, 5), (13, 3)):
        px(im, x, y, 'w1'); px(im, x + 1, y + 1, 'w3')
    # sprickor
    for (x0, y0, l) in ((9, 3, 4), (24, 3, 4)):
        for j in range(l):
            px(im, x0 + (j + 1) // 2, y0 + j, 'w4')
    # istappar (1–4 px), avsmalnande
    for x, L in ((2, 3), (8, 1), (13, 4), (17, 2), (21, 1), (25, 3), (30, 2)):
        y = bot[x] + 1
        for j in range(L):
            px(im, x, y + j, 'w1' if j == 0 else ('w2' if j < L - 1 else 'w3'))
            if j == 0 and L >= 3:
                px(im, x + 1, y, 'w3')
        px(im, x, bot[x], 'w2'); px(im, x + 1, bot[x], 'w3')
    return im


# ---------------------------------------------------------------- borrställe (26×10)
def hole_mark():
    im = new(26, 10)
    cx, cy = 13, 5
    for y in range(10):
        for x in range(26):
            q = in_ell(x, y, cx, cy, 11, 4.2)
            if q > 1:
                continue
            dy = (y + 0.5 - cy) / 4.2
            if q > 0.62:
                c = 'n3' if dy < 0.1 else 'n1'
                if dy < -0.5 and q > 0.8:
                    c = 'n4'
            else:
                c = 'n2'
                if dy < -0.3 and bay(x, y) < 0.4:
                    c = 'n3'
            px(im, x, y, c)
    # litet streck-kors
    hl(im, 11, 15, 5, 'n5'); vl(im, 13, 4, 6, 'n5')
    px(im, 11, 5, 'n4'); px(im, 15, 5, 'n4')
    return im


# ---------------------------------------------------------------- borrat hål (26×10 × 3)
def hole_frame(f, cx=13, cy=5, size=1.0):
    im = new(26, 14 if cy > 5 else 10)
    rnd = random.Random(31)
    ox, oy, wx, wy = 11.5 * size, 4.3 * size, 7.6 * size, 2.7 * size
    for y in range(im.height):
        for x in range(26):
            q = in_ell(x, y, cx, cy, ox, oy)
            if q > 1:
                continue
            dy = (y + 0.5 - cy) / oy
            dx = (x + 0.5 - cx) / ox
            qw = in_ell(x, y, cx, cy + 0.3, wx, wy)
            if qw <= 1:
                # vattnet: mörkt, djupast i mitten, isens innervägg syns upptill
                dwy = (y + 0.5 - cy - 0.3) / wy
                c = 'w6'
                if qw < 0.45:
                    c = 'w7'
                if dwy < -0.55:
                    c = 'w4' if dwy < -0.8 else 'w5'   # innerväggen av is
                px(im, x, y, c)
                continue
            # isringen: vit/blå, ljus upp till vänster
            if q < 0.72 or (q < 0.86 and rnd.random() < 0.7):
                c = 'w1' if dy < 0.1 else ('w2' if dx < 0.3 else 'w3')
                if q < 0.62 and dy > 0.2:
                    c = 'w2'
            else:
                # iskross runt kanten
                r = rnd.random()
                c = 'n1' if r < 0.4 else ('w2' if r < 0.6 else ('n3' if r < 0.85 else None))
                if c is None:
                    continue
            px(im, x, y, c)
    # glans på vattnet
    if size >= 0.95:
        if f == 0:
            px(im, cx - 3, cy + 1, 'w4'); px(im, cx - 2, cy + 1, 'w5')
        if f == 1:
            # krusning: en ljus ring som vidgas
            grid(im, cx - 3, cy, ['.aaaa.', 'a....a', '.aaaa.'], {'a': 'w5'})
            px(im, cx - 2, cy, 'w4')
        elif f == 2:
            grid(im, cx - 5, cy, ['..aaaaaa..', 'a........a', '..aaaaaa..'], {'a': 'w5'})
            px(im, cx - 4, cy, 'w4'); px(im, cx, cy + 1, 'w6')
    return im


def hole():
    frames = [hole_frame(f) for f in range(3)]
    for f in frames:
        outline(f, 'n4')
    return strip(frames)


def hole_new():
    frames = []
    rnd = random.Random(5)
    for f in range(5):
        im = new(26, 14)
        if f < 4:
            base = new(26, 14)
            m = hole_mark()
            paste(base, m, 0, 4)
            if f >= 1:
                hf = hole_frame(0, 13, 9, size=[0, 0.45, 0.7, 0.92][f])
                paste(base, hf, 0, 0)
            else:
                # borren har just tagit: liten mörk grop
                hl(base, 12, 14, 9, 'w5'); px(base, 13, 9, 'w6'); hl(base, 11, 15, 8, 'w2')
            outline(base, 'n4')
            im.alpha_composite(base)
            # iskross som sprutar upp och faller
            n = [6, 12, 14, 9][f]
            for i in range(n):
                a = rnd.uniform(-1.2, 1.2)
                hgt = [3, 8, 9, 5][f] * rnd.uniform(0.4, 1.0)
                x = 13 + a * [3, 6, 8, 10][f] * rnd.uniform(0.5, 1.0)
                y = 8 - hgt + (2 if f == 3 else 0)
                c = rnd.choice(['n1', 'n1', 'w1', 'w2'])
                px(im, x, y, c)
                if rnd.random() < 0.3:
                    px(im, x + 1, y, 'n3')
        else:
            f0 = hole_frame(0)
            outline(f0, 'n4')
            paste(im, f0, 0, 4)
        frames.append(im)
    return strip(frames)


# ---------------------------------------------------------------- saxen (18×26 × 4)
def tipup_base():
    lay = new(18, 26)
    # tvärslån som ligger över hålet (och den andra slån sedd från änden)
    hl(lay, 2, 15, 23, 'b2'); hl(lay, 2, 15, 24, 'b4')
    grid(lay, 7, 22, ['.bb.', 'b12b', '.bb.'], {'b': 'b4', '1': 'b1', '2': 'b2'})
    # stolpen
    for y in range(9, 22):
        px(lay, 8, y, 'b2'); px(lay, 9, y, 'b4')
    # spolen
    grid(lay, 6, 15, ['.ss.', 'sSLs', 'sLLs', '.ss.'], {'s': 'sv4', 'S': 'sv2', 'L': 'sv3'})
    px(lay, 10, 16, 'sv3'); px(lay, 11, 17, 'sv4')
    return lay


def flag(lay, x0, y0, f, frost=False):
    """Röd flagga på stången, fladdrar åt höger (f = 0..2)."""
    shapes = [
        ['RRRRRR', 'RrRRRr', 'rrrrRr', 'rrrdd.', 'dd....'],
        ['RRRRR.', 'RrRRRR', 'rrrRRr', 'rrrrdd', 'ddd...'],
        ['RRRRRR', 'RrRRRR', 'rrRRrr', 'rrrrd.', 'dd.d..'],
    ]
    grid(lay, x0, y0, shapes[f % 3], {'R': 'r3', 'r': 'r4', 'd': 'r5'})
    px(lay, x0, y0, 'r2'); px(lay, x0 + 1, y0, 'r2')
    if frost:
        for i, row in enumerate(shapes[f % 3]):
            for j, ch in enumerate(row):
                if ch != '.' and (i == 0 or (i + j) % 4 == 0):
                    px(lay, x0 + j, y0 + i, 'n1' if i == 0 else 'w2')
        for (j, l) in ((0, 2), (2, 1), (4, 2)):
            ybot = y0 + len([r for r in shapes[f % 3] if j < len(r) and r[j] != '.'])
            for k in range(l):
                px(lay, x0 + j, ybot + k, 'w1' if k == 0 else 'w2')


def tipup_frame(f, frost=False):
    lay = tipup_base()
    if f == 0:
        # flaggan nere: fjäderstången böjd ned åt höger
        line(lay, 10, 10, 14, 16, 'sv2')
        grid(lay, 13, 16, ['RRr', 'Rrd', 'rd.'], {'R': 'r3', 'r': 'r4', 'd': 'r5'})
        px(lay, 10, 9, 'sv3')
    else:
        # flaggan uppe
        for y in range(1, 10):
            px(lay, 9, y, 'sv2' if not frost else ('n1' if y % 3 else 'w2'))
        px(lay, 9, 0, 'sv3')
        flag(lay, 10, 1, f - 1, frost)
    if frost:
        # rimfrost på slån och spolen
        for x in (2, 5, 12, 15):
            px(lay, x, 22, 'n1')
        px(lay, 7, 15, 'n1'); px(lay, 8, 15, 'w1')
        px(lay, 8, 9, 'n1')
    smart_outline(lay)
    return lay


def tipup():
    return strip([tipup_frame(f) for f in range(4)])


def tipup_frozen():
    return tipup_frame(1, frost=True)


# ---------------------------------------------------------------- hinken (14×14)
def bucket():
    im = new(14, 14)
    # en fisk som sticker upp snett med stjärten
    tail = new(14, 14)
    grid(tail, 3, 0, [
        '.RR...RR',
        '.RRR.RRr',
        '..RRrRr.',
        '...rrr..',
        '...gGg..',
        '...gGg..',
        '...gGg..',
    ], {'R': 'sv2', 'r': 'sv3', 'g': 'g3', 'G': 'g2'})
    put(tail, new(14, 14))
    smart_outline(tail)
    im.alpha_composite(tail)
    b = new(14, 14)
    for y in range(6, 14):
        t = (y - 6) / 7.0
        x0 = 1 + int(t * 1.6); x1 = 12 - int(t * 1.6)
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            c = 'sv2' if u < 0.3 else ('sv3' if u < 0.75 else 'sv4')
            if u < 0.14:
                c = 'sv1'
            if y in (8, 11):
                c = 'sv4' if u < 0.75 else 'sv5'
            px(b, x, y, c)
    # kanten
    hl(b, 1, 12, 6, 'sv1'); hl(b, 2, 11, 7, 'sv5')
    px(b, 5, 7, 'g4'); px(b, 6, 7, 'g5'); px(b, 8, 7, 'sv4')
    put(im, b)
    # handtag
    px(im, 0, 8, 'sv4'); px(im, 13, 8, 'sv4')
    return im


def build(reg):
    reg.add('ice_top', ice_top(), 'ice')
    reg.add('ice_edge', ice_edge(), 'ice')
    reg.add('hole_mark', hole_mark(), 'ice')
    reg.add('hole', hole(), 'ice', frames=3, fps=3, anims={'still': [0, 1, 1], 'ripple': [1, 2, 3]})
    reg.add('hole_new', hole_new(), 'ice', frames=5, fps=10)
    reg.add('tipup', tipup(), 'ice', frames=4, fps=6, anims={'wait': [0, 1, 1], 'bite': [1, 3, 6]})
    reg.add('tipup_frozen', tipup_frozen(), 'ice')
    reg.add('bucket', bucket(), 'ice')


def previews(reg):
    I = reg.images
    sheet = new(32 * 4, 46 + 12 + 30, col('n2'))
    for i in range(4):
        paste(sheet, I['ice_top'], i * 32, 0)
        paste(sheet, I['ice_edge'], i * 32, 46)
    dgrad(sheet, 0, 58, 128, 30, ['w3', 'w4'], None)
    for i in range(4):
        paste(sheet, I['ice_edge'], i * 32, 46)
    # hål och saxar på isen
    foot(sheet, I['hole_mark'], 16, 36)
    foot(sheet, I['hole'], 48, 36, 0, 26)
    foot(sheet, I['hole'], 80, 36, 0, 26)
    foot(sheet, I['tipup'], 80, 31, 2, 18)
    foot(sheet, I['hole'], 112, 36, 0, 26)
    foot(sheet, I['tipup'], 112, 31, 0, 18)
    foot(sheet, I['bucket'], 30, 40)
    save_prev('a_ice', sheet, 5)
    items = frames_of(I['hole'], 26) + frames_of(I['hole_new'], 26) + [I['hole_mark']] + \
        frames_of(I['tipup'], 18) + [I['tipup_frozen'], I['bucket']]
    preview('a_ice_items', items, scale=6, cols=9, bg='#e8f1f7')
    gif('a_tipup', frames_of(I['tipup'], 18)[1:], scale=8, ms=160, bg='#e8f1f7')
    gif('a_hole_new', frames_of(I['hole_new'], 26), scale=8, ms=120, bg='#e8f1f7')
