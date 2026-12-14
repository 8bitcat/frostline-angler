# -*- coding: utf-8 -*-
"""Typsnittsmotorn (C1). Glyferna står som rader i font_*_data.py, en rad per tecken:

    <tecken> <dy> <rad>/<rad>/<rad>        t.ex.   A 0 .##./#..#/####/#..#/#..#

'#' = tänd pixel, '.' = tom. dy = raden där rutnätet börjar räknat från versaltoppen (negativt = ovanför,
t.ex. accenter; versaler har dy 0, gemener med x-höjd börjar längre ned). Tecknet är alltid radens första
tecken, så även '/', '#' och '.' går att definiera.

Remsan: alla tecken (utom mellanslag) i en rad, vita på genomskinligt, med 1 px tomt mellan tecknen.
Manifestet: glyphs[tecken] = [x, bredd]; mellanslaget har [0, space] och tar ingen plats i remsan.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import new, col, px

# specens lista (GRAFIK-SPEC C1) + tre extra pilar/bock som spelets texter använder (→ ←) eller kan använda (✓)
CHARSET = (' ' + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' + 'abcdefghijklmnopqrstuvwxyz' + '0123456789' + 'ÅÄÖåäöÉéÜü'
           + '!"#%&\'()*+,-./:;<=>?@[]_«»•…–—’‘“”×°★♥' + '→←✓'
           # de fr es it pt nl nb da fi pl tr id cs (läggs sist så att de gamla tecknens platser i remsan står kvar)
           + 'ÀÁÂÃÆÇÈÊËÌÍÎÏÑÒÓÔÕØÙÚÛÝŸŒ' + 'ĄĆĘŁŃŚŹŻĞİŞČĎĚŇŘŠŤŮŽ'
           + 'ßàáâãæçèêëìíîïñòóôõøùúûýÿœ' + 'ąćęłńśźżğışčďěňřšťůž' + '¡¿')

# tecken -> (grundbokstav, märke). Gemener med i byggs på ı (i utan prick).
LATIN = {}
for _cs, _b, _ms in [
        ('ÀÁÂÃĄ', 'A', 'grave acute circ tilde ogonek'), ('ÇĆČ', 'C', 'cedilla acute caron'), ('Ď', 'D', 'caron'),
        ('ÈÊËĘĚ', 'E', 'grave circ uml ogonek caron'), ('Ğ', 'G', 'breve'), ('ÌÍÎÏİ', 'I', 'grave acute circ uml dot'),
        ('ÑŃŇ', 'N', 'tilde acute caron'), ('ÒÓÔÕ', 'O', 'grave acute circ tilde'), ('Ř', 'R', 'caron'),
        ('ŚŞŠ', 'S', 'acute cedilla caron'), ('Ť', 'T', 'caron'), ('ÙÚÛŮ', 'U', 'grave acute circ ring'),
        ('ÝŸ', 'Y', 'acute uml'), ('ŹŻŽ', 'Z', 'acute dot caron'),
        ('àáâãą', 'a', 'grave acute circ tilde ogonek'), ('çćč', 'c', 'cedilla acute caron'), ('ď', 'd', 'apos'),
        ('èêëęě', 'e', 'grave circ uml ogonek caron'), ('ğ', 'g', 'breve'), ('ìíîï', 'ı', 'grave acute circ uml'),
        ('ñńň', 'n', 'tilde acute caron'), ('òóôõ', 'o', 'grave acute circ tilde'), ('ř', 'r', 'caron'),
        ('śşš', 's', 'acute cedilla caron'), ('ť', 't', 'apos'), ('ùúûů', 'u', 'grave acute circ ring'),
        ('ýÿ', 'y', 'acute uml'), ('źżž', 'z', 'acute dot caron')]:
    assert len(_cs) == len(_ms.split()), _cs
    for _ch, _m in zip(_cs, _ms.split()):
        LATIN[_ch] = (_b, _m)

MIRROR = {')': '(', ']': '[', '>': '<', '»': '«', '←': '→'}


def parse(txt):
    out = {}
    for ln in txt.split('\n'):
        if not ln.strip() or ln.startswith('~'):
            continue
        ch = ln[0]
        rest = ln[1:].split()
        if len(rest) != 2:
            raise ValueError('trasig rad: %r' % ln)
        dy = int(rest[0]); rows = rest[1].split('/')
        if ch in out:
            raise ValueError('dubbelt tecken %r' % ch)
        if len(set(len(r) for r in rows)) != 1 or any(set(r) - set('#.') for r in rows):
            raise ValueError('ojämna rader i %r: %r' % (ch, rows))
        out[ch] = (dy, rows)
    return out


def pen(rows, pw=2, ph=2):
    """Skelett (1 px) -> tjocka streck: varje pixel blir ett pw×ph-block åt höger/nedåt."""
    hh = len(rows); w = len(rows[0])
    g = [[False] * (w + pw - 1) for _ in range(hh + ph - 1)]
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c == '#':
                for b in range(ph):
                    for a in range(pw):
                        g[j + b][i + a] = True
    return [''.join('#' if v else '.' for v in r) for r in g]


def chisel(rows):
    """'Snidat' snitt: skär bort det yttre övre vänstra och nedre högra hörnet på tjocka streck,
    så att ändarna blir snedskurna som med en kniv (bara där strecket är minst 2×2)."""
    hh = len(rows); w = len(rows[0])
    g = [[c == '#' for c in r] for r in rows]
    on = lambda x, y: 0 <= x < w and 0 <= y < hh and g[y][x]
    cut = []
    for y in range(hh):
        for x in range(w):
            if not g[y][x]:
                continue
            if not on(x - 1, y) and not on(x, y - 1) and not on(x - 1, y - 1) and on(x + 1, y) and on(x, y + 1) and on(x + 1, y + 1) \
                    and not on(x + 1, y - 1) and not on(x - 1, y + 1) and (on(x, y + 2) or on(x + 2, y)):
                cut.append((x, y))
            if not on(x + 1, y) and not on(x, y + 1) and not on(x + 1, y + 1) and on(x - 1, y) and on(x, y - 1) and on(x - 1, y - 1) \
                    and not on(x - 1, y + 1) and not on(x + 1, y - 1) and (on(x, y - 2) or on(x - 2, y)):
                cut.append((x, y))
    for (x, y) in cut:
        g[y][x] = False
    return [''.join('#' if v else '.' for v in r) for r in g]


def center(acc, w, shift=0):
    aw = len(acc[0])
    l = max(0, min(w - aw, (w - aw) // 2 + shift))
    return ['.' * l + r + '.' * (w - aw - l) for r in acc]


def compose(g, base, acc, top, shift=0):
    """Bokstav + accent. top = accentens första rad (relativt versaltoppen). Mellanrummet fylls med tomma rader;
    accenten får också ligga direkt på bokstaven (gap 0)."""
    dy, rows = g[base]
    w = len(rows[0])
    if len(acc[0]) > w:
        raise ValueError('accent bredare än ' + base)
    a = center(acc, w, shift)
    gap = dy - (top + len(a))
    if gap < 0:
        raise ValueError('accent krockar med %s (gap %d)' % (base, gap))
    return (top, a + ['.' * w] * gap + list(rows))


def stamp(g, base, acc, top, left=None, shift=0):
    """Lägger märket acc (rader) ovanpå bokstaven med översta raden på top (relativt versaltoppen) och vänsterkanten
    på kolumn left (None = centrerat + shift). Märket får gå utanför bokstaven: då blir tecknet bredare/högre."""
    dy, rows = g[base]
    w, aw = len(rows[0]), len(acc[0])
    if left is None:
        left = (w - aw) // 2 + shift
        if aw <= w:
            left = max(0, min(w - aw, left))
    x0, x1 = min(0, left), max(w, left + aw)
    y0, y1 = min(dy, top), max(dy + len(rows), top + len(acc))
    grid = [['.'] * (x1 - x0) for _ in range(y1 - y0)]
    for src, sx, sy in ((rows, 0, dy), (acc, left, top)):
        for j, r in enumerate(src):
            for i, c in enumerate(r):
                if c == '#':
                    grid[sy - y0 + j][sx - x0 + i] = '#'
    return (y0, [''.join(r) for r in grid])


def dotless(g):
    """ı: i utan prick (allt under den första tomma raden)."""
    dy, rows = g['i']
    k = next(j for j, r in enumerate(rows) if '#' not in r)
    return (dy + k + 1, rows[k + 1:])


def rot180(g, src, dy):
    """¡ och ¿: ! och ? upp och ned."""
    return (dy, [r[::-1] for r in g[src][1][::-1]])


def latin(g, cap, marks, extra=None):
    """Bygger alla tecken i LATIN som saknas. marks = {'cap': {märke: spec}, 'low': {...}, 'below': {...}, 'apos': spec},
    spec = (rader, top, läge): rader = lista eller {bokstavsbredd: lista, 0: standard}; top = översta raden relativt
    versaltoppen (None = direkt under baslinjen); läge = heltal (förskjutning från mitten), 'r' (högerkant) eller
    'a' (efter bokstaven med en kolumns luft). extra = {tecken: spec} för enskilda tecken."""
    extra = extra or {}
    for ch, (b, m) in LATIN.items():
        if ch in g:
            continue
        if ch in extra:
            spec = extra[ch]
        elif m in ('cedilla', 'ogonek'):
            spec = marks['below'][m]
        elif m == 'apos':
            spec = marks['apos']
        else:
            spec = marks['cap' if b.isupper() else 'low'][m]
        rows, top, pos = spec
        w = len(g[b][1][0])
        if isinstance(rows, dict):
            rows = rows.get(w, rows[0])
        if top is None:
            top = cap
        aw = len(rows[0])
        if isinstance(pos, tuple):                   # ('left', n): vänsterkant på kolumn n
            g[ch] = stamp(g, b, rows, top, left=pos[1])
        elif b == 'ı' and pos not in ('r', 'a'):     # ı är smalare än märket: centrera, märket bär sin egen lutning
            g[ch] = stamp(g, b, rows, top, left=(w - aw) // 2)
        elif pos == 'r':
            g[ch] = stamp(g, b, rows, top, left=w - aw)
        elif pos == 'a':
            g[ch] = stamp(g, b, rows, top, left=w + 1)
        else:
            g[ch] = stamp(g, b, rows, top, shift=pos)
    return g


def finish(g):
    for ch, src in MIRROR.items():
        if ch not in g:
            dy, rows = g[src]
            g[ch] = (dy, [r[::-1] for r in rows])
    return g


class Font:
    def __init__(self, name, glyphs, cap, base, hh, lh, space):
        self.name, self.g, self.cap, self.base, self.h, self.lh, self.space = name, glyphs, cap, base, hh, lh, space
        miss = [c for c in CHARSET[1:] if c not in glyphs]
        if miss:
            raise ValueError('%s saknar: %s' % (name, ''.join(miss)))
        extra = [c for c in glyphs if c not in CHARSET]
        if extra:
            raise ValueError('%s har tecken utanför listan: %s' % (name, ''.join(extra)))
        self.top = base - cap
        x = 0; self.pos = {' ': (0, space)}
        for ch in CHARSET[1:]:
            dy, rows = glyphs[ch]
            w = len(rows[0]); y0 = self.top + dy
            if y0 < 0 or y0 + len(rows) > hh:
                raise ValueError('%s: %r går utanför remsan (y %d..%d, h %d)' % (name, ch, y0, y0 + len(rows) - 1, hh))
            self.pos[ch] = (x, w); x += w + 1
        self.strip = new(x - 1, hh)
        for ch in CHARSET[1:]:
            dy, rows = glyphs[ch]; gx = self.pos[ch][0]
            for j, r in enumerate(rows):
                for i, c in enumerate(r):
                    if c == '#':
                        self.strip.putpixel((gx + i, self.top + dy + j), (255, 255, 255, 255))
        self.verify()

    def verify(self):
        sp = self.strip.load(); W = self.strip.width
        lit = [any(sp[x, y][3] for y in range(self.h)) for x in range(W)]
        owned = [False] * W
        for ch in CHARSET[1:]:
            x, w = self.pos[ch]
            if not lit[x] or not lit[x + w - 1]:
                raise ValueError('%s: %r har tom kant (x %d, w %d)' % (self.name, ch, x, w))
            for i in range(x, x + w):
                owned[i] = True
        if any(lit[i] and not owned[i] for i in range(W)):
            raise ValueError('%s: tänd pixel utanför tecknen' % self.name)
        # versalerna står på baslinjen och är exakt cap höga
        for ch in 'HEIOX':
            x, w = self.pos[ch]
            rows = [y for y in range(self.h) if any(sp[i, y][3] for i in range(x, x + w))]
            if rows[0] != self.top or rows[-1] != self.base - 1:
                raise ValueError('%s: %r har fel höjd %s' % (self.name, ch, rows))

    def manifest(self):
        return {'file': 'ui/%s.png' % self.name, 'h': self.h, 'base': self.base, 'cap': self.cap, 'lh': self.lh,
                'space': self.space, 'glyphs': {ch: [self.pos[ch][0], self.pos[ch][1]] for ch in CHARSET}}

    def width(self, text):
        w = 0
        for ch in text:
            w += self.pos.get(ch, self.pos['?'])[1] + 1
        return max(0, w - 1)

    def draw(self, im, x, y, text, c='ink', align='l'):
        """Som spelet: y = versalhöjdens överkant."""
        c = col(c)
        if align == 'c':
            x -= self.width(text) // 2
        elif align == 'r':
            x -= self.width(text)
        top = y - self.top; sp = self.strip.load()
        for ch in text:
            gx, w = self.pos.get(ch, self.pos['?'])
            if ch != ' ':
                for j in range(self.h):
                    for i in range(w):
                        if sp[gx + i, j][3]:
                            px(im, x + i, top + j, c)
            x += w + 1
        return x

    def draw_shadow(self, im, x, y, text, c='n1', sh='ink', align='l'):
        self.draw(im, x, y + 1, text, sh, align)
        return self.draw(im, x, y, text, c, align)

    def draw_outline(self, im, x, y, text, c='n1', oc='ink', align='l'):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1), (0, 2), (-1, 2), (1, 2)):
            self.draw(im, x + dx, y + dy, text, oc, align)
        return self.draw(im, x, y, text, c, align)
