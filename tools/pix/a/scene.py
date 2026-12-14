# -*- coding: utf-8 -*-
"""Översiktsbilder: en hel skärm (234×506) satt ihop av miljögrafiken, dag, skymning och natt."""
from lib import *
from sky import nightify
from cabin import CHIMNEY, SMOKEHOUSE

SW, SH = 234, 506


def screen(reg, mode='day', t=0):
    I = reg.images
    fr = lambda n, i=0: reg.frame(n, i)
    im = new(SW, SH, col('ink'))
    night = mode == 'night'
    sky = {'day': 'sky_day', 'eve': 'sky_eve', 'night': 'sky_night'}[mode]
    for x in range(0, SW, 8):
        paste(im, I[sky], x, 0)
    if mode != 'day':
        st = fr('stars', t % 2)
        for y in (0, 64):
            for x in range(0, SW, 64):
                lay = st if (mode == 'night' or y == 0) else new(64, 64)
                paste(im, lay, x, y)
    if night:
        au = fr('aurora', t % 6)
        for x in (-20, 108, 236):
            paste(im, au, x, 14)
    for x in range(-10, SW, 128):
        paste(im, I['hills'], x, 104)
    shore = I['shore_night' if night else 'shore']
    for x in range(-40, SW, 128):
        paste(im, shore, x, 106)
    cab = fr('cabin_n3' if night else 'cabin_3')
    kio = fr('kiosk_n' if night else 'kiosk')
    cx, kx = 64, 184
    foot(im, cab, cx, 150)
    foot(im, kio, kx, 150)
    # rök ur skorstenarna
    sm = fr('smoke', t % 6)
    if night:
        sm = nightify(sm, 'n4')
    foot(im, sm, cx - 40 + CHIMNEY[0], 150 - 60 + CHIMNEY[1])
    foot(im, fr('smoke', (t + 3) % 6) if not night else nightify(fr('smoke', (t + 3) % 6), 'n4'),
         cx - 40 + SMOKEHOUSE[0], 150 - 60 + SMOKEHOUSE[1])
    # isen
    ice = new(SW, 46)
    for x in range(0, SW, 32):
        paste(ice, I['ice_top'], x, 0)
    items = new(SW, 70)
    # hål och saxar (y relativt isens överkant 150 → +10 för marginal)
    holes = [(40, 176, 'hole', 0), (92, 172, 'hole', 1), (150, 178, 'hole', 2), (204, 174, 'hole_mark', 0)]
    for (x, y, n, f) in holes:
        foot(items, fr(n, f), x, y - 150 + 10 + 5)
    foot(items, fr('tipup', 0), 92, 172 - 150 + 10)
    foot(items, fr('tipup', 2), 150, 178 - 150 + 10)
    foot(items, I['bucket'], 22, 182 - 150 + 10)
    if night:
        ice = nightify(ice, 'n5')
        items = nightify(items, 'n5')
    # vatten
    wtr = I['water_z1']
    for x in range(0, SW, 8):
        paste(im, wtr, x, 206)
        last = wtr.crop((0, 239, 8, 240))
        for y in range(206 + 240, SH):
            paste(im, last, x, y)
    if night:
        dark = new(SW, SH - 206, A('n9', 110))
        im.alpha_composite(dark, (0, 206))
    paste(im, I['rays'], 40 - 32, 204)
    for x in range(0, SW, 128):
        paste(im, I['floor_z1'], x, SH - 72)
    for (x, f) in ((120, 0), (200, 2), (10, 1)):
        foot(im, fr('weed', (f + t) % 4), x, SH - 8)
    edge = new(SW, 12)
    for x in range(0, SW, 32):
        paste(edge, I['ice_edge'], x, 0)
    if night:
        edge = nightify(edge, 'n5')
    paste(im, ice, 0, 150)
    paste(im, edge, 0, 196)
    paste(im, items, 0, 140)
    # snöflingor
    rnd = random.Random(3 + t)
    for i in range(18):
        f = fr('snow', i % 3)
        paste(im, f if not night else nightify(f, 'n3'), rnd.randrange(SW), rnd.randrange(0, 150))
    return im


def previews(reg):
    a = screen(reg, 'day')
    b = screen(reg, 'eve')
    c = screen(reg, 'night')
    sheet = new(SW * 3 + 8, SH, col('ink'))
    paste(sheet, a, 0, 0); paste(sheet, b, SW + 4, 0); paste(sheet, c, 2 * SW + 8, 0)
    save_prev('a_screen', sheet, 2)
    save_prev('a_screen_day', a, 3)
    save_prev('a_screen_night', c, 3)
    gif('a_screen_night', [screen(reg, 'night', t) for t in range(6)], scale=2, ms=330, bg='#14213d')
