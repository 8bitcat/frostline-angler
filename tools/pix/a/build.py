# -*- coding: utf-8 -*-
"""Bygger om all miljögrafik (A) och skriver assets/manifest-a.json.

    python tools/pix/a/build.py              # allt + översiktsbilder
    python tools/pix/a/build.py sky ice      # översiktsbilder bara för vissa delar (alla filer byggs ändå)
    python tools/pix/a/build.py --noprev     # bara filerna och manifestet
"""
import sys, os, importlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa: F401,F403
from lib import Reg

# n_* = omritningen 2026-12-23. lakemap = sjökorten.
PARTS = ['n_himmel', 'n_is', 'n_hus', 'lakemap']


def main():
    only = [a for a in sys.argv[1:] if not a.startswith('-')]
    want = [a for a in sys.argv[1:] if not a.startswith('-')] or PARTS
    reg = Reg()
    extra = {}
    mods = {}
    mp = os.path.join(ASSETS, 'manifest-a.json')
    if only and os.path.exists(mp):                      # bygg bara en del: behåll resten av manifestet
        old = json.load(open(mp, encoding='utf-8')); reg.sprites.update(old.pop('sprites')); extra.update(old)
    for p in only or PARTS:
        try:
            mods[p] = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p:
                raise
            continue
        if hasattr(mods[p], 'build'):
            r = mods[p].build(reg)
            if isinstance(r, dict):
                for k, v in r.items():
                    extra.setdefault(k, {}).update(v)
    data = {'sprites': reg.sprites}
    data.update(extra)
    write_manifest('a', data)
    if '--noprev' not in sys.argv:
        for p in want:
            if p in mods and hasattr(mods[p], 'previews'):
                mods[p].previews(reg)
    print('klart: %d sprites%s' % (len(reg.sprites), ', ' + ', '.join(sorted(extra)) if extra else ''))


if __name__ == '__main__':
    main()
