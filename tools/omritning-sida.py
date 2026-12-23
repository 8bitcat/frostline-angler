# Bygger tornsidan med före och efter: python tools/omritning-sida.py <utmapp>
import sys, os
from PIL import Image
ut = sys.argv[1]; SRC = 'tools/out/omritning'
G = [('sjo', 'Sjön', 'sjo-dag sjo-kvall sjo-natt vass djup norrskensviken'), ('djup', 'Djupsjön och fjorden', 'djupsjon djupsjon-2 fjord-dag fjord-natt fjord-djup'),
     ('fiske', 'Fisket', 'kamp-gadda kamp-torsk kamp-natt fangst fangst-natt saxar'), ('hus', 'Stugan och sjöboden', 'stuga-0 stuga-1 stuga-2 stuga-4 stuga-4-natt bod-1 bod-3 stugan sjoboden'),
     ('figur', 'Mössor och följeslagare', 'hatt-katt hatt-hund hatt-rav hatt-sal garderob'), ('karta', 'Sjökorten', 'karta karta-fjord'), ('vader', 'Väder', 'snoyra dimma var'),
     ('journal', 'Journalen och trofeerna', 'journal-1 journal-3 journal-5 journal-7 trofevagg'), ('meny', 'Kiosken, butiken och menyerna', 'kiosk butik gava uppdrag prestationer pass helg handelse vanner installningar sprak fler-spel notis paus beloning')]
fanns = 0; html = ''; nav = ''
for i, namn, sc in G:
    p = ''
    for s in sc.split():
        for k in ('fore', 'efter'):
            im = Image.open(f'{SRC}/{s}-{k}.png').convert('RGB'); im.resize((im.width * 3, im.height * 3), Image.NEAREST).save(f'{ut}/b/{s}-{k}.jpg', quality=88)
        p += f'<div class="par"><figure><img loading="lazy" src="b/{s}-fore.jpg" alt="Före"><figcaption>Före</figcaption></figure><figure><img loading="lazy" src="b/{s}-efter.jpg" alt="Efter"><figcaption class="e">Efter</figcaption></figure></div>'; fanns += 1
    nav += f'<a href="#{i}">{namn}</a> '; html += f'<section id="{i}"><h2>{namn} <span>{len(sc.split())} vyer</span></h2><div class="rad">{p}</div></section>'
Image.open('assets/logo/icon_1024.png').resize((512, 512), Image.NEAREST).save(f'{ut}/b/ikon-efter.jpg', quality=90)
if os.path.exists(f'{SRC}/ikon-fore.png'): Image.open(f'{SRC}/ikon-fore.png').convert('RGB').resize((512, 512), Image.NEAREST).save(f'{ut}/b/ikon-fore.jpg', quality=90)
html += '<section id="ikon"><h2>Appikonen <span>kommer med nästa App Store-version</span></h2><div class="rad"><div class="par"><figure><img src="b/ikon-fore.jpg" alt="Före"><figcaption>Före</figcaption></figure><figure><img src="b/ikon-efter.jpg" alt="Efter"><figcaption class="e">Efter</figcaption></figure></div></div></section>'
css = '''body{margin:0;background:#16243c;color:#fff4e2;font:16px/1.5 system-ui,sans-serif}header{background:#7a4a2c;padding:18px 20px;border-bottom:3px solid #f6c848}h1{margin:0 0 4px;font-size:22px}header p{margin:0;color:#f4dcb8;max-width:900px}
nav{position:sticky;top:0;background:#16243cee;padding:10px 12px;overflow-x:auto;white-space:nowrap;z-index:2;border-bottom:1px solid #2c4468}nav a{color:#f6c848;text-decoration:none;margin-right:14px;font-size:15px}
main{max-width:1500px;margin:0 auto;padding:12px}section{margin:0 0 28px;scroll-margin-top:52px}h2{font-size:19px;border-bottom:2px solid #2c4468;padding-bottom:4px}h2 span{font-size:13px;color:#9cb8d3;font-weight:normal}
.rad{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,460px),1fr));gap:12px}.par{display:grid;grid-template-columns:1fr 1fr;gap:8px;background:#1e3050;padding:8px;border-radius:8px}figure{margin:0}img{width:100%;height:auto;image-rendering:pixelated;border-radius:4px;display:block}figcaption{font-size:13px;color:#9cb8d3}figcaption.e{color:#a4d85c;font-weight:600}'''
open(f'{ut}/index.html', 'w', encoding='utf-8').write(f'<!doctype html><html lang="sv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ice Fishing – omritningen, före och efter</title><style>{css}</style></head><body><header><h1>Ice Fishing: Cozy Winter Lake – omritningen</h1><p>All grafik är omritad i kod i Drömgården-stilen: 88 fiskar, fiskaren med sju mössor, följeslagarna, Inga, Sigge och Torvald, himlen, isen, nio bottnar, stugan, sjöboden, sjökorten, ikonerna och alla menyer. {fanns} vyer, före till vänster och efter till höger. Du får den som självuppdatering {sys.argv[2]}.</p></header><nav>{nav}<a href="#ikon">Appikonen</a></nav><main>{html}</main></body></html>')
print(fanns, 'par')
