# Game Center-bilder för prestationerna: app/gc/<id>.png, 512x512.
# Pixelmedalj ritad i 64x64 och förstorad x8: nattblå bakgrund, ring i brons/silver/guld efter steget,
# spelets egen ikon (assets/icons/<ikon>.png, 16x16) i mitten förstorad x2 och prickar för steget.
# Ikon per grupp läses ur js/prestationer.js. Kör: python tools/pix/gc_bilder.py
import json, os, re
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
src = open(os.path.join(ROOT, 'js', 'prestationer.js'), encoding='utf-8').read()
grupper = re.findall(r"\{ id: '(\w+)', icon: '(\w+)'.*?mal: \[([^\]]*)\]", src)
master = re.search(r"MASTER = \{ id: '(\w+)', icon: '(\w+)'", src).groups()
STEG = [((150, 92, 52), (214, 140, 84), (96, 56, 30)),      # brons
        ((176, 168, 152), (255, 248, 236), (100, 94, 88)),   # silver (varm sten, Drömgården-stilen)
        ((196, 146, 30), (255, 222, 96), (122, 84, 14))]     # guld
BG1, BG2, INNER = (44, 48, 88), (60, 76, 120), (34, 30, 60)   # polarnatt n8/n7/n9 i Drömgården-paletten
out = os.path.join(ROOT, 'app', 'gc'); os.makedirs(out, exist_ok=True)

def medalj(ikon, steg, pricka):
    im = Image.new('RGB', (64, 64), BG1)
    d = ImageDraw.Draw(im)
    for y in range(14):  # himlen: ett platt ljusare band överst (Drömgården: inga ränder eller toningar)
        d.line([(0, y), (63, y)], fill=BG2)
    for x, y in [(6, 7), (55, 10), (10, 52), (57, 49), (48, 4), (4, 30)]:
        d.point((x, y), fill=(205, 220, 230))
    mid, ljus, mork = STEG[steg]
    d.ellipse([5, 5, 58, 58], fill=mork)
    d.ellipse([6, 6, 57, 57], fill=mid)
    d.ellipse([7, 6, 55, 54], fill=ljus)  # ljuskant uppe till vänster
    d.ellipse([8, 8, 56, 56], fill=mid)
    d.ellipse([11, 11, 52, 52], fill=INNER)
    ic = Image.open(os.path.join(ROOT, 'assets', 'icons', ikon + '.png')).convert('RGBA').resize((32, 32), Image.NEAREST)
    im.paste(ic, (16, 15), ic)
    if pricka:
        xs = {1: [31], 2: [28, 34], 3: [25, 31, 37]}[steg + 1]
        for x in xs: d.rectangle([x, 49, x + 1, 50], fill=ljus)
    return im.resize((512, 512), Image.NEAREST)

n = 0
for gid, ikon, mal in grupper:
    for k in range(len([m for m in mal.split(',') if m.strip()])):
        medalj(ikon, k, True).save(os.path.join(out, f'{gid}_{k + 1}.png')); n += 1
medalj(master[1], 2, False).save(os.path.join(out, master[0] + '.png')); n += 1
print('klart:', n, 'bilder i app/gc')
