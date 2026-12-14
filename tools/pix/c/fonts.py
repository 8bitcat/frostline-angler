# -*- coding: utf-8 -*-
"""C1: bygger de tre typsnitten + provbilder. Kör: python tools/pix/c/fonts.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontlib import parse, pen, chisel, compose, finish, Font, CHARSET
from cutil import new, col, save, PREV, Image
import font_small_data, font_med_data, font_big_data

MODS = {'font_small': font_small_data, 'font_med': font_med_data, 'font_big': font_big_data}
CHISEL = True
_cache = {}


def glyphs_of(mod):
    g = parse(mod.DATA)
    if mod is font_big_data:
        g = {ch: (dy, chisel(pen(rows)) if CHISEL else pen(rows)) for ch, (dy, rows) in g.items()}
        for ch, v in parse(mod.FINAL).items():
            if ch in g:
                raise ValueError('dubbelt tecken ' + ch)
            g[ch] = v
    mod.accents(g, compose)
    finish(g)
    return g


def load(name):
    if name not in _cache:
        m = MODS[name]
        _cache[name] = Font(name, glyphs_of(m), m.CAP, m.BASE, m.H, m.LH, m.SPACE)
    return _cache[name]


def all_fonts():
    return [load(n) for n in ('font_small', 'font_med', 'font_big')]


def build():
    man = {}
    for f in all_fonts():
        save(f.strip, 'ui/%s.png' % f.name)
        man[f.name] = f.manifest()
    return man


SAMPLES = [
    'Frostline Angler – Journal 12/45',
    'Morfar Torvalds stuga',
    'Sälj fångsten: 1 234 mynt',
    'Ägg, Åsa och Örjan åt röding!',
    'The quick brown fox jumps',
    'over the lazy dog? vwxyz jgpq',
    '0O 1lI 5S 8B 2Z 6G rn m cl',
    'Dag 4 • 3/5 ★ ×2 +10% (tips)',
    '[OK] 07:45 «Silvergäddan» ♥',
    'Café Über-kall… -18°C ✓ → ←',
    '“Napp!” ‘hon’ — #1 @ sjön; _=<>',
    'Größe Fußball Ærøskøbing Œuvre',
    '¿Señor? ¡Olé! Łódź Żółć Gęś',
    'Çağrı İstanbul Kıyı Şeker',
    'Příliš žluťoučký kůň Ďábel Ňadra',
    'Ça va ? Où ? Là-bas, à côté.',
    'Pêche Ação São Ñandú Ýmir Ÿ',
]
_N = CHARSET.index('✓') + 1
CHARLINES = ([CHARSET[1:14], CHARSET[14:27], CHARSET[27:40], CHARSET[40:53], CHARSET[53:73], CHARSET[73:94], CHARSET[94:_N]]
             + [CHARSET[i:i + 16] for i in range(_N, len(CHARSET), 16)])


def sheet(f, lines, fg, bg, w):
    im = new(w, len(lines) * f.lh + 8, col(bg))
    y = 4 + (f.base - f.cap)
    for t in lines:
        f.draw(im, 3, y, t, fg)
        y += f.lh
    return im


def previews():
    os.makedirs(PREV, exist_ok=True)
    for f in all_fonts():
        lines = SAMPLES + CHARLINES
        w = max(f.width(t) for t in lines) + 6
        a = sheet(f, lines, 'ink', 'n1', w)
        b = sheet(f, lines, 'n1', 'n8', w)
        im = new(w, a.height + b.height)
        im.alpha_composite(a, (0, 0)); im.alpha_composite(b, (0, a.height))
        sc = max(2, min(5, 1500 // w))
        im.resize((im.width * sc, im.height * sc), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'c_%s.png' % f.name))


if __name__ == '__main__':
    m = build()
    previews()
    for k, v in m.items():
        print(k, {a: b for a, b in v.items() if a != 'glyphs'}, len(v['glyphs']), 'tecken, remsa', load(k).strip.size)
