# Frostline Angler – beslut

Carl släppte konceptet till produktion 2026-12-14 och ska inte få fler frågor. Vid varje öppen fråga tas det
rekommenderade valet, och här står en rad om varför.

- **23 dec: all grafik omritad (1.1.10 och 1.1.11), och 1.3 inskickad.** 1.3 bygge 5 har ny ikon, startbild och nya
  App Store-bilder (inskick 0710cf21). Den ligger bredvid be27afaf, eftersom ett PPO-test inte avbryts av en ny version.
  Game Center-bilderna (645 st) tas efter godkännandet: de bromsas av den delade timkvoten och får skickas separat.
  Eventen behåller de gamla bilderna, eftersom de redan är godkända.

- **22 dec: köpet och PPO-testet gick i ett inskick, eventen i ett annat.** Det var tänkt som ett enda inskick, men
  eventen saknade deepLink (409). Köpet och PPO-testet skickades därför först, och eventen fick `frostline://…` och
  skickades efteråt. Fjorden startar 23 dec, så att Apple hinner granska den. Topplistan frostline.helg väntar på
  att ett inskick blir klart, eftersom högst två får vänta samtidigt.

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

## Utbyggnaden E1–E6 = version 1.1 (branchen v1.1, kontrolltornet-9d 14:18, 2026-12-14)
- **Ny version, inte självuppdatering (rekommenderat val):** Game Center och de nya köpen kräver ett nytt bygge, och 1.0
  ligger hos App Review. Den dras inte tillbaka. Utbyggnaden blir 1.1 och skickas in när 1.0 är godkänd (PLAN-1.1.md
  har ordningen). master är kvar på 1.0, så att självuppdateringen 1.0.1 (språk, napp, AI-ljud) kan gå ut först.
  v1.1 läser sina självuppdateringar ur version-1.1.json, så de två linjerna inte krockar.
- **E1 Ishavsfjorden:** en tredje värld med tre zoner (Fjordmynningen, Tångskogen, Ishavsdjupet) och 20 havsarter.
  Det ger 80 arter i stället för 60, alltså +33 %. Svårigheten stiger: zonerna kräver polarborr (Ishavsdjupet
  isbrytarborren) och 38, 46 respektive 54 arter, och Ishavshajen är den tredje sägenfisken. Nytt bete
  (Sillbit) och ny borr (Isbrytarborr). Sjökortet har en andra sida för fjorden (pilen uppe till höger).
- **E2 nya figurer:** Gamle Sigge med sjöboden vid fjorden (fyra miner). Följeslagare: katten Morris, huskyn Laika och
  sälungen Pricken, som går bredvid fiskaren på isen.
- **E3 föremål, samlingar, kosmetika:** sjöboden byggs i tre steg för mynt (Sjöboden +10 % för fjordfisk, Nätlagret
  ger en sax till, Fyren lockar de sällsynta fjordarterna). Garderoben har sex mössor och tre följeslagare. Fyra
  samlingar i journalen (Norrsjön, Djupsjön, fjorden, alla arter) ger mynt plus en mössa eller huskyn när de är
  kompletta.
- **E4 köp (priser som butikens nivåer, befintliga köp oförändrade):** Sjökort: Ishavsfjorden 3,99 USD, Fjordpaketet
  4,99 USD (isbrytarborr, sillbit, 3 000 mynt, även som 72-timmarserbjudande i kiosken när Djupsjön nås) och Garderoben
  2,99 USD (bara kosmetika). Allt går att nå genom att spela. Köpen skickas i samma reviewSubmission som 1.1
  (`asc-iap.mjs allt` körs när 1.1 finns i ASC).
- **E5 uppdrag, prestationer, topplistor:** se avsnittet E5 ovan. Kopplingen till Game Center är gjord: 43 prestationer på
  1 000 poäng med bilder (app/gc/, tools/pix/gc_bilder.py) och texter på 15 språk (tools/gc-prestationer.mjs läser
  js/prestationer.js), tre topplistor (största fisken, arter, veckans fångst), och knappen Game Center i
  inställningarna när Game Center finns. In-App Event «Fjorden öppnar» (app/tools/asc-event.mjs, 15 språk, bilder
  utan text i app/store/event/fjorden/) skapas med `--start <släppdagen>` och gäller 14 dagar.
- **E6 nyhetsmärken och återkomst:** märket NY på kartknappen, butiken, garderoben och händelseknappen tills man tittat.
  Händelsen «Fjorden öppnar» pågår i sju dagar från första starten med 1.1, med en gåva per dag (150–1 000 mynt) och en
  daglig fiskeutmaning. Servern skickar en push «En ny värld är öppen!» till den som varit borta i minst tre dagar.
  Pushen går ut en gång, kl. 17–19 lokal tid, och bara de första 14 dagarna efter att `NY_VARLD` satts. Den sätts när
  1.1 är ute. «Nyheter i versionen» och butikstexterna för 1.1 finns på alla 15 språk
  (app/appstore*.md), och asc-app.mjs skickar nu alla 15 språken.
- **Översättningarna:** 82 nya texter per språk (62 menytexter och 20 fisknamn), gjorda av fyra agenter med spelets
  egna ord och inlagda med tools/i18n-lagg-in.mjs. i18n-koll och i18n-sprak är gröna. Ishavsfjorden heter
  Arctic Fjord, Eismeerfjord, fjord arctique, Fiordo Ártico/Artico, Fiorde Ártico, IJszeefjord, Jäämeren vuono,
  Fiord Arktyczny, Buz Denizi Fiyordu, Fjord Arktik och Arktický fjord.
- **Provspelat (Playwright):** npm test (fiskebot + rundturen) och rundturerna på finska och tyska gav «inga fel». Varje ny
  ruta har rökprovats på flera språk (bilderna nedan). tools/rok.mjs väntar nu på `__fa.ready`: förut kunde spelets
  start stänga en meny som provet just öppnat.
- **Kvar till inskick:** se checklistan i PLAN-1.1.md. Swift-pluginen är inte kompilerad än, eftersom WSL inte svarade.
  Det sker i hemmabygget via BYGGKO.

![Översikt 1.1](docs/e1-e6/oversikt.png)
![Fjorden en dag (sv)](docs/e1-e6/e-fjord-sv.png)
![Fjorden en norrskensnatt (en)](docs/e1-e6/e-fjord-natt-en.png)
![Sjökortet för fjorden (de)](docs/e1-e6/e-karta-de.png)
![Sjöboden (sv)](docs/e1-e6/e-bod-sv.png)
![Garderoben (fr)](docs/e1-e6/e-garderob-fr.png)
![Fjorden öppnar (fi)](docs/e1-e6/e-handelse-fi.png)
![Butiken med de nya köpen (sv)](docs/e1-e6/e-butik-sv.png)
![Eventkortet i App Store](app/store/event/fjorden/kort.jpg)

## Drömgården-stilen (grenen grafik/dromgarden, sessionen frostline-angler-51, 2026-12-15)

Carl 2026-12-15: «D:\GamesProjects\grafikstilar\dromgarden\README.md följ denna grafiska stil». Grafiken ritas fortfarande
i kod (tools/pix), men stilreglerna är Drömgårdens.

- **Paletten byttes centralt.** `tools/pix/common.py` har samma nycklar som förut (`ink`, `n1`–`n9`, `w1`–`w7` …), men
  tonerna kommer från Drömgårdens ramper: vatten, trä, tegel, gul, lila, gräs och sten. Snön är gräddvit (`#fff8ec`),
  silvret är varm sten och grönt drar åt gult, också norrskenet. Polarnatten är blålila och inte svartblå. De gamla
  tonerna står i `FORE`, och `tools/pix/dromgarden_js.py` byter samma färger i js/ (56 ställen).
- **Sel-out-kontur.** `outline()` (och `outline_wrap`, stugornas `smart_outline`) ritar mörka konturer som grannfärgen
  × 0,42 blandad 40 % mot `#2a1c1e`. Konturen är aldrig svart. Andra konturfärger (`n4`, `w5` …) lämnas som de är.
- **Inga ditherövergångar.** `bay()` i a/lib.py ger en fast tröskel, så himmel, vatten och is blir platta band.
  Fiskarnas dither mellan rygg, sida och buk och appikonens rutiga himmel är borttagna.
- **Gränssnittet är pergament och trä.** `panel_paper` är Drömgårdens pergament (`#fff4dc`) med 1 px mörkbrun kant.
  `panel_dark` (HUD-rutorna) är mörkt trä med guldnitar i stället för polarnatt, så att den ljusa texten står kvar.
- **Markskugga** under fiskaren, följeslagaren, saxarna, stugan och kiosken (`skugga()` i js/lake.js,
  `rgba(30,26,20,.26)`, platt pixelellips, ritad före figuren).
- **Pixelskalan var redan enhetlig** (en skärm på 264 punkter, heltalsskala, ingen utjämning) och har inte ändrats.
- **Omkört efter bytet:** Game Center-medaljerna (gc_bilder.py, med varm silverring och platt himmel), händelsebilderna
  (event_bilder.py; rok-raden står nu överst i filen) och App Store-skärmbilderna på sv och en (tur.mjs --butik).
- **Appikonen i iOS (AppIcon.appiconset) är inte bytt.** Rekommenderat val: ett ikonbyte i App Store är ett eget beslut.
  Den nya ikonen finns i assets/logo/icon_1024.png. Kör `node app/tools/ikon.mjs` om 1.1 ska ha den.
- **docs/e1–e6 visar den gamla stilen.** De är arbetsbilder och inte butiksbilder, så de är inte omtagna.

## Släppet av 1.0.1 och 1.1 (2026-12-15, Carl: «kör upp det till appstore»)
- **1.0 är godkänd** och READY_FOR_SALE (inskick 27396c54 COMPLETE).
- **1.0.1-självuppdateringen** gick ut från master (c895c09, tagg v1.0.1, version.json). Den innehåller de 15 språken och
  den tydligare nappen, och GitHub Pages visar paketet med rätt sha256.
  - Rekommenderat val: AI-ljudet väntade inte. Jobbet (gpu:33) står kvar långt ner i grafikkortets kö och släpps i en
    senare självuppdatering.
- **Drömgården-grafiken** (f9c7dfc) mergades in i v1.1 och master slogs ihop med v1.1 (923e412).
- **Appikonen:** 1.1 får den nya ikonen i Drömgården-stilen, eftersom hela spelet nu har den stilen
  (`node app/tools/ikon.mjs`, acea87d). Rekommenderat val.
- **App Store Connect:**
  - Version 1.1 skapad.
  - De tre nya köpen är READY_TO_SUBMIT: fjordkort 3,99, fjordpaket 4,99 och garderob 2,99 USD. De fyra köpen från 1.0
    har kvar sina priser.
  - Texterna och «Nyheter i versionen» finns på 15 språk.
  - Skärmbilderna i den nya stilen är uppladdade för en och sv. De 13 andra språken visar de engelska (rekommenderat val).
  - Granskningsnoterna är satta.
- **Bygget** går via BYGGKO (bygg:69), sedan TestFlight och inskick med AFTER_APPROVAL. Köpen, topplistorna och
  prestationerna ligger i samma reviewSubmission.
- **Bygge 3 (Dela + Fler spel, tornets uppdrag):**
  - Delningen går nu till App Store-länken via flerspel8.dela och Capacitor Share. navigator.share saknas i WKWebView.
  - Fler spel läser listan från appar.8bitcat.io. Den inbyggda listan finns kvar som reserv utan nät.
  - Provet `node tools/dela-prov.mjs` ger «inga fel».
  - Bygge 3 är VALID och ligger i TestFlight. Carl är INSTALLED.
- **Game Center och ASC-kvoten:** den delade nyckeln fick slut på timkvoten (429).
  - Uppladdningen skickar nu ett anrop i taget, högst ett var 3:e sekund, och följer tornets _lock/asc-paus.json.
  - Rekommenderat val, för att inte stanna: 1.1 skickas in med topplistorna och de prestationer som har bild på alla
    15 språk. Resten laddas upp efteråt och följer med nästa version.
  - Spelet fungerar utan dem, eftersom ett anrop till en prestation som inte är ute inte gör något.
- **AI-ljudet** (gpu:33) väntar inte och släpps som självuppdatering när det är klart.
- **1.1 inskickad 2026-12-15 kl. 03:4x:** inskick e54de01d, AFTER_APPROVAL, WAITING_FOR_REVIEW.
  - Med i inskicket: version 1.1 med bygge 3 och de tre köpen fjordkort, fjordpaket och garderob.
  - Game Center är på för 1.1. Inskicket har topplistorna storsta, arter och vecka och 16 av 43 prestationer, de som
    var klara med bild på alla språk.
  - De 27 andra laddas upp efteråt (`asc-gamecenter.mjs allt`, ett anrop var 3:e sekund). De skickas in med nästa
    appversion: `asc-gamecenter.mjs inskick --version <nästa>`.

## AI-ljudet ute som 1.0.2 (2026-12-15 08:2x)

- Ljudkedjan job-000049 blev klar 08:09 med 25 effekter och musiken meny och sjo.
- Nattspåret dödades fyra gånger av minnestaket på 6 GB. **Valt:** släpp utan det. Sjöspåret spelas under norrskenet
  (en rad i `js/sound.js`). Att vänta på ett femte försök hade hållit kvar grafikkortskön, och spelet tystnar ändå inte.
- 1.1 står i WAITING_FOR_REVIEW. Därför släpptes ljudet från master som 1.0.2 (f691522), enligt HANDOVER.
- Samma commit har tagits in i v1.1 (b9a469d). Där behövs 1.1.1 direkt efter godkännandet, eftersom bygge 3 saknar
  ljud.
- Prov: npm test «inga fel», alla 27 filer laddas i webbläsaren och sidan ger inga fel. Pages serverar version.json
  1.0.2 med samma sha256 (37410c14…).

## Kontrolltornet «Bygg om och skicka in» (2026-12-15 eftermiddag, frostline-angler-29)

1.1 bygge 3 står i WAITING_FOR_REVIEW (e54de01d). Den dras inte tillbaka, så allt nytt läggs i nästa steg.

- **AI-ljudet:** redan klart. Det är ute i 1.0.2 (självuppdatering) och ligger i v1.1 (b9a469d). 1.1.1 släpps direkt
  efter godkännandet. Tornets «inga ljudfiler» var gammal information.
- **Expansion E1–E6:** allt finns redan i 1.1 (Ishavsfjorden, figurer och garderob, samlingar, tre nya köp, Game
  Center och händelsen, «Nytt»-märken, notisen och «Nyheter i versionen» på 15 språk). Inget nytt bygge behövs.
- **In-App Event «Fjorden öppnar»:** skapad som utkast (6847643021) med kort och sida på 15 språk.
  - **Valt:** den preliminära starten är 18 dec 08:00 UTC. Datumet sätts om till släppdagen och eventet skickas in
    efter godkännandet, eftersom det pekar på fjorden, som inte är ute än, och eftersom inskicket av 1.1 inte går att
    ändra.
- **Produktsidetest (PPO):** experimentet «Skarmbilder: fjorden eller norrskenet (dec 2026)» är skapat (db5c8e63)
  med 66 % trafik.
  - Variant **fjord** visar den nya världen först. Variant **natt** visar norrskenet och Silvergäddan först.
  - Bilderna tas ur det riktiga spelet med `tools/tur.mjs --butik --ppo <variant>` och finns för en och sv.
  - **Valt:** bara en-US och sv är med, eftersom de andra 13 språken saknar egna bilder i den nya stilen.
  - **Valt:** testet skickas in och startas på 1.1 när den är READY_FOR_SALE. Ett test på 1.0 hade avbrutits av
    släppet av 1.1.
  - Ikonvarianter kräver alternativa ikoner i bygget och väntar till nästa App Store-version.
- **Rättning:** på sjökortet krockade «Fjordmynningen • Ishavsfjorden» med «8/8 arter» på svenska. Nu tas sjöns namn
  bort när bredden inte räcker (js/map.js). Rättningen följer med 1.1.1.
- tur.mjs väntar nu upp till 5 minuter på att sidan laddar. Disken D: var så belastad (kö 39) att 30 s inte räckte.

![PPO-varianterna (fjord sv/en, natt sv/en)](docs/ppo-varianter.png)

## Ljudet på iPhone, status 0 (2026-12-16, superprio)

- Capacitors filserver svarar ljudfiler med status 0, och `js/sound.js` kastade bort dem (tyst på iPhone). Rättningen
  (2bc346a) togs till master och släpptes som självuppdatering **1.0.3 «Ljudet spelas nu på iPhone»** (9f8170a). Pages
  serverar 1.0.3, och zip-filens sha256 91a10c83… stämmer. Den enda andra hämtningen (assets.js, manifest-JSON) rörs inte,
  eftersom grafiken redan fungerar i appen.
- **Valt:** 1.1 bygge 3 (WAITING_FOR_REVIEW, e54de01d) dras inte tillbaka. Bygget saknar ljudfiler, så 1.1.1 efter
  godkännandet tar med både ljudet och rättningen. v1.1 har den redan.
- Nytt prov `tools/ljud-status0.mjs` (i `npm test`): byter varje ljudsvar mot status 0. Med rättningen 27 av 27 filer,
  utan 0. `m_natt` saknas fortfarande (nattspåret finns inte än).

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

## Ljudeffekterna omgång 2 (2026-12-18, Carls «Gör om ljudeffekterna» i tornet)

- **Valt:** alla 24 effekter görs om med Stable Audio Open (3 tagningar var, gpu-kön job-000235). Prompterna är
  skärpta för korta och rena ljud («single», «dry», «no background»). Skripten: `ai-ljud\gen_fa2_sfx.py`,
  `fa2_kedja.sh`, `fa2_start.cmd` och `fa2_valj.py` (kopior i `tools/ljud/`).
- **Valt:** bästa tagningen väljs av `fa2_valj.py auto`: CLAP-likhet med beskrivningen, minus tal (AST), minus för
  kort eller tyst. Samma metod som Console Empire samma dag. Ingen kan lyssna när Carl är borta.
- **Valt:** `sprattel` byts inte. Carl valde själv den riktiga CC0-inspelningen 16 dec. Tagningarna görs ändå.
- **Valt:** `vind` görs inte om. Den hörs aldrig sedan miljöslingorna kom (`loop('amb')` står på 0).
- **Valt:** musiken och miljöslingorna rörs inte. Syntljuden i `js/sound.js` står kvar som reserv om en fil inte laddas.
- **Nivåerna:** högsta momentana ljudstyrkan (EBU R128, 400 ms) × volymen ska vara lika. Stora ljud på medianen av
  de gamla (−27,4 LUFS i spelet), små gränssnitts- och foleyljud 3 dB lägre, knarr 3 dB under dem. Före: 14,7 dB
  mellan tystast och starkast bland de stora ljuden (hämta, sänk och rulle låg nästan i nivå med miljön).
- **Valt:** v1.1 mergades till master 18 dec (1.1 READY_FOR_SALE). Ljuden släpps som självuppdatering 1.1.1, som också
  tar med ljudet i 1.1-appen (bygge 3 har inget) och rättningen på sjökortet.

## Apprapporten 18 dec

- **Rapporten med fem flikar (UX, Spelmoment, Animationer, Utbyggnad, Försäljning) ligger i tornet:**
  https://kingensdator.taildec823.ts.net/rapport/frostline-angler/ med 35 förslag. Största fynden: säljrutorna har
  bara «Visa», pausen pausar inte kampen, ett tryck på stranden mitt i kampen öppnar stugan och tappar fisken, och
  spelet syns nästan inte i App Store (104 visningar på tre dagar). Därför står namnbytet enligt NAMNVAL först. Ljudet
  bedömdes inte, eftersom omgång 2 görs i 1.1.2. Verktygen: `kontrolltorn\app\rapporter\_verktyg\frostline\`.

- **2026-12-18 · rapporten genomförd (33/35).**
  - OTA 1.1.5–1.1.9 släpptes efter inskicket av 1.2.
  - Isfiskepasset (p6) är ett förbrukningsköp för 3.99 USD, samma prisnivå som Guldrullen. Den betalda raden gäller kalendermånaden och sakerna behålls för alltid. Köpet ligger som READY_TO_SUBMIT och knappen syns först när Apple har godkänt köpet. Rekommenderat val, eftersom det är ett nytt köp och inte ändrar priset på något som redan är ute.
  - Kvar: p4 (eventen) och p5 (PPO). Båda kräver att 1.2 först är godkänd.

- **2026-12-20 · tornet väckte p4 och p5.** 1.2 (bygge 4, reviewSubmission 278ddc40) står fortfarande som
  WAITING_FOR_REVIEW. Bara ett inskick får vara öppet åt gången, så eventen (p4) kan inte skickas än, och PPO (p5)
  kräver att 1.2 är ute. Båda är markerade `--vantar` i framsteg. Ordningen när 1.2 är godkänd står i HANDOVER.md.

- **2026-12-24 · balansen, grenen `balans`:** småstegen har 30 nivåer per rad i stället för 27 och priset stiger 15,2 % per
  nivå i stället för 16 %. Varje nivå är alltså billigare än förut i grenen, men det finns fler. Allt upplåst dag 22 i stället
  för dag 20. `krav.mjs`: I BALANS. Passets månadsskifte är orört (`tools/pass-prov.mjs` GODKÄNT).
- **2026-12-24 · Fjordkortet, grenen `balans`:** den som köpte kortet blev klar dag 27–28 mot dag 22 utan köp. Kortet öppnade alla
  zoner direkt, och då kom också alla 30 småsteg per rad. Mynten gick till dem i stället för till borr, bete och stuga. Nu räknas
  en köpt zon till småstegen först när borren och arterna räcker till den (`game.stegTak`), precis som utan köp. Kiosken skriver
  «Fler steg: Polarborr» i stället för «när nästa zon öppnar». Zonerna öppnas direkt som förut och priset är orört. Klar dag 23.
