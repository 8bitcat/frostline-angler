# Frostline Angler (Ice Fishing: Cozy Winter Lake) – avslutande överlämning 2026-12-22

## Läget nu
- **App Store:** 1.2 (bygge 4) är ute (READY_FOR_SALE, kollat 22 dec), med namnet «Ice Fishing: Cozy Winter Lake»,
  Guldrullen och 27 Game Center-prestationer.
- **Självuppdatering:** senaste är 1.1.9 «Isfiskepasset» (`version-1.1.json`). 1.2-appen läser också den filen.
- **Master** är enda grenen. Inget arbete pågår. Inga loopar, vakter, bakgrundsskal eller köjobb körs från sessionen.
- **Apprapporten** (https://kingensdator.taildec823.ts.net/rapport/frostline-angler/): 34/35 klara.
  p5 står `--vantar` och väntar på Apple.

## Väntar på Apple (två inskick, båda WAITING_FOR_REVIEW sedan 22 dec ~02:50 svensk tid)
- **Inskick 1, `be27afaf-bd64-46f0-ac26-c3d3397246bc`:**
  - köpet isfiskepass (iap 6849189396, inAppPurchaseVersion 77652b89, CONSUMABLE, 3.99 USD)
  - PPO-testet `db5c8e63-2dcf-4011-90b7-ba313790be70` «Skarmbilder: fjorden eller norrskenet» på 1.2
- **Inskick 2, `8a9e73b2-051d-4a38-995a-2f95bfd95f65`:**
  - eventet Fjorden öppnar (6847643021): syns och startar 23 dec 08:00Z, slutar 6 jan
  - eventet Midvinterlaxen (6849160582): syns 25 dec, pågår 1–31 jan
  - deepLinks `frostline://fjorden` och `frostline://midvinterlax` (commit 635a10b). Bygget av 1.2 har schemat
    `frostline` i Info.plist, och SceneDelegate tar emot länken. Kollat i WSL `~/xt/Frostline`.
- **Topplistan frostline.helg** (a4613d49) finns i ASC i läget PREPARE_FOR_SUBMISSION, men är **inte inskickad**.
  Den väntar eftersom högst 2 inskick får vänta samtidigt (App Store-läget).

## Nästa steg när tornet väcker sessionen
1. **Inskick 1 godkänt:**
   - `node app/tools/asc-ppo.mjs starta 1.2`
   - `node D:/GamesProjects/kontrolltorn/app/tools/framsteg.mjs --rapport frostline-angler --inte-vantar p5`, sedan `--klar p5`
   - klart-notis med `klart.mjs`
2. **Något av inskicken klart:**
   - Skicka topplistan frostline.helg i en egen reviewSubmission: POST `reviewSubmissions` och `reviewSubmissionItems`
     med `gameCenterLeaderboardVersion` (helgs version, hämtas från `/v2/gameCenterLeaderboards/a4613d49…/versions`),
     sedan PATCH `submitted: true`.
   - Använd **inte** `asc-gamecenter.mjs inskick`, eftersom det också lägger till en appversion.
   - Skriptet som användes för de andra inskicken: `C:\Users\palss\AppData\Local\Temp\claude\s\014359892754\scratchpad\skicka.mjs`
     (kan vara rensat; mönstret står i `app/tools/asc-event.mjs`, kommandot `skicka`).
3. **Avslag:** rätta och skicka in igen. Ändra inte priset på något köp som redan är ute.
4. **Ingen ny App Store-version** på 14 dagar efter att PPO-testet startat. Ett nytt bygge avbryter testet.
   Självuppdateringar går bra.
- Kör bara ett ASC-verktyg åt gången, och respektera `D:/GamesProjects/_lock/asc-paus.json`.
- `asc-gamecenter.mjs allt` tar ungefär 1 minut per prestation (~30 min). Kör det i bakgrunden mot en loggfil.
  Den 22 dec var allt «oförändrat» t.o.m. arter_3, och körningen stoppades där.

## Öppna frågor
- Inga beslut behövs från Carl.
- Master ligger 5 commits före origin (dokument och deepLink-rättningen). Pushen fick 403, eftersom gh är inloggat som
  carlpalsson och repot ägs av 8bitcat. Pusha med 8bitcat-kontot (`/byt-konto`) när inga andra sessioner behöver
  carlpalsson.
- Worktreen `frostline-angler-e5` ger likhetskollen falsklarm. Den kan tas bort om den inte används.
- Servern (frostline.8bitcat.io) ska driftsättas om (`bash tools/server-deploy.sh`) varje gång en art läggs till i
  `js/fiskar.js`.

## Bevis
- ASC-läget 22 dec: 1.2 READY_FOR_SALE. Inskicken be27afaf och 8a9e73b2 står WAITING_FOR_REVIEW (GET `reviewSubmissions`).
- Beslut: `BESLUT.md` (raden 22 dec). Minnet: `project_release_1-2.md`.
- Tidigare prov och skärmbilder från rapporten: `D:\GamesProjects\kontrolltorn\app\rapporter\_verktyg\frostline\`.
