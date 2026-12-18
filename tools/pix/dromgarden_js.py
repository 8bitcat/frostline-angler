# -*- coding: utf-8 -*-
"""Byter spelkodens hårdkodade färger (js/*.js) från den gamla kalla paletten till Drömgården-paletten.
Samma nycklar som tools/pix/common.py: FORE[k] → P[k]. Kör: python tools/pix/dromgarden_js.py (idempotent)."""
import os, re, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FORE, P, ROOT

# en gammal ton kan ha flera nycklar (ink = n9); den första i FORE vinner
MAP = {}
for k, v in FORE.items():
    MAP.setdefault(v.lower(), P[k])
# enstaka toner i js som inte låg i paletten
MAP.update({'#ffffff': P['n1'], '#123561': P['w7'], '#0b1428': P['ink2']})

n = 0
for f in glob.glob(os.path.join(ROOT, 'js', '*.js')):
    s = open(f, encoding='utf-8', newline='').read()  # behåll radsluten (CRLF eller LF)
    t = re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: MAP.get(m.group(0).lower(), m.group(0)), s)
    if t != s:
        n += sum(1 for a, b in zip(re.findall(r"#[0-9a-fA-F]{6}\b", s), re.findall(r"#[0-9a-fA-F]{6}\b", t)) if a != b)
        open(f, 'w', encoding='utf-8', newline='').write(t)
        print(os.path.relpath(f, ROOT))
print(n, 'färger bytta')
