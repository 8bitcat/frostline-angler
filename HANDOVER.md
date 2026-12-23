# Frostline Angler (Ice Fishing: Cozy Winter Lake) – överlämning 2026-12-23

## Läget nu
- **App Store:** 1.2 (bygge 4) är ute (READY_FOR_SALE, kollat 22 dec), med namnet «Ice Fishing: Cozy Winter Lake»,
  Guldrullen och 27 Game Center-prestationer.
- **Självuppdatering:** senaste är 1.1.11 (23 dec). 1.1.10 = all grafik omritad, 1.1.11 = texten vid dragmätaren syns hel (`version-1.1.json`). 1.2-appen läser också den filen.
- **Master** är enda grenen. Inget arbete pågår. Inga loopar, vakter, bakgrundsskal eller köjobb körs från sessionen.
- **Apprapporten** (https://kingensdator.taildec823.ts.net/rapport/frostline-angler/): 34/35 klara.
  p5 står `--vantar` och väntar på Apple.

## Omritningen 23 dec och App Store-version 1.3
- All grafik i spelet är omritad och släppt som självuppdatering 1.1.10/1.1.11. Före och efter:
  https://kingensdator.taildec823.ts.net/rapport/frostline-angler-omritning/
- **1.3 bygge 5** är VALID och IN_BETA_TESTING (Carl INSTALLED). Inskickskoll 0 fel, likhet högst 21 %.
- **Versionen 1.3 finns i ASC** (PREPARE_FOR_SUBMISSION, AFTER_APPROVAL): texter på 15 språk, bygge 5 kopplat, 36 nya
  App Store-bilder (en, sv), Game Center påslaget. **Inte inskickad.**
- **Game Center-bilderna** byts med `node app/tools/asc-gamecenter.mjs bytbilder` (kan köras om, minns var den var i
  `tools/out/gc-bilder.json`). Logg: `tools/out/gc-byt.txt`.
- **Väntar på beslut:** PPO-testet `db5c8e63` skulle tas ur inskicket `be27afaf`, men Apple svarar 409 «Cannot remove item
  because of state of reviewSubmission». Bara hela inskicket går att dra tillbaka, och där ligger också köpet
  isfiskepass. Dra inte tillbaka det utan ett ja.
- **Eventen** Fjorden och Midvinterlaxen är APPROVED med de gamla bilderna. De nya ligger i `app/store/event/`. De är inte
  uppladdade, eftersom ett byte på ett godkänt event kan kräva ny granskning.

### Ordningen från beslutet
1. **Ja:** dra tillbaka `be27afaf` (PATCH `canceled: true`). **Nej:** vänta tills Apple är klar med det, och starta inte testet.
2. `asc-gamecenter.mjs inskick --version 1.3` (prestationerna och topplistan frostline.helg i samma inskick), sedan
   `asc-app.mjs skicka`. Den tar också med isfiskepass, om köpet inte redan granskas eller är godkänt.
3. **När 1.3 är godkänd: skapa om PPO-testet** med samma idé och de nya bilderna, och starta det.
   - Nytt namn i `TEST.namn` i `app/tools/asc-ppo.mjs`, annars hittar verktyget det gamla testet.
   - Ta om `app/store/ppo-natt/en/iphone65-3.png` först (väderrutan ligger över mätaren).
   - `asc-ppo.mjs skapa`, `bilder`, `skicka 1.3`. När Apple har godkänt testet: `starta 1.3`.
   - Framsteg p5 (`--inte-vantar p5`, `--klar p5`) och klart-notis när testet är igång.
   - Ingen ny App Store-version på 14 dagar efter starten. Skriv in start- och slutdatum här.

## Nästa steg när tornet väcker sessionen
1. Följ «Ordningen från beslutet» ovan. Starta inte det gamla PPO-testet på 1.2.
2. Topplistan frostline.helg följer med 1.3.
3. **Avslag:** rätta och skicka in igen. Ändra inte priset på något köp som redan är ute.
4. **Ingen ny App Store-version** på 14 dagar efter att PPO-testet startat. Ett nytt bygge avbryter testet.
   Självuppdateringar går bra.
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
- ASC-läget 22 dec: 1.2 READY_FOR_SALE. Inskicken be27afaf och 8a9e73b2 står WAITING_FOR_REVIEW (GET `reviewSubmissions`).
- Beslut: `BESLUT.md` (raden 22 dec). Minnet: `project_release_1-2.md`.
- Tidigare prov och skärmbilder från rapporten: `D:\GamesProjects\kontrolltorn\app\rapporter\_verktyg\frostline\`.
