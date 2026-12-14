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
