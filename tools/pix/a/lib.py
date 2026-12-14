# -*- coding: utf-8 -*-
"""Egna hjälpfunktioner för miljögrafiken (grafiker A, Frostline Angler)."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *  # noqa
from PIL import Image, ImageDraw

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
TAU = math.pi * 2


def px(im, x, y, c):
    """Som common.px men tål flyttal."""
    x = int(math.floor(x)); y = int(math.floor(y))
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col(c))


def pxw(im, x, y, c):
    """Pixel som lindas runt i sidled (för kaklade bilder)."""
    x = int(math.floor(x)) % im.width; y = int(math.floor(y))
    if 0 <= y < im.height:
        im.putpixel((x, y), col(c))


def bay(x, y):
    return (BAYER[int(y) & 3][int(x) & 3] + 0.5) / 16.0


def mix(a, b, t, alpha=255):
    a = col(a); b = col(b)
    t = max(0.0, min(1.0, t))
    return (int(round(a[0] + (b[0] - a[0]) * t)), int(round(a[1] + (b[1] - a[1]) * t)),
            int(round(a[2] + (b[2] - a[2]) * t)), alpha)


def A(c, a):
    c = col(c)
    return (c[0], c[1], c[2], int(a))


def get(im, x, y):
    if 0 <= x < im.width and 0 <= y < im.height:
        return im.getpixel((int(x), int(y)))
    return CLEAR


def getw(im, x, y):
    if 0 <= y < im.height:
        return im.getpixel((int(x) % im.width, int(y)))
    return CLEAR


def hl(im, x0, x1, y, c, wrap=False):
    if x1 < x0:
        x0, x1 = x1, x0
    f = pxw if wrap else px
    for x in range(int(x0), int(x1) + 1):
        f(im, x, int(y), c)


def vl(im, x, y0, y1, c, wrap=False):
    if y1 < y0:
        y0, y1 = y1, y0
    f = pxw if wrap else px
    for y in range(int(y0), int(y1) + 1):
        f(im, int(x), y, c)


def line(im, x0, y0, x1, y1, c, wrap=False):
    f = pxw if wrap else px
    x0 = int(round(x0)); y0 = int(round(y0)); x1 = int(round(x1)); y1 = int(round(y1))
    dx = abs(x1 - x0); dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        f(im, x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def ell(im, cx, cy, rx, ry, c, wrap=False):
    f = pxw if wrap else px
    if rx <= 0 or ry <= 0:
        return
    for y in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
        for x in range(int(math.floor(cx - rx)), int(math.ceil(cx + rx)) + 1):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                f(im, x, y, c)


def in_ell(x, y, cx, cy, rx, ry):
    return ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2


def poly(im, pts, c, wrap=False):
    d = ImageDraw.Draw(im)
    offs = (-im.width, 0, im.width) if wrap else (0,)
    for o in offs:
        d.polygon([(int(round(x + o)), int(round(y))) for x, y in pts], fill=col(c))


def layer(im):
    return new(im.width, im.height)


def outline_wrap(im, c='ink', diagonal=False):
    """Som common.outline men lindar runt i sidled (söm-fri kontur på kaklade bilder)."""
    c = col(c)
    src = im.copy(); w, hh = im.size; a = src.load(); out = im.load()
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if diagonal else [])
    for y in range(hh):
        for x in range(w):
            if a[x, y][3] != 0:
                continue
            for dx, dy in nb:
                xx, yy = (x + dx) % w, y + dy
                if 0 <= yy < hh and a[xx, yy][3] != 0:
                    out[x, y] = c
                    break
    return im


def commit(im, lay, oc='ink', diagonal=False, wrap=False):
    if oc:
        (outline_wrap if wrap else outline)(lay, oc, diagonal)
    im.alpha_composite(lay)
    return im


def paste(dst, src, x, y):
    x = int(x); y = int(y)
    sx0 = max(0, -x); sy0 = max(0, -y)
    sx1 = min(src.width, dst.width - x); sy1 = min(src.height, dst.height - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    dst.alpha_composite(src.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))


def foot(dst, src, x, y, frame=0, fw=None):
    if fw:
        src = src.crop((frame * fw, 0, frame * fw + fw, src.height))
    paste(dst, src, x - src.width // 2, y - src.height)


def tile_x(dst, src, y, x0=0):
    x = x0 - src.width * 4
    while x < dst.width:
        paste(dst, src, x, y)
        x += src.width


def dgrad(im, x0, y0, w, hh, ramp, stops=None, sharp=0.0):
    """Lodrät gradient med ordnad dithering mellan tonerna i ramp (sharp 0..0.45 = smalare ditherzoner)."""
    n = len(ramp)
    cols = [col(c) for c in ramp]
    for j in range(hh):
        f = j / max(1, hh - 1)
        if stops:
            t = 0
            for k in range(n - 1):
                if f >= stops[k + 1]:
                    t = k + 1
                elif f >= stops[k]:
                    t = k + (f - stops[k]) / (stops[k + 1] - stops[k])
        else:
            t = f * (n - 1)
        for i in range(w):
            k = int(t); fr = t - k
            if sharp:
                fr = max(0.0, min(1.0, (fr - sharp) / (1 - 2 * sharp)))
            if k >= n - 1:
                c = cols[n - 1]
            else:
                c = cols[k + 1] if fr > bay(x0 + i, y0 + j) else cols[k]
            px(im, x0 + i, y0 + j, c)


def alpha_clean(im, keep_semi=False):
    p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]
            if keep_semi:
                if a < 8:
                    p[x, y] = (0, 0, 0, 0)
            else:
                p[x, y] = (r, g, b, 255) if a >= 128 else (0, 0, 0, 0)
    return im


def gif(name, frames, scale=5, ms=150, bg='#5b7f99'):
    os.makedirs(PREV, exist_ok=True)
    out = []
    for f in frames:
        b = Image.new('RGBA', f.size, h(bg) if isinstance(bg, str) else bg); b.alpha_composite(f)
        out.append(b.resize((f.width * scale, f.height * scale), Image.NEAREST).convert('RGB').convert('P', palette=Image.ADAPTIVE))
    out[0].save(os.path.join(PREV, name + '.gif'), save_all=True, append_images=out[1:], duration=ms, loop=0, disposal=2)


def frames_of(im, fw):
    return [im.crop((i * fw, 0, i * fw + fw, im.height)) for i in range(im.width // fw)]


def big(im, scale=4, bg=None):
    if bg:
        b = Image.new('RGBA', im.size, h(bg) if isinstance(bg, str) else bg); b.alpha_composite(im); im = b
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def save_prev(name, im, scale=3, bg=None):
    os.makedirs(PREV, exist_ok=True)
    p = os.path.join(PREV, name + '.png')
    big(im, scale, bg).convert('RGB').save(p)
    return p


def tiled(im, n=3, bg=None):
    """Bilden upprepad n gånger i sidled (för att granska sömmar)."""
    out = new(im.width * n, im.height, h(bg) if bg else CLEAR)
    for i in range(n):
        out.alpha_composite(im, (i * im.width, 0))
    return out


class Reg:
    """Samlar sprites till manifestet."""
    def __init__(self):
        self.sprites = {}
        self.images = {}

    def add(self, name, im, folder, frames=1, fps=None, anims=None, semi=False):
        alpha_clean(im, keep_semi=semi)
        fw = im.width // frames
        rel = save(im, '%s/%s.png' % (folder, name))
        e = {'file': rel, 'w': fw, 'h': im.height, 'frames': frames, 'fps': fps or 1}
        if anims:
            e['anims'] = anims
        self.sprites[name] = e
        self.images[name] = im
        return im

    def frame(self, name, i=0):
        e = self.sprites[name]
        return self.images[name].crop((i * e['w'], 0, i * e['w'] + e['w'], e['h']))


# ---------- periodisk brus (söm-fri i sidled) ----------
class PNoise:
    """1D/2D värdebrus som är periodiskt i x med perioden W (heltal av celler)."""
    def __init__(self, seed, W, cell=8, H=256):
        self.W = W; self.cell = cell
        self.nx = max(1, W // cell)
        rnd = random.Random(seed)
        self.ny = H // cell + 2
        self.v = [[rnd.random() for _ in range(self.nx)] for _ in range(self.ny)]

    def __call__(self, x, y=0.0):
        fx = (x / self.cell) % self.nx; fy = max(0.0, y / self.cell)
        ix = int(fx); iy = min(self.ny - 2, int(fy))
        tx = fx - ix; ty = min(1.0, fy - iy)
        tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty)
        a = self.v[iy][ix]; b = self.v[iy][(ix + 1) % self.nx]
        c = self.v[iy + 1][ix]; d = self.v[iy + 1][(ix + 1) % self.nx]
        return (a + (b - a) * tx) * (1 - ty) + (c + (d - c) * tx) * ty
