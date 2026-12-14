# Frostline Angler – grafikspec (2026-12-14)

Grafiken säljer spelet i skärmbilderna: hellre få saker som är riktigt fina än många slarviga.

## Spelet

Ett mysigt isfiskespel på iPhone, **stående skärm**. Du ärver morfar Torvalds lilla röda isstuga vid den frusna
**Norrsjön**. Du sitter på en hink vid ditt pimpelhål i **morfars stickade röd-vita mössa** och mörkblå täckjacka,
borrar hål i isen, sätter ut **saxar** (små träkors med en röd flagga som fälls upp när det nappar) och drar upp fiskar
som simmar under isen. Fisken säljs i **strandkiosken** (kioskägaren **Inga**, en glad äldre dam med glasögon och
grå knut) och stugan byggs ut i steg. Vissa kvällar dansar **norrskenet** i grönt och lila, och då nappar de sällsynta
arterna, till exempel sägenfisken **Silvergäddan**.

**Känslan:** kallt men mysigt. Krispig vit och blå snö, mörkblå polarnatt med stjärnor, gröna och lila norrskensband,
varmt gult ljus från stugans fönster, röd stuga med rökande skorsten, granar i snö, fiskar i genomskärning under isen
med fjällglans. 16-bitarsstil (SNES-eran), mjuka former, **sedd från sidan**. **Helt egen grafik**: inga figurer,
logotyper eller motiv från något befintligt spel.

## Teknik (gäller alla)

- Spelet ritar i en canvas med **heltalsskala** (×3–×8), utan utjämning. Skärmen är ca **206–264 px bred och 330–510
  px hög** i spelpixlar (iPhone: ~234 × 506).
- **PNG med alfakanal, rena pixlar.** Alfa är 0 eller 255, utom där det står «halvgenomskinlig».
- **Kontur:** mörk färgad kontur, aldrig ren svart: `ink` #14213d på det mesta, `inkwarm` på trä/hud, `inkgreen` på
  granar. Ljuset kommer **uppifrån vänster**. 3–4 toner per yta, lite dithering där det passar.
- **Paletten** står i `tools/pix/common.py` (`P`, kring konceptets #14213d #4a6fa5 #e8f1f7 #ff6b4a #7cf2b5). Håll dig
  till den. Enstaka mellantoner får läggas till i din egen kod. **Ändra inte `common.py`.**
- Skriv **generatorskript i Python** (Pillow) i din egen mapp `tools/pix/<a|b|c>/` med en `build.py` som gör om allt.
  Överst: `import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))` och
  `from common import *` (funktionerna `new px rect grid outline strip save preview write_manifest`).
- Allt hamnar under `D:\GamesProjects\frostline-angler\assets\<mapp>\`. Du skriver **din egen manifestfil**
  `assets/manifest-<a|b|c>.json` med `write_manifest`. Rör inte de andras mappar eller manifest.
- **Animationer är vågräta remsor**: alla bildrutor lika breda, i en PNG. Manifestet säger `w`, `h`, `frames`, `fps`
  och ev. `anims` (`{"namn": [första ruta, antal rutor, fps]}`).
- **Granska ditt eget arbete:** spara översiktsbilder med `preview(...)` (förstorade, i `assets/_preview/`) och
  **titta på dem med Read-verktyget**. Rätta det som ser fel ut och titta igen. Minst två granskningsvarv per grupp.
  För animationer: kontrollera att rörelsen är mjuk och att figuren inte hoppar.
- Inga texter i bilderna (texten ritas av spelet), utom logotypen.
- Namnen i tabellerna nedan är **exakt** de namn spelets kod använder (nyckeln i `sprites` i manifestet). Lägg inte
  till prefix. Storlekarna är bindande (±0 px), eftersom koden placerar bilderna efter dem.
- Teknisk förlaga (bara för hur koden kan se ut, **inte** för utseendet): `D:\GamesProjects\raingutter-gardens\tools\pix\`.

### Manifestformat

```json
{ "sprites": { "namn": { "file": "bg/sky_day.png", "w": 8, "h": 180, "frames": 1, "fps": 1 } },
  "fonts": { … bara C … }, "zones": { … bara A … }, "anchors": { … bara B … } }
```

---

## A. Miljön – `tools/pix/a/`, `assets/manifest-a.json`

Skärmens lager uppifrån och ned (iPhone 234 × 506): himmel 0–150, stranden med stuga och kiosk står på y ≈ 150 (deras
fotpunkt), isen (snöyta) 150–196, isflakets kant 196–206, vattnet under isen 206 och nedåt, sjöbotten längst ned.

### A1. Himmel och strand – `assets/bg/`

| Namn | Storlek | Beskrivning |
|---|---|---|
| `sky_day` | 8×160 | Klar vinterdag: ljust blå (`n4`/`w3`) överst → nästan vit (`n2`) mot horisonten. Kaklas i sidled |
| `sky_eve` | 8×160 | Skymning: djupblå (`n7`) överst → rosa/korall (`r2`) och guld (`y2`) mot horisonten |
| `sky_night` | 8×160 | Polarnatt: `ink2`/`n9` överst → `n8`/`n7` mot horisonten. Dithering tillåten |
| `stars` | 64×64 × 2 | Glesa stjärnor (1 px, några 3 px kors) på genomskinligt; ruta 2 = några blinkar. Kaklas |
| `aurora` | 128×64 × 6 | **Norrskenet**: mjuka, vågiga gardinband i grönt (`a2`–`a5`) med lila (`p2`–`p4`) kant upptill, lodräta strålar. **Halvgenomskinligt** (alfa 60–200). 6 rutor som böljar långsamt (loop). Kaklas i sidled utan söm |
| `hills` | 128×40 | Avlägsna snöiga kullar och skog i silhuett (`n5`/`n6`), genomskinligt ovanför. Kaklas |
| `shore` | 128×44 | Närmare strand: granar i snö (`f1`–`f4` med vita snölock), en snövall som stranden. Nederkanten (y 40–43) är snö som möter isen. Genomskinligt ovanför trädtopparna. Kaklas |
| `shore_night` | 128×44 | Samma som `shore` i nattfärger (mörkare, blåare, snön `n5`/`n6`) |
| `cabin_0` … `cabin_4` | 80×60 | **Morfars stuga i fem steg** (fotpunkt = nederkant mitten). 0: liten sliten röd stuga, en kall skorsten, igensnöat fönster, en planka saknas. 1 **Kaminen**: hel, skorstenen ryker (röken är eget sprite), fönstret har lite ljus. 2 **Fönster**: ett stort spröjsat fönster med varmt gult ljus (`y2`), lykta vid dörren. 3 **Rökeri**: ett litet rökeri (grått trähus med plåtskorsten) bredvid stugan. 4 **Fiskeläge**: allt det och en kort brygga av trä ut på isen, en flaggstång med röd vimpel, en vedstapel, en liten båt uppdragen under snö. Röd falu-färg (`r3`–`r5`), vita knutar, snö på taket |
| `cabin_n0` … `cabin_n4` | 80×60 | Samma fem i nattljus (mörkare väggar, fönstren lyser starkare och kastar gult ljus på snön) |
| `smoke` | 12×28 × 6 | Mjuk grå-vit rök som ringlar uppåt (loop, `n2`–`n4`, halvgenomskinlig i toppen) |
| `kiosk` | 52×48 | **Strandkiosken**: liten trä-kiosk med randig markis (röd/vit), lucka med disk, en träfisk som skylt på taket, en hink med is och en hylla med rökt fisk. Fotpunkt nederkant mitten |
| `kiosk_n` | 52×48 | Samma på natten med lysande lykta och upplyst lucka |
| `snow` | 4×4 × 3 | Snöflinga (vit), tre varianter (bildrutor) – spelet strör ut dem |

### A2. Isen och hålen – `assets/ice/`

| Namn | Storlek | Beskrivning |
|---|---|---|
| `ice_top` | 32×46 | **Isens yta sedd lite uppifrån**: snö (`n1`–`n3`) med lätta drivor, några blanka blå isfläckar (`w2`) och spår av skidor/fotsteg. Kaklas i sidled utan söm |
| `ice_edge` | 32×12 | **Isflakets kant i genomskärning** (undersidan av isen mot vattnet): tjock blåvit is (`w1`–`w3`) med luftbubblor och sprickor, ojämn underkant (istappar, 1–4 px). Kaklas |
| `hole_mark` | 26×10 | Ett ställe där man kan borra: en svag oval i snön (snön lite nedtrampad) med ett litet streck-kors. Fotpunkt = mitten |
| `hole` | 26×10 × 3 | **Borrat hål**: svart-blått vatten (`w6`/`w7`) i en oval, en vit/blå isring runt, iskross runt kanten. Ruta 1–2: vattnet krusar sig (loop) |
| `hole_new` | 26×14 × 5 | Hålet borras upp: iskross som sprutar upp och blir ett hål (spelas en gång) |
| `tipup` | 18×26 × 4 | **Saxen** (passiv lina): ett litet träkors över hålet med en spole och en röd flagga på en fjäder. Ruta 0: flaggan nere (väntar). Ruta 1–3: flaggan uppe och vajar (fångst väntar, loop 1–3). Fotpunkt = mitten av hålet (nederkant) |
| `tipup_frozen` | 18×26 | Saxen när fångsten står still (taket nått): frost och små istappar på flaggan, flaggan uppe |
| `bucket` | 14×14 | Hinken spelaren sitter på / fångsthinken (plåt, lite fiskstjärt som sticker upp) |

### A3. Under isen – `assets/water/`

Vattnet ritas som en lodrät övergång (spelet kaklar den) och en botten per zon längst ned.

| Namn | Storlek | Beskrivning |
|---|---|---|
| `water_z1` … `water_z6` | 8×240 | Vattnets färg uppifrån och ned. z1 Grundet: ljust grönblått (`w3`→`w5`). z2 Vassen: grönare (`a5`/`g4` i `w5`). z3 Djupet: mörkt (`w5`→`w7`→`ink2`). z4 Silverviken: blått med silverskimmer (`w4`→`n7`). z5 Kallkällan: klart isblått (`w2`→`w5`). z6 Avgrunden: nästan svart med lila (`n9`→`p5`-ton) |
| `floor_z1` … `floor_z6` | 128×72 | Sjöbotten (genomskinligt ovanför, kaklas utan söm): z1 sand med småsten och en snäcka. z2 dy med höga vassrör och näckrosstjälkar som går upp ur bild (40–70 px höga, gröna/bruna). z3 stora mörka stenblock. z4 silversand med glittrande stenar och lite frostiga växter. z5 blå iskristaller och en kallkälla som bubblar. z6 mörk klippkant med lysande små växter (`a3`/`p3`) |
| `rays` | 64×120 | Halvgenomskinliga ljusstrålar som faller ned genom vattnet från hålet (ljusare upptill) |
| `weed` | 12×40 × 4 | Vattenväxt som vajar (loop), grön |

### A4. Sjökartan – `assets/map/`

| Namn | Storlek | Beskrivning |
|---|---|---|
| `map_bg` | 232×320 | **Morfars sjökort** på gammalt papper: överst **Norrsjön** (stor sjö), en å som rinner ned till **Djupsjön** (mindre, längre ned). Stränder med granar, stugan (liten röd prick med rök) vid Norrsjöns sydstrand, en kompassros, små vågor/isrutor. Norrsjön har fyra tydliga zoner (grunt vid stranden, vass i en vik, djupt i mitten, en vik i norr som glittrar), Djupsjön två (källan och avgrunden). Inga texter. De mittersta 200 px är viktigast (sidorna kan beskäras) |
| `map_pin` | 16×20 × 2 | Kartnål/flagga för en zon (ruta 1 = vald, lyser) |
| `map_lock` | 14×16 | Hänglås för en låst zon |

Manifest-tillägg: `"zones": { "z1": [x, y], … "z6": [x, y] }` = varje zons nål (fotpunkt) i `map_bg`.

---

## B. Figurerna och fiskarna – `tools/pix/b/`, `assets/manifest-b.json`

### B1. Fiskaren – `assets/chars/`

Fiskaren sitter **på en hink**, vänd **åt höger** mot hålet, med morfars stickade mössa (röd med vita mönsterrader och
vit tofs), mörkblå täckjacka, ljusa vantar, mörka byxor och kängor. Rundad, söt, 16-bitars. Spöet är ett kort
pimpelspö (30 cm) som pekar snett ned åt höger mot hålet.

`angler` = **32×36**, en remsa med alla animationer (`anims`):
- `idle` 4 rutor, 3 fps: andas, mössans tofs gungar, spöet stilla
- `jig` 4 rutor, 6 fps: små ryck med spöet (pimplar)
- `reel` 4 rutor, 10 fps: vevar på rullen, spöet böjt nedåt
- `cheer` 4 rutor, 6 fps: står upp och håller upp händerna glatt (fisken ritas av spelet)
- `drill` 4 rutor, 10 fps: står och vevar en isborr ned i isen till höger

Manifest-tillägg `"anchors": { "angler": { "tip": [x, y], "feet": [x, y] } }`: spöspetsen (där linan börjar) i
`idle` och var fötterna/hinken står (fotpunkten). Spelet ställer figuren så att `feet` står på isen och drar linan från
`tip` ned i hålet.

| Namn | Storlek | Beskrivning |
|---|---|---|
| `inga_happy`, `inga_neutral`, `inga_think`, `inga_wow` | 40×40 | **Inga** i kiosken (bröstbild): rund glad äldre dam, runda glasögon, grått hår i knut, röd sjal och stickad tröja. Ansiktsuttryck enligt namnet. Används i guiden och i rutor |
| `torvald` | 40×40 | Ett gammalt inramat foto av morfar Torvald (vitt skägg, samma mössa, pipa) i en träram – för stugans skärm |

### B2. Fiskarna – `assets/fish/`

**60 arter**, listan står i `js/fiskar.js` (id, namn, form, storlek, sällsynthet, zon). Rita dem med **en egen
parametrisk fiskritare** (kroppsform + färger + mönster per art), så att alla blir enhetliga och fina. Varje fisk:
- `fish_<id>` (t.ex. `fish_abborre`), **vänd åt höger** (huvudet åt höger), 2 rutor (ruta 1 = stjärten svänger), fps 4.
- Storlek efter kolumnen storlek: **S 16×8, M 24×10, L 32×12, XL 40×16** (fisken fyller rutan nästan helt).
- Formerna: `perch` (hög rygg, taggig ryggfena, tvärband), `roach` (oval, silvrig, röda fenor), `pike` (lång, platt nos,
  fläckig), `bream` (mycket hög och platt), `trout` (torped, prickar, fettfena), `burbot` (lång, avsmalnande, skäggtöm),
  `eel` (mycket lång och smal), `sculpin` (stort platt huvud, stora bröstfenor), `minnow` (liten smal), `zander` (lång,
  taggig ryggfena, glasögon), `grayling` (stor segelryggfena), `whitefish` (smal, silvrig, litet huvud), `char` (som
  öring men röd/orange buk), `salmon` (stor silvrig torped).
- Verkliga arter i verkliga färger (abborre grön-gul med mörka band och röda fenor, gädda grön med ljusa fläckar …).
  **Fantasiarterna** (sällsynthet 3–5) ska synas vara speciella: guldabborre i guld, solmört rosa-orange glöd,
  mossmört med mossa, lyktröding med lysande prickar, järngös stålgrå, frostsik med frost, stjärnmört med
  stjärnprickar, norrskensröding med grön-lila skimmer, månabborre blek med månskära, isögat med stort ljusblått öga,
  glimmerlax glittrar, polarlake vit, **Silvergäddan** lysande silver med glans och en liten krona av fenor,
  kristallsik genomskinligt blå, blåharr blå, glaciärlax isblå, köldål vitblå, lyktfisk med lysande lockbete, djupål
  mörk, skuggöring nästan svart, spökmört halvt genomskinlig (alfa 255 men blek), fossilsik med pansarplattor, urgädda
  mossgrön och ärrad, **Djupkungen** enorm mörk lake med gyllene ögon och kronlika fenor.
- Fjällglans: en ljus rad (1 px) längs ryggen/sidan.
- Granska alla 60 i en översiktsbild per zon (förstorad ×6).

### B3. Saker och effekter – `assets/items/`, `assets/fx/`

| Namn | Storlek | Beskrivning |
|---|---|---|
| `bait_mask`, `bait_raka`, `bait_blank`, `bait_jigg`, `bait_fluga` | 16×16 | Betena: mask (rosa), räka (orange), blänke (silverskeda), glimmerjigg (gul-grön med glitter), norrskensfluga (grön-lila fluga som lyser) |
| `drill_hand`, `drill_iron`, `drill_steel`, `drill_polar` | 16×16 | Isborrar: handborr (trä och enkel stålspiral), järnborr (mörk), stålborr (blank), polarborr (blå-vit med guldkant) |
| `reel_1`, `reel_2`, `reel_3` | 16×16 | Rullar: enkel trärulle, metallrulle, guldrulle |
| `lure` | 5×9 × 2 | Kroken med bete i vattnet (spelet ritar linan) – ruta 2 vickar |
| `fx_splash` | 24×16 × 6 | Plask när fisken dras upp ur hålet (vitt/blått, stänk uppåt, spelas en gång) |
| `fx_bubble` | 6×6 × 4 | Liten luftbubbla som stiger (loop) |
| `fx_sparkle` | 9×9 × 4 | Glimt (vit/guld) för sällsynta fiskar och belöningar |
| `fx_star` | 12×12 × 4 | Stjärna som flyger (journalens stjärnor) |
| `fx_coin` | 8×8 × 4 | Mynt som snurrar (guld, `y2`–`y5`) |
| `fx_ripple` | 20×6 × 4 | Ring på vattnet i hålet när det nappar (spelas en gång) |
| `fx_snap` | 16×16 × 4 | Linan brister: ett vitt «pling»-streck som sprätter |

---

## C. Gränssnittet – `tools/pix/c/`, `assets/manifest-c.json`

Menyerna ska se ut som saker ur stugan och isfisket: **stickade mönster** (röd/vit, som mössan), **hyvlade
plankor**, **gammalt journalpapper** med blå linjer, **frostig is** och **norrskensgrönt**. Inget får likna Raingutter
Gardens (växthus/fröpåsar) eller något annat spel.

### C1. Typsnitt – `assets/ui/font_small.png`, `font_med.png`, `font_big.png`

Tre egna pixeltypsnitt med **alla tecken** i listan: `A–Z a–z 0–9 ÅÄÖ åäö É é Ü ü` och
`! " # % & ' ( ) * + , - . / : ; < = > ? @ [ ] _ « » • … – — ’ ‘ “ ” × ° ★ ♥`. Glyferna ligger i en rad i PNG:en
(vitt på genomskinligt; spelet färgar dem). Manifestet: `"fonts": { "font_small": { "file": "ui/font_small.png",
"h": <bildhöjd>, "base": <baslinjens y>, "cap": <versalhöjd>, "lh": <radavstånd>, "space": <mellanslag>,
"glyphs": { "A": [x, bredd], … } } }`.
- `font_small`: versalhöjd **5**, radavstånd 8. Läsbar i små etiketter.
- `font_med`: versalhöjd **7**, radavstånd 10. Brödtexten och knapparna.
- `font_big`: versalhöjd **11**, radavstånd 15. Rubriker – lite «snidad i trä»-känsla (fyllig, rundade hörn).
Du får använda `D:\GamesProjects\raingutter-gardens\tools\pix\c\font_*_data.py` som teknisk start för glyfernas
mått, men **formen ska vara ny** (andra bokstavsformer, egen karaktär).

### C2. Paneler och knappar – `assets/ui/` (9-slice: `"slice": <kantbredd>`, `"tile": true` om mitten ska kaklas)

| Namn | Storlek | Beskrivning |
|---|---|---|
| `panel_paper` | 32×32, slice 10 | Journalpapper: krämvitt (`n1`) med svaga blå linjer, mörkblå kontur, lite vikta hörn |
| `panel_wood` | 32×32, slice 8 | Hyvlade plankor (`b2`–`b5`) med spikar i hörnen – rubrikskylten och stugans paneler |
| `panel_knit` | 32×32, slice 10, tile | **Stickat mönster** röd/vit (som mössan): kanten är en vit stickad rand, mitten ett lugnt rött mönster. För butiken, gåvan och belöningar |
| `panel_ice` | 32×32, slice 10 | Frostig is: ljusblå (`w2`/`n3`) med rimfrost i kanterna, opak |
| `panel_dark` | 32×32, slice 8 | Mörkblå (`n8`) med ljus kant – HUD, pratbubblor på natten, vänkoden |
| `ribbon` | 48×22, slice 12 | Röd tygbanderoll med vikta ändar (rubriken på vinstrutan) |
| `bubble` | 32×32, slice 10 | Pratbubbla (vit, mörkblå kontur, liten spets nere till vänster) för Ingas guide |
| `btn_green`, `btn_green_down` | 32×24, slice 8 | **Norrskensgrön** knapp (`a2`–`a5`), 4 px «tjocklek» nedtill (`_down` = nedtryckt: tjockleken borta, flyttad 2 px ned) |
| `btn_terra`, `btn_terra_down` | 32×24, slice 8 | **Stugröd** knapp (`r2`–`r5`) |
| `btn_yellow`, `btn_yellow_down` | 32×24, slice 8 | **Lyktguld** knapp (`y1`–`y5`) – huvudknappen |
| `btn_cream`, `btn_cream_down` | 32×24, slice 8 | **Snövit** knapp (`n1`–`n4`) |
| `btn_blue`, `btn_blue_down` | 32×24, slice 8 | **Isblå** knapp (`n5`–`n8`) |
| `btn_round`, `btn_round_down` | 24×24 | Rund knapp som en träbricka/isbricka (ikonen 16×16 ritas i den) |
| `dot` | 7×7 | Röd prick (något väntar) |
| `bar_bg`, `bar_fill` | 16×8, slice 3 | Mätare: mörk ränna och norrskensgrön fyllning |
| `card`, `card_today`, `card_taken`, `card_big` | 30×40 | Dagens gåva: små stickade vantar/kort. `card_today` lyser guld, `card_taken` blekt med bock, `card_big` (dag 7) större mönster i guld |
| `tension_bg` | 20×120 | **Spänningsmätaren** (lodrät): ram av trä, mätare inuti (spelet ritar fyllningen och den gröna zonen) |
| `reel_btn`, `reel_btn_down` | 64×40 | Stor rund **RULLA IN**-knapp: en vev/rulle i trä och metall (ingen text) |

### C3. Ikoner – `assets/icons/` (16×16, en bild var; kontur `ink`)

`coin fish book map home kiosk shop quest friends gear gift close back arrow_l arrow_r check cross lock plus play pause
retry restore info globe music sound bell heart more share star star_empty trophy clock drill line bait reel smoke
aurora crown scale bucket sell hammer flag wood chart coinbag polar snow streak`
och `star_big`, `star_big_empty` (24×24).
Små 8×8: `s_coin s_fish s_star s_lock s_check s_clock s_streak s_line`.
(`streak` = en liten lägereld/vante med siffran ritad av spelet; `snow` = frysskydd: snöflinga i en sköld;
`polar` = startpaketet: en stjärna och en månskära; `chart` = sjökort; `wood` = vedklabbar; `coinbag` = mynthink.)

### C4. Logotyp och appikon – `assets/logo/`

| Namn | Storlek | Beskrivning |
|---|---|---|
| `logo` | ca 190×64 | **«Frostline Angler»** i två rader, snidade frostiga bokstäver (vit med blå skugga och rimfrost), ett litet spö med lina och en fisk som dinglar från «A», norrskensglöd bakom |
| `icon_1024` | 1024×1024, **RGB utan alfa** | Appikonen (ritas i pixlar i 128×128 och förstoras ×8): ett borrat hål i isen sett snett ovanifrån, en lina ned, en glänsande fisk på väg upp, morfars röd-vita mössa i hörnet eller den röda stugan i bakgrunden, grönt norrsken på mörkblå himmel. Tydlig även liten. Ingen text |
| `icon_180` | 180×180 | Samma, nedskalad (NEAREST från 128 → ×? fungerar inte jämnt: rita 180 som 90×90 ×2 eller skala 1024 med LANCZOS – välj det som ser bäst ut) |
| `splash` | 2732×2732, RGB | Startbilden: mörkblå (`n9`) med logotypen förstorad i mitten (×8) och lite norrsken |

Manifest-tillägg: `"appicon": "logo/icon_1024.png"`.
