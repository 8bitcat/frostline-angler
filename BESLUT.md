# Frostline Angler – beslut

Carl släppte konceptet till produktion 2026-12-14 och ska inte få fler frågor. Vid varje öppen fråga tas det
rekommenderade valet, och här står en rad om varför.

- **Skalet kopieras från Raingutter Gardens.** Det är det senast inskickade syskonet, med Capacitor 8, köp
  (StoreKit 2), notiser, OTA-uppdatering, stats8, vänservern och xtool-bygget redan godkända av Apple.
- **Sessionen äger spelet.** Två dubbla sessioner (frostline-angler-e3, -51) startades av samma klick. Båda har
  bekräftat att de inte rör mappen. frostline-angler-43 bygger, och den står i kontrolltornets sessioner.json.
- **60 arter: 45 i Norrsjön (fyra zoner) och 15 i Djupsjön (två zoner).** Konceptets «40+» höll inte för en
  journal som ska räcka i veckor. Fem sägenfiskar finns, och två av dem nappar bara under norrsken.
- **Norrsken fyra kvällar av sju, kl. 19–01.** Det är ofta nog för att vara en anledning att komma tillbaka på
  kvällen, och sällsynt nog för att kännas som en händelse. Samma kvällar för alla (dagnumrets hash), så att vänner
  ser samma himmel.
- **Saxarna fångar en fisk per 25 minuter (20 med Kaminen), högst 12/20/32 i isboxen.** En full box efter ungefär
  fyra timmar ger en naturlig anledning att öppna appen två till tre gånger om dagen. Vedkaminen dubblar taket.
- **Spänningsspelet: håll för att rulla in, nålen ska stanna i grönt (0,30–0,78).** En tumme räcker, och fiskarnas
  fem beteenden (lugn, ryck, tung, snabb, vild) ger variation utan fler knappar. Fiskeboten landade 6 av 6 vanliga
  fiskar, och tunga sägenfiskar kan slita linan.
- **Köpen:** Polarnatt $2.99 (startpaket: järnborr, en extra sax och 500 mynt, visas i kiosken i 72 timmar från
  tredje sessionen och finns alltid i butiken), Vedkaminen $4.99, Djupsjön $3.99 och Mynthink $1.99
  (förbrukningsbar, 2 000 mynt). Priserna följer betalplanen i konceptet och syskonens nivåer.
- **Stugans sista steg heter «Fiskeläget».** Det är bryggan med köpare (+25 % på all fisk), som ett mål efter
  rökeriet.
- **Vänservern räknar dagens största fisk i gram**, inte snabbaste tid som i Raingutter. Pushen säger «X drog just upp
  en gädda på 4,21 kg. Kan du slå det?», högst en vänpush per mottagare och dag, aldrig kl. 21–08.
- **Integritetstexten följer serverns städning:** dagens resultat efter 60 dagar, kod, namn och pushkod efter
  13 månader utan användning, och pushkoden direkt när påminnelserna stängs av.
- **Ljudet:** AI-musiken (ACE-Step) och AI-ljuden (Stable Audio) står i grafikkortskön (gpu:33, jobb 49). Spelet
  skickas in med sina syntljud som reserv, och AI-ljudet levereras med OTA (tools/slapp.mjs) när det är klart, som
  för Raingutter och Kitebell. Inskicket väntar inte på kön.
- **Miljöbilder som heter som en ikon** (kiosk, smoke, aurora, snow, bucket) får prefixet env_ vid laddning, i
  stället för att någon av grafikerna ritar om.
- **Isen och vattnet har ingen egen nattbild.** De mörknar med strandens nattblå (n5/n4) med multiply, som grafikerns
  översikt visar.

## Checklistan före inskick (2026-12-14)

**De tio grundreglerna**
1. Egna menyer: ✓ nyritade (journalpapper, stickat, plankor, is), inget från syskonen (tools/pix/c).
2. Korta vägar: ✓ FISKA och alla rutor nås direkt från sjön (sju runda knappar, mynt → kiosken, zonen → sjökortet).
3. Ljud från lokal AI: ⏳ ACE-Step och Stable Audio står i grafikkortskön (gpu:33, plats 16). Till dess spelar syntljud
   som spelet räknar fram själv, inget köpt ljud. AI-ljudet levereras med OTA (tools/slapp.mjs). Rekommenderat val:
   inskicket väntar inte på kön.
4. Notiser: ✓ full isbox, norrsken, rökt fisk, gåva, streak, tillbaka 3/7 dagar, roterande texter, högst två om dagen.
5. Servernotiser: ✓ frostline.8bitcat.io (vänpush «drog just upp …», kom-tillbaka), servertestet grönt, push på App ID:t.
6. Progression: ✓ sex zoner, journal 60 arter, stugans fem steg, uppgraderingar, belöningar per zon.
7. Köp i 1.0: ✓ fyra köp READY_TO_SUBMIT, skickas i samma reviewSubmission.
8. Betygsfrågan: ✓ happyMoment vid ny sällsynt art, ny zon och nytt stugsteg; «Betygsätt spelet» i inställningarna länkar.
9. Fler spel: ✓ i inställningarna, kampanjkod ct=frostline-flerspel, appen själv visas inte.
10. Statistik: ✓ stats8 «frostline», provat med ?stats8=1 (forsta_kast, forsta_vinst, kiosk_oppnad till /p, fångade),
    App Privacy Product Interaction + Device ID (Analytics), integritetssidan har meningen.
Guiden: ✓ fem steg med Inga, «Hoppa över guiden», «Visa guiden igen» i inställningarna, svenska och engelska.

**APPLE-FEL.md**
- ITMS-90725/90683/90189/90163: inskickskoll.py i bygget (SDK, syftessträngar, byggnummer, entitlements mot profil).
- iPad 13": UIDeviceFamily 1,2 och iPad-bilderna (2064×2752) är uppladdade på båda språken.
- 2.3.10: inga andra plattformars enheter eller varumärken. 2.3.3: alla skärmbilder från riktigt spel.
- 2.1(a): spelet startar utan nät (allt ligger i appen; servern behövs bara för vänner).
- 2.1 ATT: ingen ATT, ingen IDFA. 3.1.1: köpen följer med versionen. Kina avstängt (174 länder).
- Förlagans ikon/startbild: utbytta mot Frostlines (AppIcon-512@2x och Splash) före första bygget.

## Inskicket (2026-12-14)
- **1.0 bygge 1 inskickad till App Review** (inskick 27396c54, AFTER_APPROVAL) med köpen polarnatt, vedkamin, djupsjon
  och mynthink i samma reviewSubmission.
- **AI-ljudet:** ljudjobbet ligger redan i grafikkortets kö (job-000049, gpu:33, fa_kedja.sh startad och väntar själv).
  När det är klart väljs ljuden med ai-ljud/fa_valj.py och släpps som självuppdatering med tools/slapp.mjs efter
  godkännandet (tornet 08:20).
- **15 språk:** spelet har svenska och engelska. De 13 språk som fattas läggs till i appen (i18n) och i App Store-texterna
  i nästa självuppdatering eller version, enligt tornets regelkoll 08:20. Inskicket väntade inte på det.
- **Tydligare napp (Carl 13:00, d245f88, pushad):** fisken biter synligt i kroken, och kampen börjar först när man håller
  inne. Ändringen ligger bara i js/, så inget nytt bygge behövs. Den släpps som **1.0.1-självuppdatering efter
  godkännandet**, ihop med AI-ljudet. Rekommenderat val: appen ska inte byta spel medan App Review provar 1.0.
  OBS: slapp.mjs kör `git add -A`. Stasha byggresterna från cap sync (app/ios/App/App/capacitor.config.json och public/)
  innan skriptet körs.
- **De 13 språken (tornet 13:01, rekommenderat val):** de fr es it pt nl nb da fi pl tr id cs, alla med latinskt alfabet.
  Arabiska, vietnamesiska och asiatiska skriftspråk valdes bort, eftersom pixeltypsnittet inte kan rita dem.
  - Typsnittet får de accenter som behövs. Språket väljs i inställningarna (knappen Språk); utan val gäller enhetens språk,
    annars engelska.
  - Språkfilerna ligger i js/i18n/<id>.js och kollas med `node tools/i18n-sprak.mjs`.
  - Vännernas namn översätts i appen (spanska, franska, italienska, portugisiska och indonesiska sätter djuret först).
    Serverns push-texter är fortfarande svenska eller engelska; övriga språk får engelska.
  - Butikstexterna (app/appstore-<id>.md) laddas upp med nästa butiksversion, eftersom 1.0 är låst medan den granskas.
    Då ska också raden «English and Swedish.» i sv/en-texterna och i granskningsanteckningen ändras till 15 språk.
- **Fel i butikstexten:** beskrivningen säger «alla fem sägenfiskar», men spelet har bara två (Silvergäddan och
  Djupkungen). Rättat till «båda» i alla 15 språkfiler. Den inskickade 1.0 är låst medan den granskas. Rekommenderat val:
  inskicket dras inte tillbaka för det, och texten rättas i ASC med nästa version.

## Ljudvalen från ljudsidan (2026-12-16, «Skicka till fixning» 11:01)

Carls val: `sprattel` Gör om; `meny` och `sjo` byts mot miljöljud («ute på en frusen sjö, vind som blåser lugnt in och
is som knakar», «flera ambient-slingor med ljud för livet ute på en isvak/kusten»). De 23 «Bra»-ljuden är orörda.

- **sprattel (släppt i 1.0.4):** gjord av en riktig inspelning, inte AI (ett djurläte). Två tagningar mättes:
  A1 ur «Dying Fish» (caitlynbananas, freesound 563593, CC0), med fyra blöta smällar 30 dB över bruset, och C1 ur
  «Wet Cloth … Fish Flopping» (ChristopherJngs 846432, CC0, foley med jämn takt och mer bas). **Valt: A1.** Filen är
  0,95 s, −24,7 LUFS, topp −1,5 dBFS och högpass 120 Hz. Källorna står i `miljoljud/inspelat/KALLOR-sfx.md`, och filen
  delas som `miljoljud/inspelat/sfx/fisk-sprattel.m4a`.
- **Miljöslingorna VÄNTAR PÅ CARLS OK:** `miljoljud/inspelat/frusen-sjo-1.m4a` (arktisk vind, is som knakar och
  mullrar) och `frusen-sjo-2.m4a` (vatten under isen, vind i skogen, korpar långt bort). Ingen är godkänd än, så de är
  inte med i spelet. Koden är klar och avstängd (`MILJO_PA = false` i `js/sound.js`), och musiken spelas som förut.
  - **När Carl har tryckt OK:** kopiera de godkända slingorna till `audio/miljo/`, rätta `MILJO.slingor`, sätt
    `MILJO_PA = true`, kör `npm test` och släpp «Nya ljud».
  - Med slingorna på ersätter en slinga all musik (stugan, isen och norrskenet). Den startar inte om mellan scenerna, och
    slingorna avlöser varandra i slumpad ordning med 4 s övertoning. Den gamla vindslingan `vind` tystnar, och
    inställningarna visar «Miljöljud» På/Av (egen nyckel `frostline.miljo`, 15 språk) i stället för «Musik».
  - Provet `node tools/miljo-prov.mjs` ingår i `npm test`. Det slår på slingorna lokalt och ger 11 av 11 ✓.
- **Nivån (mätt med `tools/miljo_mix.py`, en minut fiskerunda med 18 effekter):**
  - Valt: gain **0,25** (≈ −12 dB) och ducking **0,4** (−8 dB) medan en effekt låter, med 15 ms in och 250 ms tillbaka.
  - Slingan ligger då på −39 LUFS i spelet. Det är 12,6 dB under den gamla sjömusiken (−26,5) och 15 dB under menymusiken.
  - Spelets effekter är tysta (sfx-bussen 0,36 × v). Utan ducking låg mynt, rulle och hämta på 0,3 nästan i nivå med
    vinden (50 ms-topp −4 till +2 dB), och därför valdes duckingen.
  - Med 0,25 och ducking ligger effekternas 50 ms-topp i median +10,4/+10,9 dB över slingan (sjö 1/sjö 2). Klick ligger
    +15, napp +17, köp +18, plask +20, mynt +10–12 och ny art +11. De små foley-ljuden sänk, hämta och rulle ligger
    +2 till +5, men de är också korta och tysta i sig.

## Miljöslingorna på (2026-12-16 kväll, Carls «Ja, lägg in» 22:21)

- **Godkänt och inlagt:** `frusen-sjo-1` (egen inspelning, CC0), `isvind_sjo` (mentos987, CC0), `is_knakar` (Vrymaa, CC0)
  och `fjall_kvall` (VSCRL FX, Sonniss GDC-licens, inget erkännande krävs) i `audio/miljo/`. Inga eftertexter behövs.
  `MILJO_PA = true`. Ljudeffekterna är orörda.
- **Valt:** `frusen-sjo-2` var inte med i godkännandet och ligger inte i spelet. frusen-sjo-1 växlar i stället med
  `isvind_sjo` på dagen.
- **Var och när** (spelets klocka, `skyNow`: dag 8–15, skymning 15–18):
  - skymningen, på isen och på kartan: `fjall_kvall`
  - dagen på Norrsjön och Djupsjön: `isvind_sjo`, som växlar med `frusen-sjo-1`
  - annars (natten, norrskenet, fjorden och kartan): `frusen-sjo-1`, i stället för sjo.m4a
  - på isen hela tiden: `is_knakar` svagt under (−6 dB under grundslingan), tonas bort på kartan
  - När plats eller tid byts tonar slingorna över på 2 s, och slingorna avlöser varandra med 4 s.
- **Valt:** kartan/stugan får också miljöljud i stället för menymusiken, eftersom Carls val 16 dec var att meny och sjo byts.
- **Nivån:** bibliotekets slingor (−18 LUFS) sänktes 8 dB vid kopieringen, så att alla fyra ligger på −26 LUFS, som
  frusen-sjo-1. I spelet har de gain 0,25 (fjall_kvall 0,22 och is_knakar 0,125), med ducking 0,4 under effekterna.
  Mätningen gjordes med `tools/miljo_mix.py`: en minut fiskerunda med 18 effekter, grundslinga + knakande. Effekternas
  50 ms-topp ligger i median över miljön:
  - isvind_sjo: +12,6 dB
  - frusen-sjo-1: +10,4 dB
  - fjall_kvall: +10,4 dB (+9,3 med 0,25, därför 0,22)
  - Miljön ligger på −41 till −42 LUFS i spelet.
- **Prov:** `tools/miljo-prov.mjs` ger 14 av 14 ✓ (dag, skymning, natt, kartan, av/på, inga fel), och
  `ljud-status0.mjs` 29 laddade, 0 misslyckade. `npm test` gav kod 0 på master och v1.1.
- Släpps som självuppdatering **1.0.5 «Miljöljud»** från master, eftersom 1.1 fortfarande väntar på granskning. Samma
  ändring ligger i v1.1 (5ea867f), så 1.1.1 tar med den.
