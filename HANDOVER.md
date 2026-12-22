# Frostline Angler – överlämning (2026-12-22, 1.2 ute, apprapporten 34/35, två inskick väntar på Apple)

## 22 dec: 1.2 är ute (READY_FOR_SALE). Stegen efter godkännandet är gjorda så långt det går
- **Inskick 1, `be27afaf-bd64-46f0-ac26-c3d3397246bc`** (WAITING_FOR_REVIEW): köpet isfiskepass (inAppPurchaseVersion
  77652b89, 3.99 USD) och PPO-testet `db5c8e63-2dcf-4011-90b7-ba313790be70` på 1.2.
- **Inskick 2, `8a9e73b2-051d-4a38-995a-2f95bfd95f65`** (WAITING_FOR_REVIEW): eventen Fjorden öppnar (6847643021,
  23 dec 08:00Z – 6 jan) och Midvinterlaxen (6849160582, syns 25 dec, pågår 1–31 jan).
  - Apple krävde `deepLink` på eventen. Nu: `frostline://fjorden` och `frostline://midvinterlax` (635a10b).
  - Bygget av 1.2 har schemat `frostline` i Info.plist, och SceneDelegate tar emot länken. Kollat i ~/xt/Frostline.
- p4 är klar (34/35). p5 står `--vantar` tills PPO-testet är godkänt.
- **Topplistan frostline.helg** (a4613d49) finns och står i PREPARE_FOR_SUBMISSION, men är **inte inskickad**.
  App Store-läget kräver högst 2 inskick som väntar samtidigt.

### När tornet väcker sessionen (Apple har beslutat)
1. Inskick 1 godkänt:
   - `node app/tools/asc-ppo.mjs starta 1.2`
   - `node D:/GamesProjects/kontrolltorn/app/tools/framsteg.mjs --rapport frostline-angler --inte-vantar p5`, sedan `--klar p5`
   - klart-notis
2. Något av inskicken klart: skicka topplistan frostline.helg i en egen reviewSubmission (reviewSubmissionItems med
   `gameCenterLeaderboardVersion`). `asc-gamecenter.mjs inskick` lägger också till en appversion, så använd det inte nu.
3. Avslag: rätta och skicka in igen. Bygg ingen ny appversion de 14 dagar PPO-testet går (till ungefär 6 jan efter start).

## 20 dec: väckt av tornet för p4/p5
- Kollat 20 dec: 1.2 står fortfarande som WAITING_FOR_REVIEW. Därför är p4 och p5 markerade `--vantar` i framsteg
  (33/35). Raden står i BESLUT.md (2f436f2).
- Inget arbete pågår. Inga loopar, vakter eller köjobb körs från den här sessionen.
- Gör stegen under «Väntar på Apple» nedan, i den ordningen, när tornet väcker sessionen för att 1.2 är godkänd.

## Läget nu
- **App Store:** 1.2 (bygge 4) är inskickad och väntar på granskning (WAITING_FOR_REVIEW, kollat 20 dec).
  - reviewSubmission 278ddc40, inskickad 18 dec kl. 13:08, AFTER_APPROVAL.
  - Ändringar: namnet «Ice Fishing: Cozy Winter Lake» på 15 språk, köpet Guldrullen och 27 Game Center-prestationer.
  - Carl stod som INSTALLED i TestFlight.
- **Självuppdatering:** senaste är **1.1.9 «Isfiskepasset»**. Den ligger i `version-1.1.json`, sha 0e6751b8…, kontrollerad på Pages.
  1.2-appen läser också `version-1.1.json`.
- **Master** är enda grenen. Inget arbete pågår och inga bakgrundsjobb körs.

## Klart i den här sessionen (rapporten https://kingensdator.taildec823.ts.net/rapport/frostline-angler/)
- Alla UX-, spelmoments-, animations- och utbyggnadsförslag samt p1, p2, p3, p6 och p7. Framsteg: 33/35.
- OTA:
  - 1.1.5: väder, Ingas beställningar, troféväggen, fångstbild och följeslagare.
  - 1.1.6: månadens sägenfisk (s5) och helgtävlingen (s4).
  - 1.1.7: rättning, samlingarna räknar inte säsongsfiskar.
  - 1.1.8: Vårisen (s8).
  - 1.1.9: Isfiskepasset (p6).
- Servern (frostline.8bitcat.io) är driftsatt med `/helg` och 88 arter, och SERVERTEST är GODKÄNT.
  Den ska driftsättas om (`bash tools/server-deploy.sh`) varje gång en art läggs till i `js/fiskar.js`.
- Köpet **isfiskepass** (id 6849189396, CONSUMABLE, 3.99 USD) står som READY_TO_SUBMIT, med en granskningsbild och Review Notes.
  Köpknappen i spelet visas först när Apple ger ett pris.
- Eventen i ASC: «Fjorden öppnar» (6847643021) och «Midvinterlaxen» (6849160582, 1–31 jan) är båda utkast med alla bilder klara.

## Väntar på Apple – gör detta när 1.2 är godkänd
1. `node app/tools/asc-event.mjs skapa fjorden --start <dag>T08:00:00Z`.
2. Skicka sedan eventen och köpet isfiskepass i **ett** inskick: `node app/tools/asc-event.mjs skicka fjorden,midvinterlax`.
   Lägg till isfiskepass i samma reviewSubmission som en inAppPurchaseVersion.
   - Kollat 20 dec (App Store-läget frågade): isfiskepass är **inte** det första köpet av sin typ, eftersom mynthink
     (CONSUMABLE) redan är APPROVED. Regeln `FIRST_CONSUMABLE_MUST_BE_SUBMITTED_ON_VERSION` gäller alltså inte, och
     köpet behöver ingen ny appversion.
   - Vägrar Apple ändå att ta köpet i samma reviewSubmission som eventen: skicka eventen först. Skicka köpet när det
     inskicket är klart, för sig med `inAppPurchaseSubmissions`.
   - Bygg aldrig en ny version bara för köpet, eftersom det avbryter PPO-planen. Ändra inte priset på något befintligt köp.
3. `node app/tools/asc-gamecenter.mjs allt` skapar topplistan `frostline.helg` (står i `app/gamecenter.json`). Skicka in den.
   Kollsteget tar ungefär 1 h.
4. p5, PPO-testet: `node app/tools/asc-ppo.mjs skicka 1.2`, sedan `starta`. Skicka **ingen** ny App Store-version på 14 dagar.
5. Rapportera:
   - `node D:/GamesProjects/kontrolltorn/app/tools/framsteg.mjs --rapport frostline-angler --klar p4`, sedan samma för p5.
   - Skicka en klart-notis och App Store-läget på en rad till Carl.
- Kör bara ett ASC-verktyg åt gången, och respektera `D:/GamesProjects/_lock/asc-paus.json`.

## Öppna frågor
- Inga beslut behövs från Carl.
- Master ligger 3 commits före origin (bara dokument: BESLUT och HANDOVER). Pushen 20 dec fick 403, eftersom gh var
  inloggat som carlpalsson och repot ägs av 8bitcat. Pusha med 8bitcat-kontot vid nästa släpp (`/byt-konto`).
- Worktreen `frostline-angler-e5` ger likhetskollen falsklarm. Den kan tas bort om den inte används.

## Bevis
- Prov och skärmbilder ligger i `D:\GamesProjects\kontrolltorn\app\rapporter\_verktyg\frostline\`:
  - skripten `prov-s4.mjs`, `prov-s5.mjs`, `prov-s8.mjs`, `prov-p6.mjs` och `iap-pass.mjs`
  - skärmbilderna i `efter/`
- Testerna gav «inga fel»:
  - `FA_PORT=8996 node tools/tur.mjs`
  - `FA_PORT=8997 node tools/fiskebot.mjs 4`. Port 8984 var upptagen av en annan app.
- `node tools/i18n-koll.mjs` → «Allt på plats».
- Beslut står i `BESLUT.md`, och minnet i `project_release_1-2.md`.
