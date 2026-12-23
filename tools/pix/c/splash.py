# Startbilden (2732x2732) i den omritade grafiken: appikonens motiv i en träram på natthimlen. Ingen text, så den
# stämmer med namnet på alla språk. Telefonen visar mitten av bilden (stående ca 1260 punkter brett).
#   python tools/pix/c/splash.py
import os, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marke
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
S, N = 7, 391                                   # 1 bildpunkt = 7 skärmpixlar
im = Image.new('RGB', (N, N), '#14213d'); d = ImageDraw.Draw(im); r = random.Random(4)
for _ in range(260):
    im.putpixel((r.randrange(N), r.randrange(N)), r.choice([(58, 84, 128), (120, 146, 184), (240, 236, 220)]))
sc = marke.scene().convert('RGB'); w = sc.width; x = (N - w) // 2
for k, c in enumerate(['#2a1c1e', '#6e4028', '#ba7f47', '#d9a566', '#ba7f47', '#6e4028', '#2a1c1e'][::-1]):
    o = 1 + k; d.rectangle([x - o, x - o, x + w - 1 + o, x + w - 1 + o], outline=c)
for a in (x - 7, x + w + 6):                    # rundade hörn på ramen
    for b in (x - 7, x + w + 6): im.putpixel((a, b), (20, 33, 61))
im.paste(sc, (x, x))
ut = Image.new('RGB', (2732, 2732), '#14213d'); f = im.resize((N * S, N * S), Image.NEAREST); o = (2732 - N * S) // 2
ut.paste(f, (o, o))
m = os.path.join(ROOT, 'app/ios/App/App/Assets.xcassets/Splash.imageset')
for n in ('', '-1', '-2'): ut.save(os.path.join(m, f'splash-2732x2732{n}.png'), optimize=True)
ut.save(os.path.join(ROOT, 'assets/logo/splash.png'), optimize=True)
ut.crop((736, 0, 1996, 2732)).resize((420, 911)).save(os.path.join(ROOT, 'tools/out/_splash.png'))
