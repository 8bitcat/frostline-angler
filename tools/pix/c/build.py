# -*- coding: utf-8 -*-
"""Bygger om hela gränssnittsgrafiken (C): python tools/pix/c/build.py

Skriver assets/ui, assets/icons, assets/logo, assets/manifest-c.json och provbilder assets/_preview/c_*."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from cutil import new, col, px, nine, write_manifest, ASSETS, PREV, Image
import fonts, logo
import paneler as panels, ikoner as icons
from fontlib import CHARSET


def check_fonts_on_disk():
    """Oberoende kontroll: läs remsorna från disk och jämför med manifestets glyph-tabell."""
    man = json.load(open(os.path.join(ASSETS, 'manifest-c.json'), encoding='utf-8'))
    for name, f in man['fonts'].items():
        im = Image.open(os.path.join(ASSETS, f['file'])).convert('RGBA')
        assert im.height == f['h'], name
        p = im.load()
        lit = [any(p[x, y][3] for y in range(im.height)) for x in range(im.width)]
        used = [False] * im.width
        assert set(f['glyphs']) == set(CHARSET), '%s: teckenlistan stämmer inte' % name
        assert f['glyphs'][' '] == [0, f['space']]
        for ch in CHARSET[1:]:
            x, w = f['glyphs'][ch]
            assert w > 0 and x + w <= im.width, (name, ch)
            assert lit[x] and lit[x + w - 1], '%s: %r börjar/slutar inte med en tänd kolumn' % (name, ch)
            for i in range(x, x + w):
                assert not used[i], '%s: %r överlappar' % (name, ch)
                used[i] = True
        assert not [i for i in range(im.width) if lit[i] and not used[i]], name
        for x in range(im.width):
            for y in range(im.height):
                q = p[x, y]
                assert q[3] in (0, 255) and (q[3] == 0 or q[:3] == (255, 255, 255)), (name, x, y, q)
        top = f['base'] - f['cap']
        for ch in 'HEIOX':
            x, w = f['glyphs'][ch]
            rows = [y for y in range(im.height) if any(p[i, y][3] for i in range(x, x + w))]
            assert rows[0] == top and rows[-1] == f['base'] - 1, '%s: %r har fel höjd (%s)' % (name, ch, rows)
    print('typsnitt: glyph-tabellerna stämmer mot remsorna (%d tecken × %d typsnitt)' % (len(CHARSET), len(man['fonts'])))


def check_sprites_on_disk(sprites):
    for k, v in sprites.items():
        im = Image.open(os.path.join(ASSETS, v['file']))
        assert im.size == (v['w'] * v.get('frames', 1), v['h']), (k, im.size)


SPEC_SIZES = {'panel_paper': (32, 32), 'panel_wood': (32, 32), 'panel_knit': (32, 32), 'panel_ice': (32, 32),
              'panel_dark': (32, 32), 'ribbon': (48, 22), 'bubble': (32, 32), 'btn_round': (24, 24),
              'btn_round_down': (24, 24), 'dot': (7, 7), 'bar_bg': (16, 8), 'bar_fill': (16, 8), 'card': (30, 40),
              'card_today': (30, 40), 'card_taken': (30, 40), 'card_big': (30, 40), 'tension_bg': (20, 120),
              'reel_btn': (64, 40), 'reel_btn_down': (64, 40), 'star_big': (24, 24), 'star_big_empty': (24, 24)}


def check_spec(sprites):
    for k in ('green', 'terra', 'yellow', 'cream', 'blue'):
        SPEC_SIZES['btn_' + k] = SPEC_SIZES['btn_%s_down' % k] = (32, 24)
    icons16 = ('coin fish book map home kiosk shop quest friends gear gift close back arrow_l arrow_r check cross lock '
               'plus play pause retry restore info globe music sound bell heart more share star star_empty trophy clock '
               'drill line bait reel smoke aurora crown scale bucket sell hammer flag wood chart coinbag polar snow '
               'streak').split()
    for n in icons16:
        SPEC_SIZES[n] = (16, 16)
    for n in 's_coin s_fish s_star s_lock s_check s_clock s_streak s_line'.split():
        SPEC_SIZES[n] = (8, 8)
    miss = [n for n in SPEC_SIZES if n not in sprites]
    assert not miss, 'saknas: %s' % miss
    for n, (w, h) in SPEC_SIZES.items():
        assert (sprites[n]['w'], sprites[n]['h']) == (w, h), (n, sprites[n]['w'], sprites[n]['h'])
    print('spec: alla %d namn finns med rätt storlek' % len(SPEC_SIZES))


def mock(ui, ic, lg, man):
    """Provbild 234×506 (iPhone i spelpixlar): titel, journalpanel, knappar och vinstruta med alla tre typsnitten."""
    W, H = 234, 506
    im = new(W, H, col('n9'))
    for y in range(H):
        c = 'n9' if y < 150 else ('n8' if y < 330 else 'n7')
        for x in range(W):
            px(im, x, y, c)
    for k in range(60):
        px(im, (k * 53) % W, (k * 97) % 300, 'n4')
    fs, fm, fb = fonts.load('font_small'), fonts.load('font_med'), fonts.load('font_big')

    def n(name, x, y, w, hh):
        im.alpha_composite(nine(ui[name], man[name]['slice'], w, hh, bool(man[name].get('tile'))), (x, y))

    TXT = {'green': 'ink', 'terra': 'n1', 'yellow': 'ink', 'cream': 'ink', 'blue': 'n1'}

    def btn(kind, x, y, w, hh, label, icon=None, down=False):
        n('btn_%s%s' % (kind, '_down' if down else ''), x, y, w, hh)
        font = fb if hh >= 26 else fm
        dy = 2 if down else 0
        iw = 19 if icon else 0
        cx = x + (w - iw - font.width(label)) // 2
        mid = y + (hh - 4) // 2 + dy
        if icon:
            im.alpha_composite(ic[icon], (cx, mid - 8)); cx += iw
        font.draw(im, cx, mid - font.cap // 2, label, TXT[kind])

    def panel(kind, x, y, w, hh, title=None):
        n(kind, x, y, w, hh)
        if title:
            tw0 = min(w - 30, fb.width(title) + 22)
            n('panel_wood', x + (w - tw0) // 2, y - 9, tw0, 24)
            fb.draw_shadow(im, x + w // 2, y - 3, title, 'n1', 'inkwarm', 'c')

    # HUD på mörk panel
    n('panel_dark', 4, 6, 226, 22)
    im.alpha_composite(ic['coin'], (8, 9)); fm.draw(im, 26, 13, '1 234', 'n1')
    im.alpha_composite(ic['book'], (66, 9)); fm.draw(im, 84, 13, '12/45', 'n1')
    im.alpha_composite(ic['streak'], (120, 9)); fm.draw(im, 138, 13, 'Dag 4', 'n1')
    im.alpha_composite(ui['btn_round'], (203, 5)); im.alpha_composite(ic['gear'], (207, 8))
    im.alpha_composite(ui['dot'], (220, 3))
    im.alpha_composite(lg, ((W - lg.width) // 2, 34))
    # journalpapper med rubrikskylt
    panel('panel_paper', 10, 116, 214, 170, 'Journal')
    fm.draw(im, W // 2, 136, 'Frostline Angler – Journal 12/45', 'ink', 'c')
    fs.draw(im, W // 2, 148, 'Sälj fångsten • 1 234 mynt • ÅÄÖ åäö', 'n6', 'c')
    fb.draw(im, W // 2, 158, 'Röding ÅÄÖ åäö', 'r5', 'c')
    btn('yellow', 26, 178, 182, 30, 'Sälj fångsten', 'sell')
    btn('green', 26, 213, 88, 22, 'Fiska', 'play')
    btn('blue', 120, 213, 88, 22, 'Kartan', 'map', down=True)
    btn('terra', 26, 239, 88, 22, 'Butik', 'shop')
    btn('cream', 120, 239, 88, 22, 'Stugan', 'home')
    n('bar_bg', 26, 268, 120, 8); n('bar_fill', 27, 268, 80, 8)
    fs.draw(im, 152, 270, '30/45 arter', 'ink')
    # ikonrad på stickat
    panel('panel_knit', 10, 294, 214, 40)
    xs = 22
    for k, name in enumerate(('home', 'kiosk', 'quest', 'friends', 'aurora', 'trophy', 'gift', 'more')):
        im.alpha_composite(ui['btn_round' + ('_down' if k == 2 else '')], (xs + k * 25, 302))
        im.alpha_composite(ic[name], (xs + k * 25 + 4, 305 + (2 if k == 2 else 0)))
    # vinstruta på is med banderoll
    n('panel_ice', 12, 350, 210, 96)
    n('ribbon', 40, 342, 154, 22)
    fb.draw_shadow(im, W // 2, 346, 'Ny art!', 'n1', 'r6', 'c')
    for k in range(3):
        im.alpha_composite(ic['star_big' if k < 2 else 'star_big_empty'], (80 + k * 25, 368))
    fm.draw(im, W // 2, 398, 'Silvergäddan – 3,4 kg ★ rekord!', 'ink', 'c')
    btn('yellow', 30, 414, 84, 22, 'Nästa', 'arrow_r')
    btn('cream', 120, 414, 84, 22, 'Igen', 'retry')
    # pratbubbla
    n('bubble', 20, 452, 194, 40)
    fm.draw(im, 30, 458, 'Hej! Jag heter Inga.', 'ink')
    fm.draw(im, 30, 469, '«Sälj fångsten hos mig» – 2×!', 'ink')
    im.resize((W * 3, H * 3), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'c_prov_meny.png'))

    # sida 2: gåvokort, spänningsmätare, RULLA IN och små ikoner
    W2, H2 = 234, 250
    im = new(W2, H2, col('n7'))
    panel('panel_paper', 8, 12, 218, 104, 'Dagens gåva')
    for k, nm in enumerate(('card_taken', 'card_taken', 'card_today', 'card', 'card', 'card', 'card_big')):
        x = 14 + k * 30; y = 30
        im.alpha_composite(ui[nm], (x, y))
        if nm != 'card_taken':
            im.alpha_composite(ic[('coin', 'bait', 'gift', 'coin', 'drill', 'coinbag', 'crown')[k]], (x + 7, y + 8))
            fs.draw(im, x + 15, y + 27, ('+50', '+1', '?', '+80', '+1', '+200', '?')[k], 'ink', 'c')
        fs.draw(im, x + 3, y + 3, str(k + 1), 'n4' if nm == 'card_taken' else 'a6')
    fs.draw(im, W2 // 2, 76, '3 dagar i rad • frysskydd 1', 'ink', 'c')
    for k, nm in enumerate(('s_coin', 's_fish', 's_star', 's_lock', 's_check', 's_clock', 's_streak', 's_line')):
        im.alpha_composite(ic[nm], (24 + k * 24, 90)); fs.draw(im, 34 + k * 24, 91, str(k), 'ink')
    im.alpha_composite(ui['tension_bg'], (200, 124))
    rect_y = 130
    im.alpha_composite(ui['reel_btn'], (40, 140)); im.alpha_composite(ui['reel_btn_down'], (110, 140))
    fs.draw(im, 72, 186, 'HÅLL: RULLA IN', 'n1', 'c'); fs.draw(im, 142, 186, '(nedtryckt)', 'n3', 'c')
    n('panel_wood', 10, 200, 180, 40)
    fb.draw_shadow(im, 100, 206, 'Morfars stuga', 'n1', 'inkwarm', 'c')
    fm.draw(im, 100, 225, 'Steg 2 av 4: Fönster', 'y1', 'c')
    im.resize((W2 * 3, H2 * 3), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'c_prov_meny2.png'))


def main():
    sprites = {}
    fman = fonts.build(); fonts.previews()
    po, pman = panels.build(); panels.previews(po, pman)
    io, iman = icons.build(); icons.previews(io)
    lg, icn, lman = logo.build(); logo.previews(lg, icn)
    for part in (pman, iman, lman):
        for k in part:
            if k in sprites:
                raise ValueError('dubbelt namn ' + k)
        sprites.update(part)
    write_manifest('c', {'sprites': sprites, 'fonts': fman, 'appicon': 'logo/icon_1024.png'})
    check_fonts_on_disk()
    check_sprites_on_disk(sprites)
    check_spec(sprites)
    ai = Image.open(os.path.join(ASSETS, 'logo', 'icon_1024.png'))
    assert ai.mode == 'RGB' and ai.size == (1024, 1024), (ai.mode, ai.size)
    a1 = Image.open(os.path.join(ASSETS, 'logo', 'icon_180.png')); assert a1.size == (180, 180) and a1.mode == 'RGB'
    sp = Image.open(os.path.join(ASSETS, 'logo', 'splash.png')); assert sp.size == (2732, 2732) and sp.mode == 'RGB'
    mock(dict(po), dict(io), lg, pman)
    print('klart: %d bilder i sprites, %d typsnitt, appikon %s %s' % (len(sprites), len(fman), ai.mode, ai.size))


if __name__ == '__main__':
    main()
