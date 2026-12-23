# Bilderna till App Store-händelsen för månadens sägenfisk (1.2, s5): app/store/event/<fisk>/kort.jpg (1920x1080) och sida.jpg (1080x1920).
# Utgår från en skärmbild av zonen en snöig kväll och lägger sägenfisken stor i vattnet. Ingen text i bilden (samma på alla språk).
#   node tools/rok.mjs "lang=sv" 6 "__fa.guide.skip?.(); __fa.sky='night'; __fa.aurora=false; __fa.vader='snoyra'; __fa.save.zone='z3'; __fa.save.cabin=3; __fa.save.hat='fur'; __fa.save.pet='cat'" event-midvinter
#   python tools/pix/event_manad.py midvinterlax event-midvinter
import os, sys
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
fisk, shot = sys.argv[1], sys.argv[2]
im = Image.open(os.path.join(ROOT, 'shots', shot + '.png')).convert('RGBA')
# lappen mitt i bilden (prestation e.d.) målas över med vattnets färg; vattnet är platta band utan gradient
band = im.getpixel((30, 600))
for y in range(515, 585):
    for x in range(im.width):
        im.putpixel((x, y), band)
sp = Image.open(os.path.join(ROOT, 'assets', 'fish', 'fish_%s.png' % fisk)).convert('RGBA')
fr = sp.crop((0, 0, sp.width // 4, sp.height))           # första rutan


def med_fisk(bas, k, cx, cy):
    b = bas.copy()
    f = fr.resize((fr.width * k, fr.height * k), Image.NEAREST)
    b.alpha_composite(f, (cx - f.width // 2, cy - f.height // 2))
    return b


ut = os.path.join(ROOT, 'app', 'store', 'event', fisk); os.makedirs(ut, exist_ok=True)
kort = med_fisk(im, 5, 560, 570).crop((8, 186, 796, 629)).resize((1920, 1080), Image.NEAREST)
sida = med_fisk(im, 9, 402, 760).crop((20, 140, 782, 1495)).resize((1080, 1920), Image.NEAREST)
kort.convert('RGB').save(os.path.join(ut, 'kort.jpg'), quality=92); sida.convert('RGB').save(os.path.join(ut, 'sida.jpg'), quality=92)
print('klart:', ut)
