# Frostline Angler 1.1 – «Ishavsfjorden» (utbyggnaden E1–E6)

Beställd av tornet 14:18 («Expandera»). 1.0 ligger hos Apple och dras inte tillbaka. Utbyggnaden blir **version 1.1**,
ett nytt bygge, eftersom Game Center kräver ett tillägg och en entitlement, och de nya köpen ska granskas med en version.
Arbetet görs på branchen `v1.1`. Master hålls 1.0-kompatibel tills 1.1 är godkänd, eftersom GitHub Pages och
självuppdateringen (version.json) läses från master.

**Självuppdateringen:** 1.1-appen läser `version-1.1.json` i stället för `version.json`. Då kan en 1.1-uppdatering aldrig
hamna i en 1.0-app som saknar Game Center och de nya köpen.

## E1 Ny värld: Ishavsfjorden (sjö `f`)
- Tre nya zoner, med stigande krav:

  | Zon | Namn | Borr | Arter |
  |---|---|---|---|
  | z7 | Fjordmynningen | 3 | 38 |
  | z8 | Tångskogen | 3 | 46 |
  | z9 | Ishavsdjupet | 4 | 54 |

- Borr 4 är nya **Isbrytarborren** (20 000 mynt).
- Köpet `fjordkort` öppnar z7–z9 direkt, på samma sätt som `djupsjon` öppnar Djupsjön.
- **20 nya arter** (60 → 80, +33 %). Bara saltvattensfisk som går att pimpla genom havsis: torsk, kolja, sej, vitling,
  sill, lodda, polartorsk, stenbit, tånglake, hornsimpa, skrubbskädda, rödspätta, piggvar, hälleflundra, havskatt,
  kungsfisk m.fl.
  - Två är sällsynta (rar 4).
  - En sägenfisk (rar 5): **Ishavshajen**, som bara går upp under norrsken.
- Nytt bete, steg 6: **Sillbiten** (12 000).
- Nya kroppsformer i grafiken: torsk, plattfisk, haj, stenbit och havskatt.
- Egen strand vid fjorden: klippor, fyren och sjöboden i stället för stugan. Kiosken nås med knappen som förut.

## E2 Nya figurer
- **Sigge**, fiskaren vid fjorden. Han välkomnar spelaren i en pratbubbla, precis som Inga gör vid sjön.
- **Sjöboden** vid fjorden, en ny byggnad i tre steg:

  | Steg | Kostnad | Fördel |
  |---|---|---|
  | Bod | 5 000 | Fjordfisk säljs för 10 % mer |
  | Nätlagret | 12 000 | +1 sax vid fjorden |
  | Fyren | 25 000 | Fjordarterna syns på kortet med när de hugger |

- **Tre följeslagare** som sitter bredvid fiskaren. De är bara utseende och ger inga fördelar.

  | Följeslagare | Hur den fås |
  |---|---|
  | Katten Morris | 40 arter |
  | Hunden Lajka | Fjordsamlingen komplett |
  | Sälungen Pricken | Garderobsköpet |

## E3 Föremål, samlingar och utseende
- **Sex mössor** till fiskaren:

  | Mössa | Hur den fås |
  |---|---|
  | Röd tofsmössa | Från start |
  | Blå mössa | 1 500 mynt |
  | Pälsmössa | 4 000 mynt |
  | Fyrmössa | Norrsjön komplett |
  | Djuphavsmössa | Djupsjön komplett |
  | Guldmössa | Alla 80 arter |

- **Samlingar med belöning:** varje sjö som blir komplett ger en mössa eller en följeslagare plus mynt.
- **Garderoben** är en ny ruta där mössa och följeslagare väljs. Den nås från stugan och från inställningarna.

## E4 Nya köp
Priserna följer butiken: 1,99 / 2,99 / 3,99 / 4,99. Befintliga köp ändras inte.

| Köp | Typ | Pris | Innehåll |
|---|---|---|---|
| `fjordkort` | NON_CONSUMABLE | 3,99 | Öppnar Ishavsfjorden direkt. Den öppnas också genom att spela. |
| `fjordpaket` | NON_CONSUMABLE | 4,99 | Sillbiten, Isbrytarborren och 3 000 mynt. Erbjuds i kiosken i 72 timmar när fjorden syns första gången. |
| `garderob` | NON_CONSUMABLE | 2,99 | Alla mössor och Sälungen Pricken. |

## E5 Mål
- **I spelet** (sessionen «Nappknapp vid fiske», branchen `exp/e5`): nya uppdrag för fjorden och prestationer.
- **Game Center** (`app/`, ASC): tre topplistor och prestationerna från E5, inloggning utan att spelet väntar.

  | Topplista | Vad den räknar |
  |---|---|
  | Största fisken | gram |
  | Arter i journalen | antal |
  | Veckans fångst | mynt sålda |

- **Händelsen «Fjorden öppnar»:** sju dagar i spelet med ett dagligt fjorduppdrag och en gåva per dag, och en
  In-App Event i App Store (`asc-event.mjs`).

## E6 Säga till spelarna
- Märket «Nytt» på sjökortsknappen, fjorden, garderoben och de nya köpen, tills spelaren har öppnat dem.
- Servern skickar «Ny värld öppen! Isen har lagt sig på Ishavsfjorden.» en gång till spelare som har slutat.
- «Nyheter i versionen» finns på alla 15 språk.

## Släpp
Bygget går via `_lock/BYGGKO.md` och sedan TestFlight. Inskicket sker med AFTER_APPROVAL och med de tre nya köpen,
när 1.0 inte längre ligger i granskning.

## Checklista när 1.1 släpps
1. 1.0.1-självuppdateringen släpps från **master** med `tools/slapp.mjs`, som skriver `version.json`. Den har språken, nappen
   och AI-ljudet. Gör det före sammanslagningen nedan, så att master fortfarande är 1.0-kompatibel.
2. När 1.0 är godkänd:
   - Skapa 1.1 i ASC.
   - `node app/tools/asc-iap.mjs allt` skapar de tre nya köpen.
   - `node app/tools/asc-gamecenter.mjs allt` laddar upp topplistor och 43 prestationer med bilder (15 språk × 43 bilder,
     tar en stund). Ändras js/prestationer.js: kör `node tools/gc-prestationer.mjs` och `python tools/pix/gc_bilder.py` först.
     Därefter `asc-gamecenter.mjs version --version 1.1` (Game Center på appversionen).
   - `asc-app.mjs info` och `version` skickar texterna och «Nyheter i versionen» på 15 språk.
3. Bygg via BYGGKO och lägg ut i TestFlight. Skicka in med AFTER_APPROVAL och de nya köpen i samma reviewSubmission.
4. När 1.1 är godkänd:
   - Slå ihop v1.1 med master.
   - Därefter skriver `tools/slapp.mjs` till `version-1.1.json`. `version.json` rörs aldrig mer.
5. Sätt `NY_VARLD` i server/wrangler.toml till dagen då 1.1 släpps, och kör `bash tools/server-deploy.sh`.
6. In-App Event «Fjorden öppnar» med start samma dag:
   `node app/tools/asc-event.mjs skapa fjorden --start <släppdag>T08:00:00Z`,
   `node app/tools/asc-event.mjs bilder fjorden app/store/event/fjorden` och `node app/tools/asc-event.mjs skicka fjorden`.
   Ta nya bilder vid behov med `node tools/rok.mjs` (se tools/pix/event_bilder.py) och `python tools/pix/event_bilder.py`.
