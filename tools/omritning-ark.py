"""Kontaktark: python tools/omritning-ark.py ut.png fore|efter|par scen scen …  (par = före och efter bredvid varandra)"""
import sys, os
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'omritning')
ut, kind, names = sys.argv[1], sys.argv[2], sys.argv[3:]
ims = [Image.open(os.path.join(D, '%s-%s.png' % (n, k))).convert('RGB') for n in names for k in (['fore', 'efter'] if kind == 'par' else [kind])]
W = ims[0].width * 2; ims = [i.resize((i.width * 2, i.height * 2), Image.NEAREST) for i in ims]
s = Image.new('RGB', ((W + 6) * len(ims), ims[0].height), (30, 30, 30))
for k, i in enumerate(ims): s.paste(i, (k * (W + 6), 0))
s.save(os.path.join(D, ut))
