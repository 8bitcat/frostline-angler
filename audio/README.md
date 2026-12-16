# Ljudet i Frostline Angler

Ljudet är gjort med vår lokala AI på Carls dator eller klippt ur CC0-inspelningar. Inga ljud är köpta.

- **Effekterna** (`sfx/`, 25 filer) gjordes med Stable Audio Open, utom `sprattel` (16 dec 2026), som är klippt ur en
  riktig CC0-inspelning (freesound 563593, se `D:\GamesProjects\miljoljud\inspelat\KALLOR-sfx.md`).
- **Miljöljud** (`miljo/`, väntar på Carls OK): inspelade slingor för frusen sjö som ska ersätta musiken. Koden är klar
  men avstängd (`MILJO_PA` i `js/sound.js`). Se BESLUT.md.
- **Musiken** (`music/`) gjordes med ACE-Step: `meny` (stugan) och `sjo` (isen).
- Allt är kodat som AAC m4a. Toppen ligger på -1 dBFS.

Kedjan som gör ljudet ligger i `D:\GamesProjects\ai-ljud\`. Den startas med `fa_start.cmd`, som kör `fa_kedja.sh`
genom kön till grafikkortet. Där väljer `fa_valj.py auto` versioner, och `fa_valj.py kontroll` mäter de färdiga filerna.

**Nattspåret (`natt`, under norrskenet) saknas än.** ACE-Step gick över minnestaket på 6 GB i alla fyra försöken
den 15 december 2026. Under tiden spelar `js/sound.js` sjöspåret under norrskenet.

Så här gör du nattspåret senare:

1. Ställ ett jobb i kön till grafikkortet.
2. Kör `fa_start.cmd`. Färdiga filer hoppas över, så bara `natt` görs.
3. Kör `fa_valj.py musik natt=<n>`, eller `fa_valj.py auto`.
4. Släpp en självuppdatering med `node tools/slapp.mjs`.

Filerna här packas med i appen (`app/build.mjs`). Den här README-filen packas inte med.
