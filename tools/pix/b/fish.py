# -*- coding: utf-8 -*-
"""B2: de 60 fiskarna. En parametrisk fiskritare: kroppsform (FORMS) + färger och mönster per art (SPECIES).
Varje fisk är vänd åt höger, 2 rutor (ruta 1 = stjärten svänger), fps 4."""
import os, re, math, random
from lib import *

SIZES = {'S': (16, 8), 'M': (24, 10), 'L': (32, 12), 'XL': (40, 16)}
FSCALE = {'S': 0.75, 'M': 1.0, 'L': 1.25, 'XL': 1.7}

# ------------------------------------------------------------------ kroppsformer
# T/B = överkant/underkant som andel av halva kroppshöjden längs fisken (u = 0 vid stjärtroten, 1 vid nosen).
# dorsal: [(u0, u1, höjd, stil)], stil: spiny (taggig), soft, sail (harrens segel), low (lång och låg)
FORMS = {
    'perch': dict(tail=.19, tt='fork', cy=.55, hb=.40,
                  T=[(0, .42), (.3, .86), (.55, 1.0), (.78, .8), (.93, .5), (1, .2)],
                  B=[(0, .42), (.4, .85), (.7, .85), (.9, .55), (1, .15)],
                  dorsal=[(.46, .74, 2.2, 'spiny'), (.2, .42, 1.4, 'soft')], anal=(.16, .3, 1.3), pelvic=.62,
                  gill=.74, eye=(.88, .33), mouth=.58, span=1.05),
    'roach': dict(tail=.2, tt='fork', cy=.52, hb=.38,
                  T=[(0, .36), (.35, .9), (.6, 1.0), (.85, .72), (1, .25)],
                  B=[(0, .36), (.4, .92), (.7, .9), (.9, .55), (1, .2)],
                  dorsal=[(.44, .6, 1.5, 'soft')], anal=(.18, .32, 1.1), pelvic=.5,
                  gill=.76, eye=(.89, .36), mouth=.55, span=1.05),
    'pike': dict(tail=.15, tt='fork', cy=.54, hb=.31,
                 T=[(0, .48), (.2, .75), (.5, .85), (.72, .78), (.86, .55), (1, .22)],
                 B=[(0, .48), (.3, .85), (.7, .9), (.88, .6), (1, .4)],
                 dorsal=[(.08, .25, 2.0, 'soft')], anal=(.06, .22, 1.6), pelvic=.45,
                 gill=.7, eye=(.83, .3), mouth=.62, mlen=.12, span=1.25),
    'bream': dict(tail=.18, tt='fork', cy=.53, hb=.42,
                  T=[(0, .28), (.3, .92), (.55, 1.12), (.8, .78), (1, .22)],
                  B=[(0, .28), (.35, 1.0), (.6, 1.05), (.85, .6), (1, .15)],
                  dorsal=[(.5, .64, 1.8, 'peak')], anal=(.1, .46, 1.2), pelvic=.6,
                  gill=.78, eye=(.9, .34), mouth=.5, span=1.0),
    'trout': dict(tail=.17, tt='notch', cy=.53, hb=.37,
                  T=[(0, .42), (.3, .85), (.55, .95), (.8, .8), (1, .3)],
                  B=[(0, .42), (.4, .85), (.7, .85), (.9, .6), (1, .3)],
                  dorsal=[(.45, .6, 1.6, 'soft')], adip=.16, anal=(.16, .28, 1.2), pelvic=.45,
                  gill=.76, eye=(.88, .33), mouth=.58, mlen=.06, span=1.1),
    'burbot': dict(tail=.12, tt='round', cy=.55, hb=.35,
                   T=[(0, .25), (.3, .55), (.6, .8), (.85, .85), (1, .55)],
                   B=[(0, .25), (.4, .62), (.7, .82), (.9, .78), (1, .45)],
                   dorsal=[(.1, .52, 1.0, 'low'), (.58, .68, 1.2, 'soft')], anal=(.08, .5, 1.0), pelvic=.78,
                   gill=.78, eye=(.9, .28), mouth=.62, mlen=.05, barbel=True, span=.85),
    'eel': dict(tail=0, tt='eel', cy=.52, hb=.24,
                T=[(0, .05), (.3, .6), (.6, .9), (.88, .85), (1, .4)],
                B=[(0, .05), (.3, .6), (.6, .9), (.88, .85), (1, .35)],
                dorsal=[(.0, .55, 1.0, 'fringe')], anal=(.0, .5, 1.0), pelvic=None,
                gill=.84, eye=(.93, .32), mouth=.62, span=0),
    'sculpin': dict(tail=.15, tt='round', cy=.56, hb=.38,
                    T=[(0, .3), (.35, .55), (.65, .92), (.86, 1.0), (1, .55)],
                    B=[(0, .3), (.5, .55), (.8, .72), (1, .55)],
                    dorsal=[(.5, .64, 1.2, 'spiny'), (.2, .46, 1.0, 'soft')], anal=(.18, .4, 1.0), pelvic=None,
                    gill=.7, eye=(.86, .12), mouth=.6, mlen=.06, bigpect=True, span=.9),
    'minnow': dict(tail=.21, tt='fork', cy=.52, hb=.34,
                   T=[(0, .4), (.4, .85), (.65, .92), (.9, .62), (1, .3)],
                   B=[(0, .4), (.4, .85), (.7, .88), (.9, .6), (1, .3)],
                   dorsal=[(.42, .54, 1.2, 'soft')], anal=(.2, .3, 1.0), pelvic=.48,
                   gill=.76, eye=(.88, .34), mouth=.55, span=1.05),
    'zander': dict(tail=.16, tt='fork', cy=.55, hb=.35,
                   T=[(0, .42), (.3, .8), (.55, .92), (.8, .7), (1, .3)],
                   B=[(0, .42), (.4, .82), (.7, .82), (.9, .55), (1, .28)],
                   dorsal=[(.46, .72, 2.2, 'spiny'), (.18, .42, 1.5, 'soft')], anal=(.14, .3, 1.3), pelvic=.6,
                   gill=.74, eye=(.87, .3), mouth=.6, mlen=.08, span=1.1),
    'grayling': dict(tail=.18, tt='fork', cy=.6, hb=.31,
                     T=[(0, .4), (.35, .9), (.6, 1.0), (.85, .72), (1, .28)],
                     B=[(0, .4), (.4, .88), (.7, .88), (.9, .55), (1, .22)],
                     dorsal=[(.36, .78, 3.4, 'sail')], adip=.14, anal=(.18, .3, 1.1), pelvic=.5,
                     gill=.78, eye=(.9, .3), mouth=.52, span=1.05),
    'whitefish': dict(tail=.2, tt='fork', cy=.53, hb=.36,
                      T=[(0, .36), (.35, .85), (.6, .96), (.86, .68), (1, .3)],
                      B=[(0, .36), (.4, .82), (.7, .8), (.9, .5), (1, .18)],
                      dorsal=[(.48, .6, 1.6, 'peak')], adip=.15, anal=(.18, .3, 1.1), pelvic=.5,
                      gill=.8, eye=(.91, .34), mouth=.42, span=1.1),
    'char': dict(tail=.17, tt='notch', cy=.53, hb=.37,
                 T=[(0, .42), (.3, .85), (.55, .95), (.8, .8), (1, .3)],
                 B=[(0, .42), (.4, .88), (.7, .88), (.9, .6), (1, .3)],
                 dorsal=[(.45, .6, 1.6, 'soft')], adip=.16, anal=(.16, .28, 1.2), pelvic=.45,
                 gill=.76, eye=(.88, .33), mouth=.58, mlen=.06, span=1.1),
    'salmon': dict(tail=.16, tt='fork', cy=.53, hb=.37,
                   T=[(0, .36), (.3, .8), (.55, .95), (.8, .85), (1, .32)],
                   B=[(0, .36), (.4, .85), (.7, .85), (.9, .6), (1, .28)],
                   dorsal=[(.48, .62, 1.6, 'peak')], adip=.15, anal=(.15, .26, 1.2), pelvic=.45,
                   gill=.78, eye=(.89, .32), mouth=.6, mlen=.07, span=1.15),
    # ---- 1.1 Ishavsfjorden: torsk, plattfisk, haj, stenbit och havskatt
    # torsk: tungt huvud, tre ryggfenor, rak stjärt, skäggtöm under hakan
    'cod': dict(tail=.15, tt='notch', cy=.54, hb=.39,
                T=[(0, .3), (.3, .72), (.6, .96), (.82, .92), (.95, .62), (1, .3)],
                B=[(0, .3), (.35, .72), (.65, .95), (.88, .78), (1, .38)],
                dorsal=[(.62, .78, 1.7, 'soft'), (.38, .56, 1.4, 'soft'), (.12, .32, 1.2, 'soft')],
                anal=(.1, .46, 1.1), pelvic=.72,
                gill=.74, eye=(.88, .3), mouth=.62, mlen=.07, barbel=True, span=.95),
    # plattfisk från ögonsidan: en oval skiva med fenbräm runt om och båda ögonen uppe på kanten
    'flat': dict(tail=.13, tt='round', cy=.5, hb=.32, wfrac=.74,
                 T=[(0, .22), (.22, .72), (.5, 1.0), (.75, .92), (.92, .58), (1, .25)],
                 B=[(0, .22), (.25, .75), (.5, 1.0), (.75, .88), (.92, .5), (1, .18)],
                 dorsal=[(.04, .74, 1.0, 'fringe')], anal=(.05, .78, 1.2), pelvic=None,
                 gill=.8, eye=(.9, .0), mouth=.5, mlen=.03, span=.8, flateyes=(.9, .78)),
    # ishavshaj: lång och tung, små fenor, trubbig nos, gälspringor, övre stjärtfliken längre
    'shark': dict(tail=.2, tt='shark', cy=.56, hb=.34,
                  T=[(0, .3), (.3, .72), (.6, .95), (.84, .88), (.95, .64), (1, .34)],
                  B=[(0, .28), (.35, .75), (.65, .95), (.86, .82), (.96, .55), (1, .3)],
                  dorsal=[(.44, .54, 1.5, 'peak'), (.18, .26, 1.1, 'peak')], anal=None, pelvic=.32,
                  gill=.74, eye=(.9, .28), mouth=.74, mlen=.06, span=1.0, nogill=True, tinyeye=True),
    # stenbit: rund och knubbig, hög puckel med knölar, liten stjärt
    'lump': dict(tail=.14, tt='round', cy=.53, hb=.41, wfrac=.76,
                 T=[(0, .3), (.25, .8), (.5, 1.05), (.75, 1.0), (.92, .72), (1, .38)],
                 B=[(0, .3), (.3, .8), (.6, .95), (.85, .82), (1, .42)],
                 dorsal=[(.16, .3, 1.2, 'soft')], anal=(.12, .26, 1.0), pelvic=None,
                 gill=.78, eye=(.86, .3), mouth=.56, mlen=.03, span=.8),
    # havskatt: ållik kropp, stort trubbigt huvud med tänder, lång låg ryggfena
    'wolf': dict(tail=.08, tt='round', cy=.55, hb=.36,
                 T=[(0, .25), (.3, .58), (.6, .78), (.84, .95), (.95, .88), (1, .6)],
                 B=[(0, .25), (.4, .6), (.7, .8), (.88, .9), (1, .6)],
                 dorsal=[(.04, .8, 1.0, 'low')], anal=(.04, .52, 1.0), pelvic=None,
                 gill=.8, eye=(.9, .22), mouth=.62, mlen=.1, bigpect=True, span=.7),
}


# ------------------------------------------------------------------ arterna
# back/side/belly: kroppens tre toner uppifrån; fin: fenor, tail: stjärt (default fin), low: buk-/bröstfenor,
# sheen: fjällglansen, iris: ögat, pat: mönster [(namn, {param})], ink: kontur
def S(back, side, belly, fin, **kw):
    d = dict(back=back, side=side, belly=belly, fin=fin)
    d.update(kw)
    return d


SPECIES = {
    # ---- z1 Grundet
    'abborre': S('ol2', 'g2', 'n2', 'ol2', tail='r3', low='r3', sheen='g1', iris='y3', shade='g3',
                 pat=[('bands', dict(n=5, c='ol4')), ('finspot', dict(c='ink'))]),
    'mort': S('n6', 'sv2', 'sv1', 'sv4', tail='r4', low='r3', sheen='sv1', iris='r3', shade='sv3'),
    'benloja': S('w5', 'sv1', 'sv1', 'sv3', sheen='w1', shade='sv3', iris='sv2',
                 pat=[('stripe', dict(c='w2'))]),
    'sarv': S('ol3', 'br1', 'y1', 'r4', tail='r4', low='r3', sheen='y1', iris='y3', shade='br2'),
    'gers': S('br3', 'br1', 'n2', 'br2', sheen='b1', iris='p3', shade='br2',
              pat=[('speckle', dict(c='br4', n=10)), ('finspeck', dict(c='br4'))]),
    'elritsa': S('ol4', 'ol2', 'r3', 'ol2', sheen='ol1', iris='y3', shade='r4', low='r3',
                 pat=[('blotch', dict(c='ol4', n=4))]),
    'simpa': S('br3', 'br2', 'br1', 'br2', low='br1', sheen='b1', iris='y3', shade='br3',
               pat=[('mottle', dict(c='br4', n=3))]),
    'sutare': S('ol4', 'ol2', 'ol1', 'ol4', sheen='y2', iris='r3', shade='ol3'),
    'ruda': S('br3', 'br1', 'y1', 'br3', low='r4', tail='br3', sheen='y1', iris='y3', shade='br2'),
    'id': S('n7', 'sv2', 'sv1', 'sv4', tail='r4', low='r3', sheen='sv1', iris='y3', shade='sv3'),
    'guldabborre': S('y4', 'y2', 'y1', 'y3', tail='r3', low='r3', sheen='n1', iris='r3', shade='y3', ink='inkwarm',
                     pat=[('bands', dict(n=6, c='y5')), ('sparkle', dict(c='n1', n=3)), ('finspot', dict(c='r5'))]),
    'solmort': S('r3', 'or1', 'pk1', 'pk3', tail='pk3', low='y3', sheen='y1', iris='y3', shade='pk2', ink='r6',
                 pat=[('sun', dict(c='y2', c2='y1')), ('sparkle', dict(c='y1', n=2))]),
    # ---- z2 Vassen
    'gadda': S('g5', 'g4', 'g1', 'ol2', sheen='g2', iris='y3', shade='g3',
               pat=[('spots', dict(c='ol1', n=14, rows=(.25, .75))), ('finspeck', dict(c='g5'))]),
    'braxen': S('br3', 'br1', 'y1', 'br4', sheen='y1', iris='y3', shade='br2'),
    'faren': S('n6', 'sv2', 'sv1', 'n5', sheen='sv1', iris='sv2', shade='sv3'),
    'asp': S('w6', 'sv2', 'sv1', 'st2', low='r2', sheen='sv1', iris='y3', shade='sv3', adip=False),
    'vimma': S('n8', 'sv2', 'or1', 'sv3', low='or2', sheen='sv1', iris='y3', shade='or2'),
    'lake': S('br3', 'br2', 'br1', 'br3', sheen='b1', iris='y3', shade='br2',
              pat=[('mottle', dict(c='br4', n=9))]),
    'nissoga': S('br2', 'br1', 'y1', 'br1', sheen='y1', iris='y3', shade='br1', geo=dict(hb=.2, cy=.5),
                 pat=[('rowspots', dict(c='br4', n=5))]),
    'gronling': S('ol3', 'ol1', 'n2', 'ol2', sheen='g1', iris='y3', shade='ol2',
                  pat=[('mottle', dict(c='ol4', n=4))], barbel=True),
    'vassgadda': S('g4', 'g2', 'g1', 'a4', tail='a4', sheen='y1', iris='y2', shade='g3', ink='inkgreen',
                   pat=[('reeds', dict(c='g5', c2='a3')), ('finedge', dict(c='y2'))]),
    'kungsbraxen': S('y4', 'y2', 'y1', 'p4', sheen='n1', iris='r3', shade='y3', ink='inkwarm',
                     pat=[('finedge', dict(c='p2')), ('sparkle', dict(c='n1', n=3)), ('crownsmall', dict(c='y3', c2='y1'))]),
    'mossmort': S('ol4', 'ol2', 'ol1', 'g4', sheen='g1', iris='y3', shade='ol2', ink='inkgreen',
                  pat=[('moss', dict(c='a5', c2='g2', n=4))]),
    # ---- z3 Djupet
    'gos': S('ol3', 'sv2', 'n1', 'ol2', sheen='sv1', iris='w2', shade='sv3', glassy=True, scalec='sv3',
             pat=[('bands', dict(n=6, c='ol4', short=True)), ('finspeck', dict(c='ol4'))]),
    'sik': S('n6', 'sv2', 'sv1', 'sv4', sheen='sv1', iris='sv2', shade='sv3'),
    'sikloja': S('w6', 'sv1', 'sv1', 'sv3', sheen='w2', iris='sv2', shade='sv3'),
    'roding': S('f3', 'f1', 'or2', 'f2', low='or3', tail='f2', sheen='a2', iris='y3', shade='or3',
                pat=[('spots', dict(c='y1', n=8, rows=(.15, .55))), ('lowedge', dict(c='n1'))]),
    'oring': S('br3', 'br1', 'y1', 'br2', sheen='y1', iris='y3', shade='br2',
               pat=[('spots', dict(c='br4', n=9, rows=(.05, .45))), ('redspots', dict(c='r4', n=4)),
                    ('adiptip', dict(c='r3'))]),
    'harr': S('st3', 'sv2', 'sv1', 'sv3', sheen='p2', iris='y3', shade='sv3', dfin='p4',
              pat=[('sailspots', dict(c='r3', c2='a4')), ('spots', dict(c='ink', n=3, rows=(.3, .6), front=True))]),
    'hornsimpa': S('st3', 'br2', 'n2', 'st2', sheen='b1', iris='y3', shade='br2',
                   pat=[('mottle', dict(c='st4', n=5)), ('horns', dict(c='st4'))]),
    'storlake': S('ol4', 'ol2', 'br1', 'ol3', sheen='ol1', iris='br2', shade='br2',
                  pat=[('marble', dict(c='br4', n=12)), ('mottle', dict(c='ol3', n=6))]),
    'djuproding': S('n8', 'n7', 'or3', 'n6', low='or2', tail='n6', sheen='n5', iris='a2', shade='r5', glowfins='a3',
                    pat=[('glowdots', dict(c='a3', c2='a1', n=5)), ('lowedge', dict(c='a3'))]),
    'jarngos': S('st4', 'st2', 'st1', 'st3', sheen='sv1', iris='y3', shade='st3', glassy=True,
                 pat=[('bands', dict(n=6, c='st3', short=True)), ('rivets', dict(c='sv1', c2='st4')),
                      ('finedge', dict(c='st1'))]),
    'morkersik': S('sh2', 'sh1', 'n6', 'sh1', sheen='p3', iris='p2', shade='n7', glowfins='p4', ink='p5',
                   pat=[('sparkle', dict(c='p2', n=2))]),
    # ---- z4 Silverviken
    'lax': S('w6', 'sv2', 'sv1', 'st2', sheen='sv1', iris='y3', shade='sv3',
             pat=[('xspots', dict(c='ink', n=8))]),
    'nors': S('f2', 'sv2', 'sv1', 'sv3', sheen='sv1', iris='sv2', shade='sv3', pat=[('stripe', dict(c='sv1'))]),
    'silveroring': S('n5', 'sv1', 'n1', 'sv3', sheen='sv1', iris='y3', shade='sv2',
                     pat=[('spots', dict(c='w4', n=8, rows=(.05, .5))), ('sparkle', dict(c='n1', n=3)),
                          ('bigsheen', dict(c='n1'))]),
    'frostsik': S('w4', 'w2', 'n1', 'w3', sheen='n1', iris='w2', shade='n3',
                  pat=[('frost', dict(c='n1', c2='w1', n=8)), ('finedge', dict(c='n1'))]),
    'stjarnmort': S('n8', 'n7', 'n5', 'p3', sheen='n5', iris='y2', shade='n6', glowfins='p2',
                    pat=[('stars', dict(c='y2', c2='y1', n=4))]),
    'norrskensroding': S('a5', 'a3', 'a1', 'p3', tail='p4', low='a4', sheen='a1', iris='y2', shade='p2',
                         pat=[('aurora', dict()), ('spots', dict(c='a1', n=6, rows=(.1, .5))), ('finedge', dict(c='p1'))]),
    'manabborre': S('n4', 'n2', 'n1', 'n3', tail='p2', low='p2', sheen='n1', iris='y2', shade='n3',
                    pat=[('bands', dict(n=6, c='n3')), ('moon', dict(c='y1', c2='y2'))]),
    'isogat': S('w4', 'w2', 'w1', 'w3', sheen='n1', iris='w3', shade='n3', bigeye=True,
                pat=[('finedge', dict(c='w1'))]),
    'glimmerlax': S('n6', 'sv2', 'sv1', 'y3', tail='y3', low='y3', sheen='n1', iris='y2', shade='sv3',
                    pat=[('glitter', dict(n=16)), ('finedge', dict(c='y1'))]),
    'polarlake': S('sv3', 'sv1', 'n1', 'n3', sheen='n1', iris='w4', shade='n3',
                   pat=[('mottle', dict(c='w2', n=8)), ('frost', dict(c='w1', c2='n1', n=4))]),
    'silvergadda': S('n5', 'sv1', 'sv2', 'sv2', tail='sv2', sheen='n1', iris='y3', shade='sv3', scalec='sv2',
                     pat=[('spots', dict(c='n1', n=10, rows=(.05, .4))), ('bigsheen', dict(c='n1')),
                          ('finedge', dict(c='y3')), ('crown', dict(c='y3', c2='y1', c3='y4')),
                          ('glitter', dict(n=8, pal=['y1', 'n1', 'w1']))]),
    # ---- z5 Kallkällan
    'kristallsik': S('w3', 'w2', 'w1', 'w2', sheen='n1', iris='w4', shade='w3', ink='n7',
                     pat=[('skeleton', dict(c='w4', c2='w3')), ('finedge', dict(c='w1'))]),
    'blaharr': S('w6', 'w4', 'w2', 'w3', tail='w4', sheen='w1', iris='y3', shade='w3', dfin='w4',
                 pat=[('sailspots', dict(c='a2', c2='p3')), ('spots', dict(c='w6', n=3, rows=(.3, .6), front=True))]),
    'kallroding': S('w6', 'w3', 'r3', 'w4', low='r3', tail='w4', sheen='w1', iris='y3', shade='r4',
                    pat=[('spots', dict(c='w1', n=8, rows=(.1, .55))), ('lowedge', dict(c='n1'))]),
    'snoelritsa': S('n5', 'n2', 'n1', 'n3', sheen='n1', iris='w4', shade='n3',
                    pat=[('blotch', dict(c='n4', n=4))]),
    'rimabborre': S('n6', 'w2', 'n1', 'w3', tail='w3', low='w3', sheen='n1', iris='y3', shade='n3',
                    pat=[('bands', dict(n=6, c='n5')), ('frost', dict(c='n1', c2='w1', n=4)), ('finedge', dict(c='n1'))]),
    'isgos': S('w5', 'w2', 'w1', 'w3', sheen='n1', iris='w1', shade='n3', glassy=True,
               pat=[('bands', dict(n=7, c='w4', short=True)), ('frost', dict(c='n1', c2='w1', n=5)),
                    ('finedge', dict(c='n1'))]),
    'glaciarlax': S('w4', 'w2', 'w1', 'w3', sheen='n1', iris='w5', shade='n3',
                    pat=[('cracks', dict(c='w3', c2='n1')), ('xspots', dict(c='w5', n=6)),
                         ('frost', dict(c='n1', c2='w1', n=6)), ('finedge', dict(c='n1'))]),
    'koldal': S('n4', 'w2', 'n1', 'w1', sheen='n1', iris='w4', shade='n3',
                pat=[('frost', dict(c='n1', c2='w1', n=6))]),
    # ---- z6 Avgrunden
    'lyktfisk': S('n8', 'n7', 'p5', 'n6', sheen='n5', iris='a2', shade='p5', geo=dict(cy=.66, hb=.3), ink='p5',
                  pat=[('lure', dict(c='a3', c2='a1', stalk='n6')), ('glowdots', dict(c='y2', c2='y1', n=3, low=True))]),
    'djupal': S('sh3', 'sh2', 'sh1', 'p5', sheen='p5', iris='a3', shade='sh2', glowfins='p4', ink='p5'),
    'skuggoring': S('sh3', 'sh2', 'sh1', 'sh2', sheen='p5', iris='p2', shade='sh2', glowfins='p4', ink='p5',
                    pat=[('spots', dict(c='p5', n=7, rows=(.05, .5)))]),
    'spokmort': S('gh3', 'gh2', 'gh1', 'gh2', tail='gh3', low='gh2', sheen='n1', iris='p1', pupil='n7', shade='gh3',
                  ink='n6', pat=[('skeleton', dict(c='gh3', c2='gh3', faint=True))]),
    'fossilsik': S('br3', 'b1', 'n2', 'br2', sheen='y1', iris='y4', shade='b2',
                   pat=[('armor', dict(c='br4', c2='y1'))]),
    'urgadda': S('g6', 'f2', 'ol1', 'f3', sheen='f1', iris='y3', shade='ol2', ink='inkgreen',
                 pat=[('spots', dict(c='f1', n=12, rows=(.25, .75))), ('scars', dict(c='pk1', c2='r2')),
                      ('moss', dict(c='g3', c2='g2', n=6))]),
    'djupkungen': S('sh3', 'sh2', 'n7', 'sh2', tail='sh2', sheen='n6', iris='y2', pupil='ink', shade='sh1', ink='p5',
                    pat=[('marble', dict(c='sh1', n=10)), ('crown', dict(c='y3', c2='y1', c3='y5', big=True)),
                         ('finedge', dict(c='y4')), ('goldbarbel', dict(c='y3'))], bigeye=True),
    # ---- z7 Fjordmynningen (1.1)
    'sill': S('w6', 'sv2', 'sv1', 'sv4', tail='sv3', sheen='w2', iris='sv2', shade='sv3',
              pat=[('stripe', dict(c='w3'))]),
    'skarpsill': S('w5', 'sv1', 'n1', 'sv3', sheen='y1', iris='sv2', shade='sv2',
                   pat=[('stripe', dict(c='y1'))]),
    'lodda': S('g4', 'sv2', 'n1', 'g3', sheen='w1', iris='sv2', shade='sv3', geo=dict(hb=.3),
               pat=[('stripe', dict(c='sv1'))]),
    'vitling': S('st3', 'sv2', 'sv1', 'sv3', sheen='sv1', iris='sv2', shade='sv3', geo=dict(barbel=False),
                 pat=[('lateral', dict(c='br3')), ('shoulder', dict(c='ink'))]),
    'torsk': S('ol3', 'ol1', 'n2', 'ol2', sheen='g1', iris='y3', shade='ol2', scales=False,
               pat=[('speckle', dict(c='br3', n=22)), ('lateral', dict(c='n2'))]),
    'skrubba': S('br3', 'br2', 'br2', 'br2', sheen=None, iris='y3', shade='br3', low='br2',
                 pat=[('finspeck', dict(c='br3')), ('mottle', dict(c='br4', n=5)), ('speckle', dict(c='b1', n=5))]),
    'tanglake': S('br3', 'br2', 'b1', 'br2', sheen='b1', iris='y3', shade='br2',
                  pat=[('mottle', dict(c='br4', n=6))]),
    'stenbit': S('st3', 'st2', 'or2', 'st3', low='or3', sheen=None, iris='y3', shade='or3',
                 pat=[('tubercles', dict(c='st1', c2='st4')), ('bumps', dict(c='st2'))]),
    # ---- z8 Tångskogen (1.1)
    'kolja': S('st4', 'sv2', 'sv1', 'st3', sheen='sv1', iris='sv2', shade='sv3', scales=False,
               pat=[('lateral', dict(c='ink')), ('shoulder', dict(c='ink'))]),
    'sej': S('sg3', 'sg2', 'sv2', 'sg3', sheen='sg1', iris='sv2', shade='sv3', scales=False,
             pat=[('lateral', dict(c='sv2'))]),
    'lyrtorsk': S('br3', 'br1', 'y1', 'br2', sheen='y1', iris='y3', shade='br2', geo=dict(barbel=False), scales=False,
                  pat=[('lateral', dict(c='br4'))]),
    'polartorsk': S('br3', 'sv2', 'sv1', 'br2', sheen='sv1', iris='sv2', shade='sv3',
                    pat=[('speckle', dict(c='br4', n=4))]),
    'rodspatta': S('br3', 'br2', 'br2', 'br2', sheen=None, iris='y3', shade='br3', low='br2',
                   pat=[('finspeck', dict(c='or2')), ('spots', dict(c='or2', n=7, rows=(.15, .85)))]),
    'kungsfisk': S('r4', 'r3', 'or1', 'r4', tail='r4', low='r3', sheen='or1', iris='y2', shade='r4', ink='r6',
                   bigeye=True, pat=[('bands', dict(n=4, c='r5', short=True))]),
    'havskatt': S('st3', 'st2', 'st1', 'st3', sheen=None, iris='y3', shade='st3',
                  geo=dict(hb=.33), pat=[('bands', dict(n=6, c='st4', depth=.95))], teeth=True),
    # ---- z9 Ishavsdjupet (1.1)
    'piggvar': S('br3', 'br2', 'br2', 'br2', geo=dict(hb=.36, wfrac=.7), sheen=None, iris='y3', shade='br3', low='br2',
                 pat=[('finspeck', dict(c='br4')), ('mottle', dict(c='br4', n=9)), ('speckle', dict(c='b1', n=9))]),
    'frostsej': S('w3', 'w1', 'n1', 'w2', sheen='n1', iris='w4', shade='n3', scales=False,
                  pat=[('lateral', dict(c='n1')), ('frost', dict(c='n1', c2='w1', n=6)), ('finedge', dict(c='n1'))]),
    'halleflundra': S('ol4', 'ol3', 'ol3', 'ol3', sheen=None, iris='y3', shade='ol4', low='ol3',
                      geo=dict(tt='notch', tail=.15, hb=.3, wfrac=None),
                      pat=[('mottle', dict(c='br4', n=9)), ('lateral', dict(c='ol2'))]),
    'norrskenstorsk': S('a5', 'a3', 'a1', 'p3', tail='p4', low='a4', sheen='a1', iris='y2', shade='p2', scales=False,
                        pat=[('aurora', dict()), ('lateral', dict(c='a1')), ('finedge', dict(c='p1'))]),
    'ishavshajen': S('gs3', 'gs2', 'gs1', 'gs3', sheen=None, iris='a2', shade='gs3', scales=False,
                     pat=[('speckle', dict(c='gs4', n=12)), ('gillslits', dict(c='gs4')), ('finedge', dict(c='a2')),
                          ('crown', dict(c='y3', c2='y1', c3='y4', big=True)),
                          ('glitter', dict(n=6, pal=['a1', 'n1', 'w1']))]),
    # ---- månadens sägenfiskar (1.2, s5): nappar bara under sin månad
    'julabborre': S('r5', 'r3', 'y1', 'g4', tail='g4', low='y3', sheen='r1', iris='y3', shade='r4', ink='r6',
                    pat=[('bands', dict(n=5, c='g5')), ('finedge', dict(c='y3')), ('crown', dict(c='y3', c2='y1', c3='y4')),
                         ('glitter', dict(n=8, pal=['y1', 'n1', 'r1']))]),
    'midvinterlax': S('n8', 'n6', 'n2', 'p4', tail='p4', sheen='n1', iris='y2', shade='n7',
                      pat=[('stars', dict(c='y1', c2='y2', n=6)), ('finedge', dict(c='y3')),
                           ('crown', dict(c='y3', c2='y1', c3='y4'))]),
    'rosenroding': S('pk3', 'pk2', 'pk1', 'r3', tail='r3', low='r2', sheen='n1', iris='y3', shade='pk3', ink='r6',
                     pat=[('spots', dict(c='n1', n=8, rows=(.15, .55))), ('lowedge', dict(c='y1')),
                          ('crown', dict(c='y3', c2='y1', c3='y4')), ('glitter', dict(n=6, pal=['pk1', 'n1', 'y1']))]),
    'islossgadda': S('w5', 'w3', 'n1', 'g3', sheen='n1', iris='y3', shade='w4',
                     pat=[('spots', dict(c='g2', n=12, rows=(.25, .75))), ('cracks', dict(c='w2', c2='n1')),
                          ('crown', dict(c='y3', c2='y1', c3='y4', big=True)), ('finedge', dict(c='n1'))]),
    # ---- vårarterna (1.2, s8): nappar bara i mars och april
    'varabborre': S('g3', 'y2', 'y1', 'or1', tail='or2', low='or2', sheen='n1', iris='r3', shade='y3', ink='inkwarm',
                    pat=[('bands', dict(n=4, c='g3')), ('sparkle', dict(c='n1', n=2)), ('finspot', dict(c='or3'))]),
    'sippmort': S('p3', 'p1', 'n1', 'p4', tail='pk3', low='y3', sheen='n1', iris='y3', shade='p2',
                  pat=[('sparkle', dict(c='y1', n=2)), ('lowedge', dict(c='y2'))]),
    'varsik': S('a5', 'sv2', 'sv1', 'a4', sheen='a1', iris='sv2', shade='sv3',
                pat=[('stripe', dict(c='a2'))]),
    'smaltoring': S('w4', 'w2', 'n1', 'w3', sheen='n1', iris='y3', shade='w3',
                    pat=[('spots', dict(c='w5', n=8, rows=(.05, .45))), ('redspots', dict(c='or2', n=3)), ('adiptip', dict(c='or2'))]),
}


def load_fish_list():
    """Läser js/fiskar.js (id, zon, form, storlek, sällsynthet)."""
    p = os.path.join(ROOT, 'js', 'fiskar.js')
    txt = open(p, encoding='utf-8').read()
    body = txt.split('const RADER = `')[1].split('`')[0]
    out = []
    for r in body.strip().split('\n'):
        f = r.split('|')
        out.append(dict(id=f[0], sv=f[1], zon=f[3], form=f[4], stl=f[5], rar=int(f[6])))
    return out


def tail_shark(fins, g, F, top, bot, frame, tail_c, glow):
    """Hajstjärt (heterocerk): lång övre flik snett uppåt bakåt, liten nedre flik."""
    ph = (bot[g.xp] - top[g.xp] + 1) / 2.0
    pcy = (top[g.xp] + bot[g.xp] + 1) / 2.0
    span = g.hb * F['span'] * (0.82 if frame == 1 else 1.0)
    for x in range(1, g.xp + 1):
        d = min(1.0, max(0.0, (g.xp + 0.5 - (x + 0.5)) / max(1, g.lt)))
        sway = 0.9 * d if frame == 1 else 0.0
        cu = (pcy - ph * 0.2) + ((pcy - ph - span * 0.72) - (pcy - ph * 0.2)) * d + sway
        tu = ph * 1.2 * (1 - d) + 1.0
        cl = tl = None
        if d <= 0.55:
            cl = (pcy + ph * 0.3) + (span * 0.4 + ph * 0.6) * (d / 0.55) + sway
            tl = ph * 0.9 * (1 - d / 0.55) + 0.8
        for y in range(g.H):
            yc = y + 0.5
            inu = abs(yc - cu) <= tu
            inl = cl is not None and abs(yc - cl) <= tl
            if not (inu or inl) or not (1 <= y <= g.H - 2):
                continue
            c = tail_c
            if glow and d > 0.35 and ((inu and abs(yc - cu) > tu - 1) or (inl and abs(yc - cl) > tl - 1)):
                c = glow
            px(fins, x, y, c)


# ------------------------------------------------------------------ stjärtar för S och M (handritade)
# (rader, index för mittraden) för ruta 0 och ruta 1; spetsen till vänster, roten till höger.
TAILS = {
    ('fork', 'S'): ((['#..',
                      '##.',
                      '.##',
                      '.##',
                      '##.',
                      '#..'], 3),
                    (['#..',
                      '###',
                      '.##',
                      '##.',
                      '#..'], 2)),
    ('round', 'S'): ((['#.',
                       '##',
                       '##',
                       '##',
                       '#.'], 2),
                     (['..',
                       '##',
                       '##',
                       '##',
                       '..'], 2)),
    ('fork', 'M'): ((['##...',
                      '###..',
                      '.###.',
                      '..###',
                      '..###',
                      '.###.',
                      '###..',
                      '##...'], 4),
                    (['.....',
                      '#....',
                      '####.',
                      '.####',
                      '.####',
                      '####.',
                      '#....'], 3)),
    ('notch', 'M'): ((['##..',
                       '###.',
                       '####',
                       '.###',
                       '.###',
                       '####',
                       '###.',
                       '##..'], 4),
                     (['....',
                       '#...',
                       '###.',
                       '####',
                       '.###',
                       '####',
                       '##..'], 3)),
}


# ------------------------------------------------------------------ geometri
def interp(cp, u):
    if u <= cp[0][0]:
        return cp[0][1]
    for (u0, k0), (u1, k1) in zip(cp, cp[1:]):
        if u <= u1:
            t = (u - u0) / (u1 - u0)
            t = (1 - math.cos(math.pi * t)) / 2
            return k0 + (k1 - k0) * t
    return cp[-1][1]


class Geo:
    pass


def geometry(form, W, H, sz, sp=None):
    F = dict(FORMS[form])
    if sp and sp.get('geo'):
        F.update(sp['geo'])
    g = Geo()
    g.W, g.H, g.sz, g.F = W, H, sz, F
    g.fs = FSCALE[sz]
    g.cy = H * F['cy']
    g.hb = H * F['hb']
    g.xn = W - 2                      # sista kroppskolumnen (nosen)
    g.lt = int(round(W * F['tail']))  # stjärtens längd
    tp = TAILS.get((F['tt'], sz))
    if tp:
        g.lt = len(tp[0][0][0])
    g.xp = 1 + g.lt                   # stjärtroten
    g.len = g.xn + 1 - g.xp
    return g


def ucol(g, x):
    return (x + 0.5 - g.xp) / g.len


def col_of(g, u):
    return int(round(g.xp + u * g.len - 0.5))


def span_at(g, x, bend=0.0):
    """(överkant, underkant) för kroppen i kolumn x (flyttal)."""
    u = ucol(g, x)
    cy = g.cy + bend * max(0.0, 0.35 - u) / 0.35
    return cy - g.hb * interp(g.F['T'], u), cy + g.hb * interp(g.F['B'], u)


def body_rows(g, x, bend=0.0):
    t, b = span_at(g, x, bend)
    rows = [y for y in range(g.H) if t <= y + 0.5 <= b]
    if not rows:
        rows = [int(round((t + b) / 2 - 0.5))]
    return [y for y in rows if 1 <= y <= g.H - 2]


# ------------------------------------------------------------------ ritaren
def tone(sp, key, default):
    return sp.get(key) or sp.get(default)


def draw_fish(fid, form, sz, frame=0):
    """wfrac (form eller art): fisken ritas smalare och läggs mot högerkanten (nosen sitter kvar där linan fäster),
    så att runda fiskar (plattfisk, stenbit) får rätt proportioner i sin storleksruta."""
    W, H = SIZES[sz]
    wf = (SPECIES[fid].get('geo') or {}).get('wfrac', FORMS[form].get('wfrac'))
    if not wf:
        return draw_fish_w(fid, form, sz, frame, W, H)
    w2 = int(round(W * wf))
    out = new(W, H)
    blit(out, draw_fish_w(fid, form, sz, frame, w2, H), W - w2, 0)
    return out


def draw_fish_w(fid, form, sz, frame, W, H):
    sp = SPECIES[fid]
    g = geometry(form, W, H, sz, sp)
    F = g.F
    rng = random.Random(fid)
    bend = 0.0
    fin_c = sp['fin']; tail_c = sp.get('tail', fin_c); low_c = sp.get('low', fin_c); dfin_c = sp.get('dfin', fin_c)
    glow = sp.get('glowfins')

    body = {}  # x -> list(rows)
    for x in range(g.xp, g.xn + 1):
        body[x] = body_rows(g, x, bend)
    top = {x: min(r) for x, r in body.items()}
    bot = {x: max(r) for x, r in body.items()}

    fins = new(W, H)    # bakom kroppen
    # --- stjärt
    tt = F['tt']
    tp = TAILS.get((tt, sz))
    if tp:
        rows_, mid = tp[frame]
        pcy = int((top[g.xp] + bot[g.xp] + 1) // 2)
        for j, r in enumerate(rows_):
            for i, ch in enumerate(r):
                if ch == '#':
                    y = pcy + j - mid
                    x = 1 + i
                    if 1 <= y <= H - 2:
                        edge = i == 0 or r[i - 1] != '#'
                        px(fins, x, y, (glow or tail_c) if (edge and glow) else tail_c)
    elif tt == 'shark':
        tail_shark(fins, g, F, top, bot, frame, tail_c, glow)
    elif tt != 'eel':
        ph = (bot[g.xp] - top[g.xp] + 1) / 2.0
        pcy = (top[g.xp] + bot[g.xp] + 1) / 2.0
        span = g.hb * F['span']
        if frame == 1:
            span *= 0.72
        for x in range(1, g.xp + 1):
            d = (g.xp + 0.5 - (x + 0.5)) / max(1, g.lt)   # 0 vid roten, 1 vid spetsen
            d = min(1.0, max(0.0, d))
            if tt == 'round':
                th = ph + (span - ph) * min(1.0, d * 1.7)
                if d > 0.6:
                    th *= math.sqrt(max(0.0, 1 - ((d - 0.6) / 0.45) ** 2))
            else:
                th = ph + (span - ph) * (d ** 0.85)
            ccy = pcy + (0.9 * d if frame == 1 else 0.0)
            for y in range(H):
                yc = y + 0.5
                if abs(yc - ccy) <= th:
                    if tt == 'fork' and d > 0.55:
                        notch = (d - 0.55) / 0.45 * th * 0.75
                        if abs(yc - ccy) < notch:
                            continue
                    if tt == 'notch' and d > 0.8 and abs(yc - ccy) < 0.6:
                        continue
                    c = tail_c
                    if abs(yc - ccy) > th - 1.0 and d > 0.35:
                        c = glow or tail_c
                    elif (y + x) % 3 == 0 and d > 0.2 and g.sz in ('L', 'XL'):
                        c = sp.get('finray', None) or shade_of(tail_c)
                    if 1 <= y <= H - 2 and x >= 1:
                        px(fins, x, y, c)
    # --- ryggfenor
    for (u0, u1, hh, style) in F['dorsal']:
        hpx = hh * g.fs
        x0, x1 = col_of(g, u0), col_of(g, u1)
        n = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x not in top:
                continue
            t = (x - x0) / n
            if style == 'spiny':
                hgt = hpx * (0.55 + 0.45 * math.sin(math.pi * min(1, t * 1.1)))
                if (x - x0) % 2 == 1:
                    hgt -= 1
            elif style == 'sail':
                hgt = hpx * (0.45 + 0.55 * min(1.0, (1 - t) * 1.6 if t > 0.35 else 0.6 + t))
            elif style == 'peak':
                hgt = hpx * (1 - t) * 1.15 if t > 0.25 else hpx * (0.45 + t * 2.2)
            elif style == 'low' or style == 'fringe':
                hgt = hpx
            else:  # soft
                hgt = hpx * (1.0 - 0.6 * t) if t > 0.2 else hpx * (0.6 + 2 * t)
            hgt = max(0, int(round(hgt)))
            for k in range(1, hgt + 1):
                y = top[x] - k
                if y >= 1:
                    c = dfin_c
                    if k == hgt and (glow or style == 'spiny'):
                        c = glow or shade_of(dfin_c)
                    px(fins, x, y, c)
    # --- fettfena
    adip = F.get('adip')
    if adip and sp.get('adip', True):
        x = col_of(g, adip)
        if top[x] - 1 >= 1:
            px(fins, x, top[x] - 1, dfin_c)
            if g.sz in ('L', 'XL'):
                px(fins, x - 1, top[x - 1] - 1, dfin_c)
    # --- analfena / bukfenor
    if F.get('anal'):
        u0, u1, hh = F['anal']
        x0, x1 = col_of(g, u0), col_of(g, u1)
        n = max(1, x1 - x0)
        for x in range(max(g.xp, x0), x1 + 1):
            t = (x - x0) / n
            hgt = int(round(hh * g.fs * (1 - 0.5 * t if tt != 'eel' else 1)))
            if F['dorsal'][0][3] == 'fringe' or tt == 'round' and False:
                hgt = max(1, hgt)
            for k in range(1, hgt + 1):
                y = bot[x] + k
                if y <= H - 2:
                    px(fins, x, y, glow if (glow and k == hgt) else low_c)
    if F.get('pelvic'):
        x = col_of(g, F['pelvic'])
        hgt = max(1, int(round(1.2 * g.fs)))
        for k in range(1, hgt + 1):
            for dx in range(0, 1 + (1 if g.sz in ('L', 'XL') else 0) + (k == 1)):
                y = bot.get(x - dx - k + 1, bot[x]) + k
                if y <= H - 2:
                    px(fins, x - dx - k + 1, y, low_c)
    # ål: fenbräm runt stjärten
    if tt == 'eel':
        for y in range(top[g.xp] - 1, bot[g.xp] + 2):
            px(fins, g.xp - 1, y, glow or fin_c)
        px(fins, g.xp - 2, int(g.cy), glow or fin_c)

    # --- kroppen: rygg, sida, buk; ljuset uppifrån vänster
    bodyl = new(W, H)
    big = g.sz in ('L', 'XL')
    xg = col_of(g, F['gill'])
    for x, rows in body.items():
        t, b = rows[0], rows[-1]
        n = b - t + 1
        u = ucol(g, x)
        vb = 0.34 if n >= 5 else 0.3
        vl = 0.68 if n >= 5 else 0.62
        for y in rows:
            v = (y + 0.5 - t) / n
            if v < vb:
                c = sp['back']
            elif v < vl:
                c = sp['side']
            else:
                c = sp['belly']
            # mjuk övergång (dithering) på större fiskar
            if False:  # Drömgården-stilen: platta ytor, ingen dither
                if abs(v - vb) < 0.07 and (x + y) % 2 == 0:
                    c = sp['back'] if v >= vb else sp['side']
                if abs(v - vl) < 0.06 and (x + y) % 2 == 0:
                    c = sp['side'] if v >= vl else sp['belly']
            px(bodyl, x, y, c)
        # undre skugga (ljuset uppifrån vänster)
        if n >= 3 and u < 0.86:
            px(bodyl, x, b, sp.get('shade', sp['side']))
    # fenor bakom, kropp framför
    im = new(W, H)
    im.alpha_composite(fins)
    im.alpha_composite(bodyl)

    # --- fjäll (L/XL): glesa mörka bågar på sidan
    if big and sp.get('scales', F['tt'] not in ('eel', 'round')):
        sc = sp.get('scalec') or shade_of(sp['side'])
        for x, rows in body.items():
            u = ucol(g, x)
            if not (0.1 < u < 0.7):
                continue
            n = len(rows)
            for y in rows[1:-2]:
                v = (y + 0.5 - rows[0]) / n
                if 0.4 < v < 0.68 and (x + 2 * (y % 2)) % 4 == 0:
                    px(im, x, y, sc)

    # --- fjällglans: en ljus rad längs sidan (strax under ryggen)
    gl = sp.get('sheen')
    if gl:
        for x in range(g.xp + 1, g.xn + 1):
            u = ucol(g, x)
            if not (0.1 < u < xg_u(g) - 0.02):
                continue
            rows = body[x]
            n = len(rows)
            if n < 3:
                continue
            y = rows[0] + max(1, int(round(n * (0.36 if n >= 5 else 0.3))))
            if (u < 0.2 or u > 0.62) and x % 2:
                continue
            px(im, x, y, gl)

    # --- huvudet: ljusare kind framför gällocket, gällocket som en båge
    gc = sp.get('gill') or shade_of(sp['side'])
    if xg in body and not F.get('nogill'):
        for x in range(xg, g.xn + 1):
            rows = body[x]
            n = len(rows)
            for y in rows:
                v = (y + 0.5 - rows[0]) / n
                if False:  # Drömgården-stilen: ingen dither mot buken
                    if get(im, x, y) == col(sp['side']) and (x + y) % 2 == 0:
                        px(im, x, y, sp['belly'])
        rows = body[xg]
        n = len(rows)
        for y in rows[1:-1]:
            v = (y + 0.5 - rows[0]) / n
            if 0.28 < v < 0.9:
                dx = -1 if v > 0.72 else 0
                px(im, xg + dx, y, gc)

    # --- mönster (på kroppen)
    ctx = dict(g=g, body=body, top=top, bot=bot, rng=rng, sp=sp, frame=frame, fins=fins)
    for name, par in sp.get('pat', []):
        if name in PRE:
            PRE[name](im, ctx, **par)

    # --- plattfisk: en mörk kant där fenbrämet möter skivan, så att brämet syns runt om
    if F.get('flateyes'):
        rimc = sp.get('rim') or shade_of(sp['back'])
        for x, rows in body.items():
            for y, dy in ((rows[0], -1), (rows[-1], 1)):
                if fins.getpixel((x, y + dy))[3] and 0.04 < ucol(g, x) < 0.82:
                    px(im, x, y, rimc)

    # --- plattfiskens ögon sitter som små knölar uppe på kanten (före konturen, så att den går runt dem)
    if F.get('flateyes'):
        for u in F['flateyes']:
            ex = col_of(g, u)
            if ex in top:
                px(im, ex, top[ex] - 1, sp['back'])
                if g.sz in ('L', 'XL'):
                    px(im, ex + 1, top[ex] - 1, sp['back'])

    # --- bröstfena
    pect(im, g, body, sp, frame, low_c, glow)

    # konturen runt allt
    ink = sp.get('ink', 'ink')
    outline(im, ink)

    # --- mönster som ligger utanför/ovanpå konturen (mossa, krona, lockbete)
    for name, par in sp.get('pat', []):
        if name in POST:
            POST[name](im, ctx, **par)

    # --- öga och mun
    eye(im, g, body, sp)
    mouth(im, g, body, sp, ink)
    if F.get('barbel') or sp.get('barbel'):
        barbel(im, g, body, sp, ink)
    if sp.get('teeth'):
        teeth(im, g, body)
    return im


def teeth(im, g, body):
    """Havskattens tänder: vita huggtänder över och under munspringan längst fram."""
    rows = body[g.xn]
    y = rows[0] + int(round((len(rows) - 1) * g.F['mouth']))
    for dx, dy in ((0, -1), (2, -1), (1, 1), (3, 1)):
        x = g.xn - dx
        if get(im, x, y + dy)[3]:
            px(im, x, y + dy, 'n1')
    px(im, g.xn + 1, y, 'n1')


def xg_u(g):
    return g.F['gill']


def shade_of(c):
    """Nästa mörkare ton i samma familj (för fenstrålar, gällock)."""
    m = re.match(r'([a-z]+)(\d)$', c)
    if not m:
        return c
    fam, n = m.group(1), int(m.group(2))
    nxt = '%s%d' % (fam, n + 1)
    return nxt if nxt in C else c


def eye(im, g, body, sp):
    F = g.F
    ex = col_of(g, F['eye'][0] - (0.03 if g.sz == 'M' else 0) - (0.05 if sp.get('bigeye') else 0))
    rows = body[ex]
    ey = rows[0] + int(round((len(rows) - 1) * F['eye'][1])) + (1 if g.sz == 'M' and F['eye'][1] > 0.2 else 0)
    if F['tt'] == 'eel' or g.sz == 'S':
        ey = max(ey, rows[0])
    iris = sp.get('iris', 'sv2'); pupil = sp.get('pupil', 'ink')
    if F.get('flateyes'):
        # två ögon bredvid varandra på ovankanten (knölen + raden under)
        for u in F['flateyes']:
            x = col_of(g, u)
            t = min(body[x])
            if g.sz in ('L', 'XL'):
                px(im, x, t - 1, 'n1'); px(im, x + 1, t - 1, iris)
                px(im, x, t, iris); px(im, x + 1, t, pupil)
            else:
                px(im, x, t - 1, iris); px(im, x, t, pupil)
        return
    if F.get('tinyeye'):
        # ishavshajens lilla ögon, med en blek lysande parasit (som hos riktiga grönlandshajar)
        px(im, ex, ey, pupil); px(im, ex - 1, ey, pupil); px(im, ex, ey - 1, iris)
        return
    if sp.get('bigeye'):
        # stort ljust öga (Isögat, Djupkungen)
        # 3×3 iris med en lodrät pupill och ett vitt blänk, mörk ring runt
        x0, y0 = ex - 1, ey - 1
        ringc = sp.get('eyering', 'ink')
        for dy in range(-1, 4):
            for dx in range(-1, 4):
                corner = dx in (-1, 3) and dy in (-1, 3)
                if corner:
                    continue
                if dx in (-1, 3) or dy in (-1, 3):
                    p = get(im, x0 + dx, y0 + dy)
                    if p[3]:
                        px(im, x0 + dx, y0 + dy, ringc)
                else:
                    px(im, x0 + dx, y0 + dy, iris)
        px(im, x0 + 1, y0 + 1, pupil)
        px(im, x0, y0, 'n1')
        return
    if g.sz == 'S':
        px(im, ex, ey, pupil)
        px(im, ex - 1, ey, iris)
    elif g.sz == 'M':
        # 2 px pupill med ljus iris bakom och ett blänk ovanför
        px(im, ex, ey, pupil); px(im, ex, ey + 1, pupil)
        px(im, ex - 1, ey, 'n1' if not sp.get('glassy') else iris); px(im, ex - 1, ey + 1, iris)
    else:
        # 2×2 pupill med iris runt och blänk
        ring = ((-1, 0), (-1, 1), (0, -1), (1, -1))
        if g.sz == 'XL':
            ring += ((2, 0), (2, 1), (0, 2), (1, 2))
        for dx, dy in ring:
            px(im, ex + dx, ey + dy, iris)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            px(im, ex + dx, ey + dy, pupil)
        px(im, ex, ey, 'n1')
        if sp.get('glassy'):
            px(im, ex + 1, ey + 1, iris)


def mouth(im, g, body, sp, ink):
    F = g.F
    rows = body[g.xn]
    y = rows[0] + int(round((len(rows) - 1) * F['mouth']))
    if len(rows) >= 2 and g.sz != 'S':
        n = 1 + int(round(F.get('mlen', 0.03) * g.len))
        for i in range(n):
            px(im, g.xn - i, y, ink)
    elif g.sz == 'S':
        px(im, g.xn, y, ink)


def barbel(im, g, body, sp, ink):
    rows = body[g.xn]
    x = g.xn - (1 if g.sz in ('S', 'M') else 2)
    y = body[x][-1] + 1
    c = sp.get('barbelc', ink)
    px(im, x, y + 1, c) if g.sz in ('L', 'XL') and y + 1 < g.H else None
    px(im, x, y, c) if y < g.H else None


def pect(im, g, body, sp, frame, c, glow):
    F = g.F
    xg = col_of(g, F['gill'])
    rows = body[xg]
    n = len(rows)
    y = rows[0] + int(round(n * 0.6))
    big = F.get('bigpect')
    L_ = {'S': 2, 'M': 3, 'L': 4, 'XL': 5}[g.sz] + (1 if big else 0)
    dy = 1 if frame == 1 else 0
    for i in range(L_):
        x = xg - 1 - i
        yy = y + (i * (1 + dy)) // 2 + (dy if i >= L_ - 1 else 0) // 2
        px(im, x, yy, c)
        if big or (g.sz in ('L', 'XL') and i < L_ - 1):
            px(im, x, yy - 1 if big else yy + 1, shade_of(c) if c == shade_of(c) else c)
    if glow:
        px(im, xg - L_, y + (L_ - 1) // 2, glow)


# ------------------------------------------------------------------ mönster
def _cols(ctx, u0=0.1, u1=0.75):
    g = ctx['g']
    return [x for x in ctx['body'] if u0 <= ucol(g, x) <= u1]


def p_bands(im, ctx, n=6, c='ink', short=False, depth=None, wide=False):
    g = ctx['g']; body = ctx['body']
    for i in range(n):
        u = 0.12 + (0.66 - 0.12) * i / max(1, n - 1)
        x = col_of(g, u)
        if x not in body:
            continue
        rows = body[x]
        m = len(rows)
        depth = depth or (0.55 if short else 0.72)
        for y in rows:
            v = (y - rows[0]) / max(1, m)
            if v < depth:
                px(im, x, y, c)
                # kilformat band: bredare upptill
                if (wide or v < depth * 0.45) and g.sz in ('L', 'XL') and x + 1 in body and (y in body[x + 1]):
                    px(im, x + 1, y, c)


def p_spots(im, ctx, c, n=10, rows=(.2, .7), front=False):
    g = ctx['g']; body = ctx['body']; rng = ctx['rng']
    cols = _cols(ctx, 0.55 if front else 0.08, 0.76 if front else 0.72)
    if g.sz == 'S':
        n = max(1, n // 2)
    placed = set()
    tries = 0
    while len(placed) < n and tries < 400:
        tries += 1
        x = rng.choice(cols)
        r = body[x]
        m = len(r)
        v = rng.uniform(*rows)
        y = r[0] + int(v * m)
        if y in (r[0], r[-1]):
            continue
        if any(abs(x - a) + abs(y - b) < 3 for a, b in placed):
            continue
        placed.add((x, y))
        px(im, x, y, c)
        if g.sz == 'XL' and rng.random() < 0.5 and (y + 1) in r[1:-1]:
            px(im, x, y + 1, c)


def p_redspots(im, ctx, c, n=4):
    g = ctx['g']; body = ctx['body']; rng = ctx['rng']
    cols = _cols(ctx, 0.2, 0.68)
    for i in range(n):
        x = cols[int((i + 0.5) / n * len(cols))]
        r = body[x]
        y = r[0] + int(len(r) * (0.45 + 0.15 * (i % 2)))
        px(im, x, y, c)
        if g.sz in ('L', 'XL'):
            for dx, dy in ((1, 0), (-1, 0), (0, -1)):
                p = get(im, x + dx, y + dy)
                if p[3] and p != col(c):
                    px(im, x + dx, y + dy, 'n1') if dx == -1 else None


def p_speckle(im, ctx, c, n=10):
    g = ctx['g']; body = ctx['body']; rng = ctx['rng']
    cols = _cols(ctx, 0.05, 0.85)
    for i in range(n):
        x = rng.choice(cols)
        r = body[x]
        y = rng.choice(r[:max(1, int(len(r) * 0.65))])
        px(im, x, y, c)


def p_mottle(im, ctx, c, n=6):
    g = ctx['g']; body = ctx['body']; rng = ctx['rng']
    cols = _cols(ctx, 0.04, 0.82)
    for i in range(n):
        x = cols[int((i + rng.random() * 0.6) / n * len(cols)) % len(cols)]
        r = body[x]
        y = r[0] + int(len(r) * rng.uniform(0.05, 0.5))
        px(im, x, y, c)
        if g.sz != 'S':
            px(im, x + 1, y, c) if (x + 1) in body and y in body[x + 1] else None
            if rng.random() < 0.6 and (y + 1) in r[:-1]:
                px(im, x, y + 1, c)


def p_marble(im, ctx, c, n=10):
    g = ctx['g']; body = ctx['body']; rng = ctx['rng']
    cols = _cols(ctx, 0.04, 0.8)
    for i in range(n):
        x = rng.choice(cols)
        r = body[x]
        y = r[0] + int(len(r) * rng.uniform(0.0, 0.7))
        for k in range(rng.randint(2, 4)):
            if (x + k) in body and y in body[x + k][1:-1]:
                px(im, x + k, y, c)
            y += rng.choice((-1, 0, 1))


def p_blotch(im, ctx, c, n=4):
    g = ctx['g']; body = ctx['body']
    for i in range(n):
        u = 0.1 + 0.6 * i / max(1, n - 1)
        x = col_of(g, u)
        if x not in body:
            continue
        r = body[x]
        y = r[0] + int(len(r) * 0.5)
        px(im, x, y, c)
        if g.sz != 'S':
            px(im, x + 1, y, c)


def p_rowspots(im, ctx, c, n=5):
    g = ctx['g']; body = ctx['body']
    for i in range(n):
        u = 0.08 + 0.72 * i / max(1, n - 1)
        x = col_of(g, u)
        if x in body:
            r = body[x]
            px(im, x, r[0] + len(r) // 2, c)


def p_stripe(im, ctx, c):
    g = ctx['g']; body = ctx['body']
    for x in _cols(ctx, 0.08, 0.76):
        r = body[x]
        if len(r) >= 4:
            px(im, x, r[0] + int(len(r) * 0.55), c)


def p_finspot(im, ctx, c):
    """Abborrens svarta fläck längst bak på den taggiga ryggfenan."""
    g = ctx['g']; F = g.F
    for (u0, u1, hh, style) in F['dorsal']:
        if style == 'spiny':
            x = col_of(g, u0 + 0.05)
            t = ctx['top'].get(x)
            if t is not None and t - 1 >= 1:
                px(im, x, t - 1, c)
                if g.sz != 'S':
                    px(im, x + 1, t - 1, c)


def p_finspeck(im, ctx, c):
    g = ctx['g']; fins = ctx['fins']
    for y in range(g.H):
        for x in range(g.W):
            if fins.getpixel((x, y))[3] and not opaque_body(ctx, x, y) and (x * 3 + y * 2) % 5 == 0:
                px(im, x, y, c)


def opaque_body(ctx, x, y):
    return x in ctx['body'] and y in ctx['body'][x]


def p_finedge(im, ctx, c):
    """Ljus kant ytterst på fenorna (fenans pixlar som gränsar till tomt)."""
    g = ctx['g']; fins = ctx['fins']
    for y in range(g.H):
        for x in range(g.W):
            if not fins.getpixel((x, y))[3] or opaque_body(ctx, x, y):
                continue
            edge = False
            for dx, dy in ((0, -1), (-1, 0), (0, 1)):
                xx, yy = x + dx, y + dy
                if not (0 <= xx < g.W and 0 <= yy < g.H) or (not fins.getpixel((xx, yy))[3] and not opaque_body(ctx, xx, yy)):
                    edge = True
            if edge and (x + y) % 2 == 0:
                px(im, x, y, c)


def p_lowedge(im, ctx, c):
    """Vit framkant på buk-/analfenor (röding)."""
    g = ctx['g']; fins = ctx['fins']; bot = ctx['bot']
    for x in ctx['body']:
        y = bot[x] + 1
        if y <= g.H - 2 and fins.getpixel((x, y))[3] and not fins.getpixel((x + 1, y))[3] if x + 1 < g.W else False:
            px(im, x, y, c)


def p_sailspots(im, ctx, c, c2):
    """Harrens segel: prickar och en färgad kant."""
    g = ctx['g']; fins = ctx['fins']; top = ctx['top']
    for x in ctx['body']:
        t = top[x]
        k = 1
        while t - k >= 1 and fins.getpixel((x, t - k))[3]:
            k += 1
        hgt = k - 1
        if hgt >= 2:
            px(im, x, t - hgt, c)                      # kant
            if hgt >= 3 and x % 2 == 0:
                px(im, x, t - 1 - (x // 2) % max(1, hgt - 2), c2)


def p_sun(im, ctx, c, c2):
    g = ctx['g']; body = ctx['body']
    x = col_of(g, 0.5)
    r = body[x]
    y = r[0] + len(r) // 2
    pts(im, [(x, y), (x - 1, y), (x, y - 1)], c)
    px(im, x - 1, y - 1, c2)


def p_sparkle(im, ctx, c, n=3):
    g = ctx['g']; body = ctx['body']; rng = ctx['rng']
    cols = _cols(ctx, 0.15, 0.7)
    for i in range(n):
        x = rng.choice(cols)
        r = body[x]
        y = r[0] + 1 + int((len(r) - 2) * rng.uniform(0, 0.5))
        if (ctx['frame'] + i) % 2 == 0 or n < 3:
            px(im, x, y, c)


def p_glitter(im, ctx, n=16, pal=None):
    g = ctx['g']; body = ctx['body']; rng = ctx['rng']
    cols = _cols(ctx, 0.05, 0.76)
    pal = pal or ['y1', 'n1', 'a2', 'p1', 'y2', 'w1']
    for i in range(n):
        x = rng.choice(cols)
        r = body[x]
        y = rng.choice(r[1:-1]) if len(r) > 2 else r[0]
        if (i + ctx['frame']) % 3 != 0:
            px(im, x, y, pal[i % len(pal)])


def p_bigsheen(im, ctx, c):
    """Bred glansrad (två rader) som blänker."""
    g = ctx['g']; body = ctx['body']
    for x in _cols(ctx, 0.2, 0.7):
        r = body[x]
        if len(r) >= 5:
            y = r[0] + int(round(len(r) * 0.4))
            px(im, x, y - 1, c) if x % 2 == 0 else None


def p_glowdots(im, ctx, c, c2, n=5, low=False):
    g = ctx['g']; body = ctx['body']
    for i in range(n):
        u = 0.12 + 0.6 * i / max(1, n - 1)
        x = col_of(g, u)
        if x not in body:
            continue
        r = body[x]
        y = r[-1] - 1 if low else r[0] + int(len(r) * 0.55)
        px(im, x, y, c2 if (i + ctx['frame']) % 2 == 0 else c)


def p_stars(im, ctx, c, c2, n=4):
    g = ctx['g']; body = ctx['body']
    us = [0.18, 0.4, 0.58, 0.3, 0.7][:n]
    vs = [0.3, 0.55, 0.25, 0.7, 0.5]
    for i, u in enumerate(us):
        x = col_of(g, u)
        if x not in body:
            continue
        r = body[x]
        y = r[0] + int(len(r) * vs[i])
        tw = (i + ctx['frame']) % 2 == 0
        px(im, x, y, c2 if tw else c)


def p_aurora(im, ctx):
    """Norrskensröding: kroppen skimrar från grönt (bak) till lila (fram) i diagonala band."""
    g = ctx['g']; body = ctx['body']
    for x, r in body.items():
        u = ucol(g, x)
        for y in r:
            p = im.getpixel((x, y))
            v = (y - r[0]) / max(1, len(r))
            k = u + (0.5 - v) * 0.25 + (0.06 if ctx['frame'] else 0)
            if k > 0.5:
                mp = {col('a5'): col('p4'), col('a3'): col('p3'), col('a1'): col('p1'), col('p2'): col('p2')}
                if p in mp and (k > 0.6 or (x + y) % 2):
                    px(im, x, y, mp[p])


def p_moon(im, ctx, c, c2):
    g = ctx['g']; body = ctx['body']
    x = col_of(g, 0.42)
    r = body[x]
    y = r[0] + 1
    # månskära (öppen åt höger)
    pts(im, [(x + 1, y), (x, y + 1), (x, y + 2), (x + 1, y + 3)], c)
    px(im, x + 2, y, c2); px(im, x + 2, y + 3, c2)


def p_reeds(im, ctx, c, c2):
    """Vassgädda: lodräta vassränder."""
    g = ctx['g']; body = ctx['body']
    for x in _cols(ctx, 0.08, 0.7):
        if x % 3 == 0:
            r = body[x]
            for y in r[1:int(len(r) * 0.75)]:
                px(im, x, y, c)
            px(im, x, r[1], c2)


def p_rivets(im, ctx, c, c2):
    g = ctx['g']; body = ctx['body']
    for x in _cols(ctx, 0.15, 0.68):
        if x % 4 == 0:
            r = body[x]
            y = r[0] + int(len(r) * 0.62)
            px(im, x, y, c)
            px(im, x + 1, y, c2)


def p_frost(im, ctx, c, c2, n=6):
    """Frost: vita kristaller längs ryggen och några på sidan."""
    g = ctx['g']; body = ctx['body']; rng = ctx['rng']
    cols = _cols(ctx, 0.05, 0.85)
    for x in cols:
        if (x * 7) % 5 < 2:
            px(im, x, body[x][0], c)
    for i in range(n):
        x = rng.choice(cols)
        r = body[x]
        y = r[0] + 1 + int((len(r) - 2) * rng.uniform(0, 0.6))
        px(im, x, y, c2)


def p_cracks(im, ctx, c, c2):
    g = ctx['g']; body = ctx['body']
    for x0 in [col_of(g, u) for u in (0.2, 0.42, 0.62)]:
        if x0 not in body:
            continue
        r = body[x0]
        y = r[0] + 1
        x = x0
        for k in range(len(r) - 2):
            if x in body and y in body[x][1:-1]:
                px(im, x, y, c)
            y += 1
            x += (1 if k % 2 == 0 else 0)
        px(im, x0 - 1, r[0] + 1, c2)


def p_xspots(im, ctx, c, n=8):
    g = ctx['g']; body = ctx['body']; rng = ctx['rng']
    cols = _cols(ctx, 0.15, 0.7)
    for i in range(n):
        x = cols[int((i + 0.3) / n * len(cols))]
        r = body[x]
        y = r[0] + 1 + (i % 2)
        px(im, x, y, c)
        if g.sz == 'XL' and i % 2 == 0:
            px(im, x + 1, y + 1, c)


def p_skeleton(im, ctx, c, c2, faint=False):
    """Genomskinlig fisk: ryggrad och revben syns igenom."""
    g = ctx['g']; body = ctx['body']
    for x in _cols(ctx, 0.0, 0.74):
        r = body[x]
        if len(r) < 3:
            continue
        ys = r[0] + int(len(r) * 0.42)
        px(im, x, ys, c)
        if not faint and x % 2 == 0 and ucol(g, x) > 0.2 and ucol(g, x) < 0.7:
            for y in range(ys + 1, r[-1]):
                px(im, x, y, c2)
        if faint and x % 3 == 0 and len(r) >= 4 and ucol(g, x) > 0.2:
            px(im, x, ys + 1, c2)


def p_armor(im, ctx, c, c2):
    """Fossilsik: pansar av rutformade benplattor (ett diagonalt nät) med ljus mitt i varje platta."""
    g = ctx['g']; body = ctx['body']
    for x in _cols(ctx, 0.02, 0.76):
        r = body[x]
        for y in r[:-1]:
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                px(im, x, y, c)
            elif (x + y) % 4 == 2 and (x - y) % 4 == 2 and y < r[0] + len(r) * 0.6:
                px(im, x, y, c2)


def p_scars(im, ctx, c, c2):
    g = ctx['g']; body = ctx['body']
    for u, ln in ((0.3, 3), (0.55, 4)):
        x = col_of(g, u)
        r = body[x]
        y = r[0] + 2
        for k in range(ln):
            if (x + k) in body and (y + k) in body[x + k][1:-1]:
                px(im, x + k, y + k, c if k % 2 == 0 else c2)


def p_adiptip(im, ctx, c):
    g = ctx['g']
    adip = g.F.get('adip')
    if adip:
        x = col_of(g, adip)
        t = ctx['top'][x]
        px(im, x, t - 1, c)


def p_lateral(im, ctx, c):
    """Sidolinjen (torskfiskar, hälleflundra): en linje längs sidan som bågnar uppåt över bröstfenan."""
    g = ctx['g']; body = ctx['body']
    for x in _cols(ctx, 0.03, 0.76):
        r = body[x]
        if len(r) < 4:
            continue
        u = ucol(g, x)
        v = 0.46 - 0.16 * max(0.0, u - 0.4) / 0.36
        px(im, x, r[0] + int(len(r) * v), c)


def p_shoulder(im, ctx, c):
    """Koljans svarta fläck på axeln (ovanför bröstfenan)."""
    g = ctx['g']; body = ctx['body']
    x = col_of(g, 0.66)
    r = body[x]
    y = r[0] + int(len(r) * 0.42)
    px(im, x, y, c)
    if g.sz in ('L', 'XL'):
        px(im, x + 1, y, c); px(im, x, y + 1, c); px(im, x + 1, y + 1, c)


def p_tubercles(im, ctx, c, c2):
    """Stenbitens knölar: tre rader ljusa knölar med mörk skugga under."""
    g = ctx['g']; body = ctx['body']
    for x in _cols(ctx, 0.08, 0.8):
        r = body[x]
        for k, v in enumerate((0.18, 0.5)):
            if (x + k * 2) % 3 == 0 and len(r) >= 4:
                y = r[0] + int(len(r) * v)
                px(im, x, y, c)
                if y + 1 in r[:-1]:
                    px(im, x, y + 1, c2)


def p_gillslits(im, ctx, c):
    """Fem gälspringor bakom huvudet (hajen)."""
    g = ctx['g']; body = ctx['body']
    x0 = col_of(g, 0.64)
    for k in range(5 if g.sz == 'XL' else 3):
        x = x0 + 2 * k
        if x not in body:
            continue
        r = body[x]
        for y in r[int(len(r) * 0.3):int(len(r) * 0.72)]:
            px(im, x, y, c)


PRE = {'lateral': p_lateral, 'shoulder': p_shoulder, 'tubercles': p_tubercles, 'gillslits': p_gillslits,
       'bands': p_bands, 'spots': p_spots, 'redspots': p_redspots, 'speckle': p_speckle, 'mottle': p_mottle,
       'marble': p_marble, 'blotch': p_blotch, 'rowspots': p_rowspots, 'stripe': p_stripe, 'finspot': p_finspot,
       'finspeck': p_finspeck, 'finedge': p_finedge, 'lowedge': p_lowedge, 'sailspots': p_sailspots, 'sun': p_sun,
       'sparkle': p_sparkle, 'glitter': p_glitter, 'bigsheen': p_bigsheen, 'glowdots': p_glowdots,
       'stars': p_stars, 'aurora': p_aurora, 'moon': p_moon, 'reeds': p_reeds, 'rivets': p_rivets,
       'frost': p_frost, 'cracks': p_cracks, 'xspots': p_xspots, 'skeleton': p_skeleton, 'armor': p_armor,
       'scars': p_scars, 'adiptip': p_adiptip}


# ---- efter konturen: saker som sticker ut
def q_moss(im, ctx, c, c2, n=4):
    """Mossa: små tofsar på ryggen som sticker upp över konturen."""
    g = ctx['g']; top = ctx['top']
    for i in range(n):
        u = 0.15 + 0.55 * i / max(1, n - 1)
        x = col_of(g, u)
        if x not in top:
            continue
        y = top[x]
        px(im, x, y, c); px(im, x, y - 1, c2 if i % 2 else c)
        if g.sz != 'S':
            px(im, x + 1, y, c2)
        if y - 2 >= 0 and i % 2 == 0:
            px(im, x, y - 2, 'inkgreen')


def q_crown(im, ctx, c, c2, c3, big=False):
    """Krona av fenor bakom huvudet (Silvergäddan, Djupkungen)."""
    g = ctx['g']; top = ctx['top']
    x0 = col_of(g, 0.64 if big else 0.68)
    # tre fenstrålar som en krona: (dx, höjd)
    spikes = [(0, 2), (1, 1), (2, 3), (3, 1), (4, 2)]
    lay_ = new(g.W, g.H)
    for dx, hgt in spikes:
        x = x0 + dx
        if x not in top:
            continue
        t = top[x]
        for k in range(1, hgt + 1):
            y = t - k
            if y >= 1:
                px(lay_, x, y, c2 if (k == hgt and hgt >= 2) else c)
        px(lay_, x, t, c3)
    outline(lay_, 'ink')
    # konturen får inte täcka kroppen
    for y in range(g.H):
        for x in range(g.W):
            p = lay_.getpixel((x, y))
            if p[3] and not (p == col('ink') and x in ctx['body'] and y in ctx['body'][x]):
                im.putpixel((x, y), p)


def q_crownsmall(im, ctx, c, c2):
    g = ctx['g']; top = ctx['top']
    x0 = col_of(g, 0.78)
    for i, hgt in enumerate([1, 0, 1, 0, 1]):
        x = x0 + i
        if x in top:
            t = top[x]
            px(im, x, t - 1, c)
            if hgt and t - 2 >= 0:
                px(im, x, t - 2, c2)


def q_horns(im, ctx, c):
    g = ctx['g']; top = ctx['top']
    for u in (0.8, 0.92):
        x = col_of(g, u)
        if x in top:
            px(im, x, top[x] - 1, c)


def q_lure(im, ctx, c, c2, stalk):
    """Lyktfiskens lockbete: ett spö från pannan som böjer sig fram över nosen, med en lysande kula."""
    g = ctx['g']; top = ctx['top']
    xn = g.xn
    xs = xn - 3
    t = top[xs]
    path = [(xs, t - 1)]
    y = t - 2
    while y > 1:
        path.append((xs, y)); y -= 1
    path += [(xs + 1, 1), (xs + 2, 1)]
    pts(im, path, stalk)
    bx = xs + 3
    sway = ctx['frame']
    for dx, dy in ((0, 1), (1, 1), (0, 2), (1, 2)):
        px(im, bx + dx, dy + sway * 0, c)
    px(im, bx, 1, c2)
    if sway:
        px(im, bx + 1, 2, c2)

def q_goldbarbel(im, ctx, c):
    g = ctx['g']; body = ctx['body']
    x = g.xn - 2
    y = body[x][-1] + 1
    px(im, x, y + 1, c)
    px(im, x - 1, y + 2, c)


def q_bumps(im, ctx, c):
    """Stenbitens knölkam längs ryggen: små knölar som sticker upp över konturen."""
    g = ctx['g']; top = ctx['top']
    for x in _cols(ctx, 0.12, 0.8):
        if x % 3 == 0:
            y = top[x]
            px(im, x, y - 1, c)
            px(im, x, y - 2, ctx['sp'].get('ink', 'ink'))
            px(im, x - 1, y - 1, ctx['sp'].get('ink', 'ink')) if not get(im, x - 1, y - 1)[3] else None
            px(im, x + 1, y - 1, ctx['sp'].get('ink', 'ink')) if not get(im, x + 1, y - 1)[3] else None


POST = {'bumps': q_bumps, 'moss': q_moss, 'crown': q_crown, 'crownsmall': q_crownsmall, 'horns': q_horns, 'lure': q_lure,
        'goldbarbel': q_goldbarbel}


# ------------------------------------------------------------------ bygg
def build(put):
    lst = load_fish_list()
    assert len(lst) >= 88, len(lst)
    zones = {}
    for f in lst:
        assert f['id'] in SPECIES, f['id']
        fr = [draw_fish(f['id'], f['form'], f['stl'], k) for k in (0, 1)]
        assert fr[0].size == SIZES[f['stl']]
        put('fish_' + f['id'], 'fish/fish_%s.png' % f['id'], fr, fps=4)
        zones.setdefault(f['zon'], []).append(fr)
    for z, frs in zones.items():
        # ruta 0 och ruta 1 bredvid varandra, ×6
        ims = []
        for fr in frs:
            pair = new(84, 18)
            for k in (0, 1):
                blit(pair, fr[k], k * 42 + (40 - fr[k].width) // 2, (16 - fr[k].height) // 2 + 1)
            ims.append(pair)
        preview('b_fish_%s' % z, ims, scale=6, cols=2, bg='#2e78ab')
