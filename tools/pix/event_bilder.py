# Bilderna till App Store-händelsen «Fjorden öppnar»: app/store/event/fjorden/kort.jpg (1920x1080) och sida.jpg (1080x1920).
# Utgår från en skärmbild av fjorden en norrskensnatt (shots/event-natt.png, 804x1748 från tools/rok.mjs, se PLAN-1.1.md)
# och beskär bort knapparna och texterna, så att bilden är utan text på alla språk.
# Skärmbilden tas från repots rot (9 s så att norrskenet hinner byggas upp; z8 = Ishavsfjordens första zon, bod 3 = fyren):
#   node tools/rok.mjs "lang=sv" 9 "__fa.guide.skip?.(); __fa.sky='night'; __fa.aurora=true; __fa.save.zone='z8'; __fa.save.bod=3; __fa.save.hat='fur'; __fa.save.pet='dog'" event-natt
import os
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
im = Image.open(os.path.join(ROOT, 'shots', 'event-natt.png')).convert('RGB')
ut = os.path.join(ROOT, 'app', 'store', 'event', 'fjorden'); os.makedirs(ut, exist_ok=True)
y0 = 144                                   # under platsetiketten högst upp
kort = im.crop((8, y0, 796, y0 + 443)).resize((1920, 1080), Image.NEAREST)
sida = im.crop((19, y0, 785, y0 + 1361)).resize((1080, 1920), Image.NEAREST)
kort.save(os.path.join(ut, 'kort.jpg'), quality=92); sida.save(os.path.join(ut, 'sida.jpg'), quality=92)
print('klart:', ut)
