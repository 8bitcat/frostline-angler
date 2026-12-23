# Frostline Angler (Ice Fishing: Cozy Winter Lake) – överlämning 2026-12-23

## Läget nu
- **App Store:** 1.2 (bygge 4) är ute (READY_FOR_SALE, kollat 22 dec), med namnet «Ice Fishing: Cozy Winter Lake»,
  Guldrullen och 27 Game Center-prestationer.
- **Självuppdatering:** senaste är 1.1.11 (23 dec). 1.1.10 = all grafik omritad, 1.1.11 = texten vid dragmätaren syns hel (`version-1.1.json`). 1.2-appen läser också den filen.
- **Master** är enda grenen. 1.3 väntar på Apple. Inga loopar, vakter, bakgrundsskal eller köjobb körs från sessionen.
- **Apprapporten** (https://kingensdator.taildec823.ts.net/rapport/frostline-angler/): 34/35 klara.
  p5 står `--vantar` och väntar på Apple.

## Omritningen 23 dec och App Store-version 1.3
- All grafik i spelet är omritad och släppt som självuppdatering 1.1.10/1.1.11. Före och efter:
  https://kingensdator.taildec823.ts.net/rapport/frostline-angler-omritning/
- **1.3 bygge 5** är VALID och IN_BETA_TESTING (Carl INSTALLED). Inskickskoll 0 fel, likhet högst 21 %.
- **Versionen 1.3 finns i ASC** (WAITING_FOR_REVIEW, AFTER_APPROVAL): texter på 15 språk, bygge 5 kopplat, 36 nya
  App Store-bilder (en, sv), Game Center påslaget. Topplistan frostline.helg följer med.
  Inskick `0710cf21-e86e-47e9-b49c-63c79e281495`, 23 dec 06:11. CHN är av (174 av 175 länder på).
- **1.3 ligger bredvid `be27afaf`** (köpet isfiskepass + PPO-testet `db5c8e63`). Det inskicket dras inte tillbaka: ett
  PPO-test avbryts inte av en ny version (OMRITNING.md punkt 6). Apple nekar dessutom att ta bort bara testet (409).
- **Game Center-bilderna tas efter godkännandet av 1.3.** 7 av 43 prestationer har nya bilder i en osänd version 2
  (fangst_1–3, arter_1–3, stor_1), och stor_2 är halvklar. Resten kör `asc-gamecenter.mjs bytbilder`. Kommandot minns var
  det var i `tools/out/gc-bilder.json` (ligger inte i git). Skicka aldrig prestationerna innan alla 43 är klara. Kör
  `inskick` med `--bara-topplistor` tills dess.
- **Eventen** Fjorden och Midvinterlaxen är APPROVED och **behåller de gamla bilderna**. De nya ligger i `app/store/event/`.

### När Apple är klar
1. **1.3 godkänd:** kör `asc-gamecenter.mjs bytbilder` när kvoten är ledig (~3 anrop per bild, 540 bilder kvar). Skicka sedan
   alla 43 i ett eget inskick utan appversion (Apple: «together with, or separately from, an app version»). Högst två inskick
   samtidigt. `inskick` lägger till en appversion, så gör posterna själv med `gameCenterAchievementVersion`.
2. **`be27afaf` godkänt:** starta inte det gamla PPO-testet, det visar den gamla grafiken.
3. **När 1.3 är godkänd: skapa om PPO-testet** med samma idé och de nya bilderna, och starta det.
   - Nytt namn i `TEST.namn` i `app/tools/asc-ppo.mjs`, annars hittar verktyget det gamla testet.
   - Ta om `app/store/ppo-natt/en/iphone65-3.png` först (väderrutan ligger över mätaren).
   - `asc-ppo.mjs skapa`, `bilder`, `skicka 1.3`. När Apple har godkänt testet: `starta 1.3`.
   - Framsteg p5 (`--inte-vantar p5`, `--klar p5`) och klart-notis när testet är igång.
   - Låt testet gå i minst 14 dagar. Skriv in start- och slutdatum här.

## Nästa steg när tornet väcker sessionen
1. Följ «När Apple är klar» ovan.
2. Topplistan frostline.helg skickas med 1.3.
3. **Avslag:** rätta och skicka in igen. Ändra inte priset på något köp som redan är ute.
4. En ny App Store-version avbryter inte ett pågående PPO-test (kollat hos Apple 23 dec).
- Kör bara ett ASC-verktyg åt gången, och respektera `D:/GamesProjects/_lock/asc-paus.json`.
- `asc-gamecenter.mjs allt` tar ungefär 1 minut per prestation (~30 min). Kör det i bakgrunden mot en loggfil.
  Den 22 dec var allt «oförändrat» t.o.m. arter_3, och körningen stoppades där.

## Öppna frågor
- Inga beslut behövs från Carl.
- Allt är pushat. Repots egen git-config hämtar 8bitcat-token via `gh auth token --user 8bitcat`, så `git push` fungerar
  utan att byta gh-konto.
- Worktreen `frostline-angler-e5` ger likhetskollen falsklarm. Den kan tas bort om den inte används.
- Servern (frostline.8bitcat.io) ska driftsättas om (`bash tools/server-deploy.sh`) varje gång en art läggs till i
  `js/fiskar.js`.

## Bevis
- Byggjobbet job-000475 (1.3 bygge 5) är använt i inskicket. Tornets väckning för det 23 dec 06:12 krävde inget mer.
- ASC-läget 23 dec 06:12: 1.2 ute. Inskicken 0710cf21 (1.3) och be27afaf WAITING_FOR_REVIEW, 8a9e73b2 COMPLETE (båda eventen APPROVED).
- Beslut: `BESLUT.md` (raden 22 dec). Minnet: `project_release_1-2.md`.
- Tidigare prov och skärmbilder från rapporten: `D:\GamesProjects\kontrolltorn\app\rapporter\_verktyg\frostline\`.
