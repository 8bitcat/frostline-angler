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
- **Game Center (1.1, 14 dec): egen lokal plugin i stället för en färdig.** Ingen underhållen plugin passade:
  @openforge/capacitor-game-connect finns bara för Capacitor 5 (CocoaPods, inget Package.swift), och
  @mpgd/capacitor-game-services (0.10) har ingen GameKit-kod alls (topplistor svarar «unavailable»). Pluginen
  app/plugins/frostline-gamecenter (~150 rader Swift, GameKit) kopplas in som `file:`-beroende, så cap sync och
  ios-linux/forbered.sh tar den precis som de andra. Inloggningsrutan visas aldrig vid start, bara när spelaren själv
  öppnar Game Center.
- **Veckotopplistan återkommer var 7:e dag från måndag 21 dec 00:00 svensk tid.** ASC API:t tar bara
  `FREQ=MINUTELY|HOURLY|DAILY;INTERVAL=n` och en längd med tid (`PT168H`; `P7D` avvisas), så en vecka är
  `FREQ=DAILY;INTERVAL=7`.

## E5 – uppdrag och prestationer (1.1, branchen exp/e5, sessionen «Nappknapp vid fiske», 2026-12-14)
- **Prestationer** (js/prestationer.js): 14 grupper med tre steg var, brons, silver och guld (sägenfiskarna har tre
  steg tack vare Ishavshajen), plus Mästerfiskaren. Varje steg ger mynt, från 50 till 3 000. Rutan «Prestationer» nås
  från dagens uppdrag. Gamla spelare får det de redan gjort och kan hämta mynten, men visas inget meddelande för det.
- **Game Center:** tabellen `PRESTATIONER` har 43 rader på sammanlagt 1 000 poäng, med `id`, `namn`, `text`, `poang`,
  `dold` och `mal()` (0–1). Sägenfiskarna är dolda. Spelet anropar `window.gameCenter?.achieve(id, 100)` när ett steg
  nås och `gameCenter.sync([[id, procent]])` första gången. Kopplingen i app/ görs i v1.1.
- **Dagsuppdragen:**
  - Fyra nya typer: olika arter, «i det gröna», tre stjärnor och rökeriet. Rökeriet kommer bara när rökeriet är byggt.
    Tre stjärnor kommer först efter 10 fiskar.
  - Ett fjärde svårighetssteg för spelare med över 400 fiskar.
  - Dagens bonus när alla tre är hämtade (40–160 mynt).
- **Fjorden:** tre fjorduppdrag. När en fjordzon är öppen är dagens första uppdrag alltid ett fjorduppdrag.
- **Balans:** prestationerna ger 19 080 mynt för allt, inklusive Mästerfiskaren. De är utspridda över hundratals fiskar
  och dagar, så köpen behåller sitt värde. Mynthinken (2 000 mynt) motsvarar ungefär guldsteget för arter plus fjorden.
- «I det gröna» betyder att nålen aldrig nådde det röda under kampen. Det mäts i main.js via `window.__fa.F`, eftersom
  lake.js ändras i v1.1.
- Texterna finns på alla 15 språk. i18n-koll är grön, och i18n-sprak har inga fel utom fjordfiskarnas namn, som görs
  i v1.1.

![Dagens uppdrag med bonus och prestationer](docs/e5/e5-uppdrag-sv.png)
![Prestationerna](docs/e5/e5-prestationer-sv.png)
![Prestationerna på tyska](docs/e5/e5-prestationer-de.png)
![Meddelandet på sjön](docs/e5/e5-ny-prestation-sv.png)
