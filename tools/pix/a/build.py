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

PARTS = ['sky', 'cabin', 'ice', 'water', 'lakemap', 'scene', 'fjord']


def main():
    want = [a for a in sys.argv[1:] if not a.startswith('-')] or PARTS
    reg = Reg()
    extra = {}
    mods = {}
    for p in PARTS:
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
