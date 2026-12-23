# -*- coding: utf-8 -*-
"""Grafiker B: bygger om alla figurer och fiskar i Frostline Angler – fiskaren, Inga, Torvald (assets/chars/),
de 60 fiskarna (assets/fish/), beten, borrar, rullar, kroken (assets/items/) och effekterna (assets/fx/),
manifestet assets/manifest-b.json och översiktsbilderna assets/_preview/b_*.

    python tools/pix/b/build.py            # allt
    python tools/pix/b/build.py fish       # bara en del: chars fish items fx
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

MAN = {'sprites': {}, 'anchors': {}}


def add(name, rel, w, hh, **kw):
    d = {'file': rel, 'w': w, 'h': hh, 'frames': 1, 'fps': 1}
    d.update(kw)
    MAN['sprites'][name] = d


def put(name, rel, frames_or_im, fps=None, anims=None, alpha_ok=False):
    """Spara en bild eller remsa och lägg den i manifestet."""
    if isinstance(frames_or_im, list):
        fr = frames_or_im
        w, hh = fr[0].size
        assert all(f.size == (w, hh) for f in fr), name
        im = strip(fr)
        kw = {'frames': len(fr), 'fps': fps or 1}
        if anims:
            kw['anims'] = anims
    else:
        im = frames_or_im
        w, hh = im.size
        kw = {}
    if not alpha_ok:
        check_alpha(im, name)
    add(name, save(im, rel), w, hh, **kw)
    return im


def anchor(name, **pts_):
    MAN['anchors'][name] = pts_


def build_chars():
    import figurer as chars
    chars.build(put, anchor)


def build_fish():
    import fisk2 as fish
    fish.build(put)


def build_items():
    import foremal as items
    items.build_items(put)


def build_fx():
    import foremal as items
    items.build_fx(put)


PARTS = {'chars': build_chars, 'fish': build_fish, 'items': build_items, 'fx': build_fx}
MODS = {'chars': 'figurer', 'fish': 'fisk2', 'items': 'foremal', 'fx': 'foremal'}

if __name__ == '__main__':
    what = sys.argv[1:] or list(PARTS)
    mp = os.path.join(ASSETS, 'manifest-b.json')
    if os.path.exists(mp) and sys.argv[1:]:
        old = json.load(open(mp, encoding='utf-8'))
        MAN['sprites'].update(old.get('sprites', {}))
        MAN['anchors'].update(old.get('anchors', {}))
    here = os.path.dirname(os.path.abspath(__file__))
    for w_ in what:
        if not os.path.exists(os.path.join(here, MODS[w_] + '.py')):
            print('hoppar över', w_)
            continue
        PARTS[w_]()
        print('klar:', w_)
    MAN['sprites'] = dict(sorted(MAN['sprites'].items()))
    write_manifest('b', MAN)
    print('manifest-b.json:', len(MAN['sprites']), 'bilder')
