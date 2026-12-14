# Frostline Angler

*Fiske* · koncept k-202612131955-1 från Studions konceptfabrik, släppt i produktion av Carl 2026-12-14 07:39:32

**Namnet är redan reserverat i App Store Connect:** Frostline Angler, Apple ID 6846837547, bundle-id io.eightbitcat.frostlineangler. Använd det, skapa ingen ny app.

> Mysigt isfiske på en frusen nordisk sjö, där du borrar hål, drar upp fiskar under norrskenet och fyller sjöns fiskjournal.

Du ärver morfar Torvalds lilla isstuga på den frusna Norrsjön. Under isen simmar 60 arter, från vanlig abborre till den sägenomspunna Silvergäddan som bara nappar när norrskenet dansar. Du fiskar, säljer i strandkiosken och bygger upp stugan och fiskeläget igen.

## Så spelas det
- Du öppnar appen och tar in det de utlagda linorna fångat medan du var borta.
- Du borrar ett nytt hål i en zon på sjökartan (grunt, djupt, vass).
- Du väljer bete och sänker linan, och vid napp kommer spänningsmätaren.
- Du rullar in i takt så att linan inte brister, och fisken landar på isen.
- En ny art hamnar i journalen med stjärnor för storleken.
- Du säljer eller röker fisken i strandkiosken och köper ett bättre borr eller bete.
- Det blir kväll, norrskenet tänds och ett sällsynt fönster öppnar sig för rara fiskar.

## Kärnloop
- Borra ett hål i en ny zon
- Fiska: napp, spänning, rulla in
- Fyll journalen med nya arter och storlekar
- Sälj i kiosken och uppgradera borr, bete och stuga

## Huvudskärmen (skiss)
```
Dag 4   320c   Journal 12/40
 *   . ~norrsken~ .   *
  [STUGA]        [KIOSK]
=============================
  (o)    (o)    ( )   (+)
  lina   lina   tom   borra
   |
   |   ><>
   J      spanning
        [======----]
[RULLA IN]      [JOURNAL]
[BUTIK] [UPPDRAG] [VANNER]
```

## Progression
Journalen visar alltid hur många arter som saknas per zon, och nästa zon på sjökartan står låst med det borr den kräver. Stugan byggs ut i synliga steg (kamin, fönster, rökeri, fiskeläge) med en mätare för nästa steg.

## Skäl att komma tillbaka
- Linorna fångar medan du är borta, och fångsten väntar (med ett synligt tak).
- Norrskenet syns bara vissa kvällar, och då nappar de sällsynta arterna.
- Dagens fångstuppdrag och en förlåtande isstreak som ger ett frysskydd per vecka.

## Notiser
- Lokal: «Linorna har fått napp – tre fiskar väntar på isen.»
- Lokal: «Norrskenet tänds ikväll kl 21. Silvergäddan är vaken.»
- Server: «Din kompis Ella drog just upp en 4 kg gädda – slå hennes rekord!»

## Så får vi folk att betala
Spelet är gratis, och man köper sig snabbare framåt: bättre borr, fler linor och ett högre tak för fångsten medan man är borta. Allt går att nå genom att spela, men köpen sparar dagar och känns som riktiga uppgraderingar av stugan.

- Startpaket Polarnatt (29 kr): Järnborr, en extra lina och 500 mynt – erbjuds: I kiosken efter tredje sessionen, giltigt i 72 timmar
- Vedkaminen (49 kr): Dubbelt så högt tak för fångsten medan man är borta, för alltid – erbjuds: När linorna har slagit i taket och fångsten stod still
- Sjökort: Djupsjön (39 kr): Låser upp nästa sjö direkt med 15 nya arter (annars efter ungefär en veckas spel) – erbjuds: När journalen för Norrsjön är 75 % full
- Mynthink (22 kr): 2 000 mynt – erbjuds: I butiken när en uppgradering nästan är nåbar

Första erbjudandet: Tidigast i tredje sessionen, som ett startpaket i kiosken, aldrig i den första.. Inga annonser och ingen spårning: varje fisk och varje sjö går att nå genom att spela, och köpen förkortar bara väntan.

## Stil
Mysig pixelgrafik i 16-bitarsstil, sedd från sidan. Snöig is med borrhål som blå ringar, en röd isstuga med rökande skorsten, morfar Torvalds stickade mössa på spelaren, gröna och lila norrskensband på mörkblå himmel, och fiskar i genomskärning under isen med fjällglans.

Palett: #14213d, #4a6fa5, #e8f1f7, #ff6b4a, #7cf2b5

## Ljud
Lugn akustisk folkmusik med nyckelharpa och gitarr från ACE-Step, vind och knarrande is från Stable Audio, ett klickande rullhjul, ett plask vid fångst och en mjuk klocka när en ny art hamnar i journalen.

## Motor
Farm Dreams (dromgarden) för tidsbaserade linor, fångst medan man är borta och samlingen, plus kiosken och uppgraderingarna ur tycoonmotorn i Pixel Pizza

## Konkurrensen i App Store (App Store-data)
- Hooked Inc: Fishing Games (Lion Studios LLC): 506441 betyg, 4.7★, Free
- Go Fish! (Kwalee Ltd): 455460 betyg, 4.5★, Free
- Big Fish Casino: Slots Games (Product Madness, Inc): 235801 betyg, 4.5★, Free
- Fishing Clash: PvP Simulator (Ten Square Games S.A.): 159065 betyg, 4.8★, Free
- Creatures of the Deep (Infinite Dreams): 66328 betyg, 4.8★, Free

## Risker
- Fiskespel är många, så vintervärlden och journalen måste synas tydligt i ikonen och bilderna.
- Spänningsspelet kan bli enformigt om arterna inte beter sig olika.
- Tidepool Pals och Survive the Sea ligger nära i havsfiskeväg, så hålla oss till sötvatten och is.

## Varför
Isfiske ger en egen nisch i en stor genre, och mysig samling med fångst som väntar när man kommer tillbaka är beprövat för att spelare ska komma tillbaka varje dag.

Konceptsidan med bilder: https://claude.ai/artifact/5oxwYLKGGsRDjECiHMGfL3
